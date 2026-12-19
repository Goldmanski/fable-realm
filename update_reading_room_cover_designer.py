"""Fable Realm - Reading Room Cover Designer 09C."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/assets/interface/book_preview.html': [('</style>',
                                                            '.cover[data-cover-template] {\n'
                                                            '    --cover-ink: #fae9c7; --cover-ground: '
                                                            '#18272b; --cover-font: Georgia, serif;\n'
                                                            '    --cover-border: #b99559a8; background: '
                                                            'var(--cover-ground); color: '
                                                            'var(--cover-ink);\n'
                                                            '    padding: 0; isolation: isolate;\n'
                                                            '}\n'
                                                            '.cover[data-cover-template]::after { '
                                                            'border-color: var(--cover-border); }\n'
                                                            '.cover[data-cover-template] .page-content {\n'
                                                            '    position: relative; z-index: 1; height: '
                                                            '100%; padding: 44px 40px;\n'
                                                            '    justify-content: center; gap: 13px;\n'
                                                            '}\n'
                                                            '.cover[data-cover-template] .cover-heading {\n'
                                                            '    font-family: var(--cover-font); '
                                                            'font-size: var(--cover-title-size, 34px); '
                                                            'line-height: 1.12; display: block;\n'
                                                            '    width: 100%; text-wrap: balance; '
                                                            'overflow-wrap: anywhere;\n'
                                                            '}\n'
                                                            '.cover[data-cover-template] .cover-author {\n'
                                                            '    font: 600 14px/1.35 var(--cover-font); '
                                                            'overflow-wrap: anywhere;\n'
                                                            '}\n'
                                                            '.cover:not(.back)[data-cover-template] '
                                                            '.cover-author { position: absolute; inset: '
                                                            'auto 35px 36px; }\n'
                                                            '.cover[data-placement="top"] .page-content { '
                                                            'justify-content: flex-start; }\n'
                                                            '.cover[data-placement="bottom"] .page-content '
                                                            '{ justify-content: flex-end; padding-bottom: '
                                                            '90px; }\n'
                                                            '.cover[data-cover-template] .cover-art {\n'
                                                            '    width: 100%; height: auto; max-height: '
                                                            '45%; object-fit: cover; border: 1px solid '
                                                            'var(--cover-border);\n'
                                                            '}\n'
                                                            '.cover[data-cover-template="cinematic"] {\n'
                                                            '    --cover-ink: #f3f6ff; --cover-ground: '
                                                            '#121b2a; --cover-font: system-ui, '
                                                            'sans-serif;\n'
                                                            '    --cover-border: #b9d1ef77;\n'
                                                            '}\n'
                                                            '.cover[data-cover-template="cinematic"] '
                                                            '.cover-heading { font-weight: 850; '
                                                            'letter-spacing: -.025em; }\n'
                                                            '.cover[data-cover-template="cinematic"] '
                                                            '.cover-art {\n'
                                                            '    position: absolute; z-index: -2; inset: '
                                                            '0; width: 100%; height: 100%; max-height: '
                                                            'none;\n'
                                                            '    object-fit: cover; border: 0;\n'
                                                            '}\n'
                                                            '.cover[data-cover-template="cinematic"] '
                                                            '.page-content::before {\n'
                                                            '    content: ""; position: absolute; inset: '
                                                            '0; z-index: -1;\n'
                                                            '    background: linear-gradient(180deg, '
                                                            '#09101ce0, #09101c40 45%, #09101c65 65%, '
                                                            '#09101cf2);\n'
                                                            '}\n'
                                                            '.cover[data-cover-template="cinematic"] '
                                                            '.cover-heading { text-shadow: 0 2px 9px #000; '
                                                            '}\n'
                                                            '.cover[data-cover-template="enchanted"] {\n'
                                                            '    --cover-ink: #f8eaca; --cover-ground: '
                                                            '#302241; --cover-font: "Palatino Linotype", '
                                                            'Palatino, Georgia, serif;\n'
                                                            '    --cover-border: #d7ad75b8;\n'
                                                            '    background: radial-gradient(ellipse at '
                                                            '38% 30%, #54416d, var(--cover-ground) 70%);\n'
                                                            '}\n'
                                                            '.cover[data-cover-template="enchanted"] '
                                                            '.cover-art { border-radius: 50% 50% 5px 5px / '
                                                            '35% 35% 5px 5px; }\n'
                                                            '.cover[data-cover-template="storybook"] {\n'
                                                            '    --cover-ink: #4a2d24; --cover-ground: '
                                                            '#f7e0b7; --cover-font: "Trebuchet MS", '
                                                            'system-ui, sans-serif;\n'
                                                            '    --cover-border: #b96450a8;\n'
                                                            '    background: linear-gradient(150deg, '
                                                            '#fff5d5, var(--cover-ground));\n'
                                                            '}\n'
                                                            '.cover[data-cover-template="storybook"] '
                                                            '.cover-art { border-radius: 22px 22px 12px '
                                                            '12px; }\n'
                                                            '.cover[data-cover-template="minimalist"] {\n'
                                                            '    --cover-ink: #242927; --cover-ground: '
                                                            '#efede2; --cover-font: system-ui, '
                                                            'sans-serif;\n'
                                                            '    --cover-border: #777e70;\n'
                                                            '}\n'
                                                            '.cover[data-cover-template="minimalist"] '
                                                            '.cover-heading,\n'
                                                            '.cover[data-cover-template="minimalist"] '
                                                            '.cover-author { text-align: left; }\n'
                                                            '.cover[data-cover-template="minimalist"] '
                                                            '.cover-art { width: 55%; max-height: 30%; '
                                                            'align-self: flex-start; }\n'
                                                            '.cover.back[data-cover-template] '
                                                            '.cover-heading { font-size: 25px; }\n'
                                                            '.cover.back[data-cover-template] .cover-art { '
                                                            'position: absolute; inset: 0; width: 100%; '
                                                            'height: 100%; max-height: none; z-index: -2; '
                                                            'opacity: .14; }\n'
                                                            '.cover.back[data-cover-template] '
                                                            '.cover-description {\n'
                                                            '    font: 16px/1.5 var(--cover-font); width: '
                                                            '100%; margin: 0;\n'
                                                            '    white-space: normal; text-align: left; '
                                                            'overflow-wrap: anywhere;\n'
                                                            '}\n'
                                                            '</style>'),
                                                           ("const front = sheet('cover', 'Front cover');\n"
                                                            "front.firstElementChild.append(node('h1', "
                                                            'book.title));\n'
                                                            'if (book.cover) '
                                                            'front.firstElementChild.append(artwork(book.cover, '
                                                            "'', ''));\n"
                                                            "front.firstElementChild.append(node('div', "
                                                            "book.author, 'byline'));\n"
                                                            "const titlePage = sheet('title-page', 'Title "
                                                            "page');\n"
                                                            "titlePage.firstElementChild.append(node('h1', "
                                                            "book.title), node('div', book.author, "
                                                            "'byline'));",
                                                            "const front = sheet('cover', 'Front cover');\n"
                                                            "const titlePage = sheet('title-page', 'Title "
                                                            "page');\n"
                                                            "const back = sheet('cover back', 'Back "
                                                            "cover');"),
                                                           ("    const back = sheet('cover back', 'Back "
                                                            "cover');\n"
                                                            "    back.firstElementChild.append(node('h2', "
                                                            "book.title, 'chapter-heading'), node('div', "
                                                            "book.author, 'byline'));\n"
                                                            '    pages.push(back);',
                                                            '    // Keep the editable back cover when the '
                                                            'interior is recomposed.\n'
                                                            '    pages.push(back);'),
                                                           ('    syncDesigner();\n    previous.onclick',
                                                            '    syncDesigner();\n'
                                                            '    syncCoverPanel();\n'
                                                            '    previous.onclick'),
                                                           ('applyDesign();\ncompose();\nshow(0);',
                                                            "const templates = ['classic', 'cinematic', "
                                                            "'enchanted', 'storybook', 'minimalist'];\n"
                                                            'const artChoices = new Map();\n'
                                                            'for (const chapter of book.chapters) {\n'
                                                            '    for (const scene of chapter.scenes) {\n'
                                                            '        if (scene.image && scene.imageKey) '
                                                            'artChoices.set(scene.imageKey, scene.image);\n'
                                                            '    }\n'
                                                            '}\n'
                                                            "const coverDefaults = {template: 'classic', "
                                                            "placement: 'auto', art: 'auto', title: '', "
                                                            "author: '', blurb: ''};\n"
                                                            'const coverKey = book.preferenceKey ? '
                                                            "'fable.book.cover.' + book.preferenceKey : "
                                                            "'';\n"
                                                            'function normalizeCover(settings) {\n'
                                                            '    const text = (value, limit) => typeof '
                                                            "value === 'string' ? value.slice(0, limit) : "
                                                            "'';\n"
                                                            '    return {\n'
                                                            '        template: '
                                                            'templates.includes(settings.template) ? '
                                                            "settings.template : 'classic',\n"
                                                            "        placement: ['top', 'middle', "
                                                            "'bottom'].includes(settings.placement) ? "
                                                            "settings.placement : 'auto',\n"
                                                            "        art: settings.art === 'none' || "
                                                            'artChoices.has(settings.art) ? settings.art : '
                                                            "'auto',\n"
                                                            '        title: text(settings.title, 120),\n'
                                                            '        author: text(settings.author, 80),\n'
                                                            '        blurb: text(settings.blurb, 650),\n'
                                                            '    };\n'
                                                            '}\n'
                                                            'let coverDesign = {...coverDefaults};\n'
                                                            'try {\n'
                                                            '    const savedCover = coverKey && '
                                                            'JSON.parse(localStorage.getItem(coverKey));\n'
                                                            '    if (savedCover && typeof savedCover === '
                                                            "'object') coverDesign = "
                                                            'normalizeCover(savedCover);\n'
                                                            '} catch (_) { /* Editing works in memory when '
                                                            'storage is unavailable. */ }\n'
                                                            '\n'
                                                            'function drawCovers() {\n'
                                                            '    const title = coverDesign.title.trim() || '
                                                            'book.title;\n'
                                                            '    const author = coverDesign.author.trim() '
                                                            '|| book.author;\n'
                                                            "    const image = coverDesign.art === 'none' "
                                                            "? '' : artChoices.get(coverDesign.art) || "
                                                            'book.cover;\n'
                                                            '    const placement = coverDesign.placement '
                                                            "=== 'auto' && coverDesign.template === "
                                                            "'cinematic'\n"
                                                            "        ? 'bottom' : coverDesign.placement;\n"
                                                            '    front.dataset.coverTemplate = '
                                                            'coverDesign.template;\n'
                                                            '    front.dataset.placement = placement;\n'
                                                            '    back.dataset.coverTemplate = '
                                                            'coverDesign.template;\n'
                                                            '    '
                                                            'front.style.setProperty("--cover-title-size", '
                                                            'title.length > 60 ? "26px" : "34px");\n'
                                                            '    const frontContent = '
                                                            'front.firstElementChild;\n'
                                                            '    const backContent = '
                                                            'back.firstElementChild;\n'
                                                            "    frontContent.replaceChildren(node('h1', "
                                                            "title, 'cover-heading'), node('div', author, "
                                                            "'cover-author byline'));\n"
                                                            "    backContent.replaceChildren(node('h2', "
                                                            "title, 'cover-heading'), node('div', author, "
                                                            "'cover-author byline'));\n"
                                                            '    if (coverDesign.blurb.trim()) '
                                                            'backContent.insertBefore(\n'
                                                            "        node('p', coverDesign.blurb.trim(), "
                                                            "'cover-description'), "
                                                            'backContent.lastElementChild);\n'
                                                            '    if (image) {\n'
                                                            '        const frontArt = artwork(image, '
                                                            "'cover-art', '');\n"
                                                            "        if (placement === 'bottom' || "
                                                            "coverDesign.template === 'cinematic') "
                                                            'frontContent.prepend(frontArt);\n'
                                                            '        else '
                                                            'frontContent.insertBefore(frontArt, '
                                                            'frontContent.lastElementChild);\n'
                                                            '        backContent.prepend(artwork(image, '
                                                            "'cover-art', ''));\n"
                                                            '    }\n'
                                                            '    '
                                                            "titlePage.firstElementChild.replaceChildren(node('h1', "
                                                            "title), node('div', author, 'byline'));\n"
                                                            '}\n'
                                                            '\n'
                                                            'function syncCoverPanel() {\n'
                                                            '    const panel = '
                                                            "shell?.querySelector('.rr-cover-designer');\n"
                                                            '    if (!panel) return;\n'
                                                            '    for (const field of '
                                                            "panel.querySelectorAll('[data-cover-field]')) "
                                                            '{\n'
                                                            '        const key = '
                                                            'field.dataset.coverField;\n'
                                                            '        if (field.value !== coverDesign[key]) '
                                                            'field.value = coverDesign[key];\n'
                                                            "        if (key === 'title' || key === "
                                                            "'author') field.placeholder = key === 'title' "
                                                            '? book.title : book.author;\n'
                                                            '    }\n'
                                                            '    for (const button of '
                                                            "panel.querySelectorAll('[data-cover-view]')) "
                                                            '{\n'
                                                            '        const visible = '
                                                            "button.dataset.coverView === 'front' ? "
                                                            'current === 0 : current === last;\n'
                                                            "        button.setAttribute('aria-pressed', "
                                                            'String(visible));\n'
                                                            '    }\n'
                                                            '}\n'
                                                            '\n'
                                                            'function updateCover(changes, showBack = '
                                                            'false, reset = false) {\n'
                                                            '    coverDesign = normalizeCover(reset ? '
                                                            'coverDefaults : {...coverDesign, '
                                                            '...changes});\n'
                                                            '    try {\n'
                                                            '        if (coverKey) '
                                                            'localStorage.setItem(coverKey, '
                                                            'JSON.stringify(coverDesign));\n'
                                                            '    } catch (_) { /* Editing remains '
                                                            'available. */ }\n'
                                                            '    stopTurn();\n'
                                                            '    drawCovers();\n'
                                                            '    show(showBack ? last : 0);\n'
                                                            '}\n'
                                                            '\n'
                                                            'function coverFieldChanged(event) {\n'
                                                            '    const field = '
                                                            "event.target.closest('.rr-cover-designer "
                                                            "[data-cover-field]');\n"
                                                            '    if (!field || !bookHost?.isConnected) '
                                                            'return;\n'
                                                            "    if ((field.tagName === 'SELECT') !== "
                                                            "(event.type === 'change')) return;\n"
                                                            '    const key = field.dataset.coverField;\n'
                                                            '    updateCover({[key]: field.value}, key === '
                                                            "'blurb');\n"
                                                            '}\n'
                                                            "shell?.addEventListener('input', "
                                                            'coverFieldChanged, listenerOptions);\n'
                                                            "shell?.addEventListener('change', "
                                                            'coverFieldChanged, listenerOptions);\n'
                                                            "shell?.addEventListener('click', event => {\n"
                                                            '    if (!bookHost?.isConnected) return;\n'
                                                            '    if '
                                                            "(event.target.closest('.rr-cover-reset')) "
                                                            'updateCover({}, false, true);\n'
                                                            '    const target = '
                                                            "event.target.closest('.rr-cover-designer "
                                                            "[data-cover-view]');\n"
                                                            '    if (target) show(target.dataset.coverView '
                                                            "=== 'back' ? last : 0);\n"
                                                            '    if '
                                                            '(event.target.closest(\'[data-rr-tab="cover"]\')) '
                                                            'show(0);\n'
                                                            '}, listenerOptions);\n'
                                                            'drawCovers();\n'
                                                            'applyDesign();\n'
                                                            'compose();\n'
                                                            'show(0);')],
 'src/fable_realm/ui/assets/interface/book_preview_layout.html': [('</style>',
                                                                   '.rr-book-panels { height: 100%; }\n'
                                                                   '.rr-book-panels > [hidden] { display: '
                                                                   'none !important; }\n'
                                                                   '.rr-cover-designer.rr-tree {\n'
                                                                   '    grid-template-rows: minmax(85px, '
                                                                   '1fr) minmax(106px, 1.4fr) auto;\n'
                                                                   '    overflow: auto;\n'
                                                                   '}\n'
                                                                   '.rr-cover-fields {\n'
                                                                   '    display: grid;\n'
                                                                   '    grid-template-columns: '
                                                                   'repeat(auto-fit, minmax(min(150px, '
                                                                   '100%), 1fr));\n'
                                                                   '    align-content: start; gap: 8px '
                                                                   '10px;\n'
                                                                   '}\n'
                                                                   '.rr-cover-fields label { display: '
                                                                   'grid; min-width: 0; gap: 4px; }\n'
                                                                   '.rr-cover-fields .rr-cover-blurb { '
                                                                   'grid-column: 1 / -1; }\n'
                                                                   '.rr-cover-fields :is(input, select, '
                                                                   'textarea), .rr-cover-designer button '
                                                                   '{\n'
                                                                   '    min-width: 0; padding: 5px 7px; '
                                                                   'color: #d3dae2; background: #171d29;\n'
                                                                   '    border: 1px solid #575c68; '
                                                                   'border-radius: 3px; font: inherit;\n'
                                                                   '}\n'
                                                                   '.rr-cover-fields textarea { resize: '
                                                                   'vertical; }\n'
                                                                   '.rr-cover-designer button { color: '
                                                                   '#70dc86; cursor: pointer; }\n'
                                                                   '.rr-cover-designer button:hover { '
                                                                   'background: #293044; }\n'
                                                                   '.rr-cover-reset { align-self: end; }\n'
                                                                   '.rr-cover-preview > div { display: '
                                                                   'flex; flex-wrap: wrap; gap: 8px; }\n'
                                                                   '.rr-cover-preview '
                                                                   'button[aria-pressed="true"] { color: '
                                                                   '#e4e9ff; background: #292f79; '
                                                                   'border-color: #424a98; }\n'
                                                                   '</style>')],
 'src/fable_realm/ui/assets/interface/final_story.html': [('.st-key-rr_frame[data-rr-view="navigator"] '
                                                           '.st-key-rr_path { visibility: visible; }',
                                                           '.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"]) .st-key-rr_path { '
                                                           'visibility: visible; }'),
                                                          ('.st-key-rr_frame[data-rr-view="navigator"] '
                                                           '.st-key-fable-coauthor-workspace-reading-main '
                                                           '{ visibility: hidden; }',
                                                           '.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"]) '
                                                           '.st-key-fable-coauthor-workspace-reading-main '
                                                           '{ visibility: hidden; }'),
                                                          ('.st-key-rr_frame[data-rr-view="navigator"]:has(.bios-toggle[aria-expanded="true"]) '
                                                           '.st-key-rr_path {',
                                                           '.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"]):has(.bios-toggle[aria-expanded="true"]) '
                                                           '.st-key-rr_path {'),
                                                          ('.st-key-rr_frame[data-rr-view="navigator"]:has(.bios-toggle[aria-expanded="true"]) '
                                                           '.st-key-fable-coauthor-workspace-reading-main '
                                                           '{',
                                                           '.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"]):has(.bios-toggle[aria-expanded="true"]) '
                                                           '.st-key-fable-coauthor-workspace-reading-main '
                                                           '{')],
 'src/fable_realm/ui/assets/interface/reading_path.html': [('    if (navigator) navigator.inert = tab !== '
                                                            "'navigator' || setupOpen;",
                                                            '    if (navigator) navigator.inert = tab === '
                                                            "'home' || setupOpen;\n"
                                                            '    const bookPanel = '
                                                            "frame.querySelector('.rr-book-panels > "
                                                            ".rr-book-structure');\n"
                                                            '    const coverPanel = '
                                                            "frame.querySelector('.rr-book-panels > "
                                                            ".rr-cover-designer');\n"
                                                            '    if (bookPanel && bookPanel.hidden !== '
                                                            "(tab !== 'navigator')) bookPanel.hidden = tab "
                                                            "!== 'navigator';\n"
                                                            '    if (coverPanel && coverPanel.hidden !== '
                                                            "(tab !== 'cover')) coverPanel.hidden = tab "
                                                            "!== 'cover';"),
                                                           ("    for (const [tab, button] of [['home', "
                                                            "home], ['navigator', navigator]]) {",
                                                            '    const cover = '
                                                            'frame.querySelector(\'[data-tars-target="reading-cover"], '
                                                            '[data-rr-tab="cover"]\');\n'
                                                            "    for (const [tab, button] of [['home', "
                                                            "home], ['navigator', navigator], ['cover', "
                                                            'cover]]) {'),
                                                           ('    if (frame.rrBookMode !== book) {',
                                                            '    if (!book && cover) return;\n'
                                                            '    if (frame.rrBookMode !== book) {'),
                                                           ('        frame.dataset.rrView = book ? '
                                                            "'navigator' : 'home';",
                                                            '        if (!book || frame.dataset.rrView !== '
                                                            "'cover') frame.dataset.rrView = book ? "
                                                            "'navigator' : 'home';"),
                                                           ('        if (!button || button.dataset.rrTab) '
                                                            'continue;',
                                                            '        if (!button || '
                                                            'button.rrTabHandlerOwner === window) '
                                                            'continue;\n'
                                                            '        button.rrTabHandlerOwner = window;')],
 'src/fable_realm/ui/book_preview.py': [('            "image": images.get(image_id, ""),',
                                         '            "image": images.get(image_id, ""),\n'
                                         '            "imageKey": f"scene-art-{image_id}" if '
                                         'images.get(image_id) else "",'),
                                        ('    return _book_structure(chapters)',
                                         '    return \'<div class="rr-book-panels">\' + '
                                         '_book_structure(chapters) + _cover_designer(chapters) + '
                                         "'</div>'"),
                                        ('# MANUAL TESTS',
                                         'def _cover_designer(chapters):\n'
                                         '    choices = []\n'
                                         '    seen = set()\n'
                                         '    for chapter in chapters:\n'
                                         '        for scene in chapter["scenes"]:\n'
                                         '            key = scene["imageKey"]\n'
                                         '            if not key or key in seen:\n'
                                         '                continue\n'
                                         '            seen.add(key)\n'
                                         '            caption = chapter["label"] + " · " + scene["title"]\n'
                                         "            choices.append(f'<option "
                                         'value="{escape(key)}">{escape(caption)}</option>\')\n'
                                         '    template = read_ui_asset("cover_designer.html")\n'
                                         '    return template.replace("<!-- COVER_IMAGE_OPTIONS -->", '
                                         '"".join(choices), 1)\n'
                                         '\n'
                                         '\n'
                                         '# MANUAL TESTS\n'
                                         '# Select a cover template and image, then edit the cover title, '
                                         'author and back description.\n'
                                         '# Switch between front/back, reload to check project settings, '
                                         'and reset the cover.')],
 'src/fable_realm/ui/final_story_page.py': [('    tab_title = "STORY NAVIGATOR"',
                                             '    tabs = [("STORY NAVIGATOR", "reading-navigator")]'),
                                            ('        tab_title = "BOOK DESIGNER"',
                                             '        tabs = [("BOOK DESIGNER", "reading-navigator"), '
                                             '("COVER DESIGNER", "reading-cover")]'),
                                            ('home_tabs=[(tab_title, "reading-navigator")]',
                                             'home_tabs=tabs'),
                                            ('navigate chapters, adjust the page design and view book '
                                             'status."',
                                             'navigate chapters and adjust pages. Open COVER DESIGNER to '
                                             'edit the covers."')]}
new_files = {'src/fable_realm/ui/assets/interface/cover_designer.html': '<div class="rr-cover-designer rr-tree" '
                                                            'hidden>\n'
                                                            '    <section class="rr-bios-channel">\n'
                                                            '        <h3>COVER STYLE <span>BIOS // '
                                                            'CH_01</span></h3>\n'
                                                            '        <div class="rr-cover-fields">\n'
                                                            '            <label>Template\n'
                                                            '                <select '
                                                            'data-cover-field="template">\n'
                                                            '                    <option '
                                                            'value="classic">Classic</option>\n'
                                                            '                    <option '
                                                            'value="cinematic">Cinematic</option>\n'
                                                            '                    <option '
                                                            'value="enchanted">Enchanted</option>\n'
                                                            '                    <option '
                                                            'value="storybook">Storybook</option>\n'
                                                            '                    <option '
                                                            'value="minimalist">Minimalist</option>\n'
                                                            '                </select>\n'
                                                            '            </label>\n'
                                                            '            <label>Illustration\n'
                                                            '                <select '
                                                            'data-cover-field="art">\n'
                                                            '                    <option '
                                                            'value="auto">First available '
                                                            'illustration</option>\n'
                                                            '                    <option value="none">No '
                                                            'illustration</option>\n'
                                                            '                    <!-- COVER_IMAGE_OPTIONS '
                                                            '-->\n'
                                                            '                </select>\n'
                                                            '            </label>\n'
                                                            '            <label>Title placement\n'
                                                            '                <select '
                                                            'data-cover-field="placement">\n'
                                                            '                    <option '
                                                            'value="auto">Template default</option>\n'
                                                            '                    <option '
                                                            'value="top">Top</option>\n'
                                                            '                    <option '
                                                            'value="middle">Middle</option>\n'
                                                            '                    <option '
                                                            'value="bottom">Bottom</option>\n'
                                                            '                </select>\n'
                                                            '            </label>\n'
                                                            '            <button type="button" '
                                                            'class="rr-cover-reset">Reset cover</button>\n'
                                                            '        </div>\n'
                                                            '    </section>\n'
                                                            '    <section class="rr-bios-channel">\n'
                                                            '        <h3>COVER TEXT <span>BIOS // '
                                                            'CH_02</span></h3>\n'
                                                            '        <div class="rr-cover-fields">\n'
                                                            '            <label>Title <input type="text" '
                                                            'data-cover-field="title" '
                                                            'maxlength="120"></label>\n'
                                                            '            <label>Author <input type="text" '
                                                            'data-cover-field="author" '
                                                            'maxlength="80"></label>\n'
                                                            '            <label '
                                                            'class="rr-cover-blurb">Back cover '
                                                            'description\n'
                                                            '                <textarea '
                                                            'data-cover-field="blurb" rows="4" '
                                                            'maxlength="650"></textarea>\n'
                                                            '            </label>\n'
                                                            '        </div>\n'
                                                            '    </section>\n'
                                                            '    <section class="rr-bios-channel '
                                                            'rr-cover-preview">\n'
                                                            '        <h3>COVER PREVIEW <span>BIOS // '
                                                            'CH_03</span></h3>\n'
                                                            '        <div><button type="button" '
                                                            'data-cover-view="front">Front</button>\n'
                                                            '        <button type="button" '
                                                            'data-cover-view="back">Back</button></div>\n'
                                                            '    </section>\n'
                                                            '</div>\n'}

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
        data = content.encode("utf-8")
        if path.exists():
            if path.read_bytes() != data:
                raise SystemExit(f"Plik {name} juz istnieje i ma inna tresc. Przerwano bez zmian.")
        else:
            pending[path] = (None, data)
    if not pending:
        print("Patch jest juz wdrozony.")
        return
    backup=root / datetime.now().strftime("reading_room_09c_backup_%Y%m%d_%H%M%S_%f")
    for path in pending:
        if pending[path][0] is None:
            continue
        dest=backup/path.relative_to(root)
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(path,dest)
    done=[]
    try:
        for path,(old,data) in pending.items():
            current = path.read_bytes() if path.exists() else None
            if current != old:
                raise RuntimeError(f"Plik zmienil sie podczas instalacji: {path}")
            replace_file(path,data)
            done.append(path)
    except BaseException:
        for path in reversed(done):
            old = pending[path][0]
            if old is None:
                path.unlink()
            else:
                replace_file(path, old)
        raise
    print("OK - Reading Room 09C. Kopia:",backup)

if __name__=="__main__":
    main()

