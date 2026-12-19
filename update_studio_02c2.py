from pathlib import Path
from datetime import datetime
import re
import shutil

path = Path('src/fable_realm/ui/assets/interface/app/fullscreen.html')
source = path.read_bytes()
start_marker = b'function installDrawerHandle(config) {'
end_marker = b"installDrawerHandle({runtimeKey: '__fableCreativeFluidHandle'});"
if source.count(start_marker) != 1 or source.count(end_marker) != 1:
    raise SystemExit('Unexpected drawer runtime; no changes made.')
start = source.index(start_marker)
end = source.index(end_marker, start)
block = source[start:end]
newline = re.search(rb'\r*\n', block).group()
# Replace complete JS string literals, including compound selectors.
fields = {
    'st-key-creative_workbench': 'hostClass',
    'st-key-creative_navigation': 'navigationClass',
    'st-key-creative_sidebar_expand': 'expandClass',
    'st-key-creative_sidebar_collapse': 'collapseClass',
    'st-key-creative_workspace': 'workspaceClass',
    'st-key-creative_gallery_scroll': 'contentClass',
    'st-key-creative_select_': 'cardPrefix',
}
for literal in fields:
    if literal.encode() not in block:
        raise SystemExit(f'Missing selector {literal}; no changes made.')

def replace_string(match):
    value = match.group(1).decode('utf-8')
    if not any(key in value for key in fields):
        return match.group()
    for key, field in fields.items():
        value = value.replace(key, '${config.' + field + '}')
    return ('`' + value + '`').encode('utf-8')

block = re.sub(rb"'([^'\r\n]*)'", replace_string, block)
if any(key.encode() in block for key in fields):
    raise SystemExit('Unconverted selector; no changes made.')
config = ["installDrawerHandle({", "    runtimeKey: '__fableCreativeFluidHandle',"]
config += [f"    {field}: '{literal}'," for literal, field in fields.items()]
config += ['});']
updated = source[:start] + block + newline.join(line.encode() for line in config) + source[end + len(end_marker):]
backup = path.with_name(path.name + '.02c2_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '.bak')
shutil.copy2(path, backup)
try:
    path.write_bytes(updated)
except Exception:
    shutil.copy2(backup, path)
    raise
print('Updated:', path)
print('Backup:', backup)
