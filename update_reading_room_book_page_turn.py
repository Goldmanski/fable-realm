"""Fable Realm - Reading Room Book Preview 09A.4."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/assets/interface/book_preview.html': [('#spread { position: absolute; '
                                                            'transform-origin: top left; }',
                                                            '#spread { position: relative; z-index: 1; }'),
                                                           ('@keyframes turn { from { transform: '
                                                            'perspective(1000px) rotateY(var(--turn)); '
                                                            'filter: brightness(.91); } to { transform: '
                                                            'none; filter: none; } }\n'
                                                            '.turn { animation: turn .24s ease-out; }\n'
                                                            '@media (prefers-reduced-motion: reduce) { '
                                                            '.turn { animation: none; } }',
                                                            '#book-object { position: absolute; '
                                                            'transform-origin: top left; isolation: '
                                                            'isolate; }\n'
                                                            '.book-binding, .paper-edge { position: '
                                                            'absolute; pointer-events: none; }\n'
                                                            '.book-binding {\n'
                                                            '    z-index: -2; inset: -2px -8px -10px;\n'
                                                            '    background: linear-gradient(90deg, '
                                                            '#121d1f, #395050 49%, #142023 50%, #304444 '
                                                            '51%, #141e21);\n'
                                                            '    border: 1px solid #6f5c40; border-radius: '
                                                            '9px;\n'
                                                            '    box-shadow: 0 15px 25px #000b, 0 3px 4px '
                                                            '#0009;\n'
                                                            '    left: calc(-1 * var(--paper-left) - '
                                                            '6px);\n'
                                                            '    right: calc(-1 * var(--paper-right) - '
                                                            '6px);\n'
                                                            '}\n'
                                                            '.paper-edge {\n'
                                                            '    z-index: -1; top: 4px; bottom: calc(-1 * '
                                                            'var(--paper-depth));\n'
                                                            '    background:\n'
                                                            '        repeating-linear-gradient(90deg, '
                                                            '#c0aa8c 0 1px, #eee1cb 1px 2px, #d6c1a0 2px '
                                                            '3px);\n'
                                                            '    border-bottom: 1px solid #a68e6d;\n'
                                                            '}\n'
                                                            '.paper-edge-left {\n'
                                                            '    width: calc(50% + var(--paper-left)); '
                                                            'left: calc(-1 * var(--paper-left));\n'
                                                            '    border-radius: 6px 0 0 6px;\n'
                                                            '}\n'
                                                            '.paper-edge-right {\n'
                                                            '    width: calc(50% + var(--paper-right)); '
                                                            'right: calc(-1 * var(--paper-right));\n'
                                                            '    border-radius: 0 6px 6px 0;\n'
                                                            '}\n'
                                                            '.paper-edge::after {\n'
                                                            '    content: ""; position: absolute; inset: '
                                                            'auto 0 0; height: var(--paper-depth);\n'
                                                            '    background: '
                                                            'repeating-linear-gradient(0deg, #ad9879 0 '
                                                            '1px, #e1d1b3 1px 2px, #cdb998 2px 3px);\n'
                                                            '    border-radius: inherit;\n'
                                                            '}\n'
                                                            '#book-object[data-shape="closed"] .paper-edge '
                                                            '{ top: 6px; border-radius: 4px; }\n'
                                                            '#book-object[data-shape="closed"] '
                                                            '.book-binding { inset-block-start: 2px; }\n'
                                                            '.page.left { background: '
                                                            'linear-gradient(90deg, #f8efde 82%, #f3e7d2 '
                                                            '94%, #dfcdb0 99%, #ceb997); }\n'
                                                            '.page.right { background: '
                                                            'linear-gradient(90deg, #d4bf9e 0, #ecdec4 4%, '
                                                            '#f8efde 13%); }\n'
                                                            '#spread > :is(.page.left, .page.right) { '
                                                            'box-shadow: inset 0 0 18px #98682a12; }\n'
                                                            '.paper-turn {\n'
                                                            '    position: absolute; width: 420px; height: '
                                                            '600px; top: 0; z-index: 3;\n'
                                                            '    pointer-events: none; perspective: '
                                                            '2700px;\n'
                                                            '}\n'
                                                            '.paper-turn.forward { left: 50%; '
                                                            'perspective-origin: left center; }\n'
                                                            '.paper-turn.backward { right: 50%; '
                                                            'perspective-origin: right center; }\n'
                                                            '.turn-leaf {\n'
                                                            '    position: relative; width: 100%; height: '
                                                            '100%;\n'
                                                            '    transform-style: preserve-3d;\n'
                                                            '    animation: leaf-turn 560ms '
                                                            'cubic-bezier(.44,.07,.45,.99) both;\n'
                                                            '}\n'
                                                            '.forward .turn-leaf { transform-origin: left '
                                                            'center; --turn-angle: -180deg; --lift-angle: '
                                                            '-88deg; --skew: 1.8deg; }\n'
                                                            '.backward .turn-leaf { transform-origin: '
                                                            'right center; --turn-angle: 180deg; '
                                                            '--lift-angle: 88deg; --skew: -1.8deg; }\n'
                                                            '.turn-face { position: absolute; inset: 0; '
                                                            'backface-visibility: hidden; }\n'
                                                            '.turn-face.reverse { transform: '
                                                            'rotateY(180deg); }\n'
                                                            '.turn-face .page { box-shadow: none; }\n'
                                                            '.turn-face::after {\n'
                                                            '    content: ""; position: absolute; inset: '
                                                            '0; border-radius: 6px;\n'
                                                            '    background: linear-gradient(90deg, '
                                                            'transparent 12%, #52381915 58%, #38251265 '
                                                            '87%, #fff8df55);\n'
                                                            '    opacity: 0; animation: leaf-shade 560ms '
                                                            'ease-in-out both;\n'
                                                            '}\n'
                                                            '.backward .turn-face::after { transform: '
                                                            'scaleX(-1); }\n'
                                                            '@keyframes leaf-turn {\n'
                                                            '    0% { transform: rotateY(0); }\n'
                                                            '    48% { transform: '
                                                            'rotateY(var(--lift-angle)) skewY(var(--skew)) '
                                                            'scaleY(.89); }\n'
                                                            '    100% { transform: '
                                                            'rotateY(var(--turn-angle)); }\n'
                                                            '}\n'
                                                            '@keyframes leaf-shade { 0%, 100% { opacity: '
                                                            '0; } 48% { opacity: .9; } }\n'
                                                            '.paper-turn.single-turn { left: 0; right: '
                                                            'auto; perspective-origin: center; }\n'
                                                            '.paper-turn.single-at-right { left: 50%; }\n'
                                                            '.single-turn .turn-leaf {\n'
                                                            '    animation-name: single-leaf;\n'
                                                            '    animation-duration: 390ms;\n'
                                                            '    --enter: -72deg;\n'
                                                            '}\n'
                                                            '.single-turn.backward .turn-leaf { --enter: '
                                                            '72deg; }\n'
                                                            '@keyframes single-leaf {\n'
                                                            '    from { transform: rotateY(var(--enter)); '
                                                            'filter: brightness(.84); }\n'
                                                            '    to { transform: rotateY(0deg); filter: '
                                                            'none; }\n'
                                                            '}\n'
                                                            '.resting-page { position: absolute; top: 0; '
                                                            'z-index: 2; pointer-events: none; }\n'
                                                            '.resting-page.left { left: 0; }\n'
                                                            '.resting-page.right { right: 0; }\n'
                                                            '.turn-under-page { opacity: 0; }\n'
                                                            '@media (prefers-reduced-motion: reduce) {\n'
                                                            '    .paper-turn, .resting-page { display: '
                                                            'none; }\n'
                                                            '    .turn-under-page { opacity: 1; }\n'
                                                            '}'),
                                                           ('<main id="stage" aria-label="Book '
                                                            'Preview"><div id="canvas"><div '
                                                            'id="spread"></div></div></main>',
                                                            '<main id="stage" aria-label="Book Preview">\n'
                                                            '    <div id="canvas">\n'
                                                            '        <div id="book-object">\n'
                                                            '            <div class="book-binding" '
                                                            'aria-hidden="true"></div>\n'
                                                            '            <div class="paper-edge '
                                                            'paper-edge-left" aria-hidden="true"></div>\n'
                                                            '            <div class="paper-edge '
                                                            'paper-edge-right" aria-hidden="true"></div>\n'
                                                            '            <div id="spread"></div>\n'
                                                            '        </div>\n'
                                                            '    </div>\n'
                                                            '</main>'),
                                                           ('const canvas = '
                                                            "document.getElementById('canvas');",
                                                            'const canvas = '
                                                            "document.getElementById('canvas');\n"
                                                            'const bookObject = '
                                                            "document.getElementById('book-object');\n"
                                                            'const motion = '
                                                            "matchMedia('(prefers-reduced-motion: "
                                                            "reduce)');"),
                                                           ('    const scale = Math.max(.01, '
                                                            'Math.min(1.15, (viewportWidth - 32) / width, '
                                                            '(viewportHeight - 32) / 600));',
                                                            '    const scale = Math.max(.01, '
                                                            'Math.min(1.15, (viewportWidth - 4) / (width + '
                                                            '54), (viewportHeight - 4) / 640));'),
                                                           ('Math.ceil(width * zoomed + 16)',
                                                            'Math.ceil((width + 54) * zoomed)'),
                                                           ('Math.ceil(600 * zoomed + 16)',
                                                            'Math.ceil((600 + 40) * zoomed)'),
                                                           ('    spread.style.left = (canvasWidth - width '
                                                            "* zoomed) / 2 + 'px';\n"
                                                            '    spread.style.top = (canvasHeight - 600 * '
                                                            "zoomed) / 2 + 'px';\n"
                                                            "    spread.style.transform = 'scale(' + "
                                                            "zoomed + ')';",
                                                            '    bookObject.style.left = (canvasWidth - '
                                                            "width * zoomed) / 2 + 'px';\n"
                                                            '    bookObject.style.top = (canvasHeight - '
                                                            "600 * zoomed) / 2 + 'px';\n"
                                                            "    bookObject.style.transform = 'scale(' + "
                                                            "zoomed + ')';"),
                                                           ('function show(target, animate = false) {\n'
                                                            '    target = Math.max(0, Math.min(last, '
                                                            'target));\n'
                                                            '    const direction = target < current ? 1 : '
                                                            '-1;',
                                                            'function updateBinding(start, end, pair) {\n'
                                                            '    const progress = last > 1 ? (start + end) '
                                                            '/ (2 * last) : 0;\n'
                                                            '    const thickness = Math.min(20, '
                                                            'Math.max(6, Math.sqrt(last) * 2.5));\n'
                                                            '    const closed = start === 0 || end === '
                                                            'last;\n'
                                                            '    let left = Math.round(thickness * '
                                                            'progress);\n'
                                                            '    let right = Math.round(thickness * (1 - '
                                                            'progress));\n'
                                                            '    if (closed) {\n'
                                                            '        left = start === 0 ? 1 : thickness;\n'
                                                            '        right = end === last ? 1 : '
                                                            'thickness;\n'
                                                            '    }\n'
                                                            '    bookObject.dataset.shape = closed ? '
                                                            "'closed' : pair ? 'spread' : 'single';\n"
                                                            '    '
                                                            "bookObject.style.setProperty('--paper-left', "
                                                            "left + 'px');\n"
                                                            '    '
                                                            "bookObject.style.setProperty('--paper-right', "
                                                            "right + 'px');\n"
                                                            '    '
                                                            "bookObject.style.setProperty('--paper-depth', "
                                                            "Math.round(3 + thickness * .3) + 'px');\n"
                                                            '}\n'
                                                            '\n'
                                                            'let activeTurn;\n'
                                                            'function stopTurn() {\n'
                                                            '    if (!activeTurn) return;\n'
                                                            '    '
                                                            "activeTurn.hiddenPage.classList.remove('turn-under-page');\n"
                                                            '    activeTurn.overlay.remove();\n'
                                                            '    activeTurn.restingPage?.remove();\n'
                                                            '    activeTurn = null;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function turnFace(page, reverse = false) {\n'
                                                            "    const face = node('div', '', reverse ? "
                                                            "'turn-face reverse' : 'turn-face');\n"
                                                            '    face.append(page.cloneNode(true));\n'
                                                            '    return face;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function turnSheet(outgoing, incoming, '
                                                            'forward) {\n'
                                                            '    if (motion.matches) return;\n'
                                                            '    const double = outgoing.length === 2 && '
                                                            'incoming.length === 2;\n'
                                                            '    const turnedSide = forward ? 0 : '
                                                            'incoming.length - 1;\n'
                                                            '    const hiddenPage = incoming[turnedSide];\n'
                                                            "    const overlay = node('div', '', "
                                                            "'paper-turn ' + (forward ? 'forward' : "
                                                            "'backward'));\n"
                                                            "    overlay.setAttribute('aria-hidden', "
                                                            "'true');\n"
                                                            '    overlay.inert = true;\n'
                                                            "    const leaf = node('div', '', "
                                                            "'turn-leaf');\n"
                                                            '    let restingPage;\n'
                                                            '    if (double) {\n'
                                                            '        const oldFace = outgoing[forward ? 1 '
                                                            ': 0];\n'
                                                            '        restingPage = '
                                                            'outgoing[turnedSide].cloneNode(true);\n'
                                                            '        '
                                                            'restingPage.classList.add("resting-page");\n'
                                                            '        restingPage.inert = true;\n'
                                                            '        '
                                                            'restingPage.setAttribute("aria-hidden", '
                                                            '"true");\n'
                                                            '        bookObject.append(restingPage);\n'
                                                            '        leaf.append(turnFace(oldFace), '
                                                            'turnFace(hiddenPage, true));\n'
                                                            '    } else {\n'
                                                            '        '
                                                            "overlay.classList.add('single-turn');\n"
                                                            '        // In single-page view the new leaf '
                                                            'folds into place within the page viewport.\n'
                                                            '        const newFace = '
                                                            'turnFace(hiddenPage);\n'
                                                            '        const snapshot = '
                                                            'newFace.firstElementChild;\n'
                                                            '        if (incoming.length === 2 && '
                                                            'turnedSide === 1) '
                                                            "overlay.classList.add('single-at-right');\n"
                                                            '        if (incoming.length === 1) {\n'
                                                            "            snapshot.classList.remove('left', "
                                                            "'right');\n"
                                                            "            snapshot.classList.add('solo');\n"
                                                            '        }\n'
                                                            '        leaf.append(newFace);\n'
                                                            '    }\n'
                                                            '    '
                                                            "hiddenPage.classList.add('turn-under-page');\n"
                                                            '    overlay.append(leaf);\n'
                                                            '    bookObject.append(overlay);\n'
                                                            '    activeTurn = {hiddenPage, overlay, '
                                                            'restingPage};\n'
                                                            "    leaf.addEventListener('animationend', "
                                                            'event => {\n'
                                                            '        if (event.target === leaf && '
                                                            'activeTurn?.overlay === overlay) stopTurn();\n'
                                                            '    });\n'
                                                            '}\n'
                                                            '\n'
                                                            "motion.addEventListener('change', stopTurn, "
                                                            'listenerOptions);\n'
                                                            '\n'
                                                            'function show(target, animate = false) {\n'
                                                            '    stopTurn();\n'
                                                            '    target = Math.max(0, Math.min(last, '
                                                            'target));\n'
                                                            '    const outgoing = '
                                                            'Array.from(spread.children);\n'
                                                            '    const oldStart = '
                                                            'pages.indexOf(outgoing[0]);\n'
                                                            '    const oldEnd = '
                                                            'pages.indexOf(outgoing[outgoing.length - '
                                                            '1]);'),
                                                           ("page.classList.remove('left', 'right', "
                                                            "'solo', 'turn');",
                                                            "page.classList.remove('left', 'right', "
                                                            "'solo');"),
                                                           ('        if (animate) {\n'
                                                            "            page.style.setProperty('--turn', "
                                                            "direction * 11 + 'deg');\n"
                                                            '            void page.offsetWidth;\n'
                                                            "            page.classList.add('turn');\n"
                                                            '        }\n'
                                                            '    }\n'
                                                            '    const folios',
                                                            '    }\n'
                                                            '    updateBinding(start, end, pair);\n'
                                                            '    const forward = oldEnd >= 0 && start === '
                                                            'oldEnd + 1;\n'
                                                            '    const backward = oldStart > 0 && end === '
                                                            'oldStart - 1;\n'
                                                            '    if (animate && (forward || backward)) '
                                                            'turnSheet(outgoing, visible, forward);\n'
                                                            '    const folios')]}

def replace_file(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        f.write(data)
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)

def main():
    pending = {}
    for name, edits in changes.items():
        path = root / name
        if not path.is_file():
            raise SystemExit(f"Brak {path}. Umiesc patch w katalogu glownym fable-realm.")
        old = data = path.read_bytes()
        eol = b"\r\n" if b"\r\n" in data else b"\n"
        for before, after in edits:
            a,b = [s.encode().replace(b"\n", eol) for s in (before,after)]
            if data.count(b) == 1 and a not in data.replace(b, bytes(), 1):
                continue
            if data.count(a)!=1 or b in data:
                raise SystemExit(f"Inna wersja {name}. Przerwano bez zmian.")
            data=data.replace(a,b,1)
        if data != old:
            pending[path]=(old,data)
    if not pending:
        print("Patch jest juz wdrozony.")
        return
    backup=root / datetime.now().strftime("reading_room_09a4_backup_%Y%m%d_%H%M%S_%f")
    for path in pending:
        dest=backup/path.relative_to(root)
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(path,dest)
    done=[]
    try:
        for path,(old,data) in pending.items():
            if path.read_bytes()!=old:
                raise RuntimeError(f"Plik zmienil sie podczas instalacji: {path}")
            replace_file(path,data)
            done.append(path)
    except BaseException:
        for path in reversed(done):
            replace_file(path,pending[path][0])
        raise
    print("OK - Reading Room 09A.4. Kopia:",backup)

if __name__=="__main__":
    main()

