from pathlib import Path
from datetime import datetime
import shutil

path = Path('src/fable_realm/ui/assets/interface/app/fullscreen.html')
source = path.read_bytes()
newline = b'\r\n' if b'\r\n' in source else b'\n'
text = source.decode('utf-8').replace('\r\n', '\n')
marker = '/* CREATIVE STUDIO — kinetic spring single chevron */'
end_marker = '/* GLOBAL TARS SMOOTH ENERGY WAVE — shared renderer */'
start = text.index(marker)
end = text.index(end_marker, start)
block = text[start:end]
old = "(() => {\n    const host = window.parent, doc = host.document;\n    const key = '__fableCreativeFluidHandle';"
new = "function installDrawerHandle(config) {\n    const host = window.parent, doc = host.document;\n    const key = config.runtimeKey;"
if block.count(old) != 1:
    raise SystemExit('Unexpected drawer runtime; no changes made.')
block = block.replace(old, new, 1)
closing = block.rfind('})();')
if closing < 0:
    raise SystemExit('Drawer runtime ending not found.')
block = block[:closing] + "}\n\ninstallDrawerHandle({runtimeKey: '__fableCreativeFluidHandle'});" + block[closing+5:]
updated = text[:start] + block + text[end:]
backup = path.with_name(path.name + '.02c_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '.bak')
shutil.copy2(path, backup)
try:
    path.write_bytes(updated.replace('\n', newline.decode()).encode('utf-8'))
except Exception:
    shutil.copy2(backup, path)
    raise
print('Updated:', path)
print('Backup:', backup)
