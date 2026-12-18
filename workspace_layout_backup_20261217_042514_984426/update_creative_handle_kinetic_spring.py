from __future__ import annotations

import re
import shutil
from pathlib import Path

ROOT = Path.cwd()
TARGET_EXTS = {'.py', '.html', '.css', '.js'}
MARKERS = [
    'kick-right-motion',
    'kick-left-motion',
    'spring impulse',
    'KINETIC KINETIC KINETIC SPRING IMPULSE',
    'creative-drawer-handle',
    'drawer-handle',
    'handle-bidirectional',
    'Global Drawer Handle',
]

RIGHT_KEYFRAMES = """@keyframes kick-right-motion{0%{transform:translateX(0)}8%{transform:translateX(-2.6px);animation-timing-function:cubic-bezier(.65,0,.2,1)}14%{transform:translateX(4px);animation-timing-function:cubic-bezier(.2,.6,.35,1)}27%{transform:translateX(-1.5px);animation-timing-function:ease-in-out}36%{transform:translateX(.7px);animation-timing-function:ease-in-out}43%{transform:translateX(-.25px);animation-timing-function:ease-out}50%,100%{transform:translateX(0)}}"""

LEFT_KEYFRAMES = """@keyframes kick-left-motion{0%{transform:translateX(0)}8%{transform:translateX(2.6px);animation-timing-function:cubic-bezier(.65,0,.2,1)}14%{transform:translateX(-4px);animation-timing-function:cubic-bezier(.2,.6,.35,1)}27%{transform:translateX(1.5px);animation-timing-function:ease-in-out}36%{transform:translateX(-.7px);animation-timing-function:ease-in-out}43%{transform:translateX(.25px);animation-timing-function:ease-out}50%,100%{transform:translateX(0)}}"""

SVG_PATH_RIGHT = 'M2 2L7 7L2 12'
SVG_PATH_LEFT = 'M7 2L2 7L7 12'


def find_candidates(root: Path):
    for path in root.rglob('*'):
        if not path.is_file() or path.suffix.lower() not in TARGET_EXTS:
            continue
        if any(part in {'.git', '__pycache__', '.venv', 'venv', 'node_modules'} for part in path.parts):
            continue
        try:
            text = path.read_text(encoding='utf-8')
        except Exception:
            continue
        if any(marker in text for marker in MARKERS):
            yield path, text


def backup(path: Path):
    backup_path = path.with_suffix(path.suffix + '.bak_kinetic_spring')
    if not backup_path.exists():
        shutil.copy2(path, backup_path)


def patch_css_js(text: str) -> tuple[str, bool]:
    changed = False

    # Replace older right/left keyframes if present.
    patterns = [
        r'@keyframes\s+kick-right-motion\s*\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}',
        r'@keyframes\s+kick-left-motion\s*\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}',
        r'@keyframes\s+imp-spring\s*\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}',
        r'@keyframes\s+imp-anticipation\s*\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}',
        r'@keyframes\s+ks-spring\s*\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}',
        r'@keyframes\s+ks-kinetic\s*\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}',
        r'@keyframes\s+ks-hybrid-motion\s*\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}',
    ]

    replacements = {
        'kick-right-motion': RIGHT_KEYFRAMES,
        'kick-left-motion': LEFT_KEYFRAMES,
        'imp-spring': RIGHT_KEYFRAMES.replace('kick-right-motion', 'imp-spring'),
        'imp-anticipation': RIGHT_KEYFRAMES.replace('kick-right-motion', 'imp-anticipation'),
        'ks-spring': RIGHT_KEYFRAMES.replace('kick-right-motion', 'ks-spring'),
        'ks-kinetic': RIGHT_KEYFRAMES.replace('kick-right-motion', 'ks-kinetic'),
        'ks-hybrid-motion': RIGHT_KEYFRAMES.replace('kick-right-motion', 'ks-hybrid-motion'),
    }

    for name, replacement in replacements.items():
        pattern = re.compile(rf'@keyframes\s+{re.escape(name)}\s*\{{[^{{}}]*(?:\{{[^{{}}]*\}}[^{{}}]*)*\}}', re.S)
        new_text, count = pattern.subn(replacement, text)
        if count:
            text = new_text
            changed = True

    # Make arrow stroke a bit subtler if present.
    svg_patterns = [
        r'stroke-width="1.5"',
        r"stroke-width='1.5'",
        r'stroke_width\s*=\s*2',
    ]
    # Only within small arrow SVG snippets; perform conservative replacements around known arrow paths.
    for path_data in (SVG_PATH_RIGHT, SVG_PATH_LEFT):
        pat = re.compile(rf'({re.escape(path_data)}.*?stroke-width=)(["\']?)2\2', re.S)
        text, count = pat.subn(r'\g<1>\g<2>1.5\2', text)
        if count:
            changed = True

    # Ensure hovered glyph uses the same element, not separate centered glyph.
    if 'active-arrow' in text or 'active-arrow' in text:
        text = text.replace('active-arrow', 'active-arrow').replace('active-arrow', 'active-arrow')
        changed = True

    # Update labels if preview/demo code is still present.
    for old, new in [
        ('KINETIC KINETIC SPRING IMPULSE', 'KINETIC KINETIC KINETIC SPRING IMPULSE'),
        ('', ''),
        ('', ''),
    ]:
        if old in text:
            text = text.replace(old, new)
            changed = True

    return text, changed


def main():
    modified = []
    for path, text in find_candidates(ROOT):
        new_text, changed = patch_css_js(text)
        if changed and new_text != text:
            backup(path)
            path.write_text(new_text, encoding='utf-8')
            modified.append(path)

    if not modified:
        raise SystemExit('ValueError: Could not find current handle animation block. No files changed.')

    print('Updated kinetic spring handle animation in:')
    for path in modified:
        print(f' - {path}')
    print('\nDone. Restart Streamlit to see the changes.')


if __name__ == '__main__':
    main()
