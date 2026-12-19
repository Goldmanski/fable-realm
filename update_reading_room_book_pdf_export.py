"""Fable Realm - Reading Room Book PDF Export 09D."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/assets/interface/book_designer.html': [('        </dl>\n    </div>',
                                                             '        </dl>\n'
                                                             '        <button type="button" '
                                                             'class="rr-book-pdf">EXPORT PDF</button>\n'
                                                             '    </div>')],
 'src/fable_realm/ui/assets/interface/book_preview.html': [('</style>\n</head>',
                                                            '#book-print { display: none; }\n'
                                                            '#export-pdf { border-color: #9a8050 '
                                                            '!important; }\n'
                                                            '@media print {\n'
                                                            '    html, body {\n'
                                                            '        display: block !important;\n'
                                                            '        margin: 0 !important;\n'
                                                            '        padding: 0 !important;\n'
                                                            '        height: auto !important;\n'
                                                            '        overflow: visible !important;\n'
                                                            '        background: white;\n'
                                                            '        print-color-adjust: exact;\n'
                                                            '        -webkit-print-color-adjust: exact;\n'
                                                            '    }\n'
                                                            '    body > :not(#book-print) { display: none '
                                                            '!important; }\n'
                                                            '    #book-print { display: block !important; '
                                                            '}\n'
                                                            '    #book-print .print-sheet {\n'
                                                            '        position: relative;\n'
                                                            '        width: var(--trim-width);\n'
                                                            '        height: calc(var(--trim-height) - '
                                                            '.2mm);\n'
                                                            '        overflow: hidden;\n'
                                                            '        break-after: page;\n'
                                                            '        break-inside: avoid;\n'
                                                            '    }\n'
                                                            '    #book-print .print-sheet:last-child { '
                                                            'break-after: auto; }\n'
                                                            '    #book-print .page {\n'
                                                            '        position: absolute;\n'
                                                            '        inset: 0 auto auto 0;\n'
                                                            '        margin: 0;\n'
                                                            '        border-radius: 0;\n'
                                                            '        box-shadow: none;\n'
                                                            '        transform: '
                                                            'scale(var(--print-scale-x), '
                                                            'var(--print-scale-y));\n'
                                                            '        transform-origin: top left;\n'
                                                            '    }\n'
                                                            '    #book-print .page:not(.cover) { '
                                                            'background: #f8efde; }\n'
                                                            '    #book-print .toc a {\n'
                                                            '        display: flex;\n'
                                                            '        align-items: center;\n'
                                                            '        justify-content: space-between;\n'
                                                            '        gap: 8px;\n'
                                                            '        height: 42px;\n'
                                                            '        padding: 0 4px;\n'
                                                            '        color: #36281e;\n'
                                                            '        border-bottom: 1px solid #95775155;\n'
                                                            '        font: 15px var(--book-typeface);\n'
                                                            '        text-decoration: none;\n'
                                                            '    }\n'
                                                            '    #book-print .toc a span:first-child { '
                                                            'text-overflow: ellipsis; overflow: hidden; '
                                                            'white-space: nowrap; }\n'
                                                            '}\n'
                                                            '</style>\n'
                                                            '<style id="book-print-size"></style>\n'
                                                            '</head>'),
                                                           ('<script type="application/json" '
                                                            'id="book-data">',
                                                            '<article id="book-print" aria-label="Book for '
                                                            'printing"></article>\n'
                                                            '<script type="application/json" '
                                                            'id="book-data">'),
                                                           ('        <span id="view-notice" '
                                                            'class="fit-notice" role="status" '
                                                            'hidden></span>',
                                                            '        <button id="export-pdf" type="button" '
                                                            'title="Save as PDF in the print '
                                                            'dialog">Export PDF</button>\n'
                                                            '        <span id="pdf-status" '
                                                            'class="visually-hidden" '
                                                            'role="status"></span>\n'
                                                            '        <span id="view-notice" '
                                                            'class="fit-notice" role="status" '
                                                            'hidden></span>'),
                                                           ("a5: {width: 420, height: 596, label: 'A5'},",
                                                            "a5: {width: 420, height: 596, label: 'A5', "
                                                            'paperWidth: 148, paperHeight: 210},'),
                                                           ("trade: {width: 432, height: 648, label: '6 × "
                                                            "9 in'},",
                                                            "trade: {width: 432, height: 648, label: '6 × "
                                                            "9 in', paperWidth: 152.4, paperHeight: "
                                                            '228.6},'),
                                                           ("a4: {width: 480, height: 679, label: 'A4'}",
                                                            "a4: {width: 480, height: 679, label: 'A4', "
                                                            'paperWidth: 210, paperHeight: 297}'),
                                                           ('            button.title = label;',
                                                            '            button.title = label;\n'
                                                            '            button.dataset.printChapter = '
                                                            'String(index);'),
                                                           ('drawCovers();\n'
                                                            'applyDesign();\n'
                                                            'compose();\n'
                                                            'show(0);',
                                                            'drawCovers();\n'
                                                            'applyDesign();\n'
                                                            'compose();\n'
                                                            'show(0);\n'
                                                            'const pdfButton = '
                                                            "document.getElementById('export-pdf');\n"
                                                            'const printRoot = '
                                                            "document.getElementById('book-print');\n"
                                                            'const printSize = '
                                                            "document.getElementById('book-print-size');\n"
                                                            'const pdfStatus = '
                                                            "document.getElementById('pdf-status');\n"
                                                            '\n'
                                                            'function preparePrintPages() {\n'
                                                            '    const format = formats[design.format];\n'
                                                            "    printSize.textContent = '@page { size: ' "
                                                            "+ format.paperWidth + 'mm ' + "
                                                            "format.paperHeight + 'mm; margin: 0; }';\n"
                                                            '    const pixelsPerMillimeter = 96 / 25.4;\n'
                                                            '    '
                                                            "printRoot.style.setProperty('--trim-width', "
                                                            "format.paperWidth + 'mm');\n"
                                                            '    '
                                                            "printRoot.style.setProperty('--trim-height', "
                                                            "format.paperHeight + 'mm');\n"
                                                            '    '
                                                            "printRoot.style.setProperty('--print-scale-x', "
                                                            'format.paperWidth * pixelsPerMillimeter / '
                                                            'format.width);\n'
                                                            '    '
                                                            "printRoot.style.setProperty('--print-scale-y', "
                                                            '(format.paperHeight - .2) * '
                                                            'pixelsPerMillimeter / format.height);\n'
                                                            '    document.title = coverDesign.title.trim() '
                                                            '|| book.title;\n'
                                                            '\n'
                                                            '    const fragment = '
                                                            'document.createDocumentFragment();\n'
                                                            '    for (const [index, page] of '
                                                            'pages.entries()) {\n'
                                                            "        const container = node('div', '', "
                                                            "'print-sheet');\n"
                                                            "        container.id = 'print-sheet-' + "
                                                            'index;\n'
                                                            '        const clone = page.cloneNode(true);\n'
                                                            "        clone.classList.remove('left', "
                                                            "'right', 'solo', 'turn-under-page');\n"
                                                            '        if (index !== 0 && index !== last) '
                                                            "clone.classList.add(index % 2 === 0 ? 'right' "
                                                            ": 'left');\n"
                                                            '        '
                                                            "clone.querySelector('.panorama-right')?.removeAttribute('aria-hidden');\n"
                                                            '        for (const item of '
                                                            "clone.querySelectorAll('button[data-print-chapter]')) "
                                                            '{\n'
                                                            "            const link = node('a');\n"
                                                            "            link.href = '#print-sheet-' + "
                                                            '(bodyStart + '
                                                            'chapterStarts[Number(item.dataset.printChapter)]);\n'
                                                            '            link.title = item.title;\n'
                                                            '            '
                                                            'link.replaceChildren(...item.childNodes);\n'
                                                            '            item.replaceWith(link);\n'
                                                            '        }\n'
                                                            '        container.append(clone);\n'
                                                            '        fragment.append(container);\n'
                                                            '    }\n'
                                                            '    printRoot.replaceChildren(fragment);\n'
                                                            '    // Images in the current spread may '
                                                            'already be decoded. Wait for the rest before '
                                                            'printing.\n'
                                                            '    return '
                                                            "Promise.all(Array.from(printRoot.querySelectorAll('img'), "
                                                            'img => img.decode()));\n'
                                                            '}\n'
                                                            '\n'
                                                            'let printing = false;\n'
                                                            "function finishPrint(message = '') {\n"
                                                            '    printRoot.replaceChildren();\n'
                                                            "    printSize.textContent = '';\n"
                                                            '    printing = false;\n'
                                                            '    pdfButton.disabled = false;\n'
                                                            '    pdfStatus.textContent = message;\n'
                                                            '}\n'
                                                            'async function exportPdf() {\n'
                                                            '    if (printing) return;\n'
                                                            '    printing = true;\n'
                                                            '    pdfButton.disabled = true;\n'
                                                            "    pdfStatus.textContent = 'Preparing "
                                                            "PDF…';\n"
                                                            '    try {\n'
                                                            '        await preparePrintPages();\n'
                                                            '        if (document.fonts) await '
                                                            'document.fonts.ready;\n'
                                                            "        pdfStatus.textContent = 'Choose Save "
                                                            "as PDF in the print dialog.';\n"
                                                            '        window.print();\n'
                                                            '    } catch (error) {\n'
                                                            "        finishPrint('Could not prepare PDF. "
                                                            "Reopen Book Preview and try again.');\n"
                                                            '    }\n'
                                                            '}\n'
                                                            "window.addEventListener('afterprint', () => "
                                                            'finishPrint());\n'
                                                            "pdfButton.addEventListener('click', "
                                                            'exportPdf);\n'
                                                            "shell?.addEventListener('click', event => {\n"
                                                            '    if (bookHost?.isConnected && '
                                                            "event.target.closest('.rr-book-structure "
                                                            ".rr-book-pdf')) exportPdf();\n"
                                                            '}, listenerOptions);')],
 'src/fable_realm/ui/assets/interface/book_preview_layout.html': [('</style>',
                                                                   '.rr-book-status .rr-book-pdf {\n'
                                                                   '    width: auto; margin-top: 6px; '
                                                                   'justify-content: center;\n'
                                                                   '    border-color: #575c68; '
                                                                   'border-radius: 3px; padding: 5px 8px;\n'
                                                                   '}\n'
                                                                   '</style>')],
 'src/fable_realm/ui/creative_studio_page.py': [('            st.button("EXPORT STORY", '
                                                 'key="creative_export",\n'
                                                 '                      icon=INTERFACE_ICONS["export"], '
                                                 'disabled=True,\n'
                                                 '                      help="PDF export will be available '
                                                 'in a later update.",\n'
                                                 '                      use_container_width=True)',
                                                 '            if st.button("EXPORT STORY", '
                                                 'key="creative_export",\n'
                                                 '                         icon=INTERFACE_ICONS["export"], '
                                                 'disabled=(project.story_id is None),\n'
                                                 '                         help="Open the book preview and '
                                                 'export the current design as PDF.",\n'
                                                 '                         use_container_width=True):\n'
                                                 '                open_saved_project(service, user_id, '
                                                 'project.id, "final_story", book_preview=True)')],
 'src/fable_realm/ui/my_stories_navigation.py': [('def open_saved_project(service, user_id, '
                                                  'project_id=None, page=None):',
                                                  'def open_saved_project(service, user_id, '
                                                  'project_id=None, page=None, *, book_preview=False):'),
                                                 ('        st.session_state["reader_location"] = '
                                                  '(entry.chapter_id, entry.scene_id)',
                                                  '        st.session_state["reader_location"] = '
                                                  '(entry.chapter_id, entry.scene_id)\n'
                                                  '        if book_preview:\n'
                                                  '            st.session_state["rr_book_scope"] = '
                                                  '(user_id, entry.project.id)')]}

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
    backup=root / datetime.now().strftime("reading_room_09d_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Reading Room 09D. Kopia:",backup)

if __name__=="__main__":
    main()

