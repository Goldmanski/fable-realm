"""Fable Realm - Coloring Book 10G and 10H."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/application/coloring_book_state.py': [('from .coloring_art_settings import '
                                                         'normalized_art_settings\n',
                                                         'from .coloring_art_settings import '
                                                         'normalized_art_settings\n'
                                                         'from .coloring_page_design import '
                                                         'validate_layout\n'),
                                                        ('            if len(scene_titles) > 600:\n'
                                                         '                raise ValueError("Choose '
                                                         'Collection to select up to 600 scenes.")',
                                                         '            scene_count = sum(not '
                                                         'key.startswith(("character:", "location:", '
                                                         '"artifact:")) for key in scene_titles)\n'
                                                         '            if scene_count > 600:\n'
                                                         '                raise ValueError("Choose '
                                                         'Collection to select up to 600 scenes.")'),
                                                        ('            for scene_id, scene_title in '
                                                         'scene_titles.items():\n'
                                                         '                pages.append(_page(scene_id, '
                                                         'scene_title))',
                                                         '            for scene_id, scene_title in '
                                                         'scene_titles.items():\n'
                                                         '                if not '
                                                         'scene_id.startswith(("character:", "location:", '
                                                         '"artifact:")):\n'
                                                         '                    pages.append(_page(scene_id, '
                                                         'scene_title))'),
                                                        ('        if any(key not in scene_titles for key in '
                                                         'scenes):\n'
                                                         '            raise ValueError("Some selected scenes '
                                                         'are no longer available.")',
                                                         '        if any(key not in scene_titles or '
                                                         'key.startswith(("character:", "location:", '
                                                         '"artifact:")) for key in scenes):\n'
                                                         '            raise ValueError("Some selected scenes '
                                                         'are no longer available.")'),
                                                        ('    elif operation == "blank":\n'
                                                         '        additions.append(_page())',
                                                         '    elif operation == "add_archive":\n'
                                                         '        items = action.get("items")\n'
                                                         '        if not isinstance(items, list) or not '
                                                         'items or any(not isinstance(key, str) for key in '
                                                         'items):\n'
                                                         '            raise ValueError("Select at least one '
                                                         'archive element.")\n'
                                                         '        unique = list(dict.fromkeys(items))\n'
                                                         '        for key in unique:\n'
                                                         '            kind, separator, identifier = '
                                                         'key.partition(":")\n'
                                                         '            if not separator or kind not in '
                                                         '("character", "location", "artifact") or key not '
                                                         'in scene_titles:\n'
                                                         '                raise ValueError("An archive '
                                                         'element is unavailable.")\n'
                                                         '            page = _page()\n'
                                                         '            page["source"] = {"kind": kind, "id": '
                                                         'identifier}\n'
                                                         '            page["title"] = scene_titles[key]\n'
                                                         '            additions.append(page)\n'
                                                         '    elif operation == "blank":\n'
                                                         '        additions.append(_page())'),
                                                        ('    elif operation == "book_art_settings":',
                                                         '    elif operation == "book_design":\n'
                                                         '        book["design"] = '
                                                         'validate_layout(action.get("design"))\n'
                                                         '        text = action.get("text")\n'
                                                         '        if not isinstance(text, str) or len(text) '
                                                         '> 2000:\n'
                                                         '            raise ValueError("Page text can '
                                                         'contain at most 2,000 characters.")\n'
                                                         '        page = next((entry for entry in pages if '
                                                         'entry["id"] == action.get("page")), None)\n'
                                                         '        if page is None:\n'
                                                         '            raise ValueError("This page is '
                                                         'unavailable.")\n'
                                                         '        page["page_text"] = text\n'
                                                         '        return updated\n'
                                                         '    elif operation == "book_art_settings":'),
                                                        ('        elif operation == "page_art_settings":',
                                                         '        elif operation == "page_design":\n'
                                                         '            page["design"] = '
                                                         'validate_layout(action.get("design"))\n'
                                                         '            text = action.get("text")\n'
                                                         '            if not isinstance(text, str) or '
                                                         'len(text) > 2000:\n'
                                                         '                raise ValueError("Page text can '
                                                         'contain at most 2,000 characters.")\n'
                                                         '            page["page_text"] = text\n'
                                                         '        elif operation == "page_art_settings":')],
 'src/fable_realm/ui/coloring_book_frontend/index.html': [('</style>',
                                                           '#stage { display: flex; justify-content: center; '
                                                           'align-items: flex-start; gap: 12px; }\n'
                                                           '#paper-container { display: contents; }\n'
                                                           '#caption { position: fixed; top: 4px; left: 8px; '
                                                           'z-index: 4; pointer-events: none; }\n'
                                                           '#paper, #companion-paper {\n'
                                                           '    flex: none;\n'
                                                           '    width: min(100%, 430px, calc((100dvh - '
                                                           '160px) * var(--page-ratio, .707)));\n'
                                                           '    aspect-ratio: var(--page-ratio, .707);\n'
                                                           '    padding: var(--page-padding, 5%);\n'
                                                           '}\n'
                                                           '#paper.zoom, #companion-paper.zoom { width: '
                                                           'min(100%, 670px); }\n'
                                                           '#paper.has-companion, #companion-paper {\n'
                                                           '    width: min(47%, 350px, calc((100dvh - 160px) '
                                                           '* var(--page-ratio, .707)));\n'
                                                           '}\n'
                                                           '#paper.has-companion.zoom, #companion-paper.zoom '
                                                           '{ width: min(70%, 560px); }\n'
                                                           '#companion-paper {\n'
                                                           '    position: relative; background: #fffdfa; '
                                                           'color: #26272b;\n'
                                                           '    box-shadow: 0 15px 40px #0008; overflow: '
                                                           'hidden;\n'
                                                           '}\n'
                                                           '#companion-paper[hidden], '
                                                           '#story-excerpt[hidden], #page-title[hidden], '
                                                           '#visual .rr-mini-reference[hidden], #visual '
                                                           '.rr-second-panel[hidden] { display: none; }\n'
                                                           '#story-excerpt, #companion-text {\n'
                                                           '    white-space: pre-wrap; overflow: auto; '
                                                           'overflow-wrap: anywhere;\n'
                                                           '    font-family: var(--page-type, Georgia, '
                                                           'serif);\n'
                                                           '    font-size: clamp(10px, var(--page-font, '
                                                           '12px), 20px);\n'
                                                           '    line-height: 1.45;\n'
                                                           '}\n'
                                                           '#story-excerpt { max-height: 24%; margin: 8px 0 '
                                                           '0; }\n'
                                                           '#paper[data-layout="story"] #visual { height: '
                                                           '67%; }\n'
                                                           '#paper[data-layout="framed"] #visual, '
                                                           '#paper[data-border="true"] #visual {\n'
                                                           '    border: 2px solid #625947; padding: 8px;\n'
                                                           '}\n'
                                                           '#visual .rr-mini-reference {\n'
                                                           '    position: absolute; top: 3%; right: 3%; '
                                                           'width: 25%; height: 25%;\n'
                                                           '    border: 2px solid #555; background: white; '
                                                           'z-index: 4; object-fit: contain;\n'
                                                           '}\n'
                                                           '#visual.two-images { display: flex; '
                                                           'flex-direction: column; gap: 8px; }\n'
                                                           '#visual.two-images > :is(img, .rr-comparison, '
                                                           '.rr-empty-image) { width: 100%; height: 49%; '
                                                           'min-height: 0; flex: 1 1 0; object-fit: contain; '
                                                           '}\n'
                                                           '#visual.two-images > .rr-comparison img { '
                                                           'height: 100%; }\n'
                                                           '#visual .rr-empty-image { display: grid; '
                                                           'place-items: center; border: 1px dashed #aaa; '
                                                           'text-align: center; }\n'
                                                           '#companion-text { height: 90%; }\n'
                                                           '#companion-visual { height: 90%; display: grid; '
                                                           'place-items: center; }\n'
                                                           '#companion-visual img { width: 100%; height: '
                                                           '100%; object-fit: contain; }\n'
                                                           '.rr-page-number { position: absolute; bottom: '
                                                           '6px; left: 0; right: 0; text-align: center; '
                                                           'font: 11px Georgia, serif; }\n'
                                                           '#caption { position: static; display: block; '
                                                           'text-align: center; padding-top: 5px; font-size: '
                                                           '11px; color: #aab8cf; }\n'
                                                           '#page-title { font-family: var(--page-type, '
                                                           'Georgia, serif); }\n'
                                                           '</style>'),
                                                          ('<main id="stage"><article id="paper"><h1 '
                                                           'id="page-title"></h1><div '
                                                           'id="visual"></div><small '
                                                           'id="caption"></small></article></main>',
                                                           '<main id="stage">\n'
                                                           '    <article id="companion-paper" '
                                                           'aria-label="Companion page" hidden>\n'
                                                           '        <div id="companion-text" '
                                                           'hidden></div><div id="companion-visual" '
                                                           'hidden></div><span class="rr-page-number" '
                                                           'id="companion-number"></span>\n'
                                                           '    </article>\n'
                                                           '    <div id="paper-container">\n'
                                                           '        <article id="paper"><h1 '
                                                           'id="page-title"></h1><div id="visual"></div>\n'
                                                           '            <div id="story-excerpt" '
                                                           'hidden></div><span class="rr-page-number" '
                                                           'id="page-number"></span>\n'
                                                           '        </article>\n'
                                                           '        <small id="caption" '
                                                           'aria-live="polite"></small>\n'
                                                           '    </div>\n'
                                                           '</main>')],
 'src/fable_realm/ui/coloring_book_frontend/workspace.js': [('let settingsDraft = null;',
                                                             'let settingsDraft = null;\n'
                                                             "let designPageKey = '';\n"
                                                             "let designScope = 'page';\n"
                                                             'let designDraft = null;\n'
                                                             'let pageTextDraft = null;\n'
                                                             'let openArchives = false;'),
                                                            ('        const scene = data.scenes.find(item => '
                                                             'item.id === page.source.id);\n'
                                                             "        const item = node('li');",
                                                             '        const scene = page.source.kind === '
                                                             "'scene' ? data.scenes.find(item => item.id === "
                                                             'page.source.id) : null;\n'
                                                             '        const archive = '
                                                             'data.archives.find(item => item.kind === '
                                                             'page.source.kind && item.id === '
                                                             'page.source.id);\n'
                                                             "        const item = node('li');"),
                                                            ("        else if (!scene) status = 'Scene "
                                                             "unavailable';\n"
                                                             '        else if (!scene.illustrated) status = '
                                                             "'Scene has no illustration';",
                                                             "        else if (page.source.kind === 'scene' "
                                                             "&& !scene) status = 'Scene unavailable';\n"
                                                             "        else if (page.source.kind === 'scene' "
                                                             '&& !scene.illustrated && !page.active_outline) '
                                                             "status = 'Scene has no illustration';\n"
                                                             "        else if (page.source.kind !== 'scene' "
                                                             "&& !archive) status = 'Archive element "
                                                             "unavailable';"),
                                                            ("        pick.append(node('small', (scene ? "
                                                             "scene.chapter + ' · ' : '') + status));",
                                                             "        pick.append(node('small', (scene ? "
                                                             "scene.chapter + ' · ' : archive ? "
                                                             "archive.kind.toUpperCase() + ' · ' : '') + "
                                                             'status));'),
                                                            ("    panel.append(picker, actionButton('Add "
                                                             "blank page', 'blank', control => "
                                                             "request('blank', {}, control)));",
                                                             '    panel.append(picker, archivePicker(), '
                                                             "actionButton('Add blank page', 'blank', "
                                                             "control => request('blank', {}, control)));"),
                                                            ('    const scene = data.scenes.find(item => '
                                                             'item.id === page.source.id);\n'
                                                             "    const pageKey = book.id + ':' + page.id;",
                                                             "    const scene = page.source.kind === 'scene' "
                                                             '? data.scenes.find(item => item.id === '
                                                             'page.source.id) : null;\n'
                                                             '    const archive = data.archives.find(item => '
                                                             'item.kind === page.source.kind && item.id === '
                                                             'page.source.id);\n'
                                                             "    const pageKey = book.id + ':' + page.id;"),
                                                            ('        preview.disabled = data.unavailable || '
                                                             '!scene || (needsImage && !scene.illustrated);',
                                                             '        preview.disabled = data.unavailable || '
                                                             '!(scene || archive) || (needsImage && '
                                                             '!scene?.illustrated);'),
                                                            ('    panel.append(scopeLabel, methodLabel, '
                                                             'styleLabel, controls, aiOptions, detail, save, '
                                                             'reset, preview);',
                                                             '    panel.append(scopeLabel, methodLabel, '
                                                             'styleLabel, controls, aiOptions, detail, save, '
                                                             'reset, preview);\n'
                                                             "    if (archive) panel.append(node('p', 'AI "
                                                             'Generate uses this archive element’s name and '
                                                             "description.'));"),
                                                            ('    const scene = page && '
                                                             'data.scenes.find(item => item.id === '
                                                             'page.source.id);',
                                                             '    const scene = page?.source.kind === '
                                                             "'scene' ? data.scenes.find(item => item.id === "
                                                             'page.source.id) : null;'),
                                                            ('function renderPanel() {',
                                                             'function archivePicker() {\n'
                                                             "    const picker = node('details');\n"
                                                             "    picker.dataset.archivePicker = '';\n"
                                                             '    picker.open = openArchives;\n'
                                                             "    picker.addEventListener('toggle', () => { "
                                                             'openArchives = picker.open; });\n'
                                                             "    picker.append(node('summary', 'Add from "
                                                             "The Archives'));\n"
                                                             '    const checks = [];\n'
                                                             '    for (const [kind, heading] of '
                                                             "[['character', 'Characters'], ['location', "
                                                             "'Locations'], ['artifact', 'Artifacts']]) {\n"
                                                             '        const entries = '
                                                             'data.archives.filter(item => item.kind === '
                                                             'kind);\n'
                                                             '        if (!entries.length) continue;\n'
                                                             "        picker.append(node('h4', heading));\n"
                                                             '        for (const item of entries) {\n'
                                                             "            const label = node('label', '', "
                                                             "'rr-coloring-choice');\n"
                                                             "            const check = node('input');\n"
                                                             "            check.type = 'checkbox';\n"
                                                             '            check.value = item.key;\n'
                                                             '            checks.push(check);\n'
                                                             "            label.append(check, node('span', "
                                                             'item.name));\n'
                                                             '            picker.append(label);\n'
                                                             '        }\n'
                                                             '    }\n'
                                                             '    if (!checks.length) '
                                                             "picker.append(node('p', 'This story has no "
                                                             "archive elements yet.'));\n"
                                                             "    const add = actionButton('Add selected "
                                                             "elements', 'add-archives', control => {\n"
                                                             "        request('add_archive', {items: "
                                                             'checks.filter(item => item.checked).map(item '
                                                             '=> item.value)}, control);\n'
                                                             '    }, true);\n'
                                                             "    picker.addEventListener('change', () => { "
                                                             'add.disabled = !checks.some(item => '
                                                             'item.checked) || data.unavailable; });\n'
                                                             '    picker.append(add);\n'
                                                             '    return picker;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function pageDesigner(book, page) {\n'
                                                             "    const panel = section('Page designer');\n"
                                                             "    const pageKey = book.id + ':' + page.id;\n"
                                                             '    if (designPageKey !== pageKey) {\n'
                                                             '        designPageKey = pageKey;\n'
                                                             "        designScope = 'page';\n"
                                                             '        designDraft = null;\n'
                                                             '    }\n'
                                                             '    const project = {...data.layoutDefaults, '
                                                             '...(book.design || {})};\n'
                                                             '    const effective = {...project, '
                                                             '...(page.design || {})};\n'
                                                             '    const [scopeLabel, scope] = '
                                                             "dropdown('Design scope', [['page', 'This "
                                                             "page'], ['project', 'Whole coloring book']], "
                                                             'designScope);\n'
                                                             "    scope.addEventListener('change', () => {\n"
                                                             '        designScope = scope.value;\n'
                                                             '        designDraft = null;\n'
                                                             '        renderPanel();\n'
                                                             '        renderPreview();\n'
                                                             '    });\n'
                                                             '    const settings = {...(designDraft || '
                                                             "(designScope === 'project' ? project : "
                                                             'effective))};\n'
                                                             '    const selections = [\n'
                                                             "        ['format', 'Format', [['a4', 'A4 · 210 "
                                                             "× 297 mm'], ['a5', 'A5 · 148 × 210 mm'], "
                                                             "['letter', 'Letter · 8.5 × 11 in'], ['square', "
                                                             "'Square · 210 × 210 mm']]],\n"
                                                             "        ['orientation', 'Orientation', "
                                                             "[['portrait', 'Portrait'], ['landscape', "
                                                             "'Landscape']]],\n"
                                                             "        ['layout', 'Layout', [\n"
                                                             "            ['full', 'Full Page'], ['framed', "
                                                             "'Framed'], ['story', 'Story & Color'],\n"
                                                             "            ['read', 'Read & Color'], "
                                                             "['reference', 'Reference & Color'],\n"
                                                             "            ['mini_reference', 'Mini "
                                                             "Reference'], ['two', 'Two per Page'],\n"
                                                             '        ]],\n'
                                                             "        ['typeface', 'Typeface', [['georgia', "
                                                             "'Georgia'], ['cambria', 'Cambria'], ['arial', "
                                                             "'Arial']]],\n"
                                                             '    ];\n'
                                                             '    panel.append(scopeLabel);\n'
                                                             '    for (const [key, caption, choices] of '
                                                             'selections) {\n'
                                                             '        const [label, select] = '
                                                             'dropdown(caption, choices, '
                                                             'String(settings[key]));\n'
                                                             '        select.disabled = data.unavailable;\n'
                                                             "        select.addEventListener('change', () "
                                                             '=> {\n'
                                                             '            settings[key] = select.value;\n'
                                                             '            designDraft = {...settings};\n'
                                                             '            renderPreview();\n'
                                                             '        });\n'
                                                             '        panel.append(label);\n'
                                                             '    }\n'
                                                             '    for (const [key, labelText, min, max, '
                                                             'suffix] of [\n'
                                                             "        ['margin', 'Margins', 5, 35, 'mm'], "
                                                             "['text_size', 'Text size', 8, 24, 'pt'],\n"
                                                             '    ]) {\n'
                                                             "        const label = node('label', labelText "
                                                             "+ ' (' + suffix + ')');\n"
                                                             "        const input = node('input');\n"
                                                             "        input.type = 'number';\n"
                                                             '        input.min = String(min);\n'
                                                             '        input.max = String(max);\n'
                                                             "        input.step = '1';\n"
                                                             '        input.value = String(settings[key]);\n'
                                                             "        input.setAttribute('aria-label', "
                                                             "labelText + ' (' + suffix + ')');\n"
                                                             "        input.addEventListener('input', () => "
                                                             '{\n'
                                                             '            if (!input.validity.valid || '
                                                             "input.value === '') return;\n"
                                                             '            settings[key] = '
                                                             'Number(input.value);\n'
                                                             '            designDraft = {...settings};\n'
                                                             '            renderPreview();\n'
                                                             '        });\n'
                                                             '        label.append(input);\n'
                                                             '        panel.append(label);\n'
                                                             '    }\n'
                                                             "    for (const [key, caption] of [['border', "
                                                             "'Decorative border'], ['title', 'Show title'], "
                                                             "['page_number', 'Show page number']]) {\n"
                                                             "        const label = node('label', '', "
                                                             "'rr-coloring-choice');\n"
                                                             "        const input = node('input');\n"
                                                             "        input.type = 'checkbox';\n"
                                                             '        input.checked = settings[key];\n'
                                                             "        input.addEventListener('change', () => "
                                                             '{\n'
                                                             '            settings[key] = input.checked;\n'
                                                             '            designDraft = {...settings};\n'
                                                             '            renderPreview();\n'
                                                             '        });\n'
                                                             "        label.append(input, node('span', "
                                                             'caption));\n'
                                                             '        panel.append(label);\n'
                                                             '    }\n'
                                                             "    const textLabel = node('label', 'Text for "
                                                             "this page');\n"
                                                             "    const text = node('textarea');\n"
                                                             '    text.maxLength = 2000;\n'
                                                             '    text.rows = 3;\n'
                                                             '    text.value = page.page_text ?? '
                                                             "data.sourceText ?? '';\n"
                                                             "    text.placeholder = 'Optional story "
                                                             "excerpt';\n"
                                                             "    text.addEventListener('input', () => {\n"
                                                             '        pageTextDraft = text.value;\n'
                                                             '        renderPreview();\n'
                                                             '    });\n'
                                                             '    textLabel.append(text);\n'
                                                             '    panel.append(textLabel);\n'
                                                             "    const actions = node('div', '', "
                                                             "'rr-coloring-actions');\n"
                                                             "    actions.append(actionButton('Save design', "
                                                             "'design-save', control => {\n"
                                                             '        const textInput = text.value;\n'
                                                             "        request(designScope === 'project' ? "
                                                             "'book_design' : 'page_design',\n"
                                                             '            {page: page.id, design: settings, '
                                                             'text: textInput}, control);\n'
                                                             '    }));\n'
                                                             "    if (designScope === 'page') {\n"
                                                             "        actions.append(actionButton('Use book "
                                                             "design', 'design-reset', control => {\n"
                                                             "            request('page_design', {page: "
                                                             'page.id, design: {}, text: text.value}, '
                                                             'control);\n'
                                                             '        }));\n'
                                                             '    }\n'
                                                             '    panel.append(actions);\n'
                                                             "    panel.append(node('p', 'Preview shows the "
                                                             'current page. Two-page layouts use two '
                                                             "sheets.'));\n"
                                                             '    return panel;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function renderPanel() {'),
                                                            ('        if (page) '
                                                             'mounted.append(artPanel(book, page), '
                                                             'variantPanel(book, page));',
                                                             '        if (page) '
                                                             'mounted.append(pageDesigner(book, page), '
                                                             'artPanel(book, page), variantPanel(book, '
                                                             'page));'),
                                                            ('    '
                                                             "own.getElementById('page-title').textContent = "
                                                             "page?.title || book?.title || 'Coloring "
                                                             "Book';\n"
                                                             '    visual.replaceChildren();',
                                                             '    '
                                                             "own.getElementById('page-title').textContent = "
                                                             "page?.title || book?.title || 'Coloring "
                                                             "Book';\n"
                                                             '    const newDesignKey = book && page ? '
                                                             "book.id + ':' + page.id : '';\n"
                                                             '    if (designPageKey !== newDesignKey) {\n'
                                                             '        designPageKey = newDesignKey;\n'
                                                             "        designScope = 'page';\n"
                                                             '        designDraft = null;\n'
                                                             '        pageTextDraft = null;\n'
                                                             '    }\n'
                                                             '    const design = applyPageDesign(book, '
                                                             'page);\n'
                                                             '    visual.replaceChildren();'),
                                                            ('    const index = book && page ? '
                                                             'book.pages.indexOf(page) : -1;',
                                                             '    applyPageArtwork(design);\n'
                                                             '    const index = book && page ? '
                                                             'book.pages.indexOf(page) : -1;'),
                                                            ('const previewModes = '
                                                             "document.getElementById('compare-controls');",
                                                             'let currentMarginRatio = 12 / 210;\n'
                                                             'function resizePageMargins() {\n'
                                                             "    for (const id of ['paper', "
                                                             "'companion-paper']) {\n"
                                                             '        const element = '
                                                             'own.getElementById(id);\n'
                                                             '        const size = '
                                                             'element.getBoundingClientRect().width;\n'
                                                             '        if (size) element.style.padding = '
                                                             "(size * currentMarginRatio) + 'px';\n"
                                                             '    }\n'
                                                             '}\n'
                                                             'const pageResizeObserver = new '
                                                             'ResizeObserver(resizePageMargins);\n'
                                                             "pageResizeObserver.observe(own.getElementById('paper'));\n"
                                                             "window.addEventListener('pagehide', () => "
                                                             'pageResizeObserver.disconnect(), {once: '
                                                             'true});\n'
                                                             '\n'
                                                             'function applyPageDesign(book, page) {\n'
                                                             '    const paper = '
                                                             "own.getElementById('paper');\n"
                                                             '    const companion = '
                                                             "own.getElementById('companion-paper');\n"
                                                             '    const bookDesign = '
                                                             '{...data.layoutDefaults, ...(book?.design || '
                                                             '{})};\n'
                                                             '    let design = {...bookDesign, '
                                                             '...(page?.design || {})};\n'
                                                             '    if (designDraft && designPageKey === '
                                                             "book?.id + ':' + page?.id) {\n"
                                                             "        design = designScope === 'project'\n"
                                                             '            ? {...designDraft, '
                                                             '...(page?.design || {})}\n'
                                                             '            : {...bookDesign, '
                                                             '...designDraft};\n'
                                                             '    }\n'
                                                             '    const formats = {a4: [210, 297], a5: [148, '
                                                             '210], letter: [215.9, 279.4], square: [210, '
                                                             '210]};\n'
                                                             '    let [width, height] = '
                                                             'formats[design.format] || formats.a4;\n'
                                                             "    if (design.orientation === 'landscape') "
                                                             '[width, height] = [height, width];\n'
                                                             '    const pageRatio = width / height;\n'
                                                             '    '
                                                             "own.documentElement.style.setProperty('--page-ratio', "
                                                             'String(pageRatio));\n'
                                                             '    currentMarginRatio = design.margin / '
                                                             'width;\n'
                                                             '    resizePageMargins();\n'
                                                             "    const families = {georgia: 'Georgia, "
                                                             "serif', cambria: 'Cambria, Georgia, serif', "
                                                             "arial: 'Arial, sans-serif'};\n"
                                                             '    '
                                                             "own.documentElement.style.setProperty('--page-type', "
                                                             'families[design.typeface] || '
                                                             'families.georgia);\n'
                                                             '    '
                                                             "own.documentElement.style.setProperty('--page-font', "
                                                             "design.text_size + 'px');\n"
                                                             '    paper.dataset.layout = design.layout;\n'
                                                             '    paper.dataset.border = '
                                                             'String(design.border);\n'
                                                             "    own.getElementById('page-title').hidden = "
                                                             '!design.title;\n'
                                                             '    const excerpt = '
                                                             "own.getElementById('story-excerpt');\n"
                                                             '    const storyText = pageTextDraft ?? '
                                                             "page?.page_text ?? data.sourceText ?? '';\n"
                                                             '    excerpt.textContent = storyText;\n'
                                                             '    excerpt.hidden = design.layout !== '
                                                             "'story';\n"
                                                             "    companion.hidden = !['read', "
                                                             "'reference'].includes(design.layout);\n"
                                                             "    paper.classList.toggle('has-companion', "
                                                             '!companion.hidden);\n'
                                                             "    companion.classList.toggle('zoom', "
                                                             "paper.classList.contains('zoom'));\n"
                                                             '    const companionText = '
                                                             "own.getElementById('companion-text');\n"
                                                             '    const companionVisual = '
                                                             "own.getElementById('companion-visual');\n"
                                                             '    companionText.hidden = design.layout !== '
                                                             "'read';\n"
                                                             '    companionText.textContent = storyText || '
                                                             "'No text for this page.';\n"
                                                             '    companionVisual.hidden = design.layout !== '
                                                             "'reference';\n"
                                                             '    companionVisual.replaceChildren();\n'
                                                             "    if (design.layout === 'reference') {\n"
                                                             '        if (data.image) {\n'
                                                             "            const image = node('img', '', '', "
                                                             'own);\n'
                                                             '            image.src = data.image;\n'
                                                             "            image.alt = 'Original "
                                                             "illustration';\n"
                                                             '            companionVisual.append(image);\n'
                                                             '        } else '
                                                             "companionVisual.append(node('p', 'No original "
                                                             "illustration available.', '', own));\n"
                                                             '    }\n'
                                                             '    const number = book && page ? '
                                                             'book.pages.indexOf(page) + 1 : 0;\n'
                                                             '    '
                                                             "own.getElementById('page-number').textContent "
                                                             '= design.page_number && number ? '
                                                             "String(number) : '';\n"
                                                             '    '
                                                             "own.getElementById('companion-number').textContent "
                                                             "= '';\n"
                                                             '    resizePageMargins();\n'
                                                             '    return design;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function applyPageArtwork(design) {\n'
                                                             '    const visual = '
                                                             "own.getElementById('visual');\n"
                                                             "    visual.classList.toggle('two-images', "
                                                             "design.layout === 'two');\n"
                                                             "    if (design.layout === 'mini_reference' && "
                                                             'data.image) {\n'
                                                             "        const image = node('img', '', "
                                                             "'rr-mini-reference', own);\n"
                                                             '        image.src = data.image;\n'
                                                             "        image.alt = 'Original illustration "
                                                             "reference';\n"
                                                             '        visual.append(image);\n'
                                                             '    }\n'
                                                             "    if (design.layout === 'two') {\n"
                                                             '        const source = data.following?.outline '
                                                             '|| data.following?.image;\n'
                                                             '        if (source) {\n'
                                                             "            const image = node('img', '', "
                                                             "'rr-second-panel', own);\n"
                                                             '            image.src = source;\n'
                                                             '            image.alt = data.following.title + '
                                                             "(data.following.outline ? ' outline' : ' "
                                                             "original');\n"
                                                             '            visual.append(image);\n'
                                                             '        } else {\n'
                                                             "            const placeholder = node('p', "
                                                             "data.following ? 'Next page has no "
                                                             "illustration.' : 'No next included page.', "
                                                             "'rr-empty-image', own);\n"
                                                             '            visual.append(placeholder);\n'
                                                             '        }\n'
                                                             '    }\n'
                                                             '}\n'
                                                             '\n'
                                                             'const previewModes = '
                                                             "document.getElementById('compare-controls');"),
                                                            ('    '
                                                             "event.currentTarget.setAttribute('aria-pressed', "
                                                             'String(!zoom));\n'
                                                             '};',
                                                             '    '
                                                             "event.currentTarget.setAttribute('aria-pressed', "
                                                             'String(!zoom));\n'
                                                             '    '
                                                             "own.getElementById('companion-paper').classList.toggle('zoom', "
                                                             'zoom);\n'
                                                             '    resizePageMargins();\n'
                                                             '};'),
                                                            ("        if (lastControl === 'art-settings' || "
                                                             "lastControl === 'art-reset') settingsDraft = "
                                                             'null;',
                                                             "        if (lastControl === 'art-settings' || "
                                                             "lastControl === 'art-reset') settingsDraft = "
                                                             'null;\n'
                                                             "        if (lastControl === 'design-save' || "
                                                             "lastControl === 'design-reset') {\n"
                                                             '            designDraft = null;\n'
                                                             '            pageTextDraft = null;\n'
                                                             '        }'),
                                                            ('        JSON.stringify(previousData.scenes) '
                                                             '!== JSON.stringify(data.scenes);',
                                                             '        JSON.stringify(previousData.scenes) '
                                                             '!== JSON.stringify(data.scenes) ||\n'
                                                             '        JSON.stringify(previousData.archives) '
                                                             '!== JSON.stringify(data.archives);')],
 'src/fable_realm/ui/coloring_book_page.py': [('from pathlib import Path\n',
                                               'from pathlib import Path\n'
                                               'from types import SimpleNamespace\n'),
                                              ('from ..application.coloring_art_settings import STYLES, '
                                               'DEFAULTS, DIFFICULTY_VALUES, normalized_art_settings\n',
                                               'from ..application.coloring_art_settings import STYLES, '
                                               'DEFAULTS, DIFFICULTY_VALUES, normalized_art_settings\n'
                                               'from ..application.coloring_page_design import DEFAULTS as '
                                               'LAYOUT_DEFAULTS\n'),
                                              ('def render_coloring_book(title, scenes, load_image, '
                                               'project_id, user_id, scope, provider=None):',
                                               'def render_coloring_book(title, scenes, load_image, '
                                               'project_id, user_id, scope, provider=None, story=None):'),
                                              ('    storage_key = f"coloring_workspace_{scope}"',
                                               '    archives = []\n'
                                               '    for kind, field in (("character", "characters"), '
                                               '("location", "locations"), ("artifact", "artifacts")):\n'
                                               '        for element in getattr(story, field, []) or []:\n'
                                               '            identifier = str(element.id)\n'
                                               '            key = kind + ":" + identifier\n'
                                               '            caption = element.name or "Untitled " + kind\n'
                                               '            description = element.description or ""\n'
                                               '            archives.append({"key": key, "kind": kind, "id": '
                                               'identifier, "name": caption})\n'
                                               '            scene_titles[key] = caption\n'
                                               '            # Reuse the image prompt pipeline with a trusted '
                                               'description from this story.\n'
                                               '            scene_objects[key] = SimpleNamespace(\n'
                                               '                id=identifier, title=kind.capitalize() + ": '
                                               '" + caption,\n'
                                               '                content=description, dialogue=[], '
                                               'illustration_id=None,\n'
                                               '            )\n'
                                               '\n'
                                               '    storage_key = f"coloring_workspace_{scope}"'),
                                              ('    current_page = None\n    if book:',
                                               '    current_page = None\n'
                                               '    following = None\n'
                                               '    source_text = ""\n'
                                               '    if book:'),
                                              ('        if page and page["source"]["kind"] == "scene":\n'
                                               '            scene = scene_objects.get(page["source"]["id"])\n'
                                               '            if scene and scene.illustration_id is not None:\n'
                                               '                image = _book_image(load_image(scene), '
                                               'max_size=(1100, 1100))\n'
                                               '\n'
                                               '    difficulty',
                                               '        if page:\n'
                                               '            source = page["source"]\n'
                                               '            key = source["id"] if source["kind"] == "scene" '
                                               'else source["kind"] + ":" + str(source["id"])\n'
                                               '            entity = scene_objects.get(key)\n'
                                               '            if entity:\n'
                                               '                source_text = (entity.content or "")[:2000]\n'
                                               '                if source["kind"] == "scene" and '
                                               'entity.illustration_id is not None:\n'
                                               '                    image = _book_image(load_image(entity), '
                                               'max_size=(1100, 1100))\n'
                                               '            index = book["pages"].index(page)\n'
                                               '            subsequent = next((entry for entry in '
                                               'book["pages"][index + 1:] if entry.get("included", True)), '
                                               'None)\n'
                                               '            if subsequent:\n'
                                               '                following = {"title": subsequent["title"], '
                                               '"outline": "", "image": ""}\n'
                                               '                variant_id = '
                                               'subsequent.get("active_outline")\n'
                                               '                variant = next((entry for entry in '
                                               'subsequent.get("outline_variants", []) if entry.get("id") == '
                                               'variant_id), None)\n'
                                               '                if variant:\n'
                                               '                    following["outline"] = '
                                               'variant.get("image", "")\n'
                                               '                elif subsequent["source"]["kind"] == '
                                               '"scene":\n'
                                               '                    following_scene = '
                                               'scene_objects.get(subsequent["source"]["id"])\n'
                                               '                    if following_scene and '
                                               'following_scene.illustration_id is not None:\n'
                                               '                        following["image"] = '
                                               '_book_image(load_image(following_scene), max_size=(1100, '
                                               '1100))\n'
                                               '\n'
                                               '    difficulty'),
                                              ('            title=title, scenes=scene_items, image=image, '
                                               'outlineImage=outline_image,',
                                               '            title=title, scenes=scene_items, '
                                               'archives=archives, image=image, outlineImage=outline_image,\n'
                                               '            sourceText=source_text, following=following, '
                                               'layoutDefaults=LAYOUT_DEFAULTS,'),
                                              ('        scene = scene_objects.get(page["source"]["id"])\n'
                                               '        if scene is None:\n'
                                               '            raise ValueError("Select an available story '
                                               'scene.")\n'
                                               '        source = None\n'
                                               '        if method in ("local", "redraw"):\n'
                                               '            source = load_image(scene)',
                                               '        source_kind = page["source"]["kind"]\n'
                                               '        source_id = page["source"]["id"]\n'
                                               '        key = source_id if source_kind == "scene" else '
                                               'source_kind + ":" + str(source_id)\n'
                                               '        scene = scene_objects.get(key)\n'
                                               '        if scene is None:\n'
                                               '            raise ValueError("The source scene or archive '
                                               'element is unavailable.")\n'
                                               '        source = None\n'
                                               '        if method in ("local", "redraw"):\n'
                                               '            if source_kind != "scene":\n'
                                               '                raise ValueError("Archive elements can be '
                                               'generated with AI Generate.")\n'
                                               '            source = load_image(scene)'),
                                              ('# Open BIOS, return to Pages, then switch to Book Preview '
                                               'and back.',
                                               '# Add a character, location and artifact from this story. '
                                               'Generate an outline for each using a test provider.\n'
                                               '# Preview each page design, set a page override and reopen '
                                               'the saved coloring book.\n'
                                               '# Open BIOS, return to Pages, then switch to Book Preview '
                                               'and back.')],
 'src/fable_realm/ui/final_story_page.py': [('            provider=studio.creation.image_provider,\n'
                                             '        )',
                                             '            provider=studio.creation.image_provider, '
                                             'story=story,\n'
                                             '        )')]}

new_files = {'src/fable_realm/application/coloring_page_design.py': '"""Validate print layout settings for coloring '
                                                        'books."""\n'
                                                        '\n'
                                                        'FORMATS = {"a4": (210, 297), "a5": (148, 210), '
                                                        '"letter": (215.9, 279.4), "square": (210, 210)}\n'
                                                        'LAYOUTS = (\n'
                                                        '    "full", "framed", "story", "read", "reference", '
                                                        '"mini_reference", "two",\n'
                                                        ')\n'
                                                        'DEFAULTS = {\n'
                                                        '    "format": "a4", "orientation": "portrait", '
                                                        '"margin": 12,\n'
                                                        '    "layout": "full", "border": False, "title": '
                                                        'True, "page_number": True,\n'
                                                        '    "text_size": 12, "typeface": "georgia",\n'
                                                        '}\n'
                                                        '\n'
                                                        '\n'
                                                        'def validate_layout(value, partial=True):\n'
                                                        '    if not isinstance(value, dict) or set(value) - '
                                                        'set(DEFAULTS):\n'
                                                        '        raise ValueError("Invalid page design '
                                                        'settings.")\n'
                                                        '    output = {} if partial else dict(DEFAULTS)\n'
                                                        '    for key, item in value.items():\n'
                                                        '        if key == "format":\n'
                                                        '            valid = item in FORMATS\n'
                                                        '        elif key == "layout":\n'
                                                        '            valid = item in LAYOUTS\n'
                                                        '        elif key == "orientation":\n'
                                                        '            valid = item in ("portrait", '
                                                        '"landscape")\n'
                                                        '        elif key == "typeface":\n'
                                                        '            valid = item in ("georgia", "cambria", '
                                                        '"arial")\n'
                                                        '        elif key in ("margin", "text_size"):\n'
                                                        '            low, high = (5, 35) if key == "margin" '
                                                        'else (8, 24)\n'
                                                        '            valid = isinstance(item, int) and not '
                                                        'isinstance(item, bool) and low <= item <= high\n'
                                                        '        else:\n'
                                                        '            valid = isinstance(item, bool)\n'
                                                        '        if not valid:\n'
                                                        '            raise ValueError("Invalid page design '
                                                        'setting: " + key)\n'
                                                        '        output[key] = item\n'
                                                        '    return output\n'
                                                        '\n'
                                                        '\n'
                                                        '# MANUAL TESTS\n'
                                                        '# Save project and page design values, then clear '
                                                        'the page override.\n'
                                                        '# Check every layout in portrait and landscape with '
                                                        'missing illustrations.\n'}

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
    backup=root / datetime.now().strftime("reading_room_10gh_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Coloring Book 10G + 10H. Kopia:",backup)

if __name__=="__main__":
    main()

