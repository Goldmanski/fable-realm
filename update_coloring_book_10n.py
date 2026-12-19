"""Fable Realm - Coloring Book 10N."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/assets/interface/coloring_book_layout.html': [('</style>',
                                                                    '.rr-coloring-panel[data-color-view="pages"] '
                                                                    '{display:flex;flex-direction:column;overflow:hidden;font-family:monospace;color:#c5cbd6;}\n'
                                                                    '.rr-coloring-panel[data-color-view="pages"][hidden] '
                                                                    '{display:none;}\n'
                                                                    '.rr-designer-project,.rr-designer-footer '
                                                                    '{flex:none;padding:6px;}\n'
                                                                    '.rr-designer-project section '
                                                                    '{margin:0;padding:6px;}\n'
                                                                    '.rr-designer-project section details '
                                                                    '{margin-top:4px;}\n'
                                                                    '.rr-designer-tools '
                                                                    '{flex:1;min-height:0;display:flex;flex-direction:column;padding:6px;}\n'
                                                                    '.rr-designer-label '
                                                                    '{color:#b4bdcb;font:12px '
                                                                    'monospace;margin:3px 0;}\n'
                                                                    '.rr-designer-tabs '
                                                                    '{display:flex;gap:3px;flex-wrap:wrap;}\n'
                                                                    '.rr-designer-tabs button {font:12px '
                                                                    'monospace;padding:7px;color:#75df91;background:#171e30;border:1px '
                                                                    'solid #495568;}\n'
                                                                    '.rr-designer-tabs '
                                                                    'button[aria-pressed="true"] '
                                                                    '{background:#263779;color:#fff;}\n'
                                                                    '.rr-designer-content '
                                                                    '{overflow:auto;min-height:0;flex:1;}\n'
                                                                    '.rr-designer-content '
                                                                    'section,.rr-designer-project section '
                                                                    '{font:14px '
                                                                    'monospace;background:#20212b;color:#d4d7df;}\n'
                                                                    '.rr-coloring-workspace '
                                                                    'button,.rr-coloring-workspace '
                                                                    'input,.rr-coloring-workspace '
                                                                    'select,.rr-coloring-workspace textarea '
                                                                    '{font-family:monospace;}\n'
                                                                    '.rr-designer-footer p {margin:4px '
                                                                    '0;color:#6bdd8b;font:12px monospace;}\n'
                                                                    '</style>')],
 'src/fable_realm/ui/coloring_book_frontend/workspace.js': [('function renderPanel() {\n'
                                                             '    if (!data || !mounted?.isConnected) '
                                                             'return;\n'
                                                             '    const book = activeBook();\n'
                                                             '    const page = selectedPage();\n'
                                                             "    const status = node('p', message || "
                                                             "data.message, 'rr-coloring-status');\n"
                                                             "    status.setAttribute('role', 'status');\n"
                                                             '    mounted.replaceChildren(status, '
                                                             'projectPanel(book));\n'
                                                             '    renderColorPanel();\n'
                                                             '    renderPublishingPanel();\n'
                                                             "    const retry = node('button', 'Retry "
                                                             "storage');\n"
                                                             "    retry.type = 'button';\n"
                                                             "    retry.addEventListener('click', () => "
                                                             "request('refresh'));\n"
                                                             '    if (data.unavailable || message || '
                                                             'data.message) mounted.append(retry);\n'
                                                             '    if (book) {\n'
                                                             '        mounted.append(pageCollection(book), '
                                                             'coverDesigner(book), management(book, page), '
                                                             'queuePanel(book));\n'
                                                             '        if (page) {\n'
                                                             '            mounted.append(pageDesigner(book, '
                                                             'page));\n'
                                                             "            if (!['extra', "
                                                             "'blank'].includes(page.source.kind)) "
                                                             'mounted.append(artPanel(book, page), '
                                                             'variantPanel(book, page));\n'
                                                             '        }\n'
                                                             '        const count = book.pages.filter(item '
                                                             '=> item.included).length;\n'
                                                             "        const collection = section('Collection "
                                                             "status');\n"
                                                             "        collection.append(node('p', count + ' "
                                                             "included · ' + (book.pages.length - count) + ' "
                                                             "excluded'));\n"
                                                             '        mounted.append(collection);\n'
                                                             '    }\n'
                                                             "    mounted.setAttribute('aria-busy', "
                                                             'String(Boolean(pending)));\n'
                                                             '    if (lastControl) {\n'
                                                             '        const button = '
                                                             'mounted.querySelector(\'[data-color-action="\' '
                                                             '+ lastControl + \'"]:enabled\');\n'
                                                             '        if (button && shell.activeElement === '
                                                             'shell.body) button.focus({preventScroll: '
                                                             'true});\n'
                                                             "        lastControl = '';\n"
                                                             '    }\n'
                                                             '}\n',
                                                             "let designerTab = 'pages';\n"
                                                             'function renderPanel() {\n'
                                                             '    if (!data || !mounted?.isConnected) '
                                                             'return;\n'
                                                             '    const book = activeBook();\n'
                                                             '    const page = selectedPage();\n'
                                                             "    const status = node('p', message || "
                                                             "data.message, 'rr-coloring-status');\n"
                                                             "    status.setAttribute('role', 'status');\n"
                                                             "    const project = node('div', '', "
                                                             "'rr-designer-project');\n"
                                                             "    project.append(node('div', "
                                                             "'PROJECT                         BIOS // "
                                                             "CH_01', 'rr-designer-label'), "
                                                             'projectPanel(book));\n'
                                                             "    const tools = node('div', '', "
                                                             "'rr-designer-tools');\n"
                                                             "    tools.append(node('div', 'DESIGN "
                                                             "TOOLS                    BIOS // CH_02', "
                                                             "'rr-designer-label'));\n"
                                                             "    const navigation = node('nav', '', "
                                                             "'rr-designer-tabs');\n"
                                                             '    for (const [key, label] of '
                                                             "[['pages','PAGES'], ['outline','OUTLINE'], "
                                                             "['layout','LAYOUT'], ['cover','COVER'], "
                                                             "['queue','QUEUE']]) {\n"
                                                             "        const button = node('button', label);\n"
                                                             "        button.type = 'button';\n"
                                                             "        button.setAttribute('aria-pressed', "
                                                             'String(designerTab === key));\n'
                                                             "        button.addEventListener('click', () => "
                                                             '{ designerTab = key; renderPanel(); });\n'
                                                             '        navigation.append(button);\n'
                                                             '    }\n'
                                                             '    tools.append(navigation);\n'
                                                             "    const content = node('div', '', "
                                                             "'rr-designer-content');\n"
                                                             '    if (book) {\n'
                                                             "        if (designerTab === 'pages') "
                                                             'content.append(pageCollection(book), '
                                                             'management(book, page));\n'
                                                             "        if (designerTab === 'cover') "
                                                             'content.append(coverDesigner(book));\n'
                                                             "        if (designerTab === 'queue') "
                                                             'content.append(queuePanel(book));\n'
                                                             "        if (designerTab === 'layout' && page) "
                                                             'content.append(pageDesigner(book, page));\n'
                                                             "        if (designerTab === 'outline' && page "
                                                             "&& !['extra', "
                                                             "'blank'].includes(page.source.kind)) "
                                                             'content.append(artPanel(book, page), '
                                                             'variantPanel(book, page));\n'
                                                             '        if (!page && '
                                                             "['layout','outline'].includes(designerTab)) "
                                                             "content.append(node('p', 'Select a page in "
                                                             "PAGES.'));\n"
                                                             '    }\n'
                                                             '    tools.append(content);\n'
                                                             "    const footer = node('div', '', "
                                                             "'rr-designer-footer');\n"
                                                             "    footer.append(node('div', "
                                                             "'STATUS                          BIOS // "
                                                             "CH_03', 'rr-designer-label'), status);\n"
                                                             '    if (book) {\n'
                                                             '        const pages = book.pages.filter(item '
                                                             '=> item.included && !item.reverse_of);\n'
                                                             "        footer.append(node('p', "
                                                             'pages.filter(item => '
                                                             "item.active_outline).length + ' / ' + "
                                                             "pages.length + ' outlines ready'));\n"
                                                             '    }\n'
                                                             "    const retry = node('button', 'Retry "
                                                             "storage');\n"
                                                             "    retry.type = 'button';\n"
                                                             "    retry.addEventListener('click', () => "
                                                             "request('refresh'));\n"
                                                             '    if (data.unavailable || message || '
                                                             'data.message) footer.append(retry);\n'
                                                             '    mounted.replaceChildren(project, tools, '
                                                             'footer);\n'
                                                             '    renderColorPanel();\n'
                                                             '    renderPublishingPanel();\n'
                                                             "    mounted.setAttribute('aria-busy', "
                                                             'String(Boolean(pending)));\n'
                                                             '    if (lastControl) {\n'
                                                             '        const button = '
                                                             'mounted.querySelector(\'[data-color-action="\' '
                                                             '+ lastControl + \'"]:enabled\');\n'
                                                             '        if (button && shell.activeElement === '
                                                             'shell.body) '
                                                             'button.focus({preventScroll:true});\n'
                                                             "        lastControl = '';\n"
                                                             '    }\n'
                                                             '}\n')],
 'src/fable_realm/ui/final_story_page.py': [('tabs = [("PAGES", "reading-coloring"), ("COLOR", '
                                             '"reading-color-tools"), ("PUBLISH", "reading-color-publish")]',
                                             'tabs = [("DESIGNER", "reading-coloring"), ("COLOR", '
                                             '"reading-color-tools"), ("PUBLISH", '
                                             '"reading-color-publish")]')]}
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
    backup=root / datetime.now().strftime("reading_room_10n_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Coloring Book 10N. Kopia:",backup)

if __name__=="__main__":
    main()

