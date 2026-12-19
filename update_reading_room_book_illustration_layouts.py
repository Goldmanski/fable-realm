"""Fable Realm - Reading Room Book Preview 09A.3."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/assets/interface/book_preview.html': [('.illustration { display: block; width: 100%; '
                                                            'height: 165px; object-fit: contain; margin: 0 '
                                                            '0 12px; }\n'
                                                            '.compact-art .illustration { height: 105px; }',
                                                            '.illustration { display: block; width: 100%; '
                                                            'height: 232px; object-fit: contain; margin: 0 '
                                                            '0 13px; }\n'
                                                            '.compact-art .illustration { height: 170px; '
                                                            '}\n'
                                                            '.plate { display: block; width: 100%; height: '
                                                            '100%; object-fit: contain; }\n'
                                                            '.panorama {\n'
                                                            '    position: relative; overflow: hidden; '
                                                            'width: 420px; height: 208px;\n'
                                                            '    margin: -20px 0 15px -43px; background: '
                                                            '#e9dbc0;\n'
                                                            '}\n'
                                                            '.panorama img {\n'
                                                            '    display: block; position: absolute; top: '
                                                            '0; width: 840px; height: 100%;\n'
                                                            '    max-width: none; object-fit: cover; '
                                                            'object-position: center;\n'
                                                            '}\n'
                                                            '.panorama-left img { left: 0; }\n'
                                                            '.panorama-right img { right: 0; }\n'
                                                            '.page.solo .panorama img { width: 100%; '
                                                            'object-fit: contain; }\n'
                                                            '#layout {\n'
                                                            '    height: 30px; border: 1px solid #62533d; '
                                                            'border-radius: 6px;\n'
                                                            '    background: #111720; color: inherit; '
                                                            'padding: 0 6px; font: inherit;\n'
                                                            '}'),
                                                           ('<button id="view" '
                                                            'type="button">Spread</button>',
                                                            '<label class="visually-hidden" '
                                                            'for="layout">Illustration layout</label>\n'
                                                            '        <select id="layout" '
                                                            'title="Illustration layout">\n'
                                                            '            <option '
                                                            'value="balanced">Balanced</option>\n'
                                                            '            <option '
                                                            'value="illustrated">Illustrated</option>\n'
                                                            '            <option '
                                                            'value="cinematic">Cinematic</option>\n'
                                                            '        </select>\n'
                                                            '        <button id="view" '
                                                            'type="button">Spread</button>'),
                                                           ('const book = '
                                                            "JSON.parse(document.getElementById('book-data').textContent);",
                                                            'const book = '
                                                            "JSON.parse(document.getElementById('book-data').textContent);\n"
                                                            'const layoutPicker = '
                                                            "document.getElementById('layout');\n"
                                                            'const layoutKey = book.preferenceKey ? '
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
                                                            'layoutPicker.value = layout;'),
                                                           ('// Index 0 is the front cover. Odd physical '
                                                            'indices are right-hand pages.',
                                                            '// The front cover stands alone. Interior '
                                                            'spreads pair odd left indices with even right '
                                                            'indices.'),
                                                           ('const bodyStart = afterContents + '
                                                            '(afterContents % 2 === 0 ? 1 : 0);',
                                                            'let bodyStart;'),
                                                           ('const chapterStarts = [];',
                                                            'const chapterStarts = [];\n'
                                                            'const sceneStarts = [];'),
                                                           ('    measure.replaceChildren(page);',
                                                            '    measure.replaceChildren(page);\n'
                                                            '    if (!blank && panoramaToContinue) {\n'
                                                            '        addPanorama(panoramaToContinue, '
                                                            "'right');\n"
                                                            '        panoramaToContinue = null;\n'
                                                            '    }'),
                                                           ('    if (scene.image) '
                                                            'heading.append(artwork(scene.image, '
                                                            "'illustration', scene.title));",
                                                            "    if (layout === 'balanced' && scene.image) "
                                                            'heading.append(artwork(scene.image, '
                                                            "'illustration', scene.title));"),
                                                           ('for (const chapter of book.chapters) {\n'
                                                            '    if ((bodyStart + body.length) % 2 === 0) '
                                                            'beginPage(true);\n'
                                                            '    chapterStarts.push(body.length);\n'
                                                            '    beginPage();\n'
                                                            '    for (const [index, scene] of '
                                                            'chapter.scenes.entries()) {\n'
                                                            '        const opensChapter = index === 0;\n'
                                                            '        const passages = '
                                                            'scenePassages(scene);\n'
                                                            '        const initial = opensChapter && '
                                                            'Boolean(passages.length && '
                                                            '!passages[0].speaker);\n'
                                                            '        const heading = sceneHeading(chapter, '
                                                            'scene, opensChapter, !opensChapter);\n'
                                                            '        content.append(heading);\n'
                                                            '        if (!opensChapter && '
                                                            '!canStartScene(passages[0], initial)) {\n'
                                                            '            '
                                                            "heading.classList.add('compact-art');\n"
                                                            '            if (!canStartScene(passages[0], '
                                                            'initial)) {\n'
                                                            '                heading.remove();\n'
                                                            '                '
                                                            "heading.classList.remove('follows-scene', "
                                                            "'compact-art');\n"
                                                            '                beginPage();\n'
                                                            '                content.append(heading);\n'
                                                            '            }\n'
                                                            '        }\n'
                                                            '        for (const [passageIndex, passage] of '
                                                            'passages.entries()) {\n'
                                                            '            layOutPassage(passage, initial && '
                                                            'passageIndex === 0);\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '}\n'
                                                            'measure.replaceChildren();\n'
                                                            '\n'
                                                            "const pages = [front, sheet('', 'Blank "
                                                            "page'), titlePage];\n"
                                                            'for (let start = 0; start < '
                                                            'book.chapters.length; start += tocSize) {\n'
                                                            "    const page = sheet('', 'Table of "
                                                            "contents');\n"
                                                            "    const list = node('ol', '', 'toc');\n"
                                                            "    page.firstElementChild.append(node('h2', "
                                                            "'Contents'), list);\n"
                                                            '    for (let index = start; index < '
                                                            'Math.min(start + tocSize, '
                                                            'book.chapters.length); index++) {\n'
                                                            '        const chapter = '
                                                            'book.chapters[index];\n'
                                                            '        const target = chapterStarts[index];\n'
                                                            '        const label = chapter.label === '
                                                            'chapter.title ? chapter.title : chapter.label '
                                                            "+ ' · ' + chapter.title;\n"
                                                            "        const button = node('button');\n"
                                                            "        button.type = 'button';\n"
                                                            '        button.title = label;\n'
                                                            "        button.append(node('span', label), "
                                                            "node('span', String(target + 1)));\n"
                                                            "        button.addEventListener('click', () "
                                                            '=> show(bodyStart + target, true));\n'
                                                            "        const item = node('li');\n"
                                                            '        item.append(button);\n'
                                                            '        list.append(item);\n'
                                                            '    }\n'
                                                            '    pages.push(page);\n'
                                                            '}\n'
                                                            'while (pages.length < bodyStart) '
                                                            "pages.push(sheet('', 'Blank page'));\n"
                                                            'pages.push(...body);\n'
                                                            'if (pages.length % 2 === 0) '
                                                            "pages.push(sheet('', 'Blank page'));\n"
                                                            "const back = sheet('cover back', 'Back "
                                                            "cover');\n"
                                                            "back.firstElementChild.append(node('h2', "
                                                            "book.title, 'chapter-heading'), node('div', "
                                                            "book.author, 'byline'));\n"
                                                            'pages.push(back);\n'
                                                            '\n'
                                                            'const last = pages.length - 1;',
                                                            'let panoramaToContinue = null;\n'
                                                            '\n'
                                                            'function addPanorama(scene, side) {\n'
                                                            "    const banner = node('div', '', 'panorama "
                                                            "panorama-' + side);\n"
                                                            "    banner.append(artwork(scene.image, '', "
                                                            'scene.title));\n'
                                                            '    content.append(banner);\n'
                                                            '}\n'
                                                            '\n'
                                                            'function layOutBook() {\n'
                                                            '    body.length = 0;\n'
                                                            '    chapterStarts.length = 0;\n'
                                                            '    sceneStarts.length = 0;\n'
                                                            '    panoramaToContinue = null;\n'
                                                            '    for (const chapter of book.chapters) {\n'
                                                            '        const firstScene = '
                                                            'chapter.scenes[0];\n'
                                                            "        if (layout === 'illustrated' && "
                                                            'firstScene.image) {\n'
                                                            '            if ((bodyStart + body.length) % 2 '
                                                            '=== 0) beginPage(true);\n'
                                                            '            addPlate(firstScene);\n'
                                                            '        } else if ((bodyStart + body.length) '
                                                            '% 2 !== 0) {\n'
                                                            '            beginPage(true);\n'
                                                            '        }\n'
                                                            '        chapterStarts.push(body.length);\n'
                                                            '        beginPage();\n'
                                                            '        for (const [index, scene] of '
                                                            'chapter.scenes.entries()) {\n'
                                                            '            const opensChapter = index === '
                                                            '0;\n'
                                                            '            const passages = '
                                                            'scenePassages(scene);\n'
                                                            '            const initial = opensChapter && '
                                                            'Boolean(passages.length && '
                                                            '!passages[0].speaker);\n'
                                                            '            let heading = '
                                                            'sceneHeading(chapter, scene, opensChapter, '
                                                            '!opensChapter);\n'
                                                            "            if (layout === 'illustrated' && "
                                                            'scene.image) {\n'
                                                            '                if (!opensChapter) {\n'
                                                            '                    if ((bodyStart + '
                                                            'body.length) % 2 === 0) beginPage(true);\n'
                                                            '                    addPlate(scene);\n'
                                                            '                    beginPage();\n'
                                                            '                }\n'
                                                            '                '
                                                            "heading.classList.remove('follows-scene');\n"
                                                            '                content.append(heading);\n'
                                                            "            } else if (layout === 'cinematic' "
                                                            '&& scene.image) {\n'
                                                            '                if (opensChapter) {\n'
                                                            '                    const opener = '
                                                            'sceneHeading(chapter, scene, true, false);\n'
                                                            '                    '
                                                            "opener.querySelector('.scene-heading').remove();\n"
                                                            '                    content.append(opener);\n'
                                                            '                }\n'
                                                            '                if ((bodyStart + body.length) '
                                                            '% 2 === 0) beginPage(true);\n'
                                                            '                beginPage();\n'
                                                            "                addPanorama(scene, 'left');\n"
                                                            '                panoramaToContinue = scene;\n'
                                                            '                heading = '
                                                            'sceneHeading(chapter, scene, false, false);\n'
                                                            '                content.append(heading);\n'
                                                            '            } else {\n'
                                                            '                content.append(heading);\n'
                                                            '                if (!opensChapter && '
                                                            '!canStartScene(passages[0], initial)) {\n'
                                                            '                    '
                                                            "heading.classList.add('compact-art');\n"
                                                            '                    if '
                                                            '(!canStartScene(passages[0], initial)) {\n'
                                                            '                        heading.remove();\n'
                                                            '                        '
                                                            "heading.classList.remove('follows-scene', "
                                                            "'compact-art');\n"
                                                            '                        beginPage();\n'
                                                            '                        '
                                                            'content.append(heading);\n'
                                                            '                    }\n'
                                                            '                }\n'
                                                            '            }\n'
                                                            '            sceneStarts.push(body.length - '
                                                            '1);\n'
                                                            '            for (const [passageIndex, '
                                                            'passage] of passages.entries()) {\n'
                                                            '                layOutPassage(passage, '
                                                            'initial && passageIndex === 0);\n'
                                                            '            }\n'
                                                            '            if (panoramaToContinue) '
                                                            'beginPage();\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '    measure.replaceChildren();\n'
                                                            '}\n'
                                                            '\n'
                                                            'function addPlate(scene) {\n'
                                                            '    beginPage();\n'
                                                            '    content.append(artwork(scene.image, '
                                                            "'plate', scene.title));\n"
                                                            '}\n'
                                                            '\n'
                                                            'let pages;\n'
                                                            'let last;\n'
                                                            'function compose() {\n'
                                                            '    const startsWithPlate = layout === '
                                                            "'illustrated' && "
                                                            'book.chapters[0]?.scenes[0]?.image;\n'
                                                            '    const parity = startsWithPlate ? 1 : 0;\n'
                                                            '    bodyStart = afterContents + '
                                                            '(afterContents % 2 !== parity ? 1 : 0);\n'
                                                            '    layOutBook();\n'
                                                            "    pages = [front, sheet('', 'Blank page'), "
                                                            'titlePage];\n'
                                                            '    for (let start = 0; start < '
                                                            'book.chapters.length; start += tocSize) {\n'
                                                            "        const page = sheet('', 'Table of "
                                                            "contents');\n"
                                                            "        const list = node('ol', '', 'toc');\n"
                                                            '        '
                                                            "page.firstElementChild.append(node('h2', "
                                                            "'Contents'), list);\n"
                                                            '        for (let index = start; index < '
                                                            'Math.min(start + tocSize, '
                                                            'book.chapters.length); index++) {\n'
                                                            '            const chapter = '
                                                            'book.chapters[index];\n'
                                                            '            const target = '
                                                            'chapterStarts[index];\n'
                                                            '            const label = chapter.label === '
                                                            'chapter.title ? chapter.title : chapter.label '
                                                            "+ ' · ' + chapter.title;\n"
                                                            "            const button = node('button');\n"
                                                            "            button.type = 'button';\n"
                                                            '            button.title = label;\n'
                                                            "            button.append(node('span', "
                                                            "label), node('span', String(target + 1)));\n"
                                                            "            button.addEventListener('click', "
                                                            '() => show(bodyStart + target, true));\n'
                                                            "            const item = node('li');\n"
                                                            '            item.append(button);\n'
                                                            '            list.append(item);\n'
                                                            '        }\n'
                                                            '        pages.push(page);\n'
                                                            '    }\n'
                                                            '    while (pages.length < bodyStart) '
                                                            "pages.push(sheet('', 'Blank page'));\n"
                                                            '    pages.push(...body);\n'
                                                            '    if (pages.length % 2 === 0) '
                                                            "pages.push(sheet('', 'Blank page'));\n"
                                                            "    const back = sheet('cover back', 'Back "
                                                            "cover');\n"
                                                            "    back.firstElementChild.append(node('h2', "
                                                            "book.title, 'chapter-heading'), node('div', "
                                                            "book.author, 'byline'));\n"
                                                            '    pages.push(back);\n'
                                                            '    last = pages.length - 1;\n'
                                                            '}'),
                                                           ('        page.classList.add(pair ? (index ? '
                                                            "'right' : 'left') : 'solo');",
                                                            '        page.classList.add(pair ? (index ? '
                                                            "'right' : 'left') : 'solo');\n"
                                                            '        const rightPanorama = '
                                                            "page.querySelector('.panorama-right');\n"
                                                            '        if (rightPanorama) '
                                                            "rightPanorama.setAttribute('aria-hidden', "
                                                            'String(pair));'),
                                                           ('show(0);\n</script>',
                                                            "layoutPicker.addEventListener('change', () => "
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
                                                            '});\n'
                                                            'compose();\n'
                                                            'show(0);\n'
                                                            '</script>')],
 'src/fable_realm/ui/book_preview.py': [('preview.thumbnail((760, 960))',
                                         'preview.thumbnail((1440, 1600))'),
                                        ('def render_book_preview(title, scenes, story, load_image):',
                                         'def render_book_preview(title, scenes, story, load_image, '
                                         'preference_key):'),
                                        ('    document = json.dumps({"title": title, "author": name, '
                                         '"cover": cover, "chapters": chapters})',
                                         '    document = json.dumps({\n'
                                         '        "title": title, "author": name, "cover": cover, '
                                         '"chapters": chapters,\n'
                                         '        "preferenceKey": preference_key,\n'
                                         '    })')],
 'src/fable_realm/ui/final_story_page.py': [('        structure = render_book_preview(title, scenes, '
                                             'story, lambda item: _scene_image(studio, story, item))',
                                             '        preference_key = '
                                             'sha256(repr(book_scope).encode("utf-8")).hexdigest()\n'
                                             '        structure = render_book_preview(\n'
                                             '            title, scenes, story, lambda item: '
                                             '_scene_image(studio, story, item), preference_key,\n'
                                             '        )')]}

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
    backup=root / datetime.now().strftime("reading_room_09a3_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Reading Room 09A.3. Kopia:",backup)

if __name__=="__main__":
    main()

