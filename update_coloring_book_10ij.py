"""Fable Realm - Coloring Book 10I and 10J."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/application/coloring_book_state.py': [('from .coloring_page_design import '
                                                         'validate_layout\n',
                                                         'from .coloring_page_design import validate_layout\n'
                                                         'from .coloring_publication import EXTRA_TEMPLATES, '
                                                         'validate_cover\n'
                                                         'from .coloring_generation_queue import '
                                                         'queue_action\n'),
                                                        ('def apply_coloring_action(state, action, '
                                                         'scene_titles):\n'
                                                         '    """Apply one validated edit to a copy, keeping '
                                                         'the previous draft intact on error."""',
                                                         'def _apply_coloring_action(state, action, '
                                                         'scene_titles):\n'
                                                         '    """Apply one validated edit to a copy, keeping '
                                                         'the previous draft intact on error."""'),
                                                        ('    operation = action.get("op")\n'
                                                         '    if operation == "create":',
                                                         '    operation = action.get("op")\n'
                                                         '    if isinstance(operation, str) and '
                                                         'operation.startswith("queue_"):\n'
                                                         '        return queue_action(state, action, '
                                                         'scene_titles)\n'
                                                         '    if operation == "create":'),
                                                        ('    elif operation == "blank":\n'
                                                         '        additions.append(_page())',
                                                         '    elif operation == "add_extra":\n'
                                                         '        template = action.get("template")\n'
                                                         '        if template not in EXTRA_TEMPLATES:\n'
                                                         '            raise ValueError("Choose a valid '
                                                         'extra-page template.")\n'
                                                         '        title, text = EXTRA_TEMPLATES[template]\n'
                                                         '        extra = _page()\n'
                                                         '        extra.update(title=title, source={"kind": '
                                                         '"extra", "id": template}, page_text=text)\n'
                                                         '        additions.append(extra)\n'
                                                         '    elif operation == "blank":\n'
                                                         '        additions.append(_page())\n'
                                                         '    elif operation == "blank_reverse":\n'
                                                         '        value = action.get("value")\n'
                                                         '        if not isinstance(value, bool):\n'
                                                         '            raise ValueError("Invalid blank '
                                                         'reverse setting.")\n'
                                                         '        book["blank_reverse"] = value\n'
                                                         '        if not value:\n'
                                                         '            removed = {entry["id"] for entry in '
                                                         'pages if entry.get("reverse_of")}\n'
                                                         '            book["pages"] = [entry for entry in '
                                                         'pages if not entry.get("reverse_of")]\n'
                                                         '            if book["selected"] in removed:\n'
                                                         '                book["selected"] = '
                                                         'book["pages"][0]["id"] if book["pages"] else None\n'
                                                         '        return updated\n'
                                                         '    elif operation == "book_cover":\n'
                                                         '        available = {key for key in scene_titles '
                                                         'if not key.startswith(("character:", "location:", '
                                                         '"artifact:"))}\n'
                                                         '        book["cover"] = '
                                                         'validate_cover(action.get("cover"), available)\n'
                                                         '        return updated'),
                                                        ('        page = pages[index]\n'
                                                         '        if operation == "select":',
                                                         '        page = pages[index]\n'
                                                         '        if page.get("reverse_of") and operation in '
                                                         '("duplicate", "exclude", "remove", "move"):\n'
                                                         '            raise ValueError("This blank reverse '
                                                         'follows its illustration automatically.")\n'
                                                         '        if operation == "select":'),
                                                        ('        elif operation == "move":\n'
                                                         '            where = action.get("where")\n'
                                                         '            if where == "up" or where == "down":\n'
                                                         '                destination = index + (-1 if where '
                                                         '== "up" else 1)\n'
                                                         '                destination = max(0, '
                                                         'min(len(pages) - 1, destination))\n'
                                                         '            else:\n'
                                                         '                destination = next((i for i, '
                                                         'target in enumerate(pages) if target["id"] == '
                                                         'action.get("target")), None)\n'
                                                         '                if destination is None:\n'
                                                         '                    raise ValueError("The '
                                                         'destination page is unavailable.")\n'
                                                         '            pages.insert(destination, '
                                                         'pages.pop(index))\n'
                                                         '            book["selected"] = page["id"]',
                                                         '        elif operation == "move":\n'
                                                         '            real_pages = [entry for entry in pages '
                                                         'if not entry.get("reverse_of")]\n'
                                                         '            automatic = [entry for entry in pages '
                                                         'if entry.get("reverse_of")]\n'
                                                         '            source_index = real_pages.index(page)\n'
                                                         '            where = action.get("where")\n'
                                                         '            if where in ("up", "down"):\n'
                                                         '                destination = source_index + (-1 '
                                                         'if where == "up" else 1)\n'
                                                         '                destination = max(0, '
                                                         'min(len(real_pages) - 1, destination))\n'
                                                         '            else:\n'
                                                         '                destination = next((i for i, '
                                                         'target in enumerate(real_pages) if target["id"] == '
                                                         'action.get("target")), None)\n'
                                                         '                if destination is None:\n'
                                                         '                    raise ValueError("Move the '
                                                         'page relative to another non-automatic page.")\n'
                                                         '            real_pages.insert(destination, '
                                                         'real_pages.pop(source_index))\n'
                                                         '            pages[:] = real_pages + automatic\n'
                                                         '            book["selected"] = page["id"]'),
                                                        ('    return updated\n\n\n# MANUAL TESTS',
                                                         '    return updated\n'
                                                         '\n'
                                                         '\n'
                                                         'def synchronize_reverse_pages(state):\n'
                                                         '    """Maintain one blank reverse immediately '
                                                         'after each included illustration page."""\n'
                                                         '    for book in state["books"]:\n'
                                                         '        if not book.get("blank_reverse"):\n'
                                                         '            continue\n'
                                                         '        pages = book["pages"]\n'
                                                         '        known = {page.get("reverse_of"): page for '
                                                         'page in pages if page.get("reverse_of")}\n'
                                                         '        ordered = []\n'
                                                         '        for page in pages:\n'
                                                         '            if page.get("reverse_of"):\n'
                                                         '                continue\n'
                                                         '            ordered.append(page)\n'
                                                         '            if page.get("included", True) and '
                                                         'page["source"]["kind"] in ("scene", "character", '
                                                         '"location", "artifact"):\n'
                                                         '                reverse = known.get(page["id"])\n'
                                                         '                if reverse is None:\n'
                                                         '                    reverse = _page()\n'
                                                         '                    reverse.update(title="Blank '
                                                         'reverse", source={"kind": "extra", "id": '
                                                         '"blank"},\n'
                                                         '                                   page_text="", '
                                                         'reverse_of=page["id"])\n'
                                                         '                ordered.append(reverse)\n'
                                                         '        if len(ordered) > 600:\n'
                                                         '            raise ValueError("Blank reverse pages '
                                                         'would exceed the 600-page limit.")\n'
                                                         '        book["pages"] = ordered\n'
                                                         '        if book["selected"] and not any(page["id"] '
                                                         '== book["selected"] for page in ordered):\n'
                                                         '            book["selected"] = ordered[0]["id"] if '
                                                         'ordered else None\n'
                                                         '    return state\n'
                                                         '\n'
                                                         '\n'
                                                         'def apply_coloring_action(state, action, '
                                                         'scene_titles):\n'
                                                         '    updated = _apply_coloring_action(state, '
                                                         'action, scene_titles)\n'
                                                         '    return synchronize_reverse_pages(updated)\n'
                                                         '\n'
                                                         '\n'
                                                         '# MANUAL TESTS')],
 'src/fable_realm/ui/coloring_book_frontend/index.html': [('</style>',
                                                           '#paper[data-cover] { background: '
                                                           'var(--cover-ground); color: var(--cover-ink); '
                                                           'border: 2px solid var(--cover-accent); display: '
                                                           'flex; flex-direction: column; gap: 12px; }\n'
                                                           '#paper[data-cover] h1 { text-align: center; '
                                                           'color: var(--cover-ink); }\n'
                                                           '#paper[data-cover] #visual { height: auto; flex: '
                                                           '1; display: flex; flex-direction: column; '
                                                           'justify-content: center; gap: 12px; }\n'
                                                           '#paper[data-cover] #visual .rr-cover-image { '
                                                           'max-height: 65%; object-fit: contain; }\n'
                                                           '#paper[data-cover] .rr-cover-copy { white-space: '
                                                           'pre-wrap; text-align: center; max-height: 50%; '
                                                           'overflow: auto; font: 16px Georgia, serif; }\n'
                                                           '#paper[data-cover="storybook"] { border-radius: '
                                                           '12px; outline: 3px double var(--cover-accent); '
                                                           'outline-offset: -12px; }\n'
                                                           '#paper[data-cover="storybook"] .rr-cover-image { '
                                                           'border-radius: 14px; }\n'
                                                           '#paper[data-cover="minimal"] { align-items: '
                                                           'flex-start; }\n'
                                                           '#paper[data-cover="minimal"] h1, '
                                                           '#paper[data-cover="minimal"] .rr-cover-copy { '
                                                           'text-align: left; }\n'
                                                           '#paper[data-cover="outline"] { border: 4px '
                                                           'double var(--cover-accent); }\n'
                                                           '#paper[data-cover="outline"] .rr-cover-image { '
                                                           'filter: grayscale(1); }\n'
                                                           '#extra-content { white-space: pre-wrap; '
                                                           'text-align: center; overflow: auto; width: 100%; '
                                                           '}\n'
                                                           '#extra-content[hidden] { display: none; }\n'
                                                           '.rr-swatch-grid { display: grid; '
                                                           'grid-template-columns: repeat(4, 1fr); gap: 9px; '
                                                           'margin: 15px auto; width: 80%; }\n'
                                                           '.rr-swatch-grid span { aspect-ratio: 1; border: '
                                                           '1px solid #444; border-radius: 50%; }\n'
                                                           '</style>')],
 'src/fable_realm/ui/coloring_book_frontend/workspace.js': [('let openArchives = false;',
                                                             'let openArchives = false;\n'
                                                             'const queueController = {};\n'
                                                             "let queueMethod = 'local';\n"
                                                             "let queueSelection = 'remaining';\n"
                                                             'let queueSelections = new Set();\n'
                                                             "let queueEstimate = '';\n"
                                                             "let queueBudget = '';\n"
                                                             'let queueInFlight = false;\n'
                                                             'let queueTimer = 0;\n'
                                                             "let coverBook = '';\n"
                                                             "let coverView = '';\n"
                                                             'let coverDraft = null;\n'
                                                             'let coverImageDraft = null;\n'
                                                             'let openExtras = false;'),
                                                            ('function request(op, fields = {}, control = '
                                                             'null) {\n',
                                                             'function request(op, fields = {}, control = '
                                                             'null) {\n'
                                                             "    if (['select', 'open', 'create', 'add', "
                                                             "'add_archive', 'add_extra', 'blank', "
                                                             "'duplicate'].includes(op)) {\n"
                                                             "        coverView = '';\n"
                                                             '        coverDraft = null;\n'
                                                             '        coverImageDraft = null;\n'
                                                             '    }\n'),
                                                            ("    }, op === 'outline_preview' ? 240000 : "
                                                             '14000);',
                                                             "    }, (op === 'outline_preview' || op === "
                                                             "'queue_step') ? 600000 : 14000);"),
                                                            ("        if (page.source.kind === 'blank') "
                                                             "status = 'Blank page';",
                                                             "        if (page.source.kind === 'extra') "
                                                             "status = page.reverse_of ? 'Automatic blank "
                                                             "reverse' : 'Extra page';\n"
                                                             "        else if (page.source.kind === 'blank') "
                                                             "status = 'Blank page';"),
                                                            ('        item.draggable = !data.unavailable;',
                                                             '        item.draggable = !data.unavailable && '
                                                             '!page.reverse_of;'),
                                                            ('            if (!dragging || dragging === '
                                                             'page.id) return;',
                                                             '            if (!dragging || dragging === '
                                                             'page.id || page.reverse_of) return;'),
                                                            ('    panel.append(picker, archivePicker(), '
                                                             "actionButton('Add blank page', 'blank', "
                                                             "control => request('blank', {}, control)));",
                                                             '    panel.append(picker, archivePicker(), '
                                                             "extraPages(), actionButton('Add blank page', "
                                                             "'blank', control => request('blank', {}, "
                                                             'control)));'),
                                                            ('    const index = book.pages.indexOf(page);\n'
                                                             '    const actions',
                                                             "    const reverse = node('label', '', "
                                                             "'rr-coloring-choice');\n"
                                                             "    const blankBack = node('input');\n"
                                                             "    blankBack.type = 'checkbox';\n"
                                                             '    blankBack.checked = '
                                                             'Boolean(book.blank_reverse);\n'
                                                             '    blankBack.disabled = data.unavailable;\n'
                                                             "    blankBack.addEventListener('change', () => "
                                                             "request('blank_reverse', {value: "
                                                             'blankBack.checked}));\n'
                                                             "    reverse.append(blankBack, node('span', "
                                                             "'Blank reverse after each illustration'));\n"
                                                             '    panel.append(reverse);\n'
                                                             '    const index = book.pages.indexOf(page);\n'
                                                             '    const actions'),
                                                            ("pageAction('move', {where: 'up'}), index === "
                                                             '0)',
                                                             "pageAction('move', {where: 'up'}), index === 0 "
                                                             '|| Boolean(page.reverse_of))'),
                                                            ("pageAction('move', {where: 'down'}), index === "
                                                             'book.pages.length - 1)',
                                                             "pageAction('move', {where: 'down'}), index === "
                                                             'book.pages.length - 1 || '
                                                             'Boolean(page.reverse_of))'),
                                                            ("actionButton('Duplicate', 'duplicate', "
                                                             "pageAction('duplicate')),",
                                                             "actionButton('Duplicate', 'duplicate', "
                                                             "pageAction('duplicate'), "
                                                             'Boolean(page.reverse_of)),'),
                                                            ("actionButton(page.included ? 'Exclude' : "
                                                             "'Include', 'exclude', pageAction('exclude')),",
                                                             "actionButton(page.included ? 'Exclude' : "
                                                             "'Include', 'exclude', pageAction('exclude'), "
                                                             'Boolean(page.reverse_of)),'),
                                                            ("        actionButton('Remove…', "
                                                             "'remove-confirm', control => {\n"
                                                             '            '
                                                             "control.replaceWith(actionButton('Confirm "
                                                             "removal', 'remove', pageAction('remove')),\n"
                                                             "                actionButton('Cancel', "
                                                             "'cancel', () => renderPanel()));\n"
                                                             '            '
                                                             'actions.querySelector(\'[data-color-action="remove"]\').focus();\n'
                                                             '        }),',
                                                             "        actionButton('Remove…', "
                                                             "'remove-confirm', control => {\n"
                                                             '            '
                                                             "control.replaceWith(actionButton('Confirm "
                                                             "removal', 'remove', pageAction('remove')),\n"
                                                             "                actionButton('Cancel', "
                                                             "'cancel', () => renderPanel()));\n"
                                                             '            '
                                                             'actions.querySelector(\'[data-color-action="remove"]\').focus();\n'
                                                             '        }, Boolean(page.reverse_of)),'),
                                                            ('function renderPanel() {',
                                                             'function coverDesigner(book) {\n'
                                                             "    const panel = section('Coloring book "
                                                             "cover');\n"
                                                             "    const defaults = {template:'classic', "
                                                             "title:'', author:'', back:'', "
                                                             "ground:'#17343b',\n"
                                                             "        ink:'#f8e9c9', accent:'#d2ae6c', "
                                                             "art:'', art_mode:'original'};\n"
                                                             '    if (coverBook !== book.id) {\n'
                                                             '        coverBook = book.id;\n'
                                                             '        coverDraft = null;\n'
                                                             "        coverView = '';\n"
                                                             '    }\n'
                                                             '    const settings = {...defaults, '
                                                             '...(book.cover || {}), ...(coverDraft || '
                                                             '{})};\n'
                                                             '    const [templateLabel, template] = '
                                                             "dropdown('Cover template', [\n"
                                                             "        ['classic', 'Classic'], ['storybook', "
                                                             "'Storybook'], ['minimal', 'Minimal'], "
                                                             "['outline', 'Monochrome'],\n"
                                                             '    ], settings.template);\n'
                                                             '    const [imageLabel, image] = '
                                                             "dropdown('Illustration', [\n"
                                                             "        ['', 'None'], "
                                                             '...data.scenes.filter(scene => '
                                                             'scene.illustrated).map(scene => [scene.id, '
                                                             'scene.title]),\n'
                                                             '    ], settings.art);\n'
                                                             '    const [artLabel, art] = '
                                                             "dropdown('Illustration style', [['original', "
                                                             "'Original'], ['outline', 'Saved outline']], "
                                                             'settings.art_mode);\n'
                                                             '    for (const [select, key] of [[template, '
                                                             "'template'], [image, 'art'], [art, "
                                                             "'art_mode']]) {\n"
                                                             "        select.addEventListener('change', () "
                                                             '=> {\n'
                                                             '            settings[key] = select.value;\n'
                                                             '            coverDraft = {...settings};\n'
                                                             "            if (key === 'art' || key === "
                                                             "'art_mode') {\n"
                                                             "                coverImageDraft = '';\n"
                                                             '                const imageScene = '
                                                             'data.scenes.find(item => item.id === '
                                                             'settings.art);\n'
                                                             '                if (imageScene && '
                                                             "settings.art_mode === 'original' && "
                                                             "selectedPage()?.source.kind === 'scene' &&\n"
                                                             '                    selectedPage().source.id '
                                                             '=== settings.art) coverImageDraft = '
                                                             'data.image;\n'
                                                             '                if (settings.art_mode === '
                                                             "'outline') {\n"
                                                             '                    const match = '
                                                             'book.pages.find(item => item.source.kind === '
                                                             "'scene' &&\n"
                                                             '                        item.source.id === '
                                                             'settings.art && item.active_outline);\n'
                                                             '                    coverImageDraft = '
                                                             'match?.outline_variants.find(item => item.id '
                                                             "=== match.active_outline)?.image || '';\n"
                                                             '                }\n'
                                                             '            }\n'
                                                             '            renderCover();\n'
                                                             '        });\n'
                                                             '    }\n'
                                                             '    panel.append(templateLabel, imageLabel, '
                                                             'artLabel);\n'
                                                             '    for (const [key, labelText, max] of '
                                                             "[['title', 'Cover title', 120], ['author', "
                                                             "'Author', 100], ['back', 'Back description', "
                                                             '2000]]) {\n'
                                                             "        const label = node('label', "
                                                             'labelText);\n'
                                                             "        const input = node(key === 'back' ? "
                                                             "'textarea' : 'input');\n"
                                                             '        input.maxLength = max;\n'
                                                             '        input.value = settings[key];\n'
                                                             "        if (key === 'back') input.rows = 3;\n"
                                                             "        input.addEventListener('input', () => "
                                                             '{\n'
                                                             '            settings[key] = input.value;\n'
                                                             '            coverDraft = {...settings};\n'
                                                             '            renderCover();\n'
                                                             '        });\n'
                                                             '        label.append(input);\n'
                                                             '        panel.append(label);\n'
                                                             '    }\n'
                                                             '    for (const [key, text] of '
                                                             "[['ground','Background'], ['ink','Text "
                                                             "color'], ['accent','Accent']]) {\n"
                                                             "        const label = node('label', text);\n"
                                                             "        const input = node('input');\n"
                                                             "        input.type = 'color';\n"
                                                             '        input.value = settings[key];\n'
                                                             "        input.addEventListener('input', () => "
                                                             '{\n'
                                                             '            settings[key] = input.value;\n'
                                                             '            coverDraft = {...settings};\n'
                                                             '            renderCover();\n'
                                                             '        });\n'
                                                             '        label.append(input);\n'
                                                             '        panel.append(label);\n'
                                                             '    }\n'
                                                             "    const actions = node('div', '', "
                                                             "'rr-coloring-actions');\n"
                                                             '    actions.append(\n'
                                                             "        actionButton('Front cover', "
                                                             "'cover-front', () => { coverView = 'front'; "
                                                             'renderCover(); }),\n'
                                                             "        actionButton('Back cover', "
                                                             "'cover-back', () => { coverView = 'back'; "
                                                             'renderCover(); }),\n'
                                                             "        actionButton('Return to page', "
                                                             "'cover-return', () => { coverView = ''; "
                                                             'renderPreview(); }),\n'
                                                             "        actionButton('Save cover', "
                                                             "'cover-save', control => request('book_cover', "
                                                             '{cover: settings}, control)),\n'
                                                             '    );\n'
                                                             '    panel.append(actions);\n'
                                                             "    panel.append(node('p', 'Original scene "
                                                             'images update in preview after saving the '
                                                             "cover.'));\n"
                                                             '    return panel;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function extraPages() {\n'
                                                             "    const picker = node('details');\n"
                                                             "    picker.dataset.extraPicker = '';\n"
                                                             '    picker.open = openExtras;\n'
                                                             "    picker.addEventListener('toggle', () => { "
                                                             'openExtras = picker.open; });\n'
                                                             "    picker.append(node('summary', 'Add extra "
                                                             "page'));\n"
                                                             "    const [label, selected] = dropdown('Page "
                                                             "template', [\n"
                                                             "        ['belongs', 'This book belongs to'], "
                                                             "['dedication', 'Dedication'], ['test_colors', "
                                                             "'Color testing'],\n"
                                                             "        ['palette', 'Character colors'], "
                                                             "['characters', 'Meet the characters'],\n"
                                                             "        ['draw_character', 'Draw your own "
                                                             "character'], ['finish', 'Finish the "
                                                             "drawing'],\n"
                                                             "        ['drawing', 'Drawing page'], "
                                                             "['certificate', 'Certificate'], ['blank', "
                                                             "'Blank reverse'],\n"
                                                             "    ], 'belongs');\n"
                                                             "    picker.append(label, actionButton('Add "
                                                             "extra page', 'extra-add', control =>\n"
                                                             "        request('add_extra', {template: "
                                                             'selected.value}, control)));\n'
                                                             '    return picker;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function renderCover() {\n'
                                                             '    if (!coverView || !activeBook()) return;\n'
                                                             '    const book = activeBook();\n'
                                                             "    const settings = {template:'classic', "
                                                             "title:'', author:'', back:'', "
                                                             "ground:'#17343b',\n"
                                                             "        ink:'#f8e9c9', accent:'#d2ae6c', "
                                                             "art:'', art_mode:'original', ...(book.cover || "
                                                             '{}), ...(coverDraft || {})};\n'
                                                             '    const paper = '
                                                             "own.getElementById('paper');\n"
                                                             '    const companion = '
                                                             "own.getElementById('companion-paper');\n"
                                                             '    companion.hidden = true;\n'
                                                             "    paper.classList.remove('has-companion', "
                                                             "'empty');\n"
                                                             '    paper.dataset.cover = settings.template;\n'
                                                             "    paper.style.setProperty('--cover-ground', "
                                                             'settings.ground);\n'
                                                             "    paper.style.setProperty('--cover-ink', "
                                                             'settings.ink);\n'
                                                             "    paper.style.setProperty('--cover-accent', "
                                                             'settings.accent);\n'
                                                             "    own.getElementById('page-title').hidden = "
                                                             'false;\n'
                                                             '    '
                                                             "own.getElementById('page-title').textContent = "
                                                             'settings.title || book.title;\n'
                                                             '    const visual = '
                                                             "own.getElementById('visual');\n"
                                                             "    visual.classList.remove('two-images');\n"
                                                             '    visual.replaceChildren();\n'
                                                             '    const imageSrc = coverImageDraft !== null '
                                                             '? coverImageDraft : data.coverImage;\n'
                                                             "    if (coverView === 'front' && imageSrc) {\n"
                                                             "        const image = node('img', '', "
                                                             "'rr-cover-image', own);\n"
                                                             '        image.src = imageSrc;\n'
                                                             "        image.alt = 'Cover illustration';\n"
                                                             '        visual.append(image);\n'
                                                             '    }\n'
                                                             "    const copy = node('div', coverView === "
                                                             "'back' ? settings.back : settings.author, "
                                                             "'rr-cover-copy', own);\n"
                                                             '    visual.append(copy);\n'
                                                             "    own.getElementById('story-excerpt').hidden "
                                                             '= true;\n'
                                                             '    '
                                                             "own.getElementById('page-number').textContent "
                                                             "= '';\n"
                                                             "    own.getElementById('caption').textContent "
                                                             "= coverView === 'front' ? 'Front cover' : "
                                                             "'Back cover';\n"
                                                             '    previewModes.hidden = true;\n'
                                                             "    own.getElementById('position').textContent "
                                                             "= coverView === 'front' ? 'Front cover' : "
                                                             "'Back cover';\n"
                                                             "    own.getElementById('previous').disabled = "
                                                             'true;\n'
                                                             "    own.getElementById('next').disabled = "
                                                             'true;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function queuePanel(book) {\n'
                                                             "    const panel = section('Generation "
                                                             "queue');\n"
                                                             '    const queue = book.generation_queue;\n'
                                                             '    const eligible = book.pages.filter(page => '
                                                             '{\n'
                                                             "        if (!page.included || ['blank', "
                                                             "'extra'].includes(page.source.kind)) return "
                                                             'false;\n'
                                                             "        return page.source.kind === 'scene'\n"
                                                             '            ? data.scenes.some(scene => '
                                                             'scene.id === page.source.id)\n'
                                                             '            : data.archives.some(item => '
                                                             'item.kind === page.source.kind && item.id === '
                                                             'page.source.id);\n'
                                                             '    });\n'
                                                             "    if (!queue || ['completed', "
                                                             "'cancelled'].includes(queue.status)) {\n"
                                                             '        if (queue) {\n'
                                                             '            const completed = '
                                                             'queue.jobs.filter(job => job.status === '
                                                             "'done').length;\n"
                                                             "            panel.append(node('p', "
                                                             "queue.status.toUpperCase() + ' · ' + completed "
                                                             "+ ' / ' + queue.jobs.length + ' saved'));\n"
                                                             "            const details = node('details');\n"
                                                             "            details.append(node('summary', "
                                                             "'Previous queue'));\n"
                                                             "            const list = node('ol');\n"
                                                             '            for (const job of queue.jobs) {\n'
                                                             "                list.append(node('li', "
                                                             "job.title + ' · ' + job.status.toUpperCase() + "
                                                             "(job.error ? ' · ' + job.error : '')));\n"
                                                             '            }\n'
                                                             '            details.append(list);\n'
                                                             '            panel.append(details);\n'
                                                             '        }\n'
                                                             '        const [methodLabel, method] = '
                                                             "dropdown('Queue method', [\n"
                                                             "            ['local', 'Local conversion'], "
                                                             "['redraw', 'AI Redraw · paid API'], "
                                                             "['generate', 'AI Generate · paid API'],\n"
                                                             '        ], queueMethod);\n'
                                                             "        method.addEventListener('change', () "
                                                             '=> { queueMethod = method.value; '
                                                             'renderPanel(); });\n'
                                                             '        const [selectionLabel, selection] = '
                                                             "dropdown('Pages', [\n"
                                                             "            ['one', 'Current page'], "
                                                             "['remaining', 'Included pages without an "
                                                             "outline'], ['selected', 'Select pages'],\n"
                                                             '        ], queueSelection);\n'
                                                             "        selection.addEventListener('change', "
                                                             '() => { queueSelection = selection.value; '
                                                             'renderPanel(); });\n'
                                                             '        panel.append(methodLabel, '
                                                             'selectionLabel);\n'
                                                             '        const checks = [];\n'
                                                             "        if (queueSelection === 'selected') {\n"
                                                             '            for (const page of eligible) {\n'
                                                             "                const label = node('label', "
                                                             "'', 'rr-coloring-choice');\n"
                                                             "                const input = node('input');\n"
                                                             "                input.type = 'checkbox';\n"
                                                             '                input.value = page.id;\n'
                                                             '                input.checked = '
                                                             'queueSelections.has(page.id);\n'
                                                             '                '
                                                             "input.addEventListener('change', () => "
                                                             'input.checked ? queueSelections.add(page.id) : '
                                                             'queueSelections.delete(page.id));\n'
                                                             '                checks.push(input);\n'
                                                             '                label.append(input, '
                                                             "node('span', page.title));\n"
                                                             '                panel.append(label);\n'
                                                             '            }\n'
                                                             '        }\n'
                                                             "        const estimate = node('input');\n"
                                                             "        estimate.type = 'number';\n"
                                                             "        estimate.min = '0';\n"
                                                             "        estimate.max = '10000';\n"
                                                             "        estimate.step = '0.0001';\n"
                                                             '        estimate.value = queueEstimate;\n'
                                                             "        estimate.setAttribute('aria-label', "
                                                             "'Estimated cost per request USD');\n"
                                                             "        estimate.addEventListener('input', () "
                                                             '=> { queueEstimate = estimate.value; });\n'
                                                             "        const budget = node('input');\n"
                                                             "        budget.type = 'number';\n"
                                                             "        budget.min = '0';\n"
                                                             "        budget.max = '10000';\n"
                                                             "        budget.step = '0.0001';\n"
                                                             '        budget.value = queueBudget;\n'
                                                             "        budget.setAttribute('aria-label', "
                                                             "'Estimated budget USD');\n"
                                                             "        budget.addEventListener('input', () => "
                                                             '{ queueBudget = budget.value; });\n'
                                                             "        if (queueMethod !== 'local') {\n"
                                                             '            const estimateLabel = '
                                                             "node('label', 'Estimated cost per request · "
                                                             "USD');\n"
                                                             '            estimateLabel.append(estimate);\n'
                                                             "            const budgetLabel = node('label', "
                                                             "'Estimated budget · USD');\n"
                                                             '            budgetLabel.append(budget);\n'
                                                             '            panel.append(estimateLabel, '
                                                             'budgetLabel);\n'
                                                             "            panel.append(node('p', 'Enter your "
                                                             'estimate. API billing may differ, and failed '
                                                             "requests may still be charged.'));\n"
                                                             '        } else {\n'
                                                             "            panel.append(node('p', 'Local "
                                                             "conversion does not call an AI provider.'));\n"
                                                             '        }\n'
                                                             "        const total = node('p', '', "
                                                             "'rr-coloring-status');\n"
                                                             '        const updateTotal = () => {\n'
                                                             '            const pages = queueSelection === '
                                                             "'one' ? eligible.filter(item => item.id === "
                                                             'book.selected) :\n'
                                                             "                queueSelection === 'remaining' "
                                                             '? eligible.filter(item => '
                                                             '!item.active_outline) :\n'
                                                             '                eligible.filter(item => '
                                                             'queueSelections.has(item.id));\n'
                                                             '            const totalCost = queueMethod === '
                                                             "'local' ? 0 : Number(estimate.value || 0) * "
                                                             'pages.length;\n'
                                                             '            total.textContent = pages.length + '
                                                             "' pages · estimated $' + "
                                                             'totalCost.toFixed(4);\n'
                                                             '            return pages;\n'
                                                             '        };\n'
                                                             "        panel.addEventListener('change', "
                                                             'updateTotal);\n'
                                                             "        estimate.addEventListener('input', "
                                                             'updateTotal);\n'
                                                             '        updateTotal();\n'
                                                             '        panel.append(total, '
                                                             "actionButton('Prepare queue', 'queue-create', "
                                                             'control => {\n'
                                                             '            const selected = '
                                                             'updateTotal().map(item => item.id);\n'
                                                             "            request('queue_create', {\n"
                                                             '                book: book.id, pages: '
                                                             'selected, method: queueMethod,\n'
                                                             '                estimate: queueMethod === '
                                                             "'local' ? '0' : estimate.value,\n"
                                                             '                budget: queueMethod === '
                                                             "'local' ? '0' : budget.value,\n"
                                                             '            }, control);\n'
                                                             '        }));\n'
                                                             '        return panel;\n'
                                                             '    }\n'
                                                             '\n'
                                                             '    const done = queue.jobs.filter(job => '
                                                             "job.status === 'done').length;\n"
                                                             '    const waiting = queue.jobs.filter(job => '
                                                             "job.status === 'queued').length;\n"
                                                             "    panel.append(node('p', "
                                                             "queue.status.toUpperCase() + ' · ' + done + ' "
                                                             "/ ' + queue.jobs.length + ' saved · ' + "
                                                             "waiting + ' waiting'));\n"
                                                             "    panel.append(node('p', 'Estimated "
                                                             "commitments: $' + (Number(queue.estimate) * "
                                                             'queue.attempts).toFixed(4) +\n'
                                                             "        ' / $' + "
                                                             "Number(queue.budget).toFixed(4) + '. Actual AI "
                                                             "charges may differ.'));\n"
                                                             "    const list = node('ol');\n"
                                                             '    for (const job of queue.jobs) {\n'
                                                             "        const row = node('li', job.title + ' · "
                                                             "' + job.status.toUpperCase() + (job.error ? ' "
                                                             "· ' + job.error : ''));\n"
                                                             "        if (['uncertain', 'running', "
                                                             "'failed'].includes(job.status) && "
                                                             '!queueInFlight) {\n'
                                                             "            row.append(' ', actionButton('Mark "
                                                             "resolved…', 'queue-resolve-confirm', control "
                                                             '=> {\n'
                                                             '                '
                                                             "control.replaceWith(actionButton('Confirm "
                                                             "checked · skip', 'queue-resolve', confirmation "
                                                             '=>\n'
                                                             "                    request('queue_resolve', "
                                                             '{book: book.id, queue: queue.id, job: job.id, '
                                                             'acknowledge: true}, confirmation)));\n'
                                                             '            }));\n'
                                                             '        }\n'
                                                             '        list.append(row);\n'
                                                             '    }\n'
                                                             '    panel.append(list);\n'
                                                             "    const actions = node('div', '', "
                                                             "'rr-coloring-actions');\n"
                                                             '    const problem = queue.jobs.some(job => '
                                                             "['running', "
                                                             "'uncertain'].includes(job.status));\n"
                                                             "    if (queue.status === 'paused' || "
                                                             "(queue.status === 'running' && !queueOwner())) "
                                                             '{\n'
                                                             "        actions.append(actionButton('Resume "
                                                             "queue', 'queue-resume', control => {\n"
                                                             '            setQueueOwner(queue.id);\n'
                                                             "            request('queue_resume', {book: "
                                                             'book.id, queue: queue.id}, control);\n'
                                                             '        }, problem || !waiting));\n'
                                                             '    }\n'
                                                             "    if (queue.status === 'running' && "
                                                             'queueOwner()) {\n'
                                                             "        const pause = node('button', 'Pause "
                                                             "after current');\n"
                                                             "        pause.type = 'button';\n"
                                                             "        pause.addEventListener('click', () => "
                                                             "stopQueue('queue_pause'));\n"
                                                             "        const cancel = node('button', 'Cancel "
                                                             "after current');\n"
                                                             "        cancel.type = 'button';\n"
                                                             "        cancel.addEventListener('click', () => "
                                                             "stopQueue('queue_cancel'));\n"
                                                             '        actions.append(pause, cancel);\n'
                                                             '    } else {\n'
                                                             "        actions.append(actionButton('Cancel "
                                                             "queue', 'queue-cancel', control =>\n"
                                                             "            request('queue_cancel', {book: "
                                                             'book.id, queue: queue.id}, control)));\n'
                                                             '    }\n'
                                                             '    panel.append(actions);\n'
                                                             '    if (problem && !queueInFlight) {\n'
                                                             "        panel.append(node('p', 'A request was "
                                                             'interrupted or failed. Check provider billing, '
                                                             'then mark it resolved. Running requests can be '
                                                             'resolved after 15 minutes and are never '
                                                             "automatically repeated.'));\n"
                                                             '    }\n'
                                                             '    return panel;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function queueOwner() {\n'
                                                             '    return host.__fableColorQueue?.scope === '
                                                             'data.scope &&\n'
                                                             '        host.__fableColorQueue?.id === '
                                                             'activeBook()?.generation_queue?.id;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function setQueueOwner(id) {\n'
                                                             '    host.__fableColorQueue = {scope: '
                                                             'data.scope, id, controller: queueController};\n'
                                                             '}\n'
                                                             '\n'
                                                             'function stopQueue(operation) {\n'
                                                             '    if (!queueOwner()) return;\n'
                                                             '    host.__fableColorQueue.stop = operation;\n'
                                                             '    const queue = '
                                                             'activeBook().generation_queue;\n'
                                                             '    if (!pending) {\n'
                                                             '        request(operation, {book: '
                                                             'activeBook().id, queue: queue.id});\n'
                                                             '        host.__fableColorQueue = null;\n'
                                                             '    } else {\n'
                                                             '        const status = '
                                                             "mounted?.querySelector('[role=status]');\n"
                                                             "        if (status) status.textContent = 'Will "
                                                             "stop after the current request.';\n"
                                                             '    }\n'
                                                             '}\n'
                                                             '\n'
                                                             'function advanceQueue() {\n'
                                                             '    if (!data || pending || !queueOwner() || '
                                                             'data.unavailable) return;\n'
                                                             '    const book = activeBook();\n'
                                                             '    const queue = book?.generation_queue;\n'
                                                             "    if (!queue || queue.status !== 'running') "
                                                             '{\n'
                                                             '        host.__fableColorQueue = null;\n'
                                                             '        return;\n'
                                                             '    }\n'
                                                             '    if (host.__fableColorQueue.stop) {\n'
                                                             '        const action = '
                                                             'host.__fableColorQueue.stop;\n'
                                                             '        host.__fableColorQueue = null;\n'
                                                             '        request(action, {book: book.id, queue: '
                                                             'queue.id});\n'
                                                             '        return;\n'
                                                             '    }\n'
                                                             "    if (queue.jobs.some(job => ['running', "
                                                             "'uncertain', 'failed'].includes(job.status))) "
                                                             '{\n'
                                                             '        host.__fableColorQueue = null;\n'
                                                             '        renderPanel();\n'
                                                             '        return;\n'
                                                             '    }\n'
                                                             '    const job = queue.jobs.find(item => '
                                                             "item.status === 'queued');\n"
                                                             '    if (!job) {\n'
                                                             '        host.__fableColorQueue = null;\n'
                                                             '        return;\n'
                                                             '    }\n'
                                                             '    queueInFlight = true;\n'
                                                             "    request('queue_step', {book: book.id, "
                                                             'queue: queue.id, job: job.id});\n'
                                                             '}\n'
                                                             '\n'
                                                             'function renderPanel() {'),
                                                            ('        mounted.append(pageCollection(book), '
                                                             'management(book, page));\n'
                                                             '        if (page) '
                                                             'mounted.append(pageDesigner(book, page), '
                                                             'artPanel(book, page), variantPanel(book, '
                                                             'page));',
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
                                                             '        }'),
                                                            ('    const book = activeBook();\n'
                                                             '    const page = selectedPage();\n'
                                                             '    const scene = page?.source.kind === '
                                                             "'scene' ?",
                                                             '    const book = activeBook();\n'
                                                             '    const page = selectedPage();\n'
                                                             '    if (book && coverBook !== book.id) {\n'
                                                             '        coverBook = book.id;\n'
                                                             '        coverDraft = null;\n'
                                                             "        coverView = '';\n"
                                                             '        coverImageDraft = null;\n'
                                                             '    }\n'
                                                             '    if (coverView && book) { renderCover(); '
                                                             'return; }\n'
                                                             '    '
                                                             "own.getElementById('paper').removeAttribute('data-cover');\n"
                                                             '    const scene = page?.source.kind === '
                                                             "'scene' ?"),
                                                            ('    applyPageArtwork(design);\n    const index',
                                                             "    if (page?.source.kind === 'extra') {\n"
                                                             '        visual.replaceChildren();\n'
                                                             "        const extra = node('div', '', '', "
                                                             'own);\n'
                                                             "        extra.id = 'extra-content';\n"
                                                             "        const text = node('p', pageTextDraft "
                                                             "?? page.page_text ?? '', '', own);\n"
                                                             '        extra.append(text);\n'
                                                             "        if (['test_colors', "
                                                             "'palette'].includes(page.source.id)) {\n"
                                                             "            const grid = node('div', '', "
                                                             "'rr-swatch-grid', own);\n"
                                                             '            for (let count = 0; count < 12; '
                                                             "count++) grid.append(node('span', '', '', "
                                                             'own));\n'
                                                             '            extra.append(grid);\n'
                                                             '        }\n'
                                                             '        visual.append(extra);\n'
                                                             '        '
                                                             "own.getElementById('story-excerpt').hidden = "
                                                             'true;\n'
                                                             '        previewModes.hidden = true;\n'
                                                             '    } else applyPageArtwork(design);\n'
                                                             '    const index'),
                                                            ('        previousData.outlineImage !== '
                                                             'data.outlineImage ||',
                                                             '        previousData.outlineImage !== '
                                                             'data.outlineImage || previousData.coverImage '
                                                             '!== data.coverImage ||'),
                                                            ("        if (lastControl === 'art-settings' || "
                                                             "lastControl === 'art-reset') settingsDraft = "
                                                             'null;',
                                                             "        if (lastControl === 'art-settings' || "
                                                             "lastControl === 'art-reset') settingsDraft = "
                                                             'null;\n'
                                                             "        if (lastControl === 'cover-save') { "
                                                             'coverDraft = null; coverImageDraft = null; }\n'
                                                             '        if (queueInFlight) queueInFlight = '
                                                             'false;\n'
                                                             '        if (data.message && '
                                                             'host.__fableColorQueue?.scope === data.scope) '
                                                             'host.__fableColorQueue = null;'),
                                                            ('    if (mounted === previous && panelChanged) '
                                                             'renderPanel();\n'
                                                             '}, options);',
                                                             '    if (mounted === previous && panelChanged) '
                                                             'renderPanel();\n'
                                                             '    if (queueOwner()) {\n'
                                                             '        host.__fableColorQueue.controller = '
                                                             'queueController;\n'
                                                             '        clearTimeout(queueTimer);\n'
                                                             '        queueTimer = setTimeout(advanceQueue, '
                                                             '350);\n'
                                                             '    }\n'
                                                             '}, options);'),
                                                            ('    observer.disconnect();\n'
                                                             '    clearTimeout(timeout);\n'
                                                             '    listeners.abort();',
                                                             '    observer.disconnect();\n'
                                                             '    clearTimeout(timeout);\n'
                                                             '    clearTimeout(queueTimer);\n'
                                                             '    const owner = host.__fableColorQueue;\n'
                                                             '    setTimeout(() => {\n'
                                                             '        if (host.__fableColorQueue === owner '
                                                             '&& owner?.controller === queueController) '
                                                             'host.__fableColorQueue = null;\n'
                                                             '    }, 3000);\n'
                                                             '    listeners.abort();')],
 'src/fable_realm/ui/coloring_book_page.py': [('from ..application.coloring_outline import local_outline, '
                                               'normalized_png, ai_outline\n',
                                               'from ..application.coloring_outline import local_outline, '
                                               'normalized_png, ai_outline\n'
                                               'from ..application.coloring_queue_runner import '
                                               'queue_step\n'),
                                              ('    current_page = None\n    following = None',
                                               '    current_page = None\n'
                                               '    cover_image = ""\n'
                                               '    following = None'),
                                              ('    difficulty = current_page.get("difficulty") or '
                                               'book["difficulty"] if book and current_page else "Standard"',
                                               '    if book:\n'
                                               '        cover = book.get("cover", {})\n'
                                               '        cover_scene = scene_objects.get(cover.get("art", '
                                               '""))\n'
                                               '        if cover_scene and cover_scene.illustration_id is '
                                               'not None:\n'
                                               '            if cover.get("art_mode") == "outline":\n'
                                               '                selected = next((entry for entry in '
                                               'book["pages"] if entry["source"]["kind"] == "scene"\n'
                                               '                                 and entry["source"]["id"] '
                                               '== str(cover_scene.id) and entry.get("active_outline")), '
                                               'None)\n'
                                               '                if selected:\n'
                                               '                    variant = next((entry for entry in '
                                               'selected.get("outline_variants", [])\n'
                                               '                                    if entry.get("id") == '
                                               'selected["active_outline"]), None)\n'
                                               '                    if variant:\n'
                                               '                        cover_image = variant.get("image", '
                                               '"")\n'
                                               '            else:\n'
                                               '                cover_image = '
                                               '_book_image(load_image(cover_scene), max_size=(1100, 1100))\n'
                                               '\n'
                                               '    difficulty = current_page.get("difficulty") or '
                                               'book["difficulty"] if book and current_page else "Standard"'),
                                              ('            title=title, scenes=scene_items, '
                                               'archives=archives, image=image, outlineImage=outline_image,',
                                               '            title=title, scenes=scene_items, '
                                               'archives=archives, image=image, outlineImage=outline_image, '
                                               'coverImage=cover_image,'),
                                              ('            if action.get("op") in ("outline_preview", '
                                               '"outline_save", "outline_discard"):',
                                               '            if action.get("op") == "queue_step":\n'
                                               '                result = _process_queue_step(\n'
                                               '                    project_id, user_id, action, '
                                               'scene_titles, session, scene_objects, load_image, provider,\n'
                                               '                )\n'
                                               '            elif action.get("op") in ("queue_begin", '
                                               '"queue_finish"):\n'
                                               '                result = dict(session, ack=action["id"], '
                                               'message="Invalid queue request.")\n'
                                               '            elif action.get("op") in ("outline_preview", '
                                               '"outline_save", "outline_discard"):'),
                                              ('\n'
                                               'def _outline_request(project_id, user_id, action, '
                                               'scene_titles, previous, book, page,',
                                               '\n'
                                               '\n'
                                               'def _process_queue_step(project_id, user_id, action, '
                                               'scene_titles, previous, sources, load_image, provider):\n'
                                               '    try:\n'
                                               '        revision, state = queue_step(\n'
                                               '            coloring_book_drafts, project_id, user_id, '
                                               'action, scene_titles, sources, load_image, provider,\n'
                                               '        )\n'
                                               '        return {"revision": revision, "state": state, "ack": '
                                               'action["id"]}\n'
                                               '    except ValueError as error:\n'
                                               '        result = _load_coloring_state(project_id, user_id)\n'
                                               '        result.update(ack=action["id"], message=str(error))\n'
                                               '        return result\n'
                                               '    except Exception:\n'
                                               '        logging.getLogger(__name__).exception("Could not '
                                               'save a queue result.")\n'
                                               '        result = _load_coloring_state(project_id, user_id)\n'
                                               '        result.update(ack=action["id"], message="Queue '
                                               'interrupted. Check provider billing before resolving the '
                                               'request.")\n'
                                               '        return result\n'
                                               '\n'
                                               '\n'
                                               'def _outline_request(project_id, user_id, action, '
                                               'scene_titles, previous, book, page,'),
                                              ('# Open BIOS, return to Pages, then switch to Book Preview '
                                               'and back.',
                                               '# Save both covers, add extra pages and enable blank reverse '
                                               'pages. Reopen the project.\n'
                                               '# Run a local queue, pause and resume. Simulate a provider '
                                               'failure and resolve it without automatic retry.\n'
                                               '# Open BIOS, return to Pages, then switch to Book Preview '
                                               'and back.')]}

