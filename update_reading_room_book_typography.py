"""Fable Realm - Book Typography 09F.1."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/assets/interface/book_designer.html': [('        <div class="rr-design-fields" '
                                                             'role="tabpanel" id="rr-design-type-panel" '
                                                             'data-design-panel="type" '
                                                             'aria-labelledby="rr-design-type" hidden>\n'
                                                             '            <label><span>Typeface</span><select '
                                                             'data-book-design="font">\n'
                                                             '                <option '
                                                             'value="georgia">Georgia</option>\n'
                                                             '                <option '
                                                             'value="palatino">Palatino</option>\n'
                                                             '                <option value="sans">Sans '
                                                             'serif</option>\n'
                                                             '            </select></label>\n'
                                                             '            <label><span>Text size <output '
                                                             'data-book-value="fontSize">16 '
                                                             'px</output></span>\n'
                                                             '                <input '
                                                             'data-book-design="fontSize" type="range" '
                                                             'min="14" max="20" step="1" value="16"></label>\n'
                                                             '            <label><span>Line spacing <output '
                                                             'data-book-value="leading">1.48</output></span>\n'
                                                             '                <input '
                                                             'data-book-design="leading" type="range" '
                                                             'min="1.30" max="1.80" step="0.02" '
                                                             'value="1.48"></label>\n'
                                                             '        </div>\n',
                                                             '        <div class="rr-design-fields '
                                                             'rr-type-fields" role="tabpanel" '
                                                             'id="rr-design-type-panel" '
                                                             'data-design-panel="type" '
                                                             'aria-labelledby="rr-design-type" hidden>\n'
                                                             '            <label><span>Apply to</span><select '
                                                             'data-type-role>\n'
                                                             '                <option value="body">Body '
                                                             'text</option>\n'
                                                             '                <option '
                                                             'value="dialogue">Dialogue</option>\n'
                                                             '                <option value="chapter">Chapter '
                                                             'heading</option>\n'
                                                             '                <option value="scene">Scene '
                                                             'heading</option>\n'
                                                             '            </select></label>\n'
                                                             '            <label><span>Typeface</span><select '
                                                             'data-type-field="font"></select></label>\n'
                                                             '            <label><span>Size (pt)</span><input '
                                                             'data-type-field="size" type="number" step="any" '
                                                             'inputmode="decimal" required></label>\n'
                                                             '            <label><span>Line '
                                                             'spacing</span><input data-type-field="leading" '
                                                             'type="number" min="1" max="2.2" step="any" '
                                                             'inputmode="decimal" required></label>\n'
                                                             '            <label><span>Weight</span><select '
                                                             'data-type-field="weight"><option '
                                                             'value="regular">Regular</option><option '
                                                             'value="bold">Bold</option></select></label>\n'
                                                             '            <label class="rr-book-check"><input '
                                                             'data-type-field="italic" '
                                                             'type="checkbox"><span>Italic</span></label>\n'
                                                             '            <div class="rr-type-sample" '
                                                             'aria-hidden="true" data-type-sample>Aa · Zażółć '
                                                             'gęślą jaźń</div>\n'
                                                             '            <button type="button" '
                                                             'class="rr-book-reset" data-type-reset>Reset '
                                                             'selected style</button>\n'
                                                             '        </div>\n')],
 'src/fable_realm/ui/assets/interface/book_preview.html': [('const fonts = {\n'
                                                            "    georgia: 'Georgia, serif',\n"
                                                            '    palatino: \'"Palatino Linotype", Palatino, '
                                                            '"Book Antiqua", serif\',\n'
                                                            "    sans: 'system-ui, sans-serif'\n"
                                                            '};\n'
                                                            "const layouts = ['balanced', 'illustrated', "
                                                            "'cinematic'];\n"
                                                            "const defaults = {format: 'a5', font: 'georgia', "
                                                            'fontSize: 16, leading: 1.48, margin: 43, layout: '
                                                            "'balanced', illustrations: true};\n"
                                                            'const designKey = book.preferenceKey ? '
                                                            "'fable.book.design.' + book.preferenceKey : '';\n"
                                                            '\n'
                                                            'function normalizeDesign(candidate = {}) {\n'
                                                            '    const number = (key, min, max) => {\n'
                                                            '        const value = Number(candidate[key]);\n'
                                                            '        return Number.isFinite(value) && value >= '
                                                            'min && value <= max ? value : defaults[key];\n'
                                                            '    };\n'
                                                            '    return {\n'
                                                            '        format: Object.hasOwn(formats, '
                                                            'candidate.format) ? candidate.format : '
                                                            'defaults.format,\n'
                                                            '        font: Object.hasOwn(fonts, '
                                                            'candidate.font) ? candidate.font : '
                                                            'defaults.font,\n'
                                                            "        fontSize: number('fontSize', 14, 20),\n"
                                                            "        leading: number('leading', 1.3, 1.8),\n"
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
                                                            'let design = {...defaults};\n',
                                                            'const fontOptions = {\n'
                                                            "    georgia: ['Georgia', 'Georgia, serif'],\n"
                                                            '    palatino: [\'Palatino\', \'"Palatino '
                                                            'Linotype", Palatino, Georgia, serif\'],\n'
                                                            "    cambria: ['Cambria', 'Cambria, Georgia, "
                                                            "serif'],\n"
                                                            '    times: [\'Times New Roman\', \'"Times New '
                                                            'Roman", Times, serif\'],\n'
                                                            "    constantia: ['Constantia', 'Constantia, "
                                                            "Georgia, serif'],\n"
                                                            '    sitka: [\'Sitka\', \'"Sitka Text", Sitka, '
                                                            "Cambria, serif'],\n"
                                                            "    candara: ['Candara', 'Candara, Calibri, "
                                                            "Arial, sans-serif'],\n"
                                                            "    sans: ['System Sans', 'system-ui, "
                                                            "sans-serif'],\n"
                                                            "    calibri: ['Calibri', 'Calibri, Arial, "
                                                            "sans-serif'],\n"
                                                            "    arial: ['Arial', 'Arial, sans-serif'],\n"
                                                            "    verdana: ['Verdana', 'Verdana, Arial, "
                                                            "sans-serif'],\n"
                                                            '    trebuchet: [\'Trebuchet MS\', \'"Trebuchet '
                                                            'MS", Arial, sans-serif\'],\n'
                                                            "    tahoma: ['Tahoma', 'Tahoma, Arial, "
                                                            "sans-serif'],\n"
                                                            '    consolas: [\'Consolas\', \'Consolas, "Courier '
                                                            'New", monospace\'],\n'
                                                            '    courier: [\'Courier New\', \'"Courier New", '
                                                            "monospace']\n"
                                                            '};\n'
                                                            'const typeRoles = {\n'
                                                            '    body: {min: 7, max: 24},\n'
                                                            '    dialogue: {min: 7, max: 24},\n'
                                                            '    chapter: {min: 9, max: 42, pixels: 30, '
                                                            'leading: 1.12},\n'
                                                            '    scene: {min: 8, max: 36, pixels: 20, leading: '
                                                            '1.16}\n'
                                                            '};\n'
                                                            'const weights = {regular: 400, bold: 700};\n'
                                                            "const layouts = ['balanced', 'illustrated', "
                                                            "'cinematic'];\n"
                                                            "const defaults = {format: 'a5', font: 'georgia', "
                                                            'fontSize: 16, leading: 1.48, margin: 43, layout: '
                                                            "'balanced', illustrations: true};\n"
                                                            'const designKey = book.preferenceKey ? '
                                                            "'fable.book.design.' + book.preferenceKey : '';\n"
                                                            '\n'
                                                            'function normalizeType(candidate = {}) {\n'
                                                            '    const styles = {};\n'
                                                            '    for (const [role, bounds] of '
                                                            'Object.entries(typeRoles)) {\n'
                                                            '        const input = candidate?.[role];\n'
                                                            '        if (!input) continue;\n'
                                                            '        const style = {};\n'
                                                            '        if (Object.hasOwn(fontOptions, '
                                                            'input.font)) style.font = input.font;\n'
                                                            '        if (Number.isFinite(input.size) && '
                                                            'input.size >= bounds.min && input.size <= '
                                                            'bounds.max) style.size = input.size;\n'
                                                            '        if (Number.isFinite(input.leading) && '
                                                            'input.leading >= 1 && input.leading <= 2.2) '
                                                            'style.leading = input.leading;\n'
                                                            '        if (Object.hasOwn(weights, input.weight)) '
                                                            'style.weight = input.weight;\n'
                                                            "        if (typeof input.italic === 'boolean') "
                                                            'style.italic = input.italic;\n'
                                                            '        if (Object.keys(style).length) '
                                                            'styles[role] = style;\n'
                                                            '    }\n'
                                                            '    return styles;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function normalizeDesign(candidate = {}) {\n'
                                                            '    const number = (key, min, max) => {\n'
                                                            '        const value = Number(candidate[key]);\n'
                                                            '        return Number.isFinite(value) && value >= '
                                                            'min && value <= max ? value : defaults[key];\n'
                                                            '    };\n'
                                                            '    return {\n'
                                                            '        format: Object.hasOwn(formats, '
                                                            'candidate.format) ? candidate.format : '
                                                            'defaults.format,\n'
                                                            '        font: Object.hasOwn(fontOptions, '
                                                            'candidate.font) ? candidate.font : '
                                                            'defaults.font,\n'
                                                            "        fontSize: number('fontSize', 14, 20),\n"
                                                            "        leading: number('leading', 1.3, 1.8),\n"
                                                            "        margin: number('margin', 30, 62),\n"
                                                            '        layout: '
                                                            'layouts.includes(candidate.layout) ? '
                                                            'candidate.layout : defaults.layout,\n'
                                                            '        illustrations: typeof '
                                                            "candidate.illustrations === 'boolean' ? "
                                                            'candidate.illustrations : '
                                                            'defaults.illustrations,\n'
                                                            '        typography: '
                                                            'normalizeType(candidate.typography)\n'
                                                            '    };\n'
                                                            '}\n'
                                                            '\n'
                                                            '// The PDF scales each logical sheet to its '
                                                            'physical dimensions. Reverse the same\n'
                                                            '// vertical transform to give edited text the '
                                                            'requested physical point size.\n'
                                                            'function pointsPerSheetPixel(format) {\n'
                                                            '    return (format.paperHeight - .2) * 72 / 25.4 '
                                                            '/ format.height;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function effectiveType(role) {\n'
                                                            '    const points = '
                                                            'pointsPerSheetPixel(formats[design.format]);\n'
                                                            '    const body = design.typography.body || {};\n'
                                                            '    const bodyStyle = {\n'
                                                            '        font: body.font ?? design.font,\n'
                                                            '        size: body.size ?? design.fontSize * '
                                                            'points,\n'
                                                            '        leading: body.leading ?? design.leading,\n'
                                                            "        weight: body.weight ?? 'regular',\n"
                                                            '        italic: body.italic ?? false\n'
                                                            '    };\n'
                                                            "    if (role === 'body') return bodyStyle;\n"
                                                            '    const style = design.typography[role] || {};\n'
                                                            "    if (role === 'dialogue') return "
                                                            '{...bodyStyle, ...style};\n'
                                                            '    const heading = typeRoles[role];\n'
                                                            '    return {\n'
                                                            '        font: bodyStyle.font, size: '
                                                            'heading.pixels * points, leading: '
                                                            'heading.leading,\n'
                                                            "        weight: 'bold', italic: false, ...style\n"
                                                            '    };\n'
                                                            '}\n'
                                                            '\n'
                                                            "let activeTypeRole = 'body';\n"
                                                            'let design = normalizeDesign();\n'),
                                                           ('.dialogue.continuation { text-indent: 0; }',
                                                            '.dialogue.continuation { text-indent: 0; }\n'
                                                            '.narration {\n'
                                                            '    font-family: var(--type-body-family);\n'
                                                            '    font-size: var(--type-body-size); '
                                                            'line-height: var(--type-body-leading);\n'
                                                            '    font-weight: var(--type-body-weight); '
                                                            'font-style: var(--type-body-style);\n'
                                                            '}\n'
                                                            '.dialogue {\n'
                                                            '    font-family: var(--type-dialogue-family);\n'
                                                            '    font-size: var(--type-dialogue-size); '
                                                            'line-height: var(--type-dialogue-leading);\n'
                                                            '    font-weight: var(--type-dialogue-weight); '
                                                            'font-style: var(--type-dialogue-style);\n'
                                                            '}\n'
                                                            '.chapter-heading {\n'
                                                            '    font-family: var(--type-chapter-family);\n'
                                                            '    font-size: var(--type-chapter-size); '
                                                            'line-height: var(--type-chapter-leading);\n'
                                                            '    font-weight: var(--type-chapter-weight); '
                                                            'font-style: var(--type-chapter-style);\n'
                                                            '}\n'
                                                            '.scene-heading {\n'
                                                            '    font-family: var(--type-scene-family);\n'
                                                            '    font-size: var(--type-scene-size); '
                                                            'line-height: var(--type-scene-leading);\n'
                                                            '    font-weight: var(--type-scene-weight); '
                                                            'font-style: var(--type-scene-style);\n'
                                                            '}'),
                                                           ("    vars.setProperty('--book-typeface', "
                                                            'fonts[design.font]);\n'
                                                            "    vars.setProperty('--book-font-size', "
                                                            "design.fontSize + 'px');\n"
                                                            "    vars.setProperty('--book-leading', "
                                                            'design.leading);',
                                                            "    vars.setProperty('--book-typeface', "
                                                            "fontOptions[effectiveType('body').font][1]);\n"
                                                            "    vars.setProperty('--book-font-size', "
                                                            "design.fontSize + 'px');\n"
                                                            "    vars.setProperty('--book-leading', "
                                                            'design.leading);\n'
                                                            '    for (const role of Object.keys(typeRoles)) {\n'
                                                            '        const style = effectiveType(role);\n'
                                                            "        const property = '--type-' + role;\n"
                                                            "        vars.setProperty(property + '-family', "
                                                            'fontOptions[style.font][1]);\n'
                                                            "        vars.setProperty(property + '-size', "
                                                            'style.size / pointsPerSheetPixel(format) + '
                                                            "'px');\n"
                                                            "        vars.setProperty(property + '-leading', "
                                                            'style.leading);\n'
                                                            "        vars.setProperty(property + '-weight', "
                                                            'weights[style.weight]);\n'
                                                            "        vars.setProperty(property + '-style', "
                                                            "style.italic ? 'italic' : 'normal');\n"
                                                            '    }'),
                                                           ('    const statuses = {\n'
                                                            '        format: formats[design.format].label,',
                                                            '    syncType(panel);\n'
                                                            '    const statuses = {\n'
                                                            '        format: formats[design.format].label,'),
                                                           ("        const value = key === 'leading' ? "
                                                            "design[key].toFixed(2) : design[key] + ' px';",
                                                            "        const value = design[key] + ' px'; // "
                                                            'Page geometry uses logical preview pixels.'),
                                                           ('        if (Object.keys(defaults).every(key => '
                                                            'updated[key] === design[key])) {',
                                                            '        if (JSON.stringify(updated) === '
                                                            'JSON.stringify(design)) {'),
                                                           ("shell?.addEventListener('change', "
                                                            'designerChanged, listenerOptions);\n'
                                                            "shell?.addEventListener('click', event => {",
                                                            "shell?.addEventListener('change', "
                                                            'designerChanged, listenerOptions);\n'
                                                            '\n'
                                                            'function syncType(panel) {\n'
                                                            '    const rolePicker = '
                                                            "panel.querySelector('[data-type-role]');\n"
                                                            '    if (!rolePicker) return;\n'
                                                            '    rolePicker.value = activeTypeRole;\n'
                                                            '    const style = effectiveType(activeTypeRole);\n'
                                                            '    const fontPicker = '
                                                            'panel.querySelector(\'[data-type-field="font"]\');\n'
                                                            '    if (!fontPicker.options.length) {\n'
                                                            '        const doc = fontPicker.ownerDocument;\n'
                                                            '        for (const [key, [label, family]] of '
                                                            'Object.entries(fontOptions)) {\n'
                                                            '            const option = '
                                                            "doc.createElement('option');\n"
                                                            '            option.value = key;\n'
                                                            '            option.textContent = label;\n'
                                                            '            option.style.fontFamily = family;\n'
                                                            '            fontPicker.add(option);\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '    for (const field of '
                                                            "panel.querySelectorAll('[data-type-field]')) {\n"
                                                            '        const key = field.dataset.typeField;\n'
                                                            "        if (key === 'size') {\n"
                                                            '            field.min = '
                                                            'typeRoles[activeTypeRole].min;\n'
                                                            '            field.max = '
                                                            'typeRoles[activeTypeRole].max;\n'
                                                            '        }\n'
                                                            "        if (field.type === 'checkbox') "
                                                            'field.checked = style[key];\n'
                                                            "        else if (field.type === 'number') "
                                                            'field.value = '
                                                            'String(Number(style[key].toFixed(2)));\n'
                                                            '        else field.value = style[key];\n'
                                                            '    }\n'
                                                            '    '
                                                            "panel.querySelector('[data-type-reset]').disabled "
                                                            '= !design.typography[activeTypeRole];\n'
                                                            '    const sample = '
                                                            "panel.querySelector('[data-type-sample]');\n"
                                                            '    sample.style.fontFamily = '
                                                            'fontOptions[style.font][1];\n'
                                                            '    sample.style.fontWeight = '
                                                            'weights[style.weight];\n'
                                                            '    sample.style.fontStyle = style.italic ? '
                                                            "'italic' : 'normal';\n"
                                                            '}\n'
                                                            '\n'
                                                            'function typeChanged(event) {\n'
                                                            '    const control = '
                                                            "event.target.closest('.rr-book-design "
                                                            '[data-type-role], .rr-book-design '
                                                            "[data-type-field]');\n"
                                                            '    if (!control || !bookHost?.isConnected) '
                                                            'return;\n'
                                                            "    if (control.hasAttribute('data-type-role')) "
                                                            '{\n'
                                                            '        if (!Object.hasOwn(typeRoles, '
                                                            'control.value)) return;\n'
                                                            '        activeTypeRole = control.value;\n'
                                                            '        '
                                                            "syncType(control.closest('.rr-book-structure'));\n"
                                                            '        return;\n'
                                                            '    }\n'
                                                            '    let value = control.value;\n'
                                                            "    if (control.type === 'checkbox') value = "
                                                            'control.checked;\n'
                                                            "    if (control.type === 'number') {\n"
                                                            '        value = control.valueAsNumber;\n'
                                                            '        if (!Number.isFinite(value) || '
                                                            '!control.checkValidity()) {\n'
                                                            '            control.reportValidity();\n'
                                                            '            return;\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '    updateType({[control.dataset.typeField]: '
                                                            'value});\n'
                                                            '}\n'
                                                            '\n'
                                                            'function updateType(changes, reset = false) {\n'
                                                            '    const typography = {...(nextDesign || '
                                                            'design).typography};\n'
                                                            '    if (reset) delete '
                                                            'typography[activeTypeRole];\n'
                                                            '    else typography[activeTypeRole] = '
                                                            '{...typography[activeTypeRole], ...changes};\n'
                                                            '    queueDesign({typography});\n'
                                                            '}\n'
                                                            "shell?.addEventListener('change', typeChanged, "
                                                            'listenerOptions);\n'
                                                            '\n'
                                                            "shell?.addEventListener('click', event => {"),
                                                           ("    if (event.target.closest('.rr-book-design "
                                                            ".rr-book-reset')) queueDesign({}, true);",
                                                            "    if (event.target.closest('.rr-book-design "
                                                            "[data-type-reset]')) updateType({}, true);\n"
                                                            '    else if '
                                                            "(event.target.closest('.rr-book-design "
                                                            ".rr-book-reset')) queueDesign({}, true);")],
 'src/fable_realm/ui/assets/interface/book_preview_layout.html': [('/* Book Designer styles are scoped to its '
                                                                   'tab above. */',
                                                                   '.rr-type-fields input[type="number"] {\n'
                                                                   '    min-height: 28px; padding: 2px 6px; '
                                                                   'border: 1px solid #575c68;\n'
                                                                   '    border-radius: 3px; color: #d3dae2; '
                                                                   'background: #171d29; font: inherit;\n'
                                                                   '}\n'
                                                                   '.rr-type-fields input:invalid { '
                                                                   'border-color: #db7763; }\n'
                                                                   '.rr-type-fields .rr-type-sample {\n'
                                                                   '    min-height: 30px; padding: 3px 6px; '
                                                                   'align-self: center;\n'
                                                                   '    font-size: 16px; overflow-wrap: '
                                                                   'anywhere;\n'
                                                                   '}\n'
                                                                   '.rr-type-fields [data-type-reset] { '
                                                                   'align-self: center; }\n'
                                                                   '.rr-type-fields [data-type-reset]:disabled '
                                                                   '{ opacity: .48; cursor: default; }')]}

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
    backup=root / datetime.now().strftime("reading_room_09f1_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Reading Room 09F.1. Kopia:",backup)

if __name__=="__main__":
    main()

