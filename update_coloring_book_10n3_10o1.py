"""Fable Realm - Coloring Book 10N.3 + 10O.1."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/assets/interface/coloring_book_layout.html': [('</style>',
                                                                    '.rr-page-controls '
                                                                    '{display:grid;grid-template-columns:1fr '
                                                                    '1fr;gap:6px;margin:8px 0;}\n'
                                                                    '.rr-page-controls input {grid-column:1 '
                                                                    '/ -1;min-width:0;}\n'
                                                                    '.rr-page-controls select '
                                                                    '{min-width:0;}\n'
                                                                    '.rr-page-thumbnail '
                                                                    '{float:left;width:48px;height:58px;object-fit:contain;background:#fff;margin-right:8px;}\n'
                                                                    '.rr-coloring-order li[hidden] '
                                                                    '{display:none;}\n'
                                                                    '</style>')],
 'src/fable_realm/ui/coloring_book_frontend/index.html': [('nav { display: flex; flex-wrap: wrap; '
                                                           'justify-content: center; gap: 7px; align-items: '
                                                           'center; padding: 7px; border-top: 1px solid '
                                                           '#5b4b37; }',
                                                           'nav { display:flex; flex-wrap:wrap; '
                                                           'justify-content:center; gap:4px; '
                                                           'align-items:center; padding:5px 8px; '
                                                           'border-top:1px solid #5b4b37; '
                                                           'background:#0c1119; }\n'
                                                           'nav button {min-height:30px;padding:3px '
                                                           '9px;background:transparent;border-color:#66563c;color:#dec18c;}\n'
                                                           'nav output '
                                                           '{min-width:54px;text-align:center;color:#e5d7bd;}\n'
                                                           'nav button[aria-pressed="true"] '
                                                           '{background:#302d28;border-color:#c3a268;}\n'
                                                           '#stage {padding:clamp(8px,2vh,20px);}\n'
                                                           '#paper {width:min(100%,520px,calc((100dvh - '
                                                           '100px) * .707));}'),
                                                          ('width: min(100%, 430px, calc((100dvh - 160px) * '
                                                           'var(--page-ratio, .707)));',
                                                           'width: min(100%, 540px, calc((100dvh - 115px) * '
                                                           'var(--page-ratio, .707)));')],
 'src/fable_realm/ui/coloring_book_frontend/workspace.js': [('function pageCollection(book) {\n'
                                                             "    const panel = section('Page collection');\n"
                                                             "    const list = node('ol', '', "
                                                             "'rr-coloring-order');\n"
                                                             '    for (const [index, page] of '
                                                             'book.pages.entries()) {',
                                                             "let collectionFilter = 'all';\n"
                                                             "let collectionView = 'artwork';\n"
                                                             "let collectionSearch = '';\n"
                                                             'function pageCollection(book) {\n'
                                                             "    const panel = section('Page collection');\n"
                                                             "    const controls = node('div', '', "
                                                             "'rr-page-controls');\n"
                                                             "    const search = node('input');\n"
                                                             "    search.type = 'search';\n"
                                                             "    search.placeholder = 'Search pages';\n"
                                                             "    search.setAttribute('aria-label', 'Search "
                                                             "pages');\n"
                                                             '    search.value = collectionSearch;\n'
                                                             "    const filter = node('select');\n"
                                                             "    filter.setAttribute('aria-label', 'Filter "
                                                             "pages');\n"
                                                             "    for (const [value, label] of [['all','All "
                                                             "pages'], ['ready','Outline saved'], "
                                                             "['pending','Awaiting outline'], "
                                                             "['excluded','Excluded']]) {\n"
                                                             "        const option = node('option', label);\n"
                                                             '        option.value = value;\n'
                                                             '        filter.append(option);\n'
                                                             '    }\n'
                                                             '    filter.value = collectionFilter;\n'
                                                             "    const view = node('select');\n"
                                                             "    view.setAttribute('aria-label', 'Page "
                                                             "view');\n"
                                                             '    for (const [value, label] of '
                                                             "[['artwork','Artwork view'], ['print','Print "
                                                             "order']]) {\n"
                                                             "        const option = node('option', label);\n"
                                                             '        option.value = value;\n'
                                                             '        view.append(option);\n'
                                                             '    }\n'
                                                             '    view.value = collectionView;\n'
                                                             '    controls.append(search, filter, view);\n'
                                                             '    panel.append(controls);\n'
                                                             "    const list = node('ol', '', "
                                                             "'rr-coloring-order');\n"
                                                             '    function updateVisible() {\n'
                                                             '        for (const item of list.children) {\n'
                                                             '            const matchesText = '
                                                             'item.dataset.title.toLocaleLowerCase().includes(collectionSearch.toLocaleLowerCase());\n'
                                                             '            const matchesFilter = '
                                                             "collectionFilter === 'all' || "
                                                             'item.dataset.filter === collectionFilter;\n'
                                                             '            item.hidden = !matchesText || '
                                                             '!matchesFilter || (collectionView === '
                                                             "'artwork' && item.dataset.reverse === "
                                                             "'true');\n"
                                                             '        }\n'
                                                             '    }\n'
                                                             "    search.addEventListener('input', () => { "
                                                             'collectionSearch = search.value; '
                                                             'updateVisible(); });\n'
                                                             "    filter.addEventListener('change', () => { "
                                                             'collectionFilter = filter.value; '
                                                             'updateVisible(); });\n'
                                                             "    view.addEventListener('change', () => { "
                                                             'collectionView = view.value; updateVisible(); '
                                                             '});\n'
                                                             '    for (const [index, page] of '
                                                             'book.pages.entries()) {'),
                                                            ("        const item = node('li');\n"
                                                             '        const pick = actionButton((index + 1) '
                                                             "+ '. ' + page.title",
                                                             "        const item = node('li');\n"
                                                             '        item.dataset.title = page.title || '
                                                             "'';\n"
                                                             '        item.dataset.reverse = '
                                                             'String(Boolean(page.reverse_of));\n'
                                                             '        item.dataset.filter = !page.included ? '
                                                             "'excluded' : page.active_outline ? 'ready' : "
                                                             "'pending';\n"
                                                             '        const pick = actionButton((index + 1) '
                                                             "+ '. ' + page.title"),
                                                            ('        if (page.id === book.selected) '
                                                             "pick.setAttribute('aria-current', 'page');",
                                                             '        if (page.id === book.selected) '
                                                             "pick.setAttribute('aria-current', 'page');\n"
                                                             '        const variant = (page.outline_variants '
                                                             '|| []).find(entry => entry.id === '
                                                             'page.active_outline);\n'
                                                             '        if (variant?.image) {\n'
                                                             "            const thumbnail = node('img');\n"
                                                             '            thumbnail.src = variant.image;\n'
                                                             "            thumbnail.alt = '';\n"
                                                             "            thumbnail.loading = 'lazy';\n"
                                                             '            thumbnail.className = '
                                                             "'rr-page-thumbnail';\n"
                                                             '            pick.prepend(thumbnail);\n'
                                                             '        }'),
                                                            ('    panel.append(list);\n'
                                                             '    if (!book.pages.length)',
                                                             '    panel.append(list);\n'
                                                             '    updateVisible();\n'
                                                             '    if (!book.pages.length)')]}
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
    backup=root / datetime.now().strftime("reading_room_10no_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Coloring Book 10N.3 + 10O.1. Kopia:",backup)

if __name__=="__main__":
    main()