new_files = {'src/fable_realm/application/coloring_generation_queue.py': '"""Manage persistent generation queue state '
                                                             'without calling providers."""\n'
                                                             'from copy import deepcopy\n'
                                                             'from decimal import Decimal, InvalidOperation\n'
                                                             'from uuid import uuid4\n'
                                                             'from datetime import datetime, timedelta, '
                                                             'timezone\n'
                                                             '\n'
                                                             'from .coloring_art_settings import '
                                                             'effective_art_settings\n'
                                                             '\n'
                                                             '\n'
                                                             'def money(value):\n'
                                                             '    try:\n'
                                                             '        result = Decimal(str(value))\n'
                                                             '    except (InvalidOperation, ValueError):\n'
                                                             '        raise ValueError("Enter a non-negative '
                                                             'estimate and budget.")\n'
                                                             '    if not result.is_finite() or result < 0 or '
                                                             'result > 10000 or result.as_tuple().exponent < '
                                                             '-4:\n'
                                                             '        raise ValueError("Use a non-negative '
                                                             'amount up to 10000 with at most four decimal '
                                                             'places.")\n'
                                                             '    return result\n'
                                                             '\n'
                                                             '\n'
                                                             'def queue_action(state, action, '
                                                             'scene_titles):\n'
                                                             '    updated = deepcopy(state)\n'
                                                             '    op = action["op"]\n'
                                                             '    book = next((entry for entry in '
                                                             'updated["books"] if entry["id"] == '
                                                             'action.get("book")), None)\n'
                                                             '    if book is None:\n'
                                                             '        raise ValueError("This coloring book '
                                                             'is unavailable.")\n'
                                                             '    queue = book.get("generation_queue")\n'
                                                             '    if op == "queue_create":\n'
                                                             '        if queue and queue.get("status") in '
                                                             '("running", "paused") and any(\n'
                                                             '            item["status"] in ("queued", '
                                                             '"running", "uncertain") for item in '
                                                             'queue["jobs"]\n'
                                                             '        ):\n'
                                                             '            raise ValueError("Complete or '
                                                             'cancel the current queue first.")\n'
                                                             '        ids = action.get("pages")\n'
                                                             '        method = action.get("method")\n'
                                                             '        if not isinstance(ids, list) or not '
                                                             'ids or len(ids) > 100 or any(not '
                                                             'isinstance(value, str) for value in ids):\n'
                                                             '            raise ValueError("Select between 1 '
                                                             'and 100 pages.")\n'
                                                             '        if len(set(ids)) != len(ids) or method '
                                                             'not in ("local", "redraw", "generate"):\n'
                                                             '            raise ValueError("Invalid queue '
                                                             'selection.")\n'
                                                             '        estimate = '
                                                             'money(action.get("estimate"))\n'
                                                             '        budget = money(action.get("budget"))\n'
                                                             '        if method == "local":\n'
                                                             '            estimate = Decimal(0)\n'
                                                             '        elif estimate <= 0 or budget <= 0:\n'
                                                             '            raise ValueError("Enter a positive '
                                                             'estimate per request and a budget.")\n'
                                                             '        if estimate * len(ids) > budget and '
                                                             'method != "local":\n'
                                                             '            raise ValueError("The estimated '
                                                             'total exceeds the budget.")\n'
                                                             '        pages = {page["id"]: page for page in '
                                                             'book["pages"]}\n'
                                                             '        jobs = []\n'
                                                             '        for identifier in ids:\n'
                                                             '            page = pages.get(identifier)\n'
                                                             '            if not page or not '
                                                             'page.get("included", True):\n'
                                                             '                raise ValueError("A selected '
                                                             'page is unavailable or excluded.")\n'
                                                             '            kind = page["source"]["kind"]\n'
                                                             '            source_id = page["source"]["id"]\n'
                                                             '            key = source_id if kind == "scene" '
                                                             'else kind + ":" + str(source_id)\n'
                                                             '            if key not in scene_titles or kind '
                                                             'in ("blank", "extra"):\n'
                                                             '                raise ValueError("A selected '
                                                             'page has no available source.")\n'
                                                             '            if method in ("local", "redraw") '
                                                             'and kind != "scene":\n'
                                                             '                raise ValueError("Local '
                                                             'conversion and AI Redraw need scene '
                                                             'illustrations.")\n'
                                                             '            jobs.append({\n'
                                                             '                "id": uuid4().hex, "page": '
                                                             'identifier, "title": page["title"], "status": '
                                                             '"queued",\n'
                                                             '                "source": '
                                                             'deepcopy(page["source"]), "difficulty": '
                                                             'page.get("difficulty") or book["difficulty"],\n'
                                                             '                "settings": '
                                                             'effective_art_settings(book, page),\n'
                                                             '            })\n'
                                                             '        book["generation_queue"] = {\n'
                                                             '            "id": uuid4().hex, "method": '
                                                             'method, "status": "paused", "jobs": jobs,\n'
                                                             '            "estimate": str(estimate), '
                                                             '"budget": str(budget), "attempts": 0,\n'
                                                             '        }\n'
                                                             '        return updated\n'
                                                             '\n'
                                                             '    if not queue or queue["id"] != '
                                                             'action.get("queue"):\n'
                                                             '        raise ValueError("The generation queue '
                                                             'has changed.")\n'
                                                             '    if op == "queue_resume":\n'
                                                             '        if any(job["status"] in ("running", '
                                                             '"uncertain") for job in queue["jobs"]):\n'
                                                             '            raise ValueError("Resolve the '
                                                             'interrupted request before resuming.")\n'
                                                             '        if not any(job["status"] == "queued" '
                                                             'for job in queue["jobs"]):\n'
                                                             '            raise ValueError("There are no '
                                                             'queued pages.")\n'
                                                             '        queue["status"] = "running"\n'
                                                             '    elif op == "queue_pause":\n'
                                                             '        queue["status"] = "paused"\n'
                                                             '    elif op == "queue_cancel":\n'
                                                             '        queue["status"] = "cancelled"\n'
                                                             '        for job in queue["jobs"]:\n'
                                                             '            if job["status"] == "queued":\n'
                                                             '                job["status"] = "cancelled"\n'
                                                             '    elif op == "queue_begin":\n'
                                                             '        if queue["status"] != "running" or '
                                                             'any(job["status"] in ("running", "uncertain") '
                                                             'for job in queue["jobs"]):\n'
                                                             '            raise ValueError("The queue is not '
                                                             'ready to start another request.")\n'
                                                             '        job = next((item for item in '
                                                             'queue["jobs"] if item["status"] == "queued"), '
                                                             'None)\n'
                                                             '        if not job or job["id"] != '
                                                             'action.get("job"):\n'
                                                             '            raise ValueError("The queued page '
                                                             'has changed.")\n'
                                                             '        estimate = money(queue["estimate"])\n'
                                                             '        if estimate * (queue["attempts"] + 1) '
                                                             '> money(queue["budget"]) and queue["method"] '
                                                             '!= "local":\n'
                                                             '            raise ValueError("The estimated '
                                                             'budget has been reached.")\n'
                                                             '        job["status"] = "running"\n'
                                                             '        job["started_at"] = '
                                                             'datetime.now(timezone.utc).isoformat()\n'
                                                             '        queue["attempts"] += 1\n'
                                                             '    elif op == "queue_finish":\n'
                                                             '        job = next((item for item in '
                                                             'queue["jobs"] if item["id"] == '
                                                             'action.get("job")), None)\n'
                                                             '        if not job or job["status"] != '
                                                             '"running":\n'
                                                             '            raise ValueError("This request is '
                                                             'no longer active.")\n'
                                                             '        variant = action.get("variant")\n'
                                                             '        if variant:\n'
                                                             '            page = next((entry for entry in '
                                                             'book["pages"] if entry["id"] == job["page"]), '
                                                             'None)\n'
                                                             '            if page is None:\n'
                                                             '                job["status"] = "failed"\n'
                                                             '                job["error"] = "The page was '
                                                             'removed while generation was running."\n'
                                                             '            else:\n'
                                                             '                '
                                                             'page["outline_variants"].append(variant)\n'
                                                             '                page["active_outline"] = '
                                                             'variant["id"]\n'
                                                             '                job["status"] = "done"\n'
                                                             '        else:\n'
                                                             '            job["status"] = "uncertain" if '
                                                             'queue["method"] != "local" else "failed"\n'
                                                             '            job["error"] = '
                                                             'str(action.get("error", "Generation '
                                                             'failed."))[:300]\n'
                                                             '            queue["status"] = "paused"\n'
                                                             '        if queue["status"] != "cancelled" and '
                                                             'all(item["status"] in ("done", "cancelled") '
                                                             'for item in queue["jobs"]):\n'
                                                             '            queue["status"] = "completed"\n'
                                                             '    elif op == "queue_resolve":\n'
                                                             '        job = next((item for item in '
                                                             'queue["jobs"] if item["id"] == '
                                                             'action.get("job")), None)\n'
                                                             '        if not job or job["status"] not in '
                                                             '("running", "uncertain", "failed"):\n'
                                                             '            raise ValueError("This request '
                                                             'does not need attention.")\n'
                                                             '        if job["status"] == "running":\n'
                                                             '            try:\n'
                                                             '                started = '
                                                             'datetime.fromisoformat(job["started_at"])\n'
                                                             '            except (KeyError, ValueError, '
                                                             'TypeError):\n'
                                                             '                started = '
                                                             'datetime.now(timezone.utc)\n'
                                                             '            if datetime.now(timezone.utc) - '
                                                             'started < timedelta(minutes=15):\n'
                                                             '                raise ValueError("The request '
                                                             'may still be running. Wait 15 minutes before '
                                                             'resolving it.")\n'
                                                             '        if action.get("acknowledge") is not '
                                                             'True:\n'
                                                             '            raise ValueError("Confirm that you '
                                                             'have checked the interrupted request.")\n'
                                                             '        job["status"] = "cancelled"\n'
                                                             '        job["error"] = "Marked as finished '
                                                             'without a saved result."\n'
                                                             '        queue["status"] = "paused"\n'
                                                             '    else:\n'
                                                             '        raise ValueError("Unknown queue '
                                                             'action.")\n'
                                                             '    return updated\n'
                                                             '\n'
                                                             '\n'
                                                             '# MANUAL TESTS\n'
                                                             '# Create a paid queue with a user-entered '
                                                             'estimate and confirm the budget limit.\n'
                                                             '# Interrupt a request, resolve its uncertain '
                                                             'status, then resume without repeating it '
                                                             'automatically.\n',
 'src/fable_realm/application/coloring_publication.py': '"""Validate cover and extra-page content for a '
                                                        'coloring book."""\n'
                                                        'import re\n'
                                                        '\n'
                                                        'EXTRA_TEMPLATES = {\n'
                                                        '    "belongs": ("This book belongs to", "This book '
                                                        'belongs to\\n\\n________________________"),\n'
                                                        '    "dedication": ("Dedication", ""),\n'
                                                        '    "test_colors": ("Color testing", "Try your '
                                                        'colors here."),\n'
                                                        '    "palette": ("Character colors", "Make a palette '
                                                        'for your characters."),\n'
                                                        '    "characters": ("Meet the characters", ""),\n'
                                                        '    "draw_character": ("Draw your own character", '
                                                        '"Create a character for this story."),\n'
                                                        '    "finish": ("Finish the drawing", "Continue the '
                                                        'drawing in your own way."),\n'
                                                        '    "drawing": ("Drawing page", ""),\n'
                                                        '    "certificate": ("Certificate", "Awarded '
                                                        'to\\n\\n________________________\\n\\nfor '
                                                        'completing this coloring book."),\n'
                                                        '    "blank": ("Blank reverse", ""),\n'
                                                        '}\n'
                                                        'COVER_DEFAULTS = {\n'
                                                        '    "template": "classic", "title": "", "author": '
                                                        '"", "back": "",\n'
                                                        '    "ground": "#17343b", "ink": "#f8e9c9", '
                                                        '"accent": "#d2ae6c",\n'
                                                        '    "art": "", "art_mode": "original",\n'
                                                        '}\n'
                                                        '\n'
                                                        '\n'
                                                        'def validate_cover(value, available_scenes):\n'
                                                        '    if not isinstance(value, dict) or set(value) != '
                                                        'set(COVER_DEFAULTS):\n'
                                                        '        raise ValueError("Invalid cover '
                                                        'settings.")\n'
                                                        '    cover = dict(value)\n'
                                                        '    if cover["template"] not in ("classic", '
                                                        '"storybook", "minimal", "outline"):\n'
                                                        '        raise ValueError("Invalid cover '
                                                        'template.")\n'
                                                        '    if cover["art_mode"] not in ("original", '
                                                        '"outline"):\n'
                                                        '        raise ValueError("Invalid cover art.")\n'
                                                        '    if not isinstance(cover["art"], str) or '
                                                        '(cover["art"] and cover["art"] not in '
                                                        'available_scenes):\n'
                                                        '        raise ValueError("This cover illustration '
                                                        'is unavailable.")\n'
                                                        '    for key, limit in (("title", 120), ("author", '
                                                        '100), ("back", 2000)):\n'
                                                        '        if not isinstance(cover[key], str) or '
                                                        'len(cover[key]) > limit:\n'
                                                        '            raise ValueError("Cover text is too '
                                                        'long.")\n'
                                                        '    for key in ("ground", "ink", "accent"):\n'
                                                        '        if not isinstance(cover[key], str) or not '
                                                        're.fullmatch(r"#[a-fA-F0-9]{6}", cover[key]):\n'
                                                        '            raise ValueError("Invalid cover '
                                                        'color.")\n'
                                                        '    return cover\n'
                                                        '\n'
                                                        '\n'
                                                        '# MANUAL TESTS\n'
                                                        '# Save and reopen front and back covers with each '
                                                        'template.\n'
                                                        '# Add the owner, dedication, palette and '
                                                        'certificate pages.\n',
 'src/fable_realm/application/coloring_queue_runner.py': 'from copy import copy\n'
                                                         'from datetime import datetime, timezone\n'
                                                         'import base64\n'
                                                         'import logging\n'
                                                         'from uuid import uuid4\n'
                                                         '\n'
                                                         'from .coloring_outline import ai_outline, '
                                                         'local_outline\n'
                                                         '\n'
                                                         '\n'
                                                         'def queue_step(repository, project_id, user_id, '
                                                         'action, scene_titles, source_objects, load_image, '
                                                         'provider):\n'
                                                         '    """Claim one job before invoking a provider, '
                                                         'then commit its result."""\n'
                                                         '    revision, state = repository(project_id, '
                                                         'user_id)\n'
                                                         '    if revision != action.get("revision"):\n'
                                                         '        raise ValueError("This draft changed in '
                                                         'another tab. Refresh the queue.")\n'
                                                         '    book = next((entry for entry in state["books"] '
                                                         'if entry["id"] == action.get("book")), None)\n'
                                                         '    if not book:\n'
                                                         '        raise ValueError("This coloring book is '
                                                         'unavailable.")\n'
                                                         '    queue = book.get("generation_queue")\n'
                                                         '    if not queue or queue["id"] != '
                                                         'action.get("queue"):\n'
                                                         '        raise ValueError("The generation queue has '
                                                         'changed.")\n'
                                                         '    job = next((item for item in queue["jobs"] if '
                                                         'item["id"] == action.get("job")), None)\n'
                                                         '    if not job:\n'
                                                         '        raise ValueError("This queue item is '
                                                         'unavailable.")\n'
                                                         '    kind = job["source"]["kind"]\n'
                                                         '    identifier = job["source"]["id"]\n'
                                                         '    key = identifier if kind == "scene" else kind '
                                                         '+ ":" + str(identifier)\n'
                                                         '    source = source_objects.get(key)\n'
                                                         '    if source is None:\n'
                                                         '        raise ValueError("The source for this page '
                                                         'is no longer available.")\n'
                                                         '    page = next((entry for entry in book["pages"] '
                                                         'if entry["id"] == job["page"]), None)\n'
                                                         '    if not page or page["source"] != '
                                                         'job["source"]:\n'
                                                         '        raise ValueError("The source page has '
                                                         'changed.")\n'
                                                         '    image = None\n'
                                                         '    if queue["method"] in ("local", "redraw"):\n'
                                                         '        image = load_image(source)\n'
                                                         '        if image is None:\n'
                                                         '            raise ValueError("This page has no '
                                                         'readable source illustration.")\n'
                                                         '    if queue["method"] != "local" and provider is '
                                                         'None:\n'
                                                         '        raise ValueError("The AI image provider is '
                                                         'unavailable.")\n'
                                                         '\n'
                                                         '    revision, state = repository(project_id, '
                                                         'user_id, {\n'
                                                         '        "op": "queue_begin", "revision": revision, '
                                                         '"book": book["id"], "queue": queue["id"], "job": '
                                                         'job["id"],\n'
                                                         '    }, scene_titles)\n'
                                                         '\n'
                                                         '    try:\n'
                                                         '        if queue["method"] == "local":\n'
                                                         '            result = local_outline(image, '
                                                         'settings=job["settings"])\n'
                                                         '        else:\n'
                                                         '            # A timeout may mean the server '
                                                         'processed the request. Avoid automatic paid '
                                                         'retries.\n'
                                                         '            safe_provider = copy(provider)\n'
                                                         '            safe_provider.client = '
                                                         'provider.client.with_options(max_retries=0)\n'
                                                         '            result = ai_outline(safe_provider, '
                                                         'source, job["difficulty"], queue["method"], image, '
                                                         'job["settings"])\n'
                                                         '        variant = {\n'
                                                         '            "id": uuid4().hex, "method": '
                                                         'queue["method"],\n'
                                                         '            "image": "data:image/png;base64," + '
                                                         'base64.b64encode(result).decode("ascii"),\n'
                                                         '            "settings": job["settings"], '
                                                         '"difficulty": job["difficulty"],\n'
                                                         '            "created_at": '
                                                         'datetime.now(timezone.utc).isoformat(),\n'
                                                         '        }\n'
                                                         '        outcome = {"variant": variant}\n'
                                                         '    except Exception:\n'
                                                         '        '
                                                         'logging.getLogger(__name__).exception("Coloring '
                                                         'queue request failed.")\n'
                                                         '        outcome = {"variant": None, "error": '
                                                         '"Generation failed or its result could not be '
                                                         'retrieved."}\n'
                                                         '\n'
                                                         '    # Another session may edit the book while the '
                                                         'request runs. Re-read and merge the outcome.\n'
                                                         '    for attempt in range(3):\n'
                                                         '        try:\n'
                                                         '            revision, state = '
                                                         'repository(project_id, user_id)\n'
                                                         '            revision, state = '
                                                         'repository(project_id, user_id, {\n'
                                                         '                "op": "queue_finish", "revision": '
                                                         'revision, "book": book["id"],\n'
                                                         '                "queue": queue["id"], "job": '
                                                         'job["id"], **outcome,\n'
                                                         '            }, scene_titles)\n'
                                                         '            return revision, state\n'
                                                         '        except ValueError as error:\n'
                                                         '            if "changed in another tab" not in '
                                                         'str(error) or attempt == 2:\n'
                                                         '                raise\n'
                                                         '    raise ValueError("The result could not be '
                                                         'saved.")\n'
                                                         '\n'
                                                         '\n'
                                                         '# MANUAL TESTS\n'
                                                         '# Run local jobs and AI jobs against a test '
                                                         'provider and verify each page is saved.\n'
                                                         '# Interrupt an AI request, refresh, and verify it '
                                                         'is never automatically repeated.\n'}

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
    backup=root / datetime.now().strftime("reading_room_10ij_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Coloring Book 10I + 10J. Kopia:",backup)

if __name__=="__main__":
    main()

