"""Fable Realm - Coloring Book 10C and 10D."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/application/coloring_book_state.py': [('        elif operation == "page_difficulty":',
                                                         '        elif operation == "save_outline":\n'
                                                         '            variant = action.get("variant")\n'
                                                         '            if not isinstance(variant, dict) or '
                                                         'set(variant) != {"id", "method", "image"}:\n'
                                                         '                raise ValueError("Invalid '
                                                         'outline.")\n'
                                                         '            if variant["method"] not in ("local", '
                                                         '"redraw", "generate"):\n'
                                                         '                raise ValueError("Invalid outline '
                                                         'method.")\n'
                                                         '            image = variant["image"]\n'
                                                         '            if not isinstance(image, str) or not '
                                                         'image.startswith("data:image/png;base64,") or '
                                                         'len(image) > 11_200_000:\n'
                                                         '                raise ValueError("Invalid outline '
                                                         'image.")\n'
                                                         '            # Keep previous candidates available '
                                                         'in the data model for later history tools.\n'
                                                         '            '
                                                         'page["outline_variants"].append(variant)\n'
                                                         '            page["active_outline"] = '
                                                         'variant["id"]\n'
                                                         '        elif operation == "page_difficulty":')],
 'src/fable_realm/ui/coloring_book_frontend/workspace.js': [('function renderPanel() {',
                                                             'function artPanel(book, page) {\n'
                                                             "    const panel = section('Create outline');\n"
                                                             '    const scene = data.scenes.find(item => '
                                                             'item.id === page.source.id);\n'
                                                             "    const [label, method] = dropdown('Method', "
                                                             '[\n'
                                                             "        ['local', 'Local conversion'],\n"
                                                             "        ['redraw', 'AI Redraw · paid API'],\n"
                                                             "        ['generate', 'AI Generate · paid "
                                                             "API'],\n"
                                                             "    ], 'local');\n"
                                                             '    const [sensitivityLabel, sensitivity] = '
                                                             "dropdown('Local line detail', [\n"
                                                             "        ['25', 'Low'], ['45', 'Medium'], "
                                                             "['70', 'High'],\n"
                                                             "    ], '45');\n"
                                                             "    const detail = node('p', 'AI requests use "
                                                             'the configured OpenAI account and may incur '
                                                             "charges.');\n"
                                                             "    const preview = actionButton('Generate "
                                                             "preview', 'outline-preview', control => {\n"
                                                             "        request('outline_preview', {page: "
                                                             'page.id, method: method.value,\n'
                                                             '            sensitivity: '
                                                             'Number(sensitivity.value)}, control);\n'
                                                             '    });\n'
                                                             '    function updateMethod() {\n'
                                                             '        sensitivityLabel.hidden = method.value '
                                                             "!== 'local';\n"
                                                             '        detail.hidden = method.value === '
                                                             "'local';\n"
                                                             '        const needsImage = method.value !== '
                                                             "'generate';\n"
                                                             '        preview.disabled = data.unavailable || '
                                                             '!scene || (needsImage && !scene.illustrated);\n'
                                                             '    }\n'
                                                             "    method.addEventListener('change', "
                                                             'updateMethod);\n'
                                                             '    updateMethod();\n'
                                                             '    panel.append(label, sensitivityLabel, '
                                                             'detail, preview);\n'
                                                             '    if (data.outlineCandidate && '
                                                             'data.outlineCandidate.page === page.id && '
                                                             'data.outlineCandidate.book === book.id) {\n'
                                                             "        panel.append(node('p', 'Preview ready. "
                                                             "Save it to use this outline on the page.'));\n"
                                                             "        panel.append(actionButton('Save "
                                                             "outline', 'outline-save', control =>\n"
                                                             "            request('outline_save', {page: "
                                                             'page.id}, control)));\n'
                                                             "        panel.append(actionButton('Discard "
                                                             "preview', 'outline-discard', control =>\n"
                                                             "            request('outline_discard', {page: "
                                                             'page.id}, control)));\n'
                                                             '    } else if (data.outlineImage) {\n'
                                                             "        panel.append(node('p', 'Saved outline "
                                                             "is shown on the page.'));\n"
                                                             '    }\n'
                                                             '    return panel;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function renderPanel() {'),
                                                            ('        mounted.append(pageCollection(book), '
                                                             'management(book, page));',
                                                             '        mounted.append(pageCollection(book), '
                                                             'management(book, page));\n'
                                                             '        if (page) '
                                                             'mounted.append(artPanel(book, page));'),
                                                            ("        let status = 'Awaiting outline';",
                                                             '        let status = page.active_outline ? '
                                                             "'Outline saved' : 'Awaiting outline';"),
                                                            ('    }, 14000);',
                                                             "    }, op === 'outline_preview' ? 240000 : "
                                                             '14000);'),
                                                            ("    paper.classList.toggle('empty', "
                                                             '!data.image);\n'
                                                             '    if (data.image && page) {',
                                                             '    const candidate = data.outlineCandidate && '
                                                             'data.outlineCandidate.page === page?.id && '
                                                             'data.outlineCandidate.book === book?.id\n'
                                                             "        ? data.outlineCandidate.image : '';\n"
                                                             '    const displayImage = candidate || '
                                                             'data.outlineImage || data.image;\n'
                                                             "    paper.classList.toggle('empty', "
                                                             '!displayImage);\n'
                                                             '    if (displayImage && page) {'),
                                                            ('        image.src = data.image;\n'
                                                             "        image.alt = 'Original illustration for "
                                                             "' + page.title;",
                                                             '        image.src = displayImage;\n'
                                                             "        image.alt = (candidate ? 'Outline "
                                                             "preview for ' : data.outlineImage ? 'Saved "
                                                             "outline for ' : 'Original illustration for ') "
                                                             '+ page.title;'),
                                                            ("    own.getElementById('caption').textContent "
                                                             "= page ? (data.image ? 'Original illustration' "
                                                             ": '') +\n"
                                                             "        (!page.included ? (data.image ? ' · ' "
                                                             ": '') + 'Excluded' : '') : '';",
                                                             "    const caption = candidate ? 'Outline "
                                                             "preview · not yet saved' : data.outlineImage ? "
                                                             "'Saved outline' : data.image ? 'Original "
                                                             "illustration' : '';\n"
                                                             "    own.getElementById('caption').textContent "
                                                             '= page ? caption +\n'
                                                             "        (!page.included ? (caption ? ' · ' : "
                                                             "'') + 'Excluded' : '') : '';"),
                                                            ('        previousData.unavailable !== '
                                                             'data.unavailable || previousData.title !== '
                                                             'data.title ||',
                                                             '        previousData.unavailable !== '
                                                             'data.unavailable || previousData.title !== '
                                                             'data.title ||\n'
                                                             '        previousData.outlineImage !== '
                                                             'data.outlineImage ||\n'
                                                             '        previousData.outlineCandidate?.id !== '
                                                             'data.outlineCandidate?.id ||')],
 'src/fable_realm/ui/coloring_book_page.py': [('import logging\n',
                                               'import base64\nimport logging\nfrom uuid import uuid4\n'),
                                              ('from ..application.coloring_book_state import DIFFICULTIES, '
                                               'new_coloring_state',
                                               'from ..application.coloring_book_state import DIFFICULTIES, '
                                               'new_coloring_state\n'
                                               'from ..application.coloring_outline import local_outline, '
                                               'normalized_png, ai_outline'),
                                              ('def render_coloring_book(title, scenes, load_image, '
                                               'project_id, user_id, scope):',
                                               'def render_coloring_book(title, scenes, load_image, '
                                               'project_id, user_id, scope, provider=None):'),
                                              ('    image = ""\n    if book:',
                                               '    image = ""\n'
                                               '    outline_image = ""\n'
                                               '    current_page = None\n'
                                               '    if book:'),
                                              ('        if page and page["source"]["kind"] == "scene":',
                                               '        current_page = page\n'
                                               '        if page:\n'
                                               '            active_outline = page.get("active_outline")\n'
                                               '            variant = next((item for item in '
                                               'page.get("outline_variants", []) if item.get("id") == '
                                               'active_outline), None)\n'
                                               '            if variant:\n'
                                               '                outline_image = variant.get("image", "")\n'
                                               '        if page and page["source"]["kind"] == "scene":'),
                                              ('            title=title, scenes=scene_items, image=image, '
                                               'difficulties=DIFFICULTIES,',
                                               '            title=title, scenes=scene_items, image=image, '
                                               'outlineImage=outline_image,\n'
                                               '            outlineCandidate=session.get("candidate"), '
                                               'difficulties=DIFFICULTIES,'),
                                              ('            st.session_state[storage_key] = '
                                               '_apply_coloring_request(\n'
                                               '                project_id, user_id, action, scene_titles, '
                                               'session\n'
                                               '            )',
                                               '            if action.get("op") in ("outline_preview", '
                                               '"outline_save", "outline_discard"):\n'
                                               '                result = _outline_request(\n'
                                               '                    project_id, user_id, action, '
                                               'scene_titles, session, book, current_page,\n'
                                               '                    scene_objects, load_image, provider,\n'
                                               '                )\n'
                                               '            else:\n'
                                               '                result = _apply_coloring_request(project_id, '
                                               'user_id, action, scene_titles, session)\n'
                                               '                if action.get("op") not in ("select", '
                                               '"open"):\n'
                                               '                    result["candidate"] = '
                                               'session.get("candidate")\n'
                                               '            st.session_state[storage_key] = result'),
                                              ('\ndef _load_coloring_state(project_id, user_id):',
                                               '\n'
                                               '\n'
                                               'def _outline_request(project_id, user_id, action, '
                                               'scene_titles, previous, book, page,\n'
                                               '                     scene_objects, load_image, provider):\n'
                                               '    result = dict(previous)\n'
                                               '    result["ack"] = action["id"]\n'
                                               '    result.pop("message", None)\n'
                                               '    if not book or not page or page["id"] != '
                                               'action.get("page"):\n'
                                               '        result["message"] = "Select the page again."\n'
                                               '        return result\n'
                                               '    try:\n'
                                               '        # Re-read ownership and revision before generating a '
                                               'potentially paid result.\n'
                                               '        revision, latest = coloring_book_drafts(project_id, '
                                               'user_id)\n'
                                               '        if revision != action.get("revision"):\n'
                                               '            return {"revision": revision, "state": latest, '
                                               '"ack": action["id"],\n'
                                               '                    "message": "The project changed in '
                                               'another tab. The latest version is open."}\n'
                                               '        operation = action["op"]\n'
                                               '        if operation == "outline_discard":\n'
                                               '            result.pop("candidate", None)\n'
                                               '            return result\n'
                                               '        if operation == "outline_save":\n'
                                               '            candidate = previous.get("candidate")\n'
                                               '            if not candidate or candidate["book"] != '
                                               'book["id"] or candidate["page"] != page["id"]:\n'
                                               '                raise ValueError("Generate a preview for '
                                               'this page first.")\n'
                                               '            variant = {key: candidate[key] for key in ("id", '
                                               '"method", "image")}\n'
                                               '            revision, state = '
                                               'coloring_book_drafts(project_id, user_id, {\n'
                                               '                "revision": revision, "op": "save_outline", '
                                               '"page": page["id"], "variant": variant,\n'
                                               '            }, scene_titles)\n'
                                               '            result.update(revision=revision, state=state, '
                                               'message="Outline saved.")\n'
                                               '            result.pop("candidate", None)\n'
                                               '            return result\n'
                                               '\n'
                                               '        method = action.get("method")\n'
                                               '        if method not in ("local", "redraw", "generate"):\n'
                                               '            raise ValueError("Choose a valid outline '
                                               'method.")\n'
                                               '        scene = scene_objects.get(page["source"]["id"])\n'
                                               '        if scene is None:\n'
                                               '            raise ValueError("Select an available story '
                                               'scene.")\n'
                                               '        source = None\n'
                                               '        if method in ("local", "redraw"):\n'
                                               '            source = load_image(scene)\n'
                                               '            if source is None:\n'
                                               '                raise ValueError("This scene has no readable '
                                               'illustration.")\n'
                                               '        if method == "local":\n'
                                               '            sensitivity = action.get("sensitivity")\n'
                                               '            if sensitivity not in (25, 45, 70):\n'
                                               '                raise ValueError("Choose a valid detail '
                                               'level.")\n'
                                               '            result_bytes = local_outline(source, '
                                               'sensitivity)\n'
                                               '        else:\n'
                                               '            if provider is None:\n'
                                               '                raise ValueError("The image provider is '
                                               'unavailable.")\n'
                                               '            result_bytes = ai_outline(provider, scene, '
                                               'page.get("difficulty") or book["difficulty"], method, '
                                               'source)\n'
                                               '        result["candidate"] = {\n'
                                               '            "id": uuid4().hex, "book": book["id"], "page": '
                                               'page["id"], "method": method,\n'
                                               '            "image": "data:image/png;base64," + '
                                               'base64.b64encode(result_bytes).decode("ascii"),\n'
                                               '        }\n'
                                               '        result["message"] = "Preview ready. Save it to use '
                                               'on this page."\n'
                                               '    except ValueError as error:\n'
                                               '        result["message"] = str(error)\n'
                                               '    except Exception:\n'
                                               '        logging.getLogger(__name__).exception("Could not '
                                               'create or save coloring outline.")\n'
                                               '        result["message"] = "Could not create or save the '
                                               'outline. Check the image or AI connection and retry."\n'
                                               '    return result\n'
                                               '\n'
                                               '\n'
                                               'def _load_coloring_state(project_id, user_id):'),
                                              ('# Open BIOS, return to Pages, then switch to Book Preview '
                                               'and back.',
                                               '# Preview and save a local outline. Reload, duplicate the '
                                               'page and check the outline.\n'
                                               '# With an API test account, preview AI Redraw and AI '
                                               'Generate, then discard and save candidates.\n'
                                               '# Open BIOS, return to Pages, then switch to Book Preview '
                                               'and back.')],
 'src/fable_realm/ui/final_story_page.py': [('            title, scenes, lambda item: _scene_image(studio, '
                                             'story, item), project.id, user_id, scope,\n'
                                             '        )',
                                             '            title, scenes, lambda item: _scene_image(studio, '
                                             'story, item), project.id, user_id, scope,\n'
                                             '            provider=studio.creation.image_provider,\n'
                                             '        )')]}

new_files = {'src/fable_realm/application/coloring_outline.py': '"""Create outline candidates for Coloring Book '
                                                    'pages."""\n'
                                                    'import base64\n'
                                                    'from io import BytesIO\n'
                                                    '\n'
                                                    'import numpy as np\n'
                                                    'from PIL import Image, ImageFilter, ImageOps\n'
                                                    '\n'
                                                    'from ..ai.image_provider import ImageRequest\n'
                                                    '\n'
                                                    '\n'
                                                    'def image_bytes(image):\n'
                                                    '    if isinstance(image, (bytes, bytearray)):\n'
                                                    '        return bytes(image)\n'
                                                    '    if isinstance(image, Image.Image):\n'
                                                    '        stream = BytesIO()\n'
                                                    '        image.save(stream, format="PNG")\n'
                                                    '        return stream.getvalue()\n'
                                                    '    raise ValueError("This page has no source '
                                                    'illustration.")\n'
                                                    '\n'
                                                    '\n'
                                                    'def local_outline(source, sensitivity=45):\n'
                                                    '    with Image.open(BytesIO(image_bytes(source))) as '
                                                    'original:\n'
                                                    '        original = '
                                                    'ImageOps.exif_transpose(original).convert("L")\n'
                                                    '        original.thumbnail((1800, 1800))\n'
                                                    '        original = '
                                                    'ImageOps.autocontrast(original.filter(ImageFilter.GaussianBlur(1.0)))\n'
                                                    '        pixels = np.asarray(original, dtype=np.int16)\n'
                                                    '        gx = np.abs(np.diff(pixels, axis=1, '
                                                    'prepend=pixels[:, :1]))\n'
                                                    '        gy = np.abs(np.diff(pixels, axis=0, '
                                                    'prepend=pixels[:1, :]))\n'
                                                    '        threshold = max(8, min(80, 68 - '
                                                    'int(sensitivity) // 2))\n'
                                                    '        edges = np.where(gx + gy >= threshold, 0, '
                                                    '255).astype(np.uint8)\n'
                                                    '        outline = Image.fromarray(edges, '
                                                    '"L").filter(ImageFilter.MinFilter(3))\n'
                                                    '        stream = BytesIO()\n'
                                                    '        outline.save(stream, format="PNG", '
                                                    'optimize=True)\n'
                                                    '        return stream.getvalue()\n'
                                                    '\n'
                                                    '\n'
                                                    'def normalized_png(data):\n'
                                                    '    with Image.open(BytesIO(data)) as original:\n'
                                                    '        image = '
                                                    'ImageOps.exif_transpose(original).convert("RGB")\n'
                                                    '        image.thumbnail((1800, 1800))\n'
                                                    '        stream = BytesIO()\n'
                                                    '        image.save(stream, format="PNG", '
                                                    'optimize=True)\n'
                                                    '        result = stream.getvalue()\n'
                                                    '        if len(result) > 8 * 1024 * 1024:\n'
                                                    '            raise ValueError("Generated image is larger '
                                                    'than 8 MB.")\n'
                                                    '        return result\n'
                                                    '\n'
                                                    '\n'
                                                    'def ai_outline(provider, scene, difficulty, method, '
                                                    'source=None):\n'
                                                    '    if scene is None:\n'
                                                    '        raise ValueError("Choose a page linked to a '
                                                    'story scene.")\n'
                                                    '    text = (scene.content or "")[:4500]\n'
                                                    '    dialogue = " ".join(line.text for line in '
                                                    '(scene.dialogue or []) if line.text)[:1500]\n'
                                                    '    prompt = (\n'
                                                    '        "Create a printable coloring book page in black '
                                                    'ink on a pure white background. "\n'
                                                    '        "Use clean continuous outlines and open white '
                                                    'areas suitable for coloring. "\n'
                                                    '        "No text, lettering, grayscale shading, '
                                                    'crosshatching or solid black backgrounds. "\n'
                                                    '        f"Complexity level: {difficulty}. Scene: '
                                                    '{scene.title or \'Untitled scene\'}. "\n'
                                                    '        f"Story context: {text} {dialogue}"\n'
                                                    '    )\n'
                                                    '    model = "gpt-image-2.5-flare"\n'
                                                    '    if method == "redraw":\n'
                                                    '        if source is None:\n'
                                                    '            raise ValueError("AI Redraw needs a source '
                                                    'illustration.")\n'
                                                    '        with Image.open(BytesIO(image_bytes(source))) '
                                                    'as image:\n'
                                                    '            image = '
                                                    'ImageOps.exif_transpose(image).convert("RGB")\n'
                                                    '            image.thumbnail((1800, 1800))\n'
                                                    '            buffer = BytesIO()\n'
                                                    '            image.save(buffer, format="PNG")\n'
                                                    '        buffer.seek(0)\n'
                                                    '        buffer.name = "scene.png"\n'
                                                    '        response = provider.client.images.edit(\n'
                                                    '            model=model, image=[buffer],\n'
                                                    '            prompt=prompt + " Preserve the reference '
                                                    'image composition and characters.",\n'
                                                    '            quality="medium", size="1024x1536", '
                                                    'output_format="png",\n'
                                                    '        )\n'
                                                    '        return '
                                                    'normalized_png(base64.b64decode(response.data[0].b64_json, '
                                                    'validate=True))\n'
                                                    '    response = provider.generate(ImageRequest(\n'
                                                    '        model=model, prompt=prompt, size="1024x1536", '
                                                    'quality="medium", output_format="png"\n'
                                                    '    ))\n'
                                                    '    return normalized_png(response.image_data)\n'
                                                    '\n'
                                                    '\n'
                                                    '# MANUAL TESTS\n'
                                                    '# Convert a scene locally and inspect the resulting '
                                                    'black lines on white paper.\n'
                                                    '# With an API test account, redraw a reference and '
                                                    'generate a page from its story text.\n'}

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
    backup=root / datetime.now().strftime("reading_room_10cd_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Coloring Book 10C + 10D. Kopia:",backup)

if __name__=="__main__":
    main()

