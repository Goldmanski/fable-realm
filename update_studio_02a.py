from pathlib import Path
from datetime import datetime
import shutil
import subprocess

PATCH = '--- a/src/fable_realm/ui/workspace_layout.py\n+++ b/src/fable_realm/ui/workspace_layout.py\n@@ -2,6 +2,22 @@\n import streamlit as st\n \n from ._assets import read_ui_asset\n+\n+\n+DRAWER_HANDLE_VARIANTS = {\n+    "workspace": {\n+        "orientation": "horizontal",\n+        "palette": "blue",\n+        "expand_label": "»",\n+        "collapse_label": "«",\n+    },\n+    "workflow": {\n+        "orientation": "vertical",\n+        "palette": "gold",\n+        "expand_label": "⌄",\n+        "collapse_label": "⌃",\n+    },\n+}\n \n \n def render_workspace_layout(host, navigation, right, frame, prefix):\n@@ -19,16 +35,44 @@\n     st.html(styles)\n \n \n-def render_sidebar_toggle(prefix):\n-    """Return the persistent, per-screen collapsed state."""\n+def render_drawer_toggle(prefix, variant="workspace"):\n+    """Render a drawer toggle and return its collapsed state."""\n+    config = DRAWER_HANDLE_VARIANTS[variant]\n     state_key = f"{prefix}_drawer_closed"\n     collapsed = bool(st.session_state.get(state_key, True))\n     action = "expand" if collapsed else "collapse"\n+    label = config["expand_label"] if collapsed else config["collapse_label"]\n+    if prefix == "creative_sidebar":\n+        help_text = None\n+    elif variant == "workflow":\n+        help_text = "Show workflow progress" if collapsed else "Hide workflow progress"\n+    else:\n+        help_text = "Show workspace navigation" if collapsed else "Hide workspace navigation"\n+\n     st.button(\n-        "»" if collapsed else "«",\n+        label,\n         key=f"{prefix}_{action}",\n-        help=None if prefix == "creative_sidebar" else ("Show workspace navigation" if collapsed else "Hide workspace navigation"),\n+        help=help_text,\n         on_click=lambda: st.session_state.update({state_key: not collapsed}),\n         use_container_width=True,\n     )\n     return collapsed\n+\n+\n+def render_sidebar_toggle(prefix):\n+    """Preserve compatibility with existing workspace screens."""\n+    return render_drawer_toggle(prefix, variant="workspace")\n+\n+\n+# ============================================================\n+# MANUAL TESTS\n+# ============================================================\n+\n+if __name__ == "__main__":\n+    workspace = DRAWER_HANDLE_VARIANTS["workspace"]\n+    workflow = DRAWER_HANDLE_VARIANTS["workflow"]\n+    assert workspace["orientation"] == "horizontal"\n+    assert workspace["palette"] == "blue"\n+    assert workflow["orientation"] == "vertical"\n+    assert workflow["palette"] == "gold"\n+    print("DRAWER HANDLE VARIANTS PASSED")\n'

root = Path(__file__).resolve().parent
relative = Path("src/fable_realm/ui/workspace_layout.py")
target = root / relative
if not target.is_file():
    raise SystemExit("Run this script from the Fable Realm project root.")

payload = PATCH.encode("utf-8")
subprocess.run(["git", "apply", "--check", "-"], input=payload, cwd=root, check=True)
backup = root / ("studio_02a_backup_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f")) / relative
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(target, backup)
try:
    subprocess.run(["git", "apply", "-"], input=payload, cwd=root, check=True)
    compile(target.read_text(encoding="utf-8"), str(target), "exec")
except Exception:
    shutil.copy2(backup, target)
    raise
print(f"Updated: {relative}")
print(f"Backup: {backup.relative_to(root)}")
