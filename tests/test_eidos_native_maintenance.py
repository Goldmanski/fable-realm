"""Windows regression: the native maintenance child must not lock the install directory."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


PROBE = r"""
using System;
using System.Diagnostics;
using System.IO;
using System.Reflection;

static class MaintenanceProbe {
    static int Main(string[] args) {
        if (args.Length == 2 && (args[0] == "--retire" || args[0] == "--publish-product")) {
            Console.WriteLine(Directory.GetCurrentDirectory());
            Console.ReadLine();
            return 0;
        }
        string container = args[0];
        string neutral = Directory.GetCurrentDirectory();
        var restart = Launcher.ResumeStartInfo(container);
        if(restart.FileName!=Path.Combine(container,"EIDOS ENGINE.exe") || restart.Arguments!="--resume" || restart.WorkingDirectory!=container || restart.UseShellExecute)
            throw new IOException("Invalid product restart.");
        Console.WriteLine("resume launcher: PASS");
        string guarded = Path.Combine(container, "guarded");
        ManagedInstall.RequireNoPendingProduct(guarded);
        Directory.CreateDirectory(guarded+".pending-product");
        File.WriteAllText(Path.Combine(guarded+".pending-product","partial"),"keep");
        File.WriteAllText(guarded+".pending-product.ticket","keep");
        bool blocked=false;
        try { ManagedInstall.RequireNoPendingProduct(guarded); } catch(IOException) { blocked=true; }
        if(!blocked || !File.Exists(Path.Combine(guarded+".pending-product","partial")) || !File.Exists(guarded+".pending-product.ticket"))
            throw new IOException("Pending product guard failed.");
        Directory.Move(guarded+".pending-product", guarded+".recovery");
        blocked=false;
        try { ManagedInstall.RequireNoPendingProduct(guarded); } catch(IOException) { blocked=true; }
        if(!blocked || !File.Exists(guarded+".pending-product.ticket"))
            throw new IOException("Orphan ticket guard failed.");
        File.Move(guarded+".pending-product.ticket", guarded+".recovery.ticket");
        ManagedInstall.RequireNoPendingProduct(guarded);
        Console.WriteLine("pending guard: PASS");
        foreach (string mode in new[]{"--publish-product", "--retire"}) {
            string root = Path.Combine(container, "installation");
            string backup = Path.Combine(container, "backup-" + mode);
            Directory.CreateDirectory(root);
            Directory.SetCurrentDirectory(root);
            var info = Launcher.MaintenanceStartInfo(Assembly.GetExecutingAssembly().Location, mode, Process.GetCurrentProcess().Id);
            info.RedirectStandardOutput = true;
            info.RedirectStandardInput = true;
            using (var child = Process.Start(info)) {
                try {
                    Directory.SetCurrentDirectory(neutral);
                    string cwd = child.StandardOutput.ReadLine();
                    if (!String.Equals(Path.GetFullPath(cwd).TrimEnd('\\'), Path.GetFullPath(Path.GetTempPath()).TrimEnd('\\'), StringComparison.OrdinalIgnoreCase))
                        throw new IOException("Maintenance inherited a non-neutral working directory: " + cwd);
                    Directory.Move(root, backup);
                    if (child.HasExited || !Directory.Exists(backup)) throw new IOException("Directory move did not complete with live child.");
                    child.StandardInput.WriteLine();
                    if (!child.WaitForExit(5000) || child.ExitCode != 0) throw new IOException("Child failed.");
                    Console.WriteLine(mode + ": PASS");
                } finally {
                    Directory.SetCurrentDirectory(neutral);
                    if (!child.HasExited) { child.Kill(); child.WaitForExit(); }
                }
            }
        }
        return 0;
    }
}
"""


class NativeMaintenanceTests(unittest.TestCase):
    def test_child_does_not_lock_installation(self):
        if os.name != "nt":
            self.skipTest("Windows maintenance launcher")
        compiler = Path(os.environ["SystemRoot"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
        if not compiler.is_file():
            self.skipTest("Windows C# compiler unavailable")
        docs = Path(__file__).resolve().parents[1] / "docs/eidos"
        with tempfile.TemporaryDirectory(prefix="eidos-maintenance-probe-") as temp:
            root = Path(temp)
            sources = []
            for name in ("Launcher", "ManagedInstall"):
                path = root / (name + ".cs")
                path.write_text((docs / ("EIDOS_" + name + ".cs.txt")).read_text(encoding="utf8"), encoding="utf-8-sig")
                sources.append(str(path))
            probe = root / "Probe.cs"
            probe.write_text(PROBE, encoding="utf-8-sig")
            exe = root / "Probe.exe"
            command = [str(compiler), "/nologo", "/target:exe", "/platform:x64", "/main:MaintenanceProbe", "/out:" + str(exe)]
            command += ["/r:" + name + ".dll" for name in ("System.Windows.Forms", "System.Drawing", "System.Core", "Microsoft.CSharp", "System.IO.Compression", "System.IO.Compression.FileSystem")]
            subprocess.run(command + sources + [str(probe)], check=True, capture_output=True, timeout=30)
            result = subprocess.run([str(exe), str(root)], cwd=root, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("--publish-product: PASS", result.stdout)
            self.assertIn("--retire: PASS", result.stdout)
            self.assertIn("pending guard: PASS", result.stdout)
            self.assertIn("resume launcher: PASS", result.stdout)


if __name__ == "__main__":
    unittest.main()
