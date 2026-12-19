"""Fable Realm - Reading Room Book Designer 09B."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/assets/interface/book_preview.html': [('* { box-sizing: border-box; }',
                                                            '* { box-sizing: border-box; }\n'
                                                            ':root {\n'
                                                            '    --sheet-width: 420px; --sheet-height: '
                                                            '596px; --page-margin: 43px;\n'
                                                            '    --book-typeface: Georgia, serif; '
                                                            '--book-font-size: 16px; --book-leading: '
                                                            '1.48;\n'
                                                            '}'),
                                                           ('    width: 420px;\n    height: 600px;',
                                                            '    width: var(--sheet-width);\n'
                                                            '    height: var(--sheet-height);'),
                                                           ('padding: 45px 43px 48px;',
                                                            'padding: calc(var(--page-margin) + 2px) '
                                                            'var(--page-margin) calc(var(--page-margin) + '
                                                            '5px);'),
                                                           ('font: 16px/1.48 Georgia, serif;',
                                                            'font: '
                                                            'var(--book-font-size)/var(--book-leading) '
                                                            'var(--book-typeface);'),
                                                           ('font: 15px Georgia;',
                                                            'font: 15px var(--book-typeface);'),
                                                           ('width: 420px; height: 208px;',
                                                            'width: var(--sheet-width); height: 208px;'),
                                                           ('margin: -20px 0 15px -43px;',
                                                            'margin: -20px 0 15px calc(-1 * '
                                                            'var(--page-margin));'),
                                                           ('width: 840px; height: 100%;',
                                                            'width: calc(2 * var(--sheet-width)); height: '
                                                            '100%;'),
                                                           ('width: 420px; height: 600px; top: 0;',
                                                            'width: var(--sheet-width); height: '
                                                            'var(--sheet-height); top: 0;'),
                                                           ('height: 232px; object-fit: contain;',
                                                            'height: min(232px, calc(var(--sheet-height) * '
                                                            '.39)); object-fit: contain;'),
                                                           ('.compact-art .illustration { height: 170px; }',
                                                            '.compact-art .illustration { height: 128px; '
                                                            '}'),
                                                           ('const layoutKey = book.preferenceKey ? '
                                                            "'fable.book.layout.' + book.preferenceKey : "
                                                            "'';\n"
                                                            "let layout = 'balanced';\n"
                                                            'try {\n'
                                                            '    const saved = layoutKey && '
                                                            'sessionStorage.getItem(layoutKey);\n'
                                                            "    if (['balanced', 'illustrated', "
                                                            "'cinematic'].includes(saved)) layout = "
                                                            'saved;\n'
                                                            '} catch (_) { /* The default remains '
                                                            'available when storage is disabled. */ }\n'
                                                            'layoutPicker.value = layout;',
                                                            'const formats = {\n'
                                                            '    a5: {width: 420, height: 596, label: '
                                                            "'A5'},\n"
                                                            '    trade: {width: 432, height: 648, label: '
                                                            "'6 × 9 in'},\n"
                                                            '    a4: {width: 480, height: 679, label: '
                                                            "'A4'}\n"
                                                            '};\n'
                                                            'const fonts = {\n'
                                                            "    georgia: 'Georgia, serif',\n"
                                                            '    palatino: \'"Palatino Linotype", '
                                                            'Palatino, "Book Antiqua", serif\',\n'
                                                            "    sans: 'system-ui, sans-serif'\n"
                                                            '};\n'
                                                            "const layouts = ['balanced', 'illustrated', "
                                                            "'cinematic'];\n"
                                                            "const defaults = {format: 'a5', font: "
                                                            "'georgia', fontSize: 16, leading: 1.48, "
                                                            "margin: 43, layout: 'balanced', "
                                                            'illustrations: true};\n'
                                                            'const designKey = book.preferenceKey ? '
                                                            "'fable.book.design.' + book.preferenceKey : "
                                                            "'';\n"
                                                            '\n'
                                                            'function normalizeDesign(candidate = {}) {\n'
                                                            '    const number = (key, min, max) => {\n'
                                                            '        const value = '
                                                            'Number(candidate[key]);\n'
                                                            '        return Number.isFinite(value) && '
                                                            'value >= min && value <= max ? value : '
                                                            'defaults[key];\n'
                                                            '    };\n'
                                                            '    return {\n'
                                                            '        format: Object.hasOwn(formats, '
                                                            'candidate.format) ? candidate.format : '
                                                            'defaults.format,\n'
                                                            '        font: Object.hasOwn(fonts, '
                                                            'candidate.font) ? candidate.font : '
                                                            'defaults.font,\n'
                                                            "        fontSize: number('fontSize', 14, "
                                                            '20),\n'
                                                            "        leading: number('leading', 1.3, "
                                                            '1.8),\n'
                                                            "        margin: number('margin', 30, 62),\n"
                                                            '        layout: '
                                                            'layouts.includes(candidate.layout) ? '
                                                            'candidate.layout : defaults.layout,\n'
                                                            '        illustrations: typeof '
                                                            "candidate.illustrations === 'boolean' ? "
                                                            'candidate.illustrations : '
                                                            'defaults.illustrations,\n'
                                                            '    };\n'
                                                            '}\n'
                                                            '\n'
                                                            'let design = {...defaults};\n'
                                                            'try {\n'
                                                            '    const saved = designKey && '
                                                            'localStorage.getItem(designKey);\n'
                                                            '    if (saved) {\n'
                                                            '        const candidate = JSON.parse(saved);\n'
                                                            '        if (candidate && typeof candidate === '
                                                            "'object') design = "
                                                            'normalizeDesign(candidate);\n'
                                                            '    } else if (book.preferenceKey) {\n'
                                                            '        const legacyLayout = '
                                                            "sessionStorage.getItem('fable.book.layout.' + "
                                                            'book.preferenceKey);\n'
                                                            '        design = normalizeDesign({layout: '
                                                            'legacyLayout});\n'
                                                            '    }\n'
                                                            '} catch (_) { /* Preview remains usable when '
                                                            'storage is disabled. */ }\n'
                                                            'layoutPicker.value = design.layout;'),
                                                           ('const sceneStarts = [];',
                                                            'const sceneStarts = [];\n'
                                                            'const illustratedScenes = '
                                                            'book.chapters.reduce((count, chapter) =>\n'
                                                            '    count + chapter.scenes.filter(scene => '
                                                            'scene.image).length, 0);'),
                                                           ("if (layout === 'balanced' && scene.image)",
                                                            "if (design.layout === 'balanced' && "
                                                            'design.illustrations && scene.image)'),
                                                           ("if (layout === 'illustrated' && "
                                                            'firstScene.image)',
                                                            "if (design.layout === 'illustrated' && "
                                                            'design.illustrations && firstScene.image)'),
                                                           ("if (layout === 'illustrated' && scene.image)",
                                                            "if (design.layout === 'illustrated' && "
                                                            'design.illustrations && scene.image)'),
                                                           ("else if (layout === 'cinematic' && "
                                                            'scene.image)',
                                                            "else if (design.layout === 'cinematic' && "
                                                            'design.illustrations && scene.image)'),
                                                           ('const startsWithPlate = layout === '
                                                            "'illustrated' && "
                                                            'book.chapters[0]?.scenes[0]?.image;',
                                                            'const startsWithPlate = design.layout === '
                                                            "'illustrated' && design.illustrations && "
                                                            'book.chapters[0]?.scenes[0]?.image;'),
                                                           ('                if (!opensChapter && '
                                                            '!canStartScene(passages[0], initial)) {',
                                                            '                if (opensChapter && '
                                                            '!canStartScene(passages[0], initial)) '
                                                            "heading.classList.add('compact-art');\n"
                                                            '                if (!opensChapter && '
                                                            '!canStartScene(passages[0], initial)) {'),
                                                           ('    const width = spread.children.length * '
                                                            '420;',
                                                            '    const format = formats[design.format];\n'
                                                            '    const width = spread.children.length * '
                                                            'format.width;\n'
                                                            '    const height = format.height;'),
                                                           ('(viewportHeight - 4) / 640',
                                                            '(viewportHeight - 4) / (height + 40)'),
                                                           ('(600 + 40) * zoomed',
                                                            '(height + 40) * zoomed'),
                                                           ('(canvasHeight - 600 * zoomed)',
                                                            '(canvasHeight - height * zoomed)'),
                                                           ('    syncStructure(start, end);',
                                                            '    syncStructure(start, end);\n'
                                                            '    syncDesigner();'),
                                                           ("layoutPicker.addEventListener('change', () => "
                                                            '{\n'
                                                            '    const onBackCover = current === last;\n'
                                                            '    let sceneIndex = -1;\n'
                                                            '    if (current >= bodyStart && !onBackCover) '
                                                            '{\n'
                                                            '        sceneIndex = '
                                                            'sceneStarts.findLastIndex(start => start <= '
                                                            'current - bodyStart);\n'
                                                            '    }\n'
                                                            '    const previousPage = current;\n'
                                                            '    layout = layoutPicker.value;\n'
                                                            '    try {\n'
                                                            '        if (layoutKey) '
                                                            'sessionStorage.setItem(layoutKey, layout);\n'
                                                            '    } catch (_) { /* Layout changes still '
                                                            'work without storage. */ }\n'
                                                            '    compose();\n'
                                                            '    let destination = previousPage;\n'
                                                            '    if (onBackCover) destination = last;\n'
                                                            '    else if (sceneIndex >= 0) destination = '
                                                            'bodyStart + sceneStarts[sceneIndex];\n'
                                                            '    show(destination);\n'
                                                            '});',
                                                            'function applyDesign() {\n'
                                                            '    const format = formats[design.format];\n'
                                                            '    const vars = '
                                                            'document.documentElement.style;\n'
                                                            "    vars.setProperty('--sheet-width', "
                                                            "format.width + 'px');\n"
                                                            "    vars.setProperty('--sheet-height', "
                                                            "format.height + 'px');\n"
                                                            "    vars.setProperty('--page-margin', "
                                                            "design.margin + 'px');\n"
                                                            "    vars.setProperty('--book-typeface', "
                                                            'fonts[design.font]);\n'
                                                            "    vars.setProperty('--book-font-size', "
                                                            "design.fontSize + 'px');\n"
                                                            "    vars.setProperty('--book-leading', "
                                                            'design.leading);\n'
                                                            '}\n'
                                                            '\n'
                                                            'function syncDesigner() {\n'
                                                            '    const panel = '
                                                            "shell?.querySelector('.rr-book-structure');\n"
                                                            '    if (!panel) return;\n'
                                                            '    for (const field of '
                                                            "panel.querySelectorAll('[data-book-design]')) "
                                                            '{\n'
                                                            '        const key = '
                                                            'field.dataset.bookDesign;\n'
                                                            "        if (field.type === 'checkbox') "
                                                            'field.checked = design[key];\n'
                                                            '        else if (Number(field.value) !== '
                                                            'design[key] && field.value !== '
                                                            'String(design[key])) {\n'
                                                            '            field.value = design[key];\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '    const statuses = {\n'
                                                            '        format: '
                                                            'formats[design.format].label,\n'
                                                            '        pages: String(body.length),\n'
                                                            '        total: String(pages.length),\n'
                                                            '        art: String(design.illustrations ? '
                                                            'illustratedScenes : 0),\n'
                                                            '    };\n'
                                                            '    for (const item of '
                                                            "panel.querySelectorAll('[data-book-status]')) "
                                                            '{\n'
                                                            '        const value = '
                                                            'statuses[item.dataset.bookStatus];\n'
                                                            '        if (item.textContent !== value) '
                                                            'item.textContent = value;\n'
                                                            '    }\n'
                                                            '    for (const output of '
                                                            "panel.querySelectorAll('[data-book-value]')) "
                                                            '{\n'
                                                            '        const key = '
                                                            'output.dataset.bookValue;\n'
                                                            "        const value = key === 'leading' ? "
                                                            "design[key].toFixed(2) : design[key] + ' "
                                                            "px';\n"
                                                            '        if (output.textContent !== value) '
                                                            'output.textContent = value;\n'
                                                            '    }\n'
                                                            '}\n'
                                                            '\n'
                                                            'let nextDesign;\n'
                                                            'let designFrame = 0;\n'
                                                            'function queueDesign(changes, reset = false) '
                                                            '{\n'
                                                            '    nextDesign = normalizeDesign(reset ? '
                                                            'defaults : {...(nextDesign || design), '
                                                            '...changes});\n'
                                                            '    if (designFrame) return;\n'
                                                            '    designFrame = requestAnimationFrame(() => '
                                                            '{\n'
                                                            '        designFrame = 0;\n'
                                                            '        const updated = nextDesign;\n'
                                                            '        nextDesign = null;\n'
                                                            '        if (Object.keys(defaults).every(key '
                                                            '=> updated[key] === design[key])) {\n'
                                                            '            syncDesigner();\n'
                                                            '            return;\n'
                                                            '        }\n'
                                                            '        const onBackCover = current === '
                                                            'last;\n'
                                                            '        const chapterOpener = '
                                                            'chapterStarts.indexOf(current - bodyStart);\n'
                                                            '        const sceneIndex = current >= '
                                                            'bodyStart && !onBackCover\n'
                                                            '            ? sceneStarts.findLastIndex(start '
                                                            '=> start <= current - bodyStart) : -1;\n'
                                                            '        const previousPage = current;\n'
                                                            '        design = updated;\n'
                                                            '        try {\n'
                                                            '            if (designKey) '
                                                            'localStorage.setItem(designKey, '
                                                            'JSON.stringify(design));\n'
                                                            '        } catch (_) { /* Design can still be '
                                                            'edited in memory. */ }\n'
                                                            '        stopTurn();\n'
                                                            '        applyDesign();\n'
                                                            '        compose();\n'
                                                            '        let destination = previousPage;\n'
                                                            '        if (onBackCover) destination = last;\n'
                                                            '        else if (chapterOpener >= 0) '
                                                            'destination = bodyStart + '
                                                            'chapterStarts[chapterOpener];\n'
                                                            '        else if (sceneIndex >= 0) destination '
                                                            '= bodyStart + sceneStarts[sceneIndex];\n'
                                                            '        layoutPicker.value = design.layout;\n'
                                                            '        show(destination);\n'
                                                            '    });\n'
                                                            '}\n'
                                                            '\n'
                                                            'function designerChanged(event) {\n'
                                                            '    const input = '
                                                            "event.target.closest('.rr-book-design "
                                                            "[data-book-design]');\n"
                                                            '    if (!input || !bookHost?.isConnected) '
                                                            'return;\n'
                                                            "    if (event.type === 'input' && input.type "
                                                            "!== 'range') return;\n"
                                                            '    queueDesign({[input.dataset.bookDesign]: '
                                                            "input.type === 'checkbox' ? input.checked : "
                                                            'input.value});\n'
                                                            '}\n'
                                                            "shell?.addEventListener('input', "
                                                            'designerChanged, listenerOptions);\n'
                                                            "shell?.addEventListener('change', "
                                                            'designerChanged, listenerOptions);\n'
                                                            "shell?.addEventListener('click', event => {\n"
                                                            '    if (bookHost?.isConnected && '
                                                            "event.target.closest('.rr-book-design "
                                                            ".rr-book-reset')) queueDesign({}, true);\n"
                                                            '}, listenerOptions);\n'
                                                            "window.addEventListener('pagehide', () => "
                                                            'cancelAnimationFrame(designFrame), {once: '
                                                            'true});\n'
                                                            "layoutPicker.addEventListener('change', () => "
                                                            'queueDesign({layout: layoutPicker.value}));\n'
                                                            'applyDesign();')],
 'src/fable_realm/ui/assets/interface/book_preview_layout.html': [('.rr-book-structure.rr-tree { '
                                                                   'grid-template-rows: minmax(0, 1fr); }',
                                                                   '.rr-book-structure.rr-tree {\n'
                                                                   '    grid-template-rows: minmax(70px, '
                                                                   '1fr) minmax(109px, 1.55fr) auto;\n'
                                                                   '    overflow: auto;\n'
                                                                   '}\n'
                                                                   '.rr-book-design {\n'
                                                                   '    display: grid;\n'
                                                                   '    grid-template-columns: '
                                                                   'repeat(auto-fit, minmax(min(126px, '
                                                                   '100%), 1fr));\n'
                                                                   '    align-content: start;\n'
                                                                   '    gap: 8px 10px;\n'
                                                                   '}\n'
                                                                   '.rr-book-design label { display: grid; '
                                                                   'min-width: 0; gap: 3px; }\n'
                                                                   '.rr-book-design label > span { '
                                                                   'display: flex; justify-content: '
                                                                   'space-between; gap: 4px; }\n'
                                                                   '.rr-book-design output { color: '
                                                                   '#a4dfa9; white-space: nowrap; }\n'
                                                                   '.rr-book-design :is(select, input) { '
                                                                   'min-width: 0; width: 100%; '
                                                                   'accent-color: #70dc86; }\n'
                                                                   '.rr-book-design select {\n'
                                                                   '    min-height: 28px; padding: 2px '
                                                                   '4px; border: 1px solid #575c68;\n'
                                                                   '    border-radius: 3px; color: '
                                                                   '#d3dae2; background: #171d29; font: '
                                                                   'inherit;\n'
                                                                   '}\n'
                                                                   '.rr-book-design input[type="range"] { '
                                                                   'margin: 4px 0; }\n'
                                                                   '.rr-book-design .rr-book-check { '
                                                                   'display: flex; align-items: center; '
                                                                   'gap: 6px; align-self: center; }\n'
                                                                   '.rr-book-design .rr-book-check input { '
                                                                   'width: auto; }\n'
                                                                   '.rr-book-design .rr-book-reset { '
                                                                   'border-color: #575c68; border-radius: '
                                                                   '3px; justify-content: center; }\n'
                                                                   '.rr-book-status dl { display: flex; '
                                                                   'flex-wrap: wrap; gap: 4px 12px; '
                                                                   'margin: 0; }\n'
                                                                   '.rr-book-status dl > div { display: '
                                                                   'flex; gap: 5px; }\n'
                                                                   '.rr-book-status dd { margin: 0; color: '
                                                                   '#a4dfa9; }')],
 'src/fable_realm/ui/book_preview.py': [('    markup.append(\'<li><button type="button" '
                                         'data-book-target="back">Back '
                                         "cover</button></li></ul></nav></section></div>')",
                                         '    markup.append(\'<li><button type="button" '
                                         'data-book-target="back">Back cover</button></li>\')\n'
                                         '    markup.append(read_ui_asset("book_designer.html"))')],
 'src/fable_realm/ui/final_story_page.py': [('tab_title = "BOOK STRUCTURE"', 'tab_title = "BOOK DESIGNER"'),
                                            ('Open BOOK STRUCTURE to jump to the contents or a chapter.',
                                             'Open BOOK DESIGNER to navigate chapters, adjust the page '
                                             'design and view book status.'),
                                            ('Use BOOK STRUCTURE or the controls below the book.',
                                             'Use BOOK DESIGNER or the controls below the book.')]}
new_files = {'src/fable_realm/ui/assets/interface/book_designer.html': '</ul></nav></section>\n'
                                                           '<section class="rr-bios-channel">\n'
                                                           '    <h3>PAGE DESIGN <span>BIOS // '
                                                           'CH_02</span></h3>\n'
                                                           '    <div class="rr-book-design" '
                                                           'aria-label="Page design">\n'
                                                           '        <label><span>Format</span><select '
                                                           'data-book-design="format">\n'
                                                           '            <option value="a5">A5 · 148 × 210 '
                                                           'mm</option>\n'
                                                           '            <option value="trade">Trade · 6 × '
                                                           '9 in</option>\n'
                                                           '            <option value="a4">A4 · 210 × 297 '
                                                           'mm</option>\n'
                                                           '        </select></label>\n'
                                                           '        <label><span>Typeface</span><select '
                                                           'data-book-design="font">\n'
                                                           '            <option '
                                                           'value="georgia">Georgia</option>\n'
                                                           '            <option '
                                                           'value="palatino">Palatino</option>\n'
                                                           '            <option value="sans">Sans '
                                                           'serif</option>\n'
                                                           '        </select></label>\n'
                                                           '        <label><span>Text size <output '
                                                           'data-book-value="fontSize">16 '
                                                           'px</output></span>\n'
                                                           '            <input data-book-design="fontSize" '
                                                           'type="range" min="14" max="20" step="1" '
                                                           'value="16"></label>\n'
                                                           '        <label><span>Line spacing <output '
                                                           'data-book-value="leading">1.48</output></span>\n'
                                                           '            <input data-book-design="leading" '
                                                           'type="range" min="1.30" max="1.80" step="0.02" '
                                                           'value="1.48"></label>\n'
                                                           '        <label><span>Margins <output '
                                                           'data-book-value="margin">43 '
                                                           'px</output></span>\n'
                                                           '            <input data-book-design="margin" '
                                                           'type="range" min="30" max="62" step="1" '
                                                           'value="43"></label>\n'
                                                           '        <label><span>Illustration '
                                                           'layout</span><select '
                                                           'data-book-design="layout">\n'
                                                           '            <option '
                                                           'value="balanced">Balanced</option>\n'
                                                           '            <option '
                                                           'value="illustrated">Illustrated</option>\n'
                                                           '            <option '
                                                           'value="cinematic">Cinematic</option>\n'
                                                           '        </select></label>\n'
                                                           '        <label class="rr-book-check"><input '
                                                           'data-book-design="illustrations" '
                                                           'type="checkbox" checked>\n'
                                                           '            <span>Show scene '
                                                           'illustrations</span></label>\n'
                                                           '        <button type="button" '
                                                           'class="rr-book-reset">Reset design</button>\n'
                                                           '    </div>\n'
                                                           '</section>\n'
                                                           '<section class="rr-bios-channel '
                                                           'rr-book-status">\n'
                                                           '    <h3>BOOK STATUS <span>BIOS // '
                                                           'CH_03</span></h3>\n'
                                                           '    <div>\n'
                                                           '        <dl aria-live="polite">\n'
                                                           '            <div><dt>Format</dt><dd '
                                                           'data-book-status="format">—</dd></div>\n'
                                                           '            <div><dt>Story pages</dt><dd '
                                                           'data-book-status="pages">—</dd></div>\n'
                                                           '            <div><dt>Preview pages</dt><dd '
                                                           'data-book-status="total">—</dd></div>\n'
                                                           '            <div><dt>Scenes with art</dt><dd '
                                                           'data-book-status="art">—</dd></div>\n'
                                                           '        </dl>\n'
                                                           '    </div>\n'
                                                           '</section>\n'
                                                           '</div>\n'}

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
    for name, content in new_files.items():
        path = root / name
        data = content.encode("utf-8")
        if path.exists():
            if path.read_bytes() != data:
                raise SystemExit(f"Plik {name} juz istnieje i ma inna tresc. Przerwano bez zmian.")
        else:
            pending[path] = (None, data)
    if not pending:
        print("Patch jest juz wdrozony.")
        return
    backup=root / datetime.now().strftime("reading_room_09b_backup_%Y%m%d_%H%M%S_%f")
    for path in pending:
        if pending[path][0] is None:
            continue
        dest=backup/path.relative_to(root)
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(path,dest)
    done=[]
    try:
        for path,(old,data) in pending.items():
            current = path.read_bytes() if path.exists() else None
            if current != old:
                raise RuntimeError(f"Plik zmienil sie podczas instalacji: {path}")
            replace_file(path,data)
            done.append(path)
    except BaseException:
        for path in reversed(done):
            old = pending[path][0]
            if old is None:
                path.unlink()
            else:
                replace_file(path, old)
        raise
    print("OK - Reading Room 09B. Kopia:",backup)

if __name__=="__main__":
    main()

