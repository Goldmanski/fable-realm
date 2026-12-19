"""Fable Realm - Coloring Book 10P.3."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/assets/interface/coloring_book_layout.html': [('</style>',
                                                                    '.rr-variant-compare-controls '
                                                                    '{display:grid;grid-template-columns:1fr '
                                                                    '1fr;gap:8px;min-width:0;}\n'
                                                                    '.rr-variant-compare-controls label '
                                                                    '{min-width:0;}\n'
                                                                    '.rr-variant-compare-controls select '
                                                                    '{width:100%;}\n'
                                                                    '.rr-variant-compare-controls [hidden] '
                                                                    '{display:none!important;}\n'
                                                                    '.rr-variant-compare-controls button '
                                                                    '{min-width:0;}\n'
                                                                    '</style>')],
 'src/fable_realm/ui/coloring_book_frontend/index.html': [('nav { display:flex;',
                                                           '#visual .rr-variants-side '
                                                           '{display:flex;gap:8px;width:100%;height:100%;min-height:0;}\n'
                                                           '#visual .rr-variants-side img {width:calc(50% - '
                                                           '4px);height:100%;object-fit:contain;}\n'
                                                           'nav { display:flex;')],
 'src/fable_realm/ui/coloring_book_frontend/workspace.js': [('function variantPanel(book, page) {',
                                                             'let comparison = null;\n'
                                                             "let historyOrder = 'newest';\n"
                                                             'function comparisonChoices(page) {\n'
                                                             '    const choices = (page.outline_variants || '
                                                             '[]).map((variant, index) => ({\n'
                                                             '        id: variant.id, image: variant.image, '
                                                             "label: 'Variant ' + (index + 1),\n"
                                                             '    }));\n'
                                                             '    if (data.image) '
                                                             "choices.unshift({id:'original', "
                                                             "image:data.image, label:'Original'});\n"
                                                             '    const candidate = data.outlineCandidate;\n'
                                                             '    if (candidate && candidate.page === '
                                                             'page.id && candidate.book === '
                                                             'activeBook()?.id) {\n'
                                                             "        choices.push({id:'candidate', "
                                                             "image:candidate.image, label:'Unsaved "
                                                             "preview'});\n"
                                                             '    }\n'
                                                             '    return choices;\n'
                                                             '}\n'
                                                             'function selectedComparison(book, page) {\n'
                                                             '    if (!comparison || comparison.key !== '
                                                             "book?.id + ':' + page?.id) return null;\n"
                                                             '    const choices = comparisonChoices(page);\n'
                                                             '    const left = choices.find(item => item.id '
                                                             '=== comparison.left);\n'
                                                             '    const right = choices.find(item => item.id '
                                                             '=== comparison.right);\n'
                                                             '    if (!left || !right) return null;\n'
                                                             '    return {left, right};\n'
                                                             '}\n'
                                                             'function variantPanel(book, page) {'),
                                                            ('    const page = selectedPage();\n'
                                                             '    if (book && coverBook !== book.id) {',
                                                             '    const page = selectedPage();\n'
                                                             '    if (comparison && comparison.key !== '
                                                             "book?.id + ':' + page?.id) comparison = null;\n"
                                                             '    if (book && coverBook !== book.id) {'),
                                                            ("    const list = node('ol', '', "
                                                             "'rr-variant-list');\n"
                                                             '    for (const [index, variant] of '
                                                             'variants.entries()) {',
                                                             "    panel.append(node('p', variants.length + ' "
                                                             'saved variant(s) · active variant is '
                                                             "highlighted.'));\n"
                                                             "    const orderLabel = node('label', "
                                                             "'Order');\n"
                                                             "    const order = node('select');\n"
                                                             "    order.setAttribute('aria-label', 'Variant "
                                                             "order');\n"
                                                             '    for (const [value, label] of '
                                                             "[['newest','Newest first'], ['oldest','Oldest "
                                                             "first']]) {\n"
                                                             "        const option = node('option', label); "
                                                             'option.value = value; order.append(option);\n'
                                                             '    }\n'
                                                             '    order.value = historyOrder;\n'
                                                             "    order.addEventListener('change', () => { "
                                                             'historyOrder = order.value; renderPanel(); '
                                                             '});\n'
                                                             '    orderLabel.append(order); '
                                                             'panel.append(orderLabel);\n'
                                                             '    const choices = comparisonChoices(page);\n'
                                                             '    if (choices.length >= 2) {\n'
                                                             "        const controls = node('fieldset', '', "
                                                             "'rr-variant-compare-controls');\n"
                                                             "        controls.append(node('legend', "
                                                             "'Compare results'));\n"
                                                             '        const active = '
                                                             'selectedComparison(book, page);\n'
                                                             "        const leftLabel = node('label', "
                                                             "'Left');\n"
                                                             "        const rightLabel = node('label', "
                                                             "'Right');\n"
                                                             "        const left = node('select'); const "
                                                             "right = node('select');\n"
                                                             "        left.setAttribute('aria-label', "
                                                             "'Compare left'); "
                                                             "right.setAttribute('aria-label', 'Compare "
                                                             "right');\n"
                                                             '        for (const item of choices) {\n'
                                                             '            for (const select of [left,right]) '
                                                             "{ const option=node('option',item.label); "
                                                             'option.value=item.id; select.append(option); '
                                                             '}\n'
                                                             '        }\n'
                                                             '        left.value = active ? comparison.left '
                                                             ': choices[0].id;\n'
                                                             '        right.value = active ? '
                                                             'comparison.right : choices[choices.length - '
                                                             '1].id;\n'
                                                             '        leftLabel.append(left); '
                                                             'rightLabel.append(right); '
                                                             'controls.append(leftLabel,rightLabel);\n'
                                                             '        const [viewLabel, view] = '
                                                             "dropdown('Comparison view', [['side','Side by "
                                                             "side'],['split','Sliding split']], active ? "
                                                             "comparison.view : 'side');\n"
                                                             '        controls.append(viewLabel);\n'
                                                             "        const sliderLabel = node('label', "
                                                             "'Split position');\n"
                                                             "        const slider = node('input'); "
                                                             "slider.type='range'; slider.min='0'; "
                                                             "slider.max='100';\n"
                                                             '        slider.value=String(active ? '
                                                             'comparison.split : 50); '
                                                             "slider.setAttribute('aria-label','Variant "
                                                             "split position');\n"
                                                             '        sliderLabel.append(slider); '
                                                             "sliderLabel.hidden = view.value !== 'split'; "
                                                             'controls.append(sliderLabel);\n'
                                                             '        function updateComparison() {\n'
                                                             "            comparison = {key:book.id + ':' + "
                                                             'page.id, left:left.value, right:right.value, '
                                                             'view:view.value, split:Number(slider.value)};\n'
                                                             '            sliderLabel.hidden = view.value '
                                                             "!== 'split';\n"
                                                             '            if (comparison.left === '
                                                             "comparison.right) { status.textContent='Choose "
                                                             "two different results.'; return; }\n"
                                                             "            status.textContent=''; "
                                                             "coverView=''; colorMode=false; "
                                                             "workspaceView='page'; renderPreview();\n"
                                                             '        }\n'
                                                             "        const status = node('p', '', "
                                                             "'rr-coloring-status'); "
                                                             "status.setAttribute('role','status');\n"
                                                             "        const start = actionButton('Compare "
                                                             "selected', 'compare-variants', () => {\n"
                                                             '            if (repairSession?.dirty && '
                                                             "!host.confirm('Discard unsaved outline "
                                                             "repairs?')) return;\n"
                                                             '            if (colorMode && '
                                                             "colorSession?.dirty && !host.confirm('Leave "
                                                             "coloring without saving?')) return;\n"
                                                             '            repairSession = null;\n'
                                                             '            updateComparison();\n'
                                                             '            if (left.value !== right.value) '
                                                             'renderPanel();\n'
                                                             '        });\n'
                                                             '        controls.append(start, status);\n'
                                                             '        if (active) {\n'
                                                             '            for (const input of '
                                                             '[left,right,view]) '
                                                             "input.addEventListener('change', "
                                                             'updateComparison);\n'
                                                             "            slider.addEventListener('input', "
                                                             'updateComparison);\n'
                                                             '            '
                                                             "controls.append(actionButton('Close "
                                                             "comparison','close-comparison',() => "
                                                             '{comparison=null; renderPreview(); '
                                                             'renderPanel();}));\n'
                                                             '        }\n'
                                                             '        panel.append(controls);\n'
                                                             '    }\n'
                                                             "    const list = node('ol', '', "
                                                             "'rr-variant-list');\n"
                                                             '    const ordered = '
                                                             'variants.map((variant,index) => '
                                                             '({variant,index}));\n'
                                                             "    if (historyOrder === 'newest') "
                                                             'ordered.reverse();\n'
                                                             '    for (const {index, variant} of ordered) {'),
                                                            ('        if (variant.id === '
                                                             'page.active_outline) '
                                                             "button.setAttribute('aria-current', 'page');",
                                                             '        if (variant.id === '
                                                             'page.active_outline) { '
                                                             "button.setAttribute('aria-current', 'page'); "
                                                             "button.append(node('small', 'ACTIVE')); }"),
                                                            ("    if (previewMode === 'compare' && "
                                                             'data.image && outline) {',
                                                             '    const pair = selectedComparison(book, '
                                                             'page);\n'
                                                             '    if (pair) {\n'
                                                             "        const view = node('div', '', "
                                                             "comparison.view === 'split' ? 'rr-comparison' "
                                                             ": 'rr-variants-side', own);\n"
                                                             "        const left = node('img', '', '', own); "
                                                             'left.src=pair.left.image; '
                                                             'left.alt=pair.left.label;\n'
                                                             "        const right = node('img', '', "
                                                             "comparison.view === 'split' ? "
                                                             "'rr-comparison-outline' : '', own);\n"
                                                             '        right.src=pair.right.image; '
                                                             'right.alt=pair.right.label;\n'
                                                             '        view.append(left,right);\n'
                                                             "        if (comparison.view === 'split') "
                                                             "visual.style.setProperty('--compare-split', "
                                                             "comparison.split + '%');\n"
                                                             '        visual.append(view);\n'
                                                             "    } else if (previewMode === 'compare' && "
                                                             'data.image && outline) {'),
                                                            ("    const caption = previewMode === 'compare' "
                                                             "? 'Original · Outline' :",
                                                             "    const caption = pair ? pair.left.label + ' "
                                                             "· ' + pair.right.label : previewMode === "
                                                             "'compare' ? 'Original · Outline' :"),
                                                            ('    previewMode = button.dataset.previewMode;\n'
                                                             '    renderPreview();',
                                                             '    comparison = null;\n'
                                                             '    previewMode = button.dataset.previewMode;\n'
                                                             '    renderPreview();\n'
                                                             '    renderPanel();'),
                                                            ('    if (data.outlineCandidate?.id && '
                                                             'data.outlineCandidate.id !== '
                                                             'previousData?.outlineCandidate?.id) {\n'
                                                             "        previewMode = 'outline';",
                                                             '    if (data.outlineCandidate?.id && '
                                                             'data.outlineCandidate.id !== '
                                                             'previousData?.outlineCandidate?.id) {\n'
                                                             '        comparison = null;\n'
                                                             "        previewMode = 'outline';")]}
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
    backup=root / datetime.now().strftime("reading_room_10p3_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Coloring Book 10P.3. Kopia:",backup)

if __name__=="__main__":
    main()

