"""Product staging under a disposable managed root, never the active installation."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch
import json
import os

from src.fable_realm.infrastructure import eidos_product_update as product
from tools.eidos.planner import digest


class ProductUpdateTest(TestCase):
    def setUp(self):
        temp=TemporaryDirectory(); self.addCleanup(temp.cleanup)
        self.local=Path(temp.name); env=patch.dict(os.environ,LOCALAPPDATA=str(self.local)); env.start(); self.addCleanup(env.stop)
        self.root=product.managed_root(); self.gate=Mock()
        self.relative="eidos_engine/ui.py"
        self.files={"EIDOS ENGINE.exe":b"test", "runtime/python.exe":b"test", "eidos_engine/__main__.py":b"pass\n", "eidos_engine/_edition.py":b"EDITION = 'dev'\n", self.relative:b"x = 1\n", "eidos-chrome/manifest.json":b'{"version":"1","permissions":[]}\n', "eidos-chrome/main.js":b"let x = 1;\n"}
        self.files["distribution-manifest.json"]=json.dumps({self.relative:digest(self.files[self.relative])}).encode()
        for name,data in self.files.items():
            target=self.root/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
        self.write_manifest()

    def write_manifest(self):
        (self.root/product.MARKER).write_text(product.HEADER+"\n"+"".join(digest(data)+"|"+name+"\n" for name,data in self.files.items()),encoding="utf-8",newline="\n")

    def package(self, relative=None, new=b"x = 2\n", category="engine-update"):
        relative=relative or self.relative;old=self.files[relative]
        return json.dumps({"format":1,"min_engine":"1.0.0","id":"test","name":"test","description":"test","category":category,"files":[{"path":relative,"before":digest(old),"after":digest(new),"replace":[{"old":old.decode(),"new":new.decode()}]}]}).encode()

    def test_stage_inverse_and_no_live_write(self):
        raw=self.package(); rows,signature,*_=product.review(self.gate,self.root,raw)
        rollback=product.stage(self.gate,self.root,raw,signature)
        stage=self.root.with_name(self.root.name+".pending-product")
        self.assertEqual((self.root/self.relative).read_bytes(),self.files[self.relative])
        self.assertEqual((stage/self.relative).read_bytes(),b"x = 2\n")
        product.inventory(stage)
        inverse=json.loads(rollback.read_bytes())
        self.assertEqual(inverse["files"][0]["after"],digest(self.files[self.relative]))
        self.assertTrue(self.root.with_name(self.root.name+".pending-product.ticket").is_file())
        with self.assertRaisesRegex(ValueError,"unfinished"):product.stage(self.gate,self.root,raw,signature)

    def test_recovery_preserves_verified_stage_and_ticket_then_allows_restage(self):
        raw=self.package(); _,signature,*_=product.review(self.gate,self.root,raw)
        product.stage(self.gate,self.root,raw,signature)
        stage,ticket=product.pending_paths(self.root)
        staged=(stage/self.relative).read_bytes(); marker=ticket.read_bytes()
        preview=product.recovery_review(self.gate,self.root)
        self.assertIn("Verified pending",preview["state"])
        archive=product.quarantine_pending_product(self.gate,self.root,preview["signature"])
        self.assertEqual((archive/"copy"/self.relative).read_bytes(),staged)
        self.assertEqual((archive/"ticket").read_bytes(),marker)
        self.assertFalse(product.pending_product_present(self.root))
        self.assertEqual((self.root/self.relative).read_bytes(),self.files[self.relative])
        product.stage(self.gate,self.root,raw,signature)

    def test_recovery_rejects_stale_preview_and_denied_access(self):
        stage,ticket=product.pending_paths(self.root)
        self.assertIsNone(product.recovery_review(self.gate,self.root))
        stage.mkdir()
        preview=product.recovery_review(self.gate,self.root)
        self.assertIn("without a ticket",preview["state"])
        ticket.write_bytes(b"partial")
        with self.assertRaisesRegex(ValueError,"preview changed"):
            product.quarantine_pending_product(self.gate,self.root,preview["signature"])
        self.gate.require.side_effect=PermissionError("denied")
        with self.assertRaises(PermissionError):
            product.recovery_review(self.gate,self.root)
        self.assertTrue(stage.is_dir())
        self.assertEqual(ticket.read_bytes(),b"partial")

    def test_recovery_ticket_only_after_publication_and_invalid_active(self):
        stage,ticket=product.pending_paths(self.root)
        manifest,_=product.inventory(self.root)
        ticket.write_text("0"*64+"\n"+manifest+"\n"+"a"*32+"\n",encoding="ascii")
        preview=product.recovery_review(self.gate,self.root)
        self.assertIn("was published",preview["state"])
        (self.root/self.relative).write_bytes(b"tampered")
        with self.assertRaisesRegex(ValueError,"mismatch"):
            product.quarantine_pending_product(self.gate,self.root,preview["signature"])
        self.assertTrue(ticket.exists())
        (self.root/self.relative).write_bytes(self.files[self.relative])
        archive=product.quarantine_pending_product(self.gate,self.root,preview["signature"])
        self.assertTrue((archive/"ticket").is_file())
        self.assertFalse(ticket.exists())

    def test_recovery_undoes_first_move_if_second_fails(self):
        stage,ticket=product.pending_paths(self.root)
        stage.mkdir(); (stage/"partial.txt").write_bytes(b"preserve")
        ticket.write_bytes(b"partial")
        preview=product.recovery_review(self.gate,self.root)
        original=Path.rename
        def fail_ticket(path,destination):
            if path==ticket:
                raise PermissionError("locked")
            return original(path,destination)
        with patch.object(Path,"rename",fail_ticket):
            with self.assertRaisesRegex(OSError,"Original files retained"):
                product.quarantine_pending_product(self.gate,self.root,preview["signature"])
        self.assertEqual((stage/"partial.txt").read_bytes(),b"preserve")
        self.assertEqual(ticket.read_bytes(),b"partial")

    def test_permission_and_scope(self):
        self.gate.require.side_effect=PermissionError("denied")
        with self.assertRaises(PermissionError):product.review(self.gate,self.root,self.package())
        self.gate.require.side_effect=None
        for path in ("runtime/python.exe","eidos_engine/_edition.py","eidos-chrome/main.js"):
            with self.assertRaises(ValueError):product.review(self.gate,self.root,self.package(path))
        raw=self.package("eidos-chrome/manifest.json",b'{"version":"2","permissions":["tabs"]}\n',"extension-update")
        with self.assertRaisesRegex(ValueError,"permission"):product.review(self.gate,self.root,raw)
        self.assertFalse(self.root.with_name(self.root.name+".pending-product").exists())

    def test_extension_and_conflict(self):
        raw=self.package("eidos-chrome/main.js",b"let x = 2;\n","extension-update")
        rows,signature,*_=product.review(self.gate,self.root,raw)
        self.assertEqual(rows[0].status,"READY")
        with self.assertRaisesRegex(ValueError,"preview changed"):product.stage(self.gate,self.root,raw,"stale")
        (self.root/self.relative).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError,"mismatch"):product.review(self.gate,self.root,raw)

    def test_user_edition_rejected_even_with_gate(self):
        self.files["eidos_engine/_edition.py"]=b"EDITION = 'user'\n"
        (self.root/"eidos_engine/_edition.py").write_bytes(self.files["eidos_engine/_edition.py"])
        self.write_manifest()
        with self.assertRaises(PermissionError):product.review(self.gate,self.root,self.package())

    def test_delivery_is_archived_only_after_verified_publication(self):
        workspace = self.local.parent / (self.local.name + "-workspace")
        workspace.mkdir()
        self.addCleanup(__import__("shutil").rmtree, workspace)
        raw = self.package()
        source = workspace / "update_product.eidos.json"
        source.write_bytes(raw)
        _, signature, *_ = product.review(self.gate, self.root, raw)
        rollback = product.stage(self.gate, self.root, raw, signature, workspace=workspace,
                                 source=source, source_identity=source.stat())
        self.assertEqual(product.finalize_deliveries(self.root, workspace), [])
        self.assertTrue(source.exists())
        stage, ticket = product.pending_paths(self.root)
        self.root.rename(self.root.with_name("old-installed"))
        stage.rename(self.root)
        ticket.unlink()
        messages = product.finalize_deliveries(self.root, workspace)
        self.assertIn("Archived product delivery", messages[0])
        self.assertFalse(source.exists())
        archive = workspace / "archive/eidos-updates/product" / rollback.parent.name
        self.assertEqual((archive / "package.eidos.json").read_bytes(), raw)
        self.assertEqual((archive / "rollback.eidos.json").read_bytes(), rollback.read_bytes())
        self.assertEqual(product.finalize_deliveries(self.root, workspace), [])
