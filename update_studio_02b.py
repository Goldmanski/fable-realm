"""Extract the existing drawer palette without changing its blue defaults."""
from pathlib import Path
from datetime import datetime
import re
import shutil

path = Path('src/fable_realm/ui/assets/interface/workspace/layout.html')
marker = '/* GLOBAL BLUE DRAWER HANDLE'
palette = {
    'border': ('#5368bc', '#a88b52'),
    'surface': ('#191f36', '#302719'),
    'text': ('#a6b5ff', '#dfc18a'),
    'background': ('#101725', '#201b13'),
    'accent': ('#5264E8', '#c4a46a'),
    'hover-surface': ('#202a49', '#42351f'),
    'glow-strong': ('#657dff88', '#d8b87888'),
    'glow-soft': ('#657dff44', '#d8b87844'),
    'focus': ('#c5d0ff', '#ead6ac'),
    'pulse-soft': ('#5264e844', '#c4a46a44'),
    'pulse-strong': ('#657dff99', '#d8b87899'),
    'surface-alt': ('#171e32', '#302719'),
    'pulse-border': ('#1828B0', '#80632d'),
    'reduced-glow': ('rgba(82,100,232,.42)', 'rgba(196,164,106,.42)'),
    'chevron': ('#B5C4F5', '#dfc18a'),
    'chevron-hover': ('#e3e9ff', '#fff0cc'),
    'inset-glow': ('rgba(82,100,232,.20)', 'rgba(196,164,106,.20)'),
    'highlight': ('rgba(205,211,255,.12)', 'rgba(255,230,180,.12)'),
    'outer-glow': ('rgba(82,100,232,.18)', 'rgba(196,164,106,.18)'),
    'outer-glow-wide': ('rgba(38,56,204,.12)', 'rgba(160,120,48,.12)'),
}

def update(source):
    if '--fable-drawer-palette-border:' in source:
        raise ValueError('Palette already installed.')
    if source.count(marker) != 1:
        raise ValueError('Unexpected layout.html version.')
    before, after = source.split(marker, 1)
    replacements = {blue: f'var(--fable-drawer-palette-{name}, {blue})' for name, (blue, gold) in palette.items()}
    pattern = re.compile('|'.join(re.escape(x) for x in sorted(replacements, key=len, reverse=True)))
    # Keep the existing global keyframe declarations and external palette fallback intact.
    after = pattern.sub(lambda m: replacements[m.group()], after)
    after = after.replace('var(--fable-button-blue-border-hover, var(--fable-drawer-palette-accent, #5264E8))', 'var(--fable-drawer-palette-hover-border, var(--fable-button-blue-border-hover, #5264E8))')
    gold_rules = '\n'.join(f'    --fable-drawer-palette-{name}: {gold};' for name, (blue, gold) in palette.items())
    rules = ('/* Optional gold drawer palette. Blue defaults remain unchanged. */\n'
             '__HOST__.fable-drawer-gold {\n' + gold_rules + '\n'
             '    --fable-drawer-palette-hover-border: #c4a46a;\n}\n\n')
    return before + rules + marker + after

if __name__ == '__main__':
    original = path.read_bytes()
    source = original.decode('utf-8')
    result = update(source)
    backup = path.with_name(path.name + '.' + datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '.bak')
    shutil.copy2(path, backup)
    try:
        path.write_bytes(result.encode('utf-8'))
    except Exception:
        shutil.copy2(backup, path)
        raise
    print(f'Updated: {path}\nBackup: {backup}')
