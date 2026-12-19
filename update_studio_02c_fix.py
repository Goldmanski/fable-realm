from pathlib import Path
from datetime import datetime
import re
import shutil

path = Path('src/fable_realm/ui/assets/interface/app/fullscreen.html')
source = path.read_bytes()
marker = '/* CREATIVE STUDIO — kinetic spring single chevron */'.encode()
end_marker = '/* GLOBAL TARS SMOOTH ENERGY WAVE — shared renderer */'.encode()
if source.count(marker) != 1 or source.count(end_marker) != 1:
    raise SystemExit('Unexpected runtime markers; no changes made.')
start = source.index(marker)
end = source.index(end_marker, start)
block = source[start:end]
pattern = rb'\(\(\)\s*=>\s*\{(\s*const host = window\.parent, doc = host\.document;\s*)const key = \'__fableCreativeFluidHandle\';'
block, count = re.subn(pattern, rb'function installDrawerHandle(config) {\1const key = config.runtimeKey;', block)
if count != 1 or block.count(b'})();') != 1:
    raise SystemExit('Unexpected drawer runtime; no changes made.')
newline = re.search(rb'\r*\n', block).group()
block = block.replace(b'})();', b'}' + newline + b"installDrawerHandle({runtimeKey: '__fableCreativeFluidHandle'});", 1)
updated = source[:start] + block + source[end:]
backup = path.with_name(path.name + '.02c_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '.bak')
shutil.copy2(path, backup)
try:
    path.write_bytes(updated)
except Exception:
    shutil.copy2(backup, path)
    raise
print('Updated:', path)
print('Backup:', backup)
