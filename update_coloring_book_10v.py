"""Fable Realm - Coloring Book 10V."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/coloring_book_frontend/workspace.js': [('}\n'
                                                             '\n'
                                                             '\n'
                                                             'function publicationPages(options) {\n'
                                                             '    const book = activeBook();\n'
                                                             '    const pages = book.pages.filter(page => '
                                                             'page.included);\n'
                                                             "    if (options.range === 'all') return "
                                                             'pages;\n'
                                                             '    const ids = new Set(options.pages || []);\n'
                                                             '    return pages.filter(page => '
                                                             'ids.has(page.id) || (page.reverse_of && '
                                                             'ids.has(page.reverse_of)));\n'
                                                             '}\n'
                                                             '\n'
                                                             'function publishingPanel() {\n'
                                                             '    const book = activeBook();\n',
                                                             '}\n'
                                                             '\n'
                                                             '\n'
                                                             'function publicationPages(options) {\n'
                                                             '    const book = activeBook();\n'
                                                             '    const pages = book.pages.filter(page => '
                                                             'page.included);\n'
                                                             '    if (!options.range || options.range === '
                                                             "'all') return pages;\n"
                                                             '    const ids = new Set(options.pages || []);\n'
                                                             '    return pages.filter(page => '
                                                             'ids.has(page.id) || (page.reverse_of && '
                                                             'ids.has(page.reverse_of)));\n'
                                                             '}\n'
                                                             '\n'
                                                             'function publishingPanel() {\n'
                                                             '    const book = activeBook();\n'),
                                                            ('    const image = await '
                                                             'loadImage(activeOutline(page));\n'
                                                             '    const {width,height} = '
                                                             'pageDimensions(settings);\n'
                                                             '    const margins = designMargins(settings);\n'
                                                             '    const availableWidth = Math.max(1, width - '
                                                             'margins.inner - margins.outer);\n'
                                                             '    const availableHeight = Math.max(1, height '
                                                             '- margins.top - margins.bottom - '
                                                             '(settings.title ? 13 : 0));\n'
                                                             "    const factor = settings.layout === 'two' ? "
                                                             ".5 : settings.layout === 'story' ? .72 : 1;\n"
                                                             '    const scale = Math.min(availableWidth / '
                                                             'image.naturalWidth, availableHeight * factor / '
                                                             'image.naturalHeight);\n'
                                                             '    let dpi = Math.floor(25.4 / scale);\n'
                                                             '    const layer = optionsForDpi && '
                                                             'page.color_layers?.[page.active_outline]?.image;\n'
                                                             '    if (layer) {\n'
                                                             '        const colorImage = await '
                                                             'loadImage(layer);\n'
                                                             '        const colorScale = '
                                                             'Math.min(availableWidth / '
                                                             'colorImage.naturalWidth, availableHeight * '
                                                             'factor / colorImage.naturalHeight);\n'
                                                             '        dpi = Math.min(dpi, Math.floor(25.4 / '
                                                             'colorScale));\n'
                                                             '    }\n'
                                                             '    const canvas = createCanvas(360, '
                                                             'Math.max(1, Math.round(360 * '
                                                             'image.naturalHeight / image.naturalWidth)));\n'
                                                             '    if (canvas.height > 540) {\n'
                                                             '        canvas.width = Math.max(1, '
                                                             'Math.round(canvas.width * 540 / '
                                                             'canvas.height));\n'
                                                             '        canvas.height = 540;\n'
                                                             '    }\n',
                                                             '    const image = await '
                                                             'loadImage(activeOutline(page));\n'
                                                             '    const {width,height} = '
                                                             'pageDimensions(settings);\n'
                                                             '    const margins = designMargins(settings);\n'
                                                             '    const availableWidth = Math.max(1, width - '
                                                             'margins.inner - margins.outer);\n'
                                                             '    const availableHeight = Math.max(1, height '
                                                             '- margins.top - margins.bottom - '
                                                             '(settings.title ? 13 : 0));\n'
                                                             "    const factor = settings.layout === 'two' ? "
                                                             ".5 : settings.layout === 'story' ? .72 : 1;\n"
                                                             '    // Cropping and enlargement increase the '
                                                             'physical size of the source pixels.\n'
                                                             '    const imageScale = source => {\n'
                                                             '        const widthScale = availableWidth / '
                                                             'source.naturalWidth;\n'
                                                             '        const heightScale = availableHeight * '
                                                             'factor / source.naturalHeight;\n'
                                                             '        const fitScale = settings.crop_fit === '
                                                             "'cover' ? Math.max(widthScale, heightScale) : "
                                                             'Math.min(widthScale, heightScale);\n'
                                                             '        return fitScale * (settings.crop_zoom '
                                                             '?? 100) / 100;\n'
                                                             '    };\n'
                                                             '    let dpi = Math.floor(25.4 / '
                                                             'imageScale(image));\n'
                                                             '    const layer = optionsForDpi && '
                                                             'page.color_layers?.[page.active_outline]?.image;\n'
                                                             '    if (layer) {\n'
                                                             '        const colorImage = await '
                                                             'loadImage(layer);\n'
                                                             '        dpi = Math.min(dpi, Math.floor(25.4 / '
                                                             'imageScale(colorImage)));\n'
                                                             '    }\n'
                                                             '    const canvas = createCanvas(360, '
                                                             'Math.max(1, Math.round(360 * '
                                                             'image.naturalHeight / image.naturalWidth)));\n'
                                                             '    if (canvas.height > 540) {\n'
                                                             '        canvas.width = Math.max(1, '
                                                             'Math.round(canvas.width * 540 / '
                                                             'canvas.height));\n'
                                                             '        canvas.height = 540;\n'
                                                             '    }\n'),
                                                            ('    } else if '
                                                             "(['printable','interior','cover','reference','colored'].includes(mode)) "
                                                             '{\n'
                                                             "        if (mode === 'colored') "
                                                             'options={...options,colored:true};\n'
                                                             '        const '
                                                             "missing=publicationPages(options).filter(page=>!['blank','extra'].includes(page.source.kind) "
                                                             '&& !activeOutline(page));\n'
                                                             "        if (mode !== 'cover' && mode !== "
                                                             "'reference' && missing.length && "
                                                             "!host.confirm(missing.length + ' included "
                                                             'artwork(s) have no saved outline and will be '
                                                             "blank. Continue?')) {\n"
                                                             "            publicationStatus='Export "
                                                             "cancelled.'; renderPublishingPanel(); return;\n"
                                                             '        }\n'
                                                             "        publicationStatus='Choose Save as PDF "
                                                             'at 100%. Enable background graphics for '
                                                             "covers.';\n"
                                                             '        renderPublishingPanel();\n'
                                                             '        await '
                                                             'printPublication(mode,publication,options);\n'
                                                             "    } else if (mode === 'png') {\n"
                                                             '        const page=selectedPage();\n'
                                                             '        const source=page && await '
                                                             'coloredArtwork(page,options.colored);\n',
                                                             '    } else if '
                                                             "(['printable','interior','cover','reference','colored'].includes(mode)) "
                                                             '{\n'
                                                             "        if (mode === 'colored') "
                                                             'options={...options,colored:true};\n'
                                                             '        const '
                                                             "missing=publicationPages(options).filter(page=>!['blank','extra'].includes(page.source.kind) "
                                                             '&& !activeOutline(page));\n'
                                                             "        if (mode !== 'cover' && mode !== "
                                                             "'reference' && missing.length && "
                                                             "!host.confirm(missing.length + ' included "
                                                             'artwork(s) have no saved outline and will be '
                                                             "blank. Continue?')) {\n"
                                                             "            publicationStatus='Export "
                                                             "cancelled.'; renderPublishingPanel(); return;\n"
                                                             '        }\n'
                                                             "        if (mode === 'reference') {\n"
                                                             '            const '
                                                             "withoutReference=publicationPages(options).filter(page=>!['blank','extra'].includes(page.source.kind) "
                                                             '&& !publicationSource(page,publication));\n'
                                                             '            if (withoutReference.length && '
                                                             "!host.confirm(withoutReference.length + ' "
                                                             'included artwork(s) have no reference image '
                                                             "and will be blank. Continue?')) {\n"
                                                             "                publicationStatus='Export "
                                                             "cancelled.'; renderPublishingPanel(); return;\n"
                                                             '            }\n'
                                                             '        }\n'
                                                             "        publicationStatus='Choose Save as PDF "
                                                             'at 100%. Enable background graphics for '
                                                             "covers.';\n"
                                                             '        renderPublishingPanel();\n'
                                                             '        await '
                                                             'printPublication(mode,publication,options);\n'
                                                             "    } else if (mode === 'png') {\n"
                                                             '        const page=selectedPage();\n'
                                                             '        const source=page && await '
                                                             'coloredArtwork(page,options.colored);\n')],
 'src/fable_realm/ui/coloring_book_page.py': [('# Add a character, location and artifact from this story. '
                                               'Generate an outline for each using a test provider.\n'
                                               '# Preview each page design, set a page override and reopen '
                                               'the saved coloring book.\n'
                                               '# Save both covers, add extra pages and enable blank reverse '
                                               'pages. Reopen the project.\n'
                                               '# Run a local queue, pause and resume. Simulate a provider '
                                               'failure and resolve it without automatic retry.\n'
                                               '# Color two saved variants, save, reopen, undo and export '
                                               'PNG.\n'
                                               '# Check every included page, print interior and covers, and '
                                               'inspect the resulting PDF.\n'
                                               '# Open BIOS, return to Pages, then switch to Book Preview '
                                               'and back.\n',
                                               '# Add a character, location and artifact from this story. '
                                               'Generate an outline for each using a test provider.\n'
                                               '# Preview each page design, set a page override and reopen '
                                               'the saved coloring book.\n'
                                               '# Save both covers, add extra pages and enable blank reverse '
                                               'pages. Reopen the project.\n'
                                               '# Run a local queue, pause and resume. Simulate a provider '
                                               'failure and resolve it without automatic retry.\n'
                                               '# Color two saved variants, save, reopen, undo and export '
                                               'PNG.\n'
                                               '# Check every included page, print interior and covers, and '
                                               'inspect the resulting PDF.\n'
                                               '# Check a 100% and 200% crop at the same target DPI; the '
                                               'enlarged image reports lower effective DPI.\n'
                                               '# Export reference PDF with a missing original; cancel the '
                                               'warning and verify that printing does not start.\n'
                                               '# Open BIOS, return to Pages, then switch to Book Preview '
                                               'and back.\n')]}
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
    backup=root / datetime.now().strftime("reading_room_10v_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Coloring Book 10V. Kopia:",backup)

if __name__=="__main__":
    main()

