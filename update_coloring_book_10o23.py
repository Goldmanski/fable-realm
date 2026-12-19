"""Fable Realm - Coloring Book 10O.2 + 10O.3."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/application/coloring_book_state.py': [('from copy import deepcopy\n',
                                                         'from copy import deepcopy\n'
                                                         'import base64\n'
                                                         'import binascii\n'),
                                                        ('page["source"]["kind"] in ("scene", "character", '
                                                         '"location", "artifact")',
                                                         'page["source"]["kind"] in ("scene", "character", '
                                                         '"location", "artifact", "import")'),
                                                        ('    elif operation == "add_archive":',
                                                         '    elif operation == "rename_page":\n'
                                                         '        title = action.get("title")\n'
                                                         '        selected_page = next((entry for entry in '
                                                         'pages if entry["id"] == action.get("page")), '
                                                         'None)\n'
                                                         '        if not selected_page or '
                                                         'selected_page.get("reverse_of"):\n'
                                                         '            raise ValueError("This page is '
                                                         'unavailable.")\n'
                                                         '        if not isinstance(title, str) or not '
                                                         'title.strip() or len(title) > 100:\n'
                                                         '            raise ValueError("Enter a title of '
                                                         '1–100 characters.")\n'
                                                         '        selected_page["title"] = title.strip()\n'
                                                         '        return updated\n'
                                                         '    elif operation == "import_image":\n'
                                                         '        from .coloring_outline import '
                                                         'normalized_png\n'
                                                         '        encoded = action.get("image")\n'
                                                         '        title = action.get("title")\n'
                                                         '        if not isinstance(title, str) or not '
                                                         'title.strip() or len(title) > 100:\n'
                                                         '            raise ValueError("Enter a title of '
                                                         '1–100 characters.")\n'
                                                         '        if not isinstance(encoded, str) or '
                                                         'len(encoded) > 12_000_000 or not '
                                                         'encoded.startswith(("data:image/png;base64,", '
                                                         '"data:image/jpeg;base64,")):\n'
                                                         '            raise ValueError("Choose a PNG or JPEG '
                                                         'up to 8 MB.")\n'
                                                         '        try:\n'
                                                         '            raw = '
                                                         'base64.b64decode(encoded.split(",", 1)[1], '
                                                         'validate=True)\n'
                                                         '            if len(raw) > 8 * 1024 * 1024:\n'
                                                         '                raise ValueError("The image '
                                                         'exceeds 8 MB.")\n'
                                                         '            image = normalized_png(raw)\n'
                                                         '        except (ValueError, OSError, '
                                                         'binascii.Error) as error:\n'
                                                         '            raise ValueError("Could not read the '
                                                         'PNG or JPEG image.") from error\n'
                                                         '        new_page = _page()\n'
                                                         '        variant_id = uuid4().hex\n'
                                                         '        new_page.update(title=title.strip(), '
                                                         'source={"kind": "import", "id": new_page["id"]})\n'
                                                         '        new_page["outline_variants"] = [{"id": '
                                                         'variant_id, "method": "local", "image": '
                                                         '"data:image/png;base64," + '
                                                         'base64.b64encode(image).decode("ascii")}]\n'
                                                         '        new_page["active_outline"] = variant_id\n'
                                                         '        additions.append(new_page)\n'
                                                         '    elif operation == "bulk_include":\n'
                                                         '        selected = action.get("pages")\n'
                                                         '        included = action.get("included")\n'
                                                         '        if not isinstance(selected, list) or not '
                                                         'selected or not isinstance(included, bool):\n'
                                                         '            raise ValueError("Select pages and an '
                                                         'inclusion state.")\n'
                                                         '        by_id = {entry["id"]: entry for entry in '
                                                         'pages}\n'
                                                         '        if any(identifier not in by_id or '
                                                         'by_id[identifier].get("reverse_of") for identifier '
                                                         'in selected):\n'
                                                         '            raise ValueError("A selected page is '
                                                         'unavailable.")\n'
                                                         '        for identifier in set(selected):\n'
                                                         '            by_id[identifier]["included"] = '
                                                         'included\n'
                                                         '        return updated\n'
                                                         '    elif operation == "add_archive":')],
 'src/fable_realm/ui/assets/interface/coloring_book_layout.html': [('</style>',
                                                                    '.rr-coloring-order li '
                                                                    '{display:flex;align-items:flex-start;gap:6px;}\n'
                                                                    '.rr-coloring-order li > button '
                                                                    '{flex:1;min-width:0;}\n'
                                                                    '</style>')],
 'src/fable_realm/ui/coloring_book_frontend/index.html': [('<nav aria-label="Coloring book navigation">',
                                                           '<div id="workspace-grid" hidden aria-label="Page '
                                                           'grid"></div>\n'
                                                           '<nav aria-label="Coloring book navigation">\n'
                                                           '    <button type="button" '
                                                           'data-workspace-view="page" '
                                                           'aria-pressed="true">Page</button>\n'
                                                           '    <button type="button" '
                                                           'data-workspace-view="spread" '
                                                           'aria-pressed="false">Spread</button>\n'
                                                           '    <button type="button" '
                                                           'data-workspace-view="grid" '
                                                           'aria-pressed="false">Grid</button>'),
                                                          ('nav { display:flex;',
                                                           '#stage[hidden], #workspace-grid[hidden] '
                                                           '{display:none!important;}\n'
                                                           '#workspace-grid '
                                                           '{overflow:auto;min-height:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(125px,1fr));align-content:start;gap:12px;padding:18px;}\n'
                                                           '.workspace-card '
                                                           '{display:grid;gap:6px;min-width:0;text-align:left;overflow-wrap:anywhere;}\n'
                                                           '.workspace-card img,.workspace-placeholder '
                                                           '{display:grid;place-items:center;width:100%;height:160px;object-fit:contain;background:white;color:#444;}\n'
                                                           '.workspace-card[aria-current="page"] '
                                                           '{border-color:#e3b976;}\n'
                                                           'nav { display:flex;')],
 'src/fable_realm/ui/coloring_book_frontend/workspace.js': [("let collectionFilter = 'all';",
                                                             'let selectedCollectionPages = new Set();\n'
                                                             "let collectionFilter = 'all';"),
                                                            ('        const pick = actionButton((index + 1) '
                                                             "+ '. ' + page.title",
                                                             "        const selection = node('input');\n"
                                                             "        selection.type = 'checkbox';\n"
                                                             "        selection.setAttribute('aria-label', "
                                                             "'Select ' + page.title);\n"
                                                             '        selection.checked = '
                                                             'selectedCollectionPages.has(page.id);\n'
                                                             '        selection.disabled = '
                                                             'Boolean(page.reverse_of);\n'
                                                             "        selection.addEventListener('change', "
                                                             '() => {\n'
                                                             '            if (selection.checked) '
                                                             'selectedCollectionPages.add(page.id);\n'
                                                             '            else '
                                                             'selectedCollectionPages.delete(page.id);\n'
                                                             '        });\n'
                                                             '        item.append(selection);\n'
                                                             '        const pick = actionButton((index + 1) '
                                                             "+ '. ' + page.title"),
                                                            ("        else if (page.source.kind !== 'scene' "
                                                             "&& !archive) status = 'Archive element "
                                                             "unavailable';",
                                                             '        else if (page.source.kind === '
                                                             "'import') status = 'Imported image';\n"
                                                             "        else if (page.source.kind !== 'scene' "
                                                             "&& !archive) status = 'Archive element "
                                                             "unavailable';"),
                                                            ('    panel.append(list);\n    updateVisible();',
                                                             '    panel.append(list);\n'
                                                             "    const bulk = node('div', '', "
                                                             "'rr-coloring-actions');\n"
                                                             "    bulk.append(actionButton('Select visible', "
                                                             "'select-visible', () => {\n"
                                                             '        for (const item of list.children) if '
                                                             '(!item.hidden) {\n'
                                                             '            const checkbox = '
                                                             'item.querySelector(\'input[type="checkbox"]\');\n'
                                                             '            if (checkbox && '
                                                             '!checkbox.disabled) { checkbox.checked = true; '
                                                             'checkbox.dispatchEvent(new '
                                                             "host.Event('change')); }\n"
                                                             '        }\n'
                                                             '    }));\n'
                                                             "    for (const [label, value] of [['Include "
                                                             "selected', true], ['Exclude selected', "
                                                             'false]]) {\n'
                                                             '        bulk.append(actionButton(label, '
                                                             "'bulk-include', () => {\n"
                                                             '            const valid = '
                                                             'book.pages.filter(entry => '
                                                             'selectedCollectionPages.has(entry.id) && '
                                                             '!entry.reverse_of).map(entry => entry.id);\n'
                                                             '            if (valid.length) '
                                                             "request('bulk_include', {pages: valid, "
                                                             'included: value});\n'
                                                             '        }));\n'
                                                             '    }\n'
                                                             '    panel.append(bulk);\n'
                                                             '    updateVisible();'),
                                                            ("        label.append(check, node('span', "
                                                             "scene.title + (scene.illustrated ? '' : ' · No "
                                                             "illustration')));",
                                                             '        const duplicate = book.pages.some(page '
                                                             "=> page.source.kind === 'scene' && "
                                                             'page.source.id === scene.id);\n'
                                                             '        check.dataset.duplicate = '
                                                             'String(duplicate);\n'
                                                             '        check.dataset.chapter = '
                                                             'scene.chapter;\n'
                                                             "        label.append(check, node('span', "
                                                             "scene.title + (duplicate ? ' · Already added' "
                                                             ": '') + (scene.illustrated ? '' : ' · No "
                                                             "illustration')));"),
                                                            ('        if (!scenes.length) return;\n'
                                                             "        request('add', {scenes}, control);",
                                                             '        if (!scenes.length) return;\n'
                                                             '        if (selections.some(check => '
                                                             'check.checked && check.dataset.duplicate === '
                                                             "'true') && !host.confirm('Some scenes are "
                                                             'already in this coloring book. Add another '
                                                             "copy?')) return;\n"
                                                             "        request('add', {scenes}, control);"),
                                                            ('    picker.append(add);\n'
                                                             '    panel.append(picker, archivePicker(), '
                                                             "extraPages(), actionButton('Add blank page', "
                                                             "'blank', control => request('blank', {}, "
                                                             'control)));',
                                                             "    const selectMissing = actionButton('Select "
                                                             "missing scenes', 'select-missing', () => {\n"
                                                             '        for (const check of selections) '
                                                             'check.checked = check.dataset.duplicate === '
                                                             "'false';\n"
                                                             '        add.disabled = !selections.some(check '
                                                             '=> check.checked);\n'
                                                             '    });\n'
                                                             "    const selectAll = actionButton('Select all "
                                                             "scenes', 'select-all-scenes', () => {\n"
                                                             '        for (const check of selections) '
                                                             'check.checked = true;\n'
                                                             '        add.disabled = !selections.length;\n'
                                                             '    });\n'
                                                             "    const chapterPicker = node('select');\n"
                                                             "    chapterPicker.setAttribute('aria-label', "
                                                             "'Select chapter');\n"
                                                             "    const placeholder = node('option', 'Select "
                                                             "chapter'); placeholder.value = ''; "
                                                             'chapterPicker.append(placeholder);\n'
                                                             '    for (const chapter of new '
                                                             'Set(data.scenes.map(scene => scene.chapter))) '
                                                             '{\n'
                                                             "        const option = node('option', "
                                                             'chapter); option.value = chapter; '
                                                             'chapterPicker.append(option);\n'
                                                             '    }\n'
                                                             "    chapterPicker.addEventListener('change', "
                                                             '() => {\n'
                                                             '        for (const check of selections) if '
                                                             '(check.dataset.chapter === '
                                                             'chapterPicker.value) check.checked = true;\n'
                                                             '        add.disabled = !selections.some(check '
                                                             '=> check.checked);\n'
                                                             '    });\n'
                                                             '    picker.append(selectAll, selectMissing, '
                                                             'chapterPicker, add);\n'
                                                             "    const importPanel = node('details');\n"
                                                             "    importPanel.append(node('summary', 'Import "
                                                             "PNG or JPEG'));\n"
                                                             "    const upload = node('input');\n"
                                                             "    upload.type = 'file'; upload.accept = "
                                                             "'image/png,image/jpeg';\n"
                                                             "    upload.setAttribute('aria-label', 'Import "
                                                             "image');\n"
                                                             "    const importStatus = node('p');\n"
                                                             "    upload.addEventListener('change', () => {\n"
                                                             '        const file = upload.files[0];\n'
                                                             '        if (!file) return;\n'
                                                             '        if (file.size > 8 * 1024 * 1024 || '
                                                             "!['image/png','image/jpeg'].includes(file.type)) "
                                                             '{\n'
                                                             "            importStatus.textContent = 'Choose "
                                                             "a PNG or JPEG up to 8 MB.'; return;\n"
                                                             '        }\n'
                                                             '        const reader = new FileReader();\n'
                                                             '        reader.onload = () => '
                                                             "request('import_image', {image: reader.result, "
                                                             'title: file.name.replace(/\\.[^.]+$/, '
                                                             "'').slice(0, 100) || 'Imported page'});\n"
                                                             '        reader.onerror = () => { '
                                                             "importStatus.textContent = 'Could not read the "
                                                             "image.'; };\n"
                                                             '        reader.readAsDataURL(file);\n'
                                                             '    });\n'
                                                             '    importPanel.append(upload, importStatus);\n'
                                                             "    const addPages = node('details');\n"
                                                             "    addPages.append(node('summary', 'Add "
                                                             "pages'), picker, archivePicker(), "
                                                             "extraPages(), importPanel, actionButton('Add "
                                                             "blank page', 'blank', control => "
                                                             "request('blank', {}, control)));\n"
                                                             '    panel.append(addPages);'),
                                                            ("    const panel = section('Page management');\n"
                                                             '    const choices',
                                                             "    const panel = section('Page management');\n"
                                                             '    if (page && !page.reverse_of) {\n'
                                                             "        const label = node('label', 'Page "
                                                             "title');\n"
                                                             "        const title = node('input'); "
                                                             'title.value = page.title; title.maxLength = '
                                                             '100;\n'
                                                             '        label.append(title);\n'
                                                             '        panel.append(label, '
                                                             "actionButton('Rename page', 'rename-page', () "
                                                             "=> request('rename_page', {page: page.id, "
                                                             'title: title.value})));\n'
                                                             '    }\n'
                                                             '    const choices'),
                                                            ("'outline_save', 'remove', "
                                                             "'library_open'].includes(op)",
                                                             "'outline_save', 'remove', 'library_open', "
                                                             "'import_image'].includes(op)"),
                                                            ('function renderPreview() {',
                                                             "let workspaceView = 'page';\n"
                                                             'function renderWorkspaceView() {\n'
                                                             '    const grid = '
                                                             "own.getElementById('workspace-grid');\n"
                                                             '    const stage = '
                                                             "own.getElementById('stage');\n"
                                                             '    const book = activeBook();\n'
                                                             "    grid.hidden = workspaceView !== 'grid';\n"
                                                             "    stage.hidden = workspaceView === 'grid';\n"
                                                             '    for (const button of '
                                                             "own.querySelectorAll('[data-workspace-view]')) "
                                                             "button.setAttribute('aria-pressed', "
                                                             'String(button.dataset.workspaceView === '
                                                             'workspaceView));\n'
                                                             "    if (workspaceView !== 'grid') return;\n"
                                                             '    grid.replaceChildren();\n'
                                                             '    if (!book) return;\n'
                                                             '    for (const page of book.pages) {\n'
                                                             '        if (page.reverse_of) continue;\n'
                                                             '        const card = '
                                                             "own.createElement('button');\n"
                                                             "        card.type = 'button'; card.className = "
                                                             "'workspace-card';\n"
                                                             '        card.draggable = !data.unavailable;\n'
                                                             "        card.setAttribute('aria-label', 'Open "
                                                             "' + page.title);\n"
                                                             '        if (page.id === book.selected) '
                                                             "card.setAttribute('aria-current', 'page');\n"
                                                             '        const variant = (page.outline_variants '
                                                             '|| []).find(item => item.id === '
                                                             'page.active_outline);\n'
                                                             '        if (variant?.image) {\n'
                                                             '            const image = '
                                                             "own.createElement('img'); image.src = "
                                                             "variant.image; image.alt = ''; image.loading = "
                                                             "'lazy'; card.append(image);\n"
                                                             '        } else {\n'
                                                             '            const blank = '
                                                             "own.createElement('span'); blank.className = "
                                                             "'workspace-placeholder'; blank.textContent = "
                                                             "'No outline'; card.append(blank);\n"
                                                             '        }\n'
                                                             '        const title = '
                                                             "own.createElement('span'); title.textContent = "
                                                             'page.title; card.append(title);\n'
                                                             "        card.addEventListener('click', () => "
                                                             "request('select', {page: page.id}));\n"
                                                             "        card.addEventListener('dragstart', "
                                                             'event => { dragging = page.id; '
                                                             "event.dataTransfer.setData('text/plain', "
                                                             'page.id); });\n'
                                                             "        card.addEventListener('dragover', "
                                                             'event => { if (dragging && dragging !== '
                                                             'page.id) event.preventDefault(); });\n'
                                                             "        card.addEventListener('drop', event => "
                                                             '{ event.preventDefault(); if (dragging && '
                                                             "dragging !== page.id) request('move', {page: "
                                                             "dragging, target: page.id}); dragging = ''; "
                                                             '});\n'
                                                             "        card.addEventListener('dragend', () => "
                                                             "{ dragging = ''; });\n"
                                                             '        grid.append(card);\n'
                                                             '    }\n'
                                                             '}\n'
                                                             "own.addEventListener('click', event => {\n"
                                                             '    const button = '
                                                             "event.target.closest('[data-workspace-view]');\n"
                                                             '    if (!button) return;\n'
                                                             '    workspaceView = '
                                                             'button.dataset.workspaceView;\n'
                                                             '    renderPreview();\n'
                                                             '});\n'
                                                             '\n'
                                                             'function renderPreview() {\n'
                                                             '    renderWorkspaceView();'),
                                                            ('    const index = book && page ? '
                                                             'book.pages.indexOf(page) : -1;\n'
                                                             "    own.getElementById('position')",
                                                             "    if (workspaceView === 'spread' && page && "
                                                             '!colorMode) {\n'
                                                             '        const companion = '
                                                             "own.getElementById('companion-paper');\n"
                                                             '        const visual = '
                                                             "own.getElementById('companion-visual');\n"
                                                             '        const text = '
                                                             "own.getElementById('companion-text');\n"
                                                             '        companion.hidden = false;\n'
                                                             "        paper.classList.add('has-companion');\n"
                                                             '        text.hidden = true;\n'
                                                             '        visual.hidden = false;\n'
                                                             '        visual.replaceChildren();\n'
                                                             '        const nextImage = '
                                                             'data.following?.outline || '
                                                             'data.following?.image;\n'
                                                             '        if (nextImage) {\n'
                                                             "            const image = node('img', '', '', "
                                                             'own); image.src = nextImage; image.alt = '
                                                             'data.following.title; visual.append(image);\n'
                                                             "        } else visual.append(node('p', "
                                                             "data.following ? data.following.title : 'End "
                                                             "of book', '', own));\n"
                                                             '        resizePageMargins();\n'
                                                             '    }\n'
                                                             '    const index = book && page ? '
                                                             'book.pages.indexOf(page) : -1;\n'
                                                             "    own.getElementById('position')")]}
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
    backup=root / datetime.now().strftime("reading_room_10o23_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Coloring Book 10O.2 + 10O.3. Kopia:",backup)

if __name__=="__main__":
    main()

