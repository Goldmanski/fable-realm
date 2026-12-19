"""Fable Realm - Coloring Book 10M."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/application/coloring_book_state.py': [('    if operation == "open":\n',
                                                         '    if operation == "library_open":\n'
                                                         '        book = next((entry for entry in books if '
                                                         'entry["id"] == action.get("book")), None)\n'
                                                         '        page = next((entry for entry in '
                                                         'book.get("pages", []) if entry["id"] == '
                                                         'action.get("page")), None) if book else None\n'
                                                         '        variant = action.get("variant")\n'
                                                         '        if not page or not any(item.get("id") == '
                                                         'variant for item in page.get("outline_variants", '
                                                         '[])) or not (page.get("color_layers") or '
                                                         '{}).get(variant, {}).get("image"):\n'
                                                         '            raise ValueError("This saved work is '
                                                         'unavailable.")\n'
                                                         '        updated["active"] = book["id"]\n'
                                                         '        book["selected"] = page["id"]\n'
                                                         '        page["active_outline"] = variant\n'
                                                         '        return updated\n'
                                                         '\n'
                                                         '    if operation == "open":\n')],
 'src/fable_realm/ui/assets/interface/book_designer.html': [('                <label><span>Scene '
                                                             'illustration</span><select '
                                                             'data-art-scene></select></label>',
                                                             '                <label><span>Scene '
                                                             'illustration</span><select '
                                                             'data-art-scene></select></label>\n'
                                                             '                <label><span>Artwork '
                                                             'source</span><select '
                                                             'data-crop-field="source"></select></label>\n'
                                                             '                <span data-colored-limit '
                                                             'hidden>Some saved works could not be loaded '
                                                             'because the library is large.</span>')],
 'src/fable_realm/ui/assets/interface/book_preview.html': [('        artScenes.push({scene, label: '
                                                            "chapter.label + ' · ' + scene.title});",
                                                            '        scene.originalImage = scene.image || '
                                                            "'';\n"
                                                            '        scene.originalMissing = '
                                                            'scene.imageMissing;\n'
                                                            '        artScenes.push({scene, label: '
                                                            "chapter.label + ' · ' + scene.title});"),
                                                           ('let selectedArt = artScenes.find(({scene}) => '
                                                            'scene.image)?.scene.sceneKey;',
                                                            'let selectedArt = artScenes.find(({scene}) => '
                                                            'scene.image || '
                                                            'scene.coloredWorks?.length)?.scene.sceneKey;'),
                                                           ('        layout: '
                                                            'sceneLayouts.includes(candidate.layout) ? '
                                                            "candidate.layout : 'inherit',",
                                                            '        source: typeof candidate.source === '
                                                            "'string' && candidate.source.length <= 160 ? "
                                                            "candidate.source : '',\n"
                                                            '        layout: '
                                                            'sceneLayouts.includes(candidate.layout) ? '
                                                            "candidate.layout : 'inherit',"),
                                                           ('function sceneLayout(scene) {',
                                                            'function applySceneArtSources() {\n'
                                                            '    for (const {scene} of artScenes) {\n'
                                                            '        const key = '
                                                            'sceneSettings(scene).source;\n'
                                                            '        const work = (scene.coloredWorks || '
                                                            '[]).find(item => item.id === key);\n'
                                                            '        scene.image = work?.image || '
                                                            "scene.originalImage || '';\n"
                                                            '        scene.imageMissing = !work && '
                                                            'scene.originalMissing;\n'
                                                            '    }\n'
                                                            '}\n'
                                                            'applySceneArtSources();\n'
                                                            '\n'
                                                            'function sceneLayout(scene) {'),
                                                           ('    const options = artScenes.filter(({scene}) '
                                                            '=> scene.image);',
                                                            '    const options = artScenes.filter(({scene}) '
                                                            '=> scene.originalImage || '
                                                            'scene.coloredWorks?.length);'),
                                                           ('    '
                                                            'editor.querySelector(\'[data-crop-field="layout"]\').closest(\'label\').hidden '
                                                            '= !scene;',
                                                            '    '
                                                            'editor.querySelector(\'[data-crop-field="layout"]\').closest(\'label\').hidden '
                                                            '= !scene;\n'
                                                            '    '
                                                            'editor.querySelector(\'[data-crop-field="source"]\').closest(\'label\').hidden '
                                                            '= !scene;\n'
                                                            '    '
                                                            "editor.querySelector('[data-colored-limit]').hidden "
                                                            '= !book.coloredWorksOmitted;'),
                                                           ('    const settings = sceneSettings(scene);\n'
                                                            '    const layout = sceneLayout(scene);\n'
                                                            "    const enabled = layout !== 'text';",
                                                            '    const settings = sceneSettings(scene);\n'
                                                            '    const sourcePicker = '
                                                            'editor.querySelector(\'[data-crop-field="source"]\');\n'
                                                            '    if (sourcePicker.dataset.scene !== '
                                                            'scene.sceneKey) {\n'
                                                            '        sourcePicker.replaceChildren();\n'
                                                            '        const original = '
                                                            "picker.ownerDocument.createElement('option');\n"
                                                            "        original.value = ''; "
                                                            'original.textContent = scene.originalImage ? '
                                                            "'Original illustration' : 'Original "
                                                            "unavailable';\n"
                                                            '        original.disabled = '
                                                            '!scene.originalImage;\n'
                                                            '        sourcePicker.add(original);\n'
                                                            '        for (const work of scene.coloredWorks '
                                                            '|| []) {\n'
                                                            '            const option = '
                                                            "picker.ownerDocument.createElement('option');\n"
                                                            '            option.value = work.id; '
                                                            "option.textContent = 'Colored · ' + "
                                                            'work.label;\n'
                                                            '            sourcePicker.add(option);\n'
                                                            '        }\n'
                                                            '        sourcePicker.dataset.scene = '
                                                            'scene.sceneKey;\n'
                                                            '    }\n'
                                                            '    const layout = sceneLayout(scene);\n'
                                                            "    const enabled = layout !== 'text';"),
                                                           ("        field.disabled = key !== 'layout' && "
                                                            '!enabled;',
                                                            "        field.disabled = key !== 'layout' && "
                                                            "key !== 'source' && !enabled;"),
                                                           ('    if (!scene?.image) return;\n'
                                                            '    const before = sceneSettings(scene);',
                                                            '    if (!scene) return;\n'
                                                            '    const before = sceneSettings(scene);'),
                                                           ('        if (before.layout !== settings.layout) '
                                                            '{\n'
                                                            '            stopTurn();',
                                                            '        if (before.layout !== settings.layout '
                                                            '|| before.source !== settings.source) {\n'
                                                            '            applySceneArtSources();\n'
                                                            '            stopTurn();'),
                                                           ("        if (event.type !== 'change' || "
                                                            '!artByKey.get(field.value)?.image) return;',
                                                            "        if (event.type !== 'change' || "
                                                            '!artByKey.has(field.value)) return;'),
                                                           ('    try {\n'
                                                            '        for (const [key, value] of [[designKey, '
                                                            'design], [coverKey, coverDesign],',
                                                            '    applySceneArtSources();\n'
                                                            '    try {\n'
                                                            '        for (const [key, value] of [[designKey, '
                                                            'design], [coverKey, coverDesign],')],
 'src/fable_realm/ui/assets/interface/coloring_book_layout.html': [('</style>',
                                                                    '.rr-colored-library '
                                                                    '{display:grid;grid-template-columns:repeat(auto-fill,minmax(125px,1fr));gap:10px;}\n'
                                                                    '.rr-colored-card {border:1px solid '
                                                                    '#49515b;padding:7px;display:grid;gap:6px;min-width:0;}\n'
                                                                    '.rr-colored-card '
                                                                    'strong,.rr-colored-card small '
                                                                    '{overflow-wrap:anywhere;}\n'
                                                                    '.rr-colored-thumb '
                                                                    '{position:relative;aspect-ratio:1;background:white;overflow:hidden;}\n'
                                                                    '.rr-colored-thumb img '
                                                                    '{position:absolute;width:100%;height:100%;object-fit:contain;inset:0;}\n'
                                                                    '.rr-colored-thumb img:last-child '
                                                                    '{mix-blend-mode:multiply;}\n'
                                                                    '</style>')],
 'src/fable_realm/ui/book_preview.py': [('    chapters = []\n    images = {}',
                                         '    colored_works, omitted = {}, 0\n'
                                         '    if project_id is not None and user_id is not None:\n'
                                         '        try:\n'
                                         '            from ..infrastructure.coloring_book_repository import '
                                         'coloring_book_drafts\n'
                                         '            from ..application.coloring_work_library import '
                                         'project_colored_works\n'
                                         '            _, coloring_state = coloring_book_drafts(project_id, '
                                         'user_id)\n'
                                         '            colored_works, omitted = '
                                         'project_colored_works(coloring_state)\n'
                                         '        except Exception:\n'
                                         '            logging.getLogger(__name__).exception("Could not load '
                                         'colored works for this project")\n'
                                         '            st.warning("Colored works could not be loaded. Reopen '
                                         'Book Preview to try again.")\n'
                                         '\n'
                                         '    chapters = []\n'
                                         '    images = {}'),
                                        ('            "sceneKey": f"scene-{scene.id}",\n',
                                         '            "sceneKey": f"scene-{scene.id}",\n'
                                         '            "coloredWorks": colored_works.get(str(scene.id), '
                                         '[]),\n'),
                                        ('    live_book = {"title": title, "author": name, "cover": cover, '
                                         '"chapters": chapters}',
                                         '    live_book = {"title": title, "author": name, "cover": cover, '
                                         '"chapters": chapters, "coloredWorksOmitted": omitted}')],
 'src/fable_realm/ui/coloring_book_frontend/workspace.js': [("'outline_save', 'remove'].includes(op)",
                                                             "'outline_save', 'remove', "
                                                             "'library_open'].includes(op)"),
                                                            ("'blank', 'duplicate'].includes(op)",
                                                             "'blank', 'duplicate', "
                                                             "'library_open'].includes(op)"),
                                                            ('function coloringPanel() {',
                                                             'function coloredLibrary() {\n'
                                                             "    const sectionNode = section('Colored works "
                                                             "library');\n"
                                                             '    const entries = [];\n'
                                                             '    for (const book of data.state.books || []) '
                                                             'for (const page of book.pages || []) {\n'
                                                             '        const variants = new '
                                                             'Map((page.outline_variants || []).map(item => '
                                                             '[item.id, item]));\n'
                                                             '        for (const [id, layer] of '
                                                             'Object.entries(page.color_layers || {})) {\n'
                                                             '            const outline = variants.get(id);\n'
                                                             '            if (outline?.image && '
                                                             'layer?.image) entries.push({book, page, '
                                                             'outline, layer, id});\n'
                                                             '        }\n'
                                                             '    }\n'
                                                             '    if (!entries.length) {\n'
                                                             "        sectionNode.append(node('p', 'Saved "
                                                             'coloring works from this story will appear '
                                                             "here.'));\n"
                                                             '        return sectionNode;\n'
                                                             '    }\n'
                                                             '    entries.sort((a, b) => '
                                                             'String(b.layer.updated_at || '
                                                             "'').localeCompare(String(a.layer.updated_at || "
                                                             "'')));\n"
                                                             "    sectionNode.append(node('p', "
                                                             "entries.length + ' saved work(s) in this "
                                                             "story.'));\n"
                                                             "    const list = node('div', '', "
                                                             "'rr-colored-library');\n"
                                                             '    for (const item of entries.slice(0, 100)) '
                                                             '{\n'
                                                             "        const card = node('article', '', "
                                                             "'rr-colored-card');\n"
                                                             "        const image = node('div', '', "
                                                             "'rr-colored-thumb');\n"
                                                             "        const base = node('img'); base.src = "
                                                             "item.layer.image; base.alt = '';\n"
                                                             "        const line = node('img'); line.src = "
                                                             "item.outline.image; line.alt = '';\n"
                                                             '        image.append(base, line);\n'
                                                             "        card.append(image, node('strong', "
                                                             "item.page.title || 'Untitled page'), "
                                                             "node('small', item.book.title || 'Coloring "
                                                             "book'));\n"
                                                             "        card.append(actionButton('Open work', "
                                                             "'library-open', () => request('library_open', "
                                                             '{\n'
                                                             '            book: item.book.id, page: '
                                                             'item.page.id, variant: item.id,\n'
                                                             '        })));\n'
                                                             '        list.append(card);\n'
                                                             '    }\n'
                                                             '    sectionNode.append(list);\n'
                                                             '    if (entries.length > 100) '
                                                             "sectionNode.append(node('p', 'Showing the 100 "
                                                             "most recently saved works.'));\n"
                                                             '    return sectionNode;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function coloringPanel() {'),
                                                            ("        panel.append(node('p', 'Select a page "
                                                             "with a saved outline to start coloring.'));\n"
                                                             '        return panel;',
                                                             "        panel.append(node('p', 'Select a page "
                                                             "with a saved outline to start coloring.'), "
                                                             'coloredLibrary());\n'
                                                             '        return panel;'),
                                                            ('    panel.append(status);\n'
                                                             '    return panel;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function renderColorPanel()',
                                                             '    panel.append(status, coloredLibrary());\n'
                                                             '    return panel;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function renderColorPanel()')]}

new_files = {'src/fable_realm/application/coloring_work_library.py': '"""Read and composite saved coloring works for '
                                                         'their owning project."""\n'
                                                         'import base64\n'
                                                         'import binascii\n'
                                                         'from io import BytesIO\n'
                                                         '\n'
                                                         'from PIL import Image, ImageChops, '
                                                         'UnidentifiedImageError\n'
                                                         '\n'
                                                         'MAX_WORKS = 150\n'
                                                         'MAX_ENCODED = 48_000_000\n'
                                                         '\n'
                                                         '\n'
                                                         'def project_colored_works(state):\n'
                                                         '    """Return scene-associated saved works; never '
                                                         'mutate project state."""\n'
                                                         '    result = {}\n'
                                                         '    count = size = omitted = 0\n'
                                                         "    for book in state.get('books', []):\n"
                                                         "        for page in book.get('pages', []):\n"
                                                         "            source = page.get('source') or {}\n"
                                                         "            if source.get('kind') != 'scene':\n"
                                                         '                continue\n'
                                                         "            variants = {entry.get('id'): entry for "
                                                         "entry in page.get('outline_variants', [])}\n"
                                                         '            for variant_id, layer in '
                                                         "(page.get('color_layers') or {}).items():\n"
                                                         '                variant = '
                                                         'variants.get(variant_id)\n'
                                                         '                if not variant or not '
                                                         'isinstance(layer, dict):\n'
                                                         '                    continue\n'
                                                         '                try:\n'
                                                         '                    image = '
                                                         "_composite(variant.get('image'), "
                                                         "layer.get('image'))\n"
                                                         '                except (ValueError, OSError, '
                                                         'UnidentifiedImageError, '
                                                         'Image.DecompressionBombError):\n'
                                                         '                    continue\n'
                                                         '                if count >= MAX_WORKS or size + '
                                                         'len(image) > MAX_ENCODED:\n'
                                                         '                    omitted += 1\n'
                                                         '                    continue\n'
                                                         "                key = ':'.join(str(x) for x in "
                                                         "(book['id'], page['id'], variant_id))\n"
                                                         '                '
                                                         "result.setdefault(str(source.get('id')), "
                                                         '[]).append({\n'
                                                         "                    'id': key, 'label': "
                                                         "str(book.get('title') or 'Coloring book')[:100] + "
                                                         "' · ' + str(page.get('title') or 'Page')[:100],\n"
                                                         "                    'image': image, 'updatedAt': "
                                                         "str(layer.get('updated_at') or ''),\n"
                                                         '                })\n'
                                                         '                count += 1\n'
                                                         '                size += len(image)\n'
                                                         '    return result, omitted\n'
                                                         '\n'
                                                         '\n'
                                                         'def _decode(value):\n'
                                                         "    prefix = 'data:image/png;base64,'\n"
                                                         '    if not isinstance(value, str) or not '
                                                         'value.startswith(prefix) or len(value) > '
                                                         '11_200_000:\n'
                                                         "        raise ValueError('Invalid coloring "
                                                         "image')\n"
                                                         '    try:\n'
                                                         '        raw = '
                                                         'base64.b64decode(value[len(prefix):], '
                                                         'validate=True)\n'
                                                         '    except (ValueError, binascii.Error) as error:\n'
                                                         "        raise ValueError('Invalid image encoding') "
                                                         'from error\n'
                                                         '    with Image.open(BytesIO(raw)) as opened:\n'
                                                         "        if opened.format != 'PNG' or opened.width "
                                                         '> 10000 or opened.height > 10000:\n'
                                                         "            raise ValueError('Invalid PNG "
                                                         "dimensions')\n"
                                                         "        return opened.convert('RGBA')\n"
                                                         '\n'
                                                         '\n'
                                                         'def _composite(outline, layer):\n'
                                                         '    line = _decode(outline)\n'
                                                         '    color = _decode(layer)\n'
                                                         '    if color.width > 1200 or color.height > 1200:\n'
                                                         "        raise ValueError('Invalid color layer "
                                                         "dimensions')\n"
                                                         '    line = line.resize(color.size, '
                                                         'Image.Resampling.LANCZOS)\n'
                                                         "    white = Image.new('RGBA', color.size, "
                                                         "'white')\n"
                                                         '    white.alpha_composite(color)\n'
                                                         "    foreground = Image.new('RGBA', color.size, "
                                                         "'white')\n"
                                                         '    foreground.alpha_composite(line)\n'
                                                         '    result = '
                                                         "ImageChops.multiply(white.convert('RGB'), "
                                                         "foreground.convert('RGB'))\n"
                                                         '    with BytesIO() as output:\n'
                                                         "        result.save(output, 'PNG', optimize=True)\n"
                                                         "        return 'data:image/png;base64,' + "
                                                         "base64.b64encode(output.getvalue()).decode('ascii')\n"}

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
    backup=root / datetime.now().strftime("reading_room_10m_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Coloring Book 10M. Kopia:",backup)

if __name__=="__main__":
    main()

