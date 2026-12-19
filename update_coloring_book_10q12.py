"""Fable Realm - Coloring Book 10Q.1 + 10Q.2."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/application/coloring_page_design.py': [('    if not isinstance(value, dict) or set(value) '
                                                          '- set(DEFAULTS):',
                                                          "    additional = {'margin_top', 'margin_bottom', "
                                                          "'margin_inner', 'margin_outer',\n"
                                                          "                  'crop_x', 'crop_y', "
                                                          "'crop_zoom', 'crop_fit', 'title_size'}\n"
                                                          '    if not isinstance(value, dict) or set(value) '
                                                          '- set(DEFAULTS) - additional:'),
                                                         ('        elif key in ("margin", "text_size"):',
                                                          '        elif key == "crop_fit":\n'
                                                          '            valid = item in ("contain", "cover")\n'
                                                          '        elif key in ("margin_top", '
                                                          '"margin_bottom", "margin_inner", '
                                                          '"margin_outer"):\n'
                                                          '            valid = isinstance(item, int) and not '
                                                          'isinstance(item, bool) and 5 <= item <= 40\n'
                                                          '        elif key in ("crop_x", "crop_y"):\n'
                                                          '            valid = isinstance(item, int) and not '
                                                          'isinstance(item, bool) and 0 <= item <= 100\n'
                                                          '        elif key == "crop_zoom":\n'
                                                          '            valid = isinstance(item, int) and not '
                                                          'isinstance(item, bool) and 100 <= item <= 200\n'
                                                          '        elif key == "title_size":\n'
                                                          '            valid = isinstance(item, int) and not '
                                                          'isinstance(item, bool) and 10 <= item <= 36\n'
                                                          '        elif key in ("margin", "text_size"):'),
                                                         ('item in ("georgia", "cambria", "arial")',
                                                          'item in ("georgia", "cambria", "arial", "times", '
                                                          '"palatino", "verdana")')],
 'src/fable_realm/ui/assets/interface/coloring_book_layout.html': [('</style>',
                                                                    '.rr-layout-presets '
                                                                    '{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:5px;margin:6px '
                                                                    '0;}\n'
                                                                    '.rr-layout-presets button '
                                                                    '{min-height:42px;white-space:normal;}\n'
                                                                    '.rr-layout-presets '
                                                                    'button[aria-pressed="true"] '
                                                                    '{background:#263779;color:#fff;}\n'
                                                                    '</style>')],
 'src/fable_realm/ui/coloring_book_frontend/index.html': [('#color-print-root .color-print-art { flex: 1;',
                                                           '#color-print-root .color-print-art { '
                                                           'overflow:hidden; flex: 1;')],
 'src/fable_realm/ui/coloring_book_frontend/workspace.js': [("['typeface', 'Typeface', [['georgia', "
                                                             "'Georgia'], ['cambria', 'Cambria'], ['arial', "
                                                             "'Arial']]],",
                                                             "['typeface', 'Typeface', [['georgia', "
                                                             "'Georgia'], ['cambria', 'Cambria'], ['arial', "
                                                             "'Arial'], ['times', 'Times New Roman'], "
                                                             "['palatino', 'Palatino'], ['verdana', "
                                                             "'Verdana']]],"),
                                                            ('    panel.append(scopeLabel);\n'
                                                             '    for (const [key, caption, choices] of '
                                                             'selections)',
                                                             '    panel.append(scopeLabel);\n'
                                                             "    const presets = node('div', '', "
                                                             "'rr-layout-presets');\n"
                                                             '    for (const [layout, label] of '
                                                             "[['full','Full page'], ['framed','Framed'], "
                                                             "['story','Story & color'], ['read','Read & "
                                                             "color'], ['reference','Reference & color'], "
                                                             "['mini_reference','Mini reference'], "
                                                             "['two','Two per page']]) {\n"
                                                             "        const button = node('button', label);\n"
                                                             "        button.type = 'button'; "
                                                             "button.setAttribute('aria-pressed', "
                                                             'String(settings.layout === layout));\n'
                                                             "        button.addEventListener('click', () => "
                                                             '{ settings.layout = layout; designDraft = '
                                                             '{...settings}; renderPreview(); renderPanel(); '
                                                             '});\n'
                                                             '        presets.append(button);\n'
                                                             '    }\n'
                                                             '    panel.append(presets);\n'
                                                             '    const presetKey = '
                                                             "'fable.coloring.layout.presets.' + "
                                                             'data.scope;\n'
                                                             '    function readPresets() {\n'
                                                             '        try { const '
                                                             'saved=JSON.parse(host.localStorage.getItem(presetKey) '
                                                             "|| '{}'); return saved && typeof saved === "
                                                             "'object' && !Array.isArray(saved) ? saved : "
                                                             '{}; }\n'
                                                             '        catch (_) { return {}; }\n'
                                                             '    }\n'
                                                             '    const savedPresets = readPresets();\n'
                                                             '    const [savedLabel, savedSelect] = '
                                                             "dropdown('Saved presets', [['','Choose "
                                                             "preset'], "
                                                             '...Object.keys(savedPresets).map(name=>[name,name])], '
                                                             "'');\n"
                                                             "    const applyPreset = actionButton('Apply "
                                                             "preset', 'apply-layout-preset', () => {\n"
                                                             '        if (!savedSelect.value) return;\n'
                                                             '        designDraft = {...settings, '
                                                             '...savedPresets[savedSelect.value]};\n'
                                                             '        renderPreview(); renderPanel();\n'
                                                             '    });\n'
                                                             "    const savePreset = actionButton('Save "
                                                             "preset', 'save-layout-preset', () => {\n"
                                                             "        const name = host.prompt('Preset "
                                                             "name');\n"
                                                             '        if (!name || !name.trim()) return;\n'
                                                             '        const all = readPresets(); '
                                                             'all[name.trim().slice(0,60)] = {...settings};\n'
                                                             '        try { '
                                                             'host.localStorage.setItem(presetKey, '
                                                             'JSON.stringify(all)); renderPanel(); }\n'
                                                             "        catch (_) { message = 'Could not save "
                                                             "this preset in browser storage.'; "
                                                             'renderPanel(); }\n'
                                                             '    });\n'
                                                             "    const deletePreset = actionButton('Delete "
                                                             "preset', 'delete-layout-preset', () => {\n"
                                                             '        if (!savedSelect.value) return;\n'
                                                             '        const all = readPresets(); delete '
                                                             'all[savedSelect.value];\n'
                                                             '        try { '
                                                             'host.localStorage.setItem(presetKey, '
                                                             'JSON.stringify(all)); renderPanel(); }\n'
                                                             "        catch (_) { message = 'Could not "
                                                             "update browser presets.'; renderPanel(); }\n"
                                                             '    });\n'
                                                             '    panel.append(savedLabel, applyPreset, '
                                                             'savePreset, deletePreset);\n'
                                                             '    for (const [key, caption, choices] of '
                                                             'selections)'),
                                                            ("    for (const [key, caption] of [['border', "
                                                             "'Decorative border'], ['title', 'Show title'], "
                                                             "['page_number', 'Show page number']]) {",
                                                             "    const advanced = node('details');\n"
                                                             "    advanced.append(node('summary', "
                                                             "'Individual margins, typography and crop'));\n"
                                                             '    for (const [key, caption, min, max, '
                                                             'fallback] of [\n'
                                                             "        ['margin_top','Top margin "
                                                             "(mm)',5,40,settings.margin],\n"
                                                             "        ['margin_bottom','Bottom margin "
                                                             "(mm)',5,40,settings.margin],\n"
                                                             "        ['margin_inner','Inner margin "
                                                             "(mm)',5,40,settings.margin],\n"
                                                             "        ['margin_outer','Outer margin "
                                                             "(mm)',5,40,settings.margin],\n"
                                                             "        ['title_size','Title size "
                                                             "(pt)',10,36,20],\n"
                                                             "        ['crop_x','Crop horizontal "
                                                             "(%)',0,100,50],\n"
                                                             "        ['crop_y','Crop vertical "
                                                             "(%)',0,100,50],\n"
                                                             "        ['crop_zoom','Crop zoom "
                                                             "(%)',100,200,100],\n"
                                                             '    ]) {\n'
                                                             "        const label = node('label', caption); "
                                                             "const input = node('input');\n"
                                                             "        input.type = 'number'; input.min = "
                                                             'String(min); input.max = String(max); '
                                                             "input.step = '1';\n"
                                                             '        input.value = String(settings[key] ?? '
                                                             'fallback); '
                                                             "input.setAttribute('aria-label',caption);\n"
                                                             "        input.addEventListener('input', () => "
                                                             '{\n'
                                                             '            if (!input.validity.valid || '
                                                             "input.value === '') return;\n"
                                                             '            settings[key] = '
                                                             'Number(input.value); designDraft = '
                                                             '{...settings}; renderPreview();\n'
                                                             '        });\n'
                                                             '        label.append(input); '
                                                             'advanced.append(label);\n'
                                                             '    }\n'
                                                             "    const [fitLabel, fit] = dropdown('Image "
                                                             "fit', [['contain','Fit entire image'], "
                                                             "['cover','Fill and crop']], settings.crop_fit "
                                                             "|| 'contain');\n"
                                                             "    fit.addEventListener('change', () => { "
                                                             'settings.crop_fit = fit.value; designDraft = '
                                                             '{...settings}; renderPreview(); });\n'
                                                             '    advanced.append(fitLabel); '
                                                             'panel.append(advanced);\n'
                                                             "    for (const [key, caption] of [['border', "
                                                             "'Decorative border'], ['title', 'Show title'], "
                                                             "['page_number', 'Show page number']]) {"),
                                                            ('let currentMarginRatio = 12 / 210;',
                                                             'let currentPageMargins = '
                                                             '{top:12,bottom:12,inner:12,outer:12,left:12,right:12,width:210};\n'
                                                             'function designMargins(design) {\n'
                                                             '    return {top:design.margin_top ?? '
                                                             'design.margin, bottom:design.margin_bottom ?? '
                                                             'design.margin,\n'
                                                             '        inner:design.margin_inner ?? '
                                                             'design.margin, outer:design.margin_outer ?? '
                                                             'design.margin};\n'
                                                             '}\n'
                                                             'function applyImageCrop(image, design) {\n'
                                                             '    if (!image) return;\n'
                                                             '    image.style.objectFit = design.crop_fit || '
                                                             "'contain';\n"
                                                             '    image.style.objectPosition = '
                                                             "(design.crop_x ?? 50) + '% ' + (design.crop_y "
                                                             "?? 50) + '%';\n"
                                                             "    image.style.transform = 'scale(' + "
                                                             "((design.crop_zoom ?? 100) / 100) + ')';\n"
                                                             '    image.style.transformOrigin = '
                                                             "(design.crop_x ?? 50) + '% ' + (design.crop_y "
                                                             "?? 50) + '%';\n"
                                                             '}'),
                                                            ('        if (size) element.style.padding = '
                                                             "(size * currentMarginRatio) + 'px';",
                                                             '        if (size) {\n'
                                                             '            const m=currentPageMargins, '
                                                             'factor=size/m.width;\n'
                                                             '            element.style.padding = '
                                                             '[m.top,m.right,m.bottom,m.left].map(value => '
                                                             "value*factor+'px').join(' ');\n"
                                                             '        }'),
                                                            ('    currentMarginRatio = design.margin / '
                                                             'width;',
                                                             '    const margins = designMargins(design);\n'
                                                             '    const pageNumber = book && page ? '
                                                             'book.pages.indexOf(page) + 1 : 1;\n'
                                                             '    currentPageMargins = {...margins, width, '
                                                             'left:pageNumber % 2 ? margins.inner : '
                                                             'margins.outer,\n'
                                                             '        right:pageNumber % 2 ? margins.outer : '
                                                             'margins.inner};'),
                                                            ("    const families = {georgia: 'Georgia, "
                                                             "serif', cambria: 'Cambria, Georgia, serif', "
                                                             "arial: 'Arial, sans-serif'};",
                                                             "    const families = {georgia:'Georgia, "
                                                             "serif', cambria:'Cambria, Georgia, serif', "
                                                             "arial:'Arial, sans-serif', times:'Times New "
                                                             "Roman, serif', palatino:'Palatino Linotype, "
                                                             "serif', verdana:'Verdana, sans-serif'};"),
                                                            ('    '
                                                             "own.documentElement.style.setProperty('--page-font', "
                                                             "design.text_size + 'px');",
                                                             '    '
                                                             "own.documentElement.style.setProperty('--page-font', "
                                                             "design.text_size + 'px');\n"
                                                             '    '
                                                             "own.getElementById('page-title').style.fontSize "
                                                             "= (design.title_size ?? 20) + 'px';"),
                                                            ('            image.alt = (previewMode === '
                                                             "'original' ? 'Original illustration for ' : "
                                                             "'Outline for ') + page.title;\n"
                                                             '            visual.append(image);',
                                                             '            image.alt = (previewMode === '
                                                             "'original' ? 'Original illustration for ' : "
                                                             "'Outline for ') + page.title;\n"
                                                             '            applyImageCrop(image, design);\n'
                                                             '            visual.append(image);'),
                                                            ('    const availableWidth = Math.max(1, width - '
                                                             '2 * settings.margin);\n'
                                                             '    const availableHeight = Math.max(1, height '
                                                             '- 2 * settings.margin - (settings.title ? 13 : '
                                                             '0));',
                                                             '    const margins = designMargins(settings);\n'
                                                             '    const availableWidth = Math.max(1, width - '
                                                             'margins.inner - margins.outer);\n'
                                                             '    const availableHeight = Math.max(1, height '
                                                             '- margins.top - margins.bottom - '
                                                             '(settings.title ? 13 : 0));'),
                                                            ("    inner.style.padding=design.margin+'mm';",
                                                             '    const margins=designMargins(design);\n'
                                                             '    const left=number % 2 ? margins.inner : '
                                                             'margins.outer;\n'
                                                             '    const right=number % 2 ? margins.outer : '
                                                             'margins.inner;\n'
                                                             '    '
                                                             "inner.style.padding=[margins.top,right,margins.bottom,left].map(value=>value+'mm').join(' "
                                                             "');"),
                                                            ('    const '
                                                             "fonts={georgia:'Georgia,serif',cambria:'Cambria,Georgia,serif',arial:'Arial,sans-serif'};",
                                                             '    const '
                                                             "fonts={georgia:'Georgia,serif',cambria:'Cambria,Georgia,serif',arial:'Arial,sans-serif',times:'Times "
                                                             "New Roman,serif',palatino:'Palatino "
                                                             "Linotype,serif',verdana:'Verdana,sans-serif'};"),
                                                            ('        if (design.title) '
                                                             "sheet.inner.append(node('h1',page.title,'',own));",
                                                             '        if (design.title) { const '
                                                             "heading=node('h1',page.title,'',own); "
                                                             'heading.style.fontSize=(design.title_size ?? '
                                                             "20)+'pt'; sheet.inner.append(heading); }"),
                                                            ('        if (image) art.append(image);\n'
                                                             "        if (mode !== 'reference' && "
                                                             "design.layout === 'mini_reference')",
                                                             '        if (image) { applyImageCrop(image, '
                                                             'design); art.append(image); }\n'
                                                             "        if (mode !== 'reference' && "
                                                             "design.layout === 'mini_reference')")]}
new_files = {}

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
        data = content.encode()
        if path.exists():
            if path.read_bytes() != data:
                raise SystemExit(f"Plik {path} juz istnieje i ma inna tresc. Przerwano bez zmian.")
        else:
            pending[path] = (None, data)
    if not pending:
        print("Patch jest juz wdrozony.")
        return
    backup=root / datetime.now().strftime("reading_room_10q_backup_%Y%m%d_%H%M%S_%f")
    for path in pending:
        dest=backup/path.relative_to(root)
        dest.parent.mkdir(parents=True,exist_ok=True)
        if path.is_file():
            shutil.copy2(path,dest)
    done=[]
    try:
        for path,(old,data) in pending.items():
            existing = path.read_bytes() if path.exists() else None
            if existing != old:
                raise RuntimeError(f"Plik zmienil sie podczas instalacji: {path}")
            path.parent.mkdir(parents=True, exist_ok=True)
            replace_file(path,data)
            done.append(path)
    except BaseException:
        for path in reversed(done):
            original = pending[path][0]
            if original is None:
                path.unlink(missing_ok=True)
            else:
                replace_file(path, original)
        raise
    print("OK - Coloring Book 10Q.1 + 10Q.2. Kopia:",backup)

if __name__=="__main__":
    main()

