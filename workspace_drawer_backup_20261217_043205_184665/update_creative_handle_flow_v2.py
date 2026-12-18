"""Refine the approved Creative Studio drawer animation only."""
from pathlib import Path
from datetime import datetime
import shutil

ROOT = Path(__file__).resolve().parent
LAYOUT = Path('src/fable_realm/ui/assets/interface/workspace/layout.html')
MARK = '/* CREATIVE STUDIO — seamless directional chevron flow */'
VERSION = '/* Drawer flow v2: 14px pitch, centered hover icon */'


def patch(source):
    if VERSION in source:
        return source
    if source.count(MARK) != 1:
        raise ValueError('Expected previous handle flow update. No files changed.')
    start = source.index(MARK)
    end = source.index('</style>', start)
    section = source[start:end]

    def replace_once(old, new):
        nonlocal section
        if section.count(old) != 1:
            raise ValueError(f'Unexpected handle style: {old}. No files changed.')
        section = section.replace(old, new, 1)

    replace_once("width='18' height='14' viewBox='0 0 18 14'", "width='14' height='14' viewBox='0 0 14 14'")
    replace_once('background-size: 18px 14px', 'background-size: 14px 14px')
    replace_once('background-position: -36px center', 'background-position: -28px center')
    replace_once('background-position: -18px center', 'background-position: -14px center')
    # Keep the original 12px/s travel speed, but reduce the pitch.
    replace_once('fable-drawer-chevron-flow 1.5s', 'fable-drawer-chevron-flow 1.166667s')
    icon = '''background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='9' height='14' viewBox='0 0 9 14'%3E%3Cpath d='M2 2L7 7L2 12' fill='none' stroke='%23c5d0ff' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E") !important;
    background-repeat: no-repeat !important;
    background-size: 9px 14px !important;
    background-position: center center !important;'''
    replace_once('animation-play-state: paused !important;', 'animation: none !important;\n    ' + icon)
    replace_once('background-position: 5px center !important;', icon)
    section = section.replace('Repeating 18px tile', 'Repeating 14px tile')
    return source[:start] + VERSION + '\n' + section + source[end:]


def main():
    path = ROOT / LAYOUT
    original = path.read_text(encoding='utf-8-sig')
    updated = patch(original)
    if updated == original:
        print('Already installed.')
        return
    backup = ROOT / ('creative_handle_flow_v2_backup_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f')) / LAYOUT
    backup.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, backup)
    try:
        path.write_text(updated, encoding='utf-8')
    except Exception:
        shutil.copy2(backup, path)
        raise
    print('Updated handle flow. Backup:', backup)


if __name__ == '__main__':
    main()
