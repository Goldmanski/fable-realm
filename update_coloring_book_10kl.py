"""Fable Realm - Coloring Book 10K and 10L."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/application/coloring_book_state.py': [('from uuid import uuid4\n',
                                                         'from uuid import uuid4\n'
                                                         'from datetime import datetime, timezone\n'),
                                                        ('from .coloring_publication import EXTRA_TEMPLATES, '
                                                         'validate_cover\n',
                                                         'from .coloring_publication import EXTRA_TEMPLATES, '
                                                         'validate_cover\n'
                                                         'from .coloring_layer_validation import '
                                                         'validate_color_layer\n'),
                                                        ('        elif operation == "activate_outline":',
                                                         '        elif operation == "save_coloring":\n'
                                                         '            variant_id = action.get("variant")\n'
                                                         '            if not any(item.get("id") == '
                                                         'variant_id for item in '
                                                         'page.get("outline_variants", [])):\n'
                                                         '                raise ValueError("This outline is '
                                                         'unavailable.")\n'
                                                         '            if page.get("active_outline") != '
                                                         'variant_id:\n'
                                                         '                raise ValueError("The active '
                                                         'outline changed. Reopen this page.")\n'
                                                         '            image = '
                                                         'validate_color_layer(action.get("image"))\n'
                                                         '            page.setdefault("color_layers", '
                                                         '{})[variant_id] = {\n'
                                                         '                "image": image, "updated_at": '
                                                         'datetime.now(timezone.utc).isoformat(),\n'
                                                         '            }\n'
                                                         '        elif operation == "activate_outline":')],
 'src/fable_realm/ui/assets/interface/coloring_book_layout.html': [('</style>',
                                                                    '.rr-coloring-workspace { height: 100%; '
                                                                    '}\n'
                                                                    '.rr-coloring-panel[hidden] { display: '
                                                                    'none !important; }\n'
                                                                    '.rr-color-palette { display: flex; '
                                                                    'flex-wrap: wrap; gap: 5px; }\n'
                                                                    '.rr-coloring-panel .rr-color-palette '
                                                                    'button { width: 30px; height: 30px; '
                                                                    'padding: 0; border: 1px solid #d5dbea; '
                                                                    '}\n'
                                                                    '.rr-coloring-panel .rr-quality-list { '
                                                                    'padding: 0; margin: 0; list-style: '
                                                                    'none; display: grid; gap: 6px; }\n'
                                                                    '.rr-coloring-panel .rr-quality-list li '
                                                                    '{ border-bottom: 1px solid #465069; '
                                                                    'padding-bottom: 6px; overflow-wrap: '
                                                                    'anywhere; }\n'
                                                                    '.rr-coloring-panel .rr-quality-list '
                                                                    'button { margin-left: 5px; }\n'
                                                                    '</style>')],
 'src/fable_realm/ui/assets/interface/final_story.html': [('.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"], '
                                                           '[data-rr-view="pages"]) .st-key-rr_path { '
                                                           'visibility: visible; }',
                                                           '.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"], '
                                                           '[data-rr-view="pages"], [data-rr-view="color"], '
                                                           '[data-rr-view="colorpublish"]) .st-key-rr_path { '
                                                           'visibility: visible; }'),
                                                          ('.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"], '
                                                           '[data-rr-view="pages"]) '
                                                           '.st-key-fable-coauthor-workspace-reading-main { '
                                                           'visibility: hidden; }',
                                                           '.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"], '
                                                           '[data-rr-view="pages"], [data-rr-view="color"], '
                                                           '[data-rr-view="colorpublish"]) '
                                                           '.st-key-fable-coauthor-workspace-reading-main { '
                                                           'visibility: hidden; }'),
                                                          ('.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"], '
                                                           '[data-rr-view="pages"]):has(.bios-toggle[aria-expanded="true"]) '
                                                           '.st-key-rr_path {',
                                                           '.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"], '
                                                           '[data-rr-view="pages"], [data-rr-view="color"], '
                                                           '[data-rr-view="colorpublish"]):has(.bios-toggle[aria-expanded="true"]) '
                                                           '.st-key-rr_path {'),
                                                          ('.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"], '
                                                           '[data-rr-view="pages"]):has(.bios-toggle[aria-expanded="true"]) '
                                                           '.st-key-fable-coauthor-workspace-reading-main {',
                                                           '.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"], '
                                                           '[data-rr-view="pages"], [data-rr-view="color"], '
                                                           '[data-rr-view="colorpublish"]):has(.bios-toggle[aria-expanded="true"]) '
                                                           '.st-key-fable-coauthor-workspace-reading-main '
                                                           '{')],
 'src/fable_realm/ui/assets/interface/reading_path.html': [('    if (terminal) terminal.inert = tab !== '
                                                            "'home' && !setupOpen;",
                                                            '    for (const panel of '
                                                            "frame.querySelectorAll('.rr-coloring-workspace "
                                                            "> [data-color-view]')) {\n"
                                                            '        panel.hidden = panel.dataset.colorView '
                                                            '!== tab;\n'
                                                            '    }\n'
                                                            '    if (terminal) terminal.inert = tab !== '
                                                            "'home' && !setupOpen;\n"
                                                            '    if (previousTab !== tab) '
                                                            'doc.dispatchEvent(new '
                                                            "CustomEvent('fable-color-tab', {detail: "
                                                            '{tab}}));'),
                                                           ("    for (const [tab, button] of [['home', "
                                                            "home], ['navigator', navigator], ['cover', "
                                                            "cover], ['publish', publish], ['pages', "
                                                            'coloringTab]]) {',
                                                            '    const coloringTools = '
                                                            'frame.querySelector(\'[data-tars-target="reading-color-tools"], '
                                                            '[data-rr-tab="color"]\');\n'
                                                            '    const coloringPublish = '
                                                            'frame.querySelector(\'[data-tars-target="reading-color-publish"], '
                                                            '[data-rr-tab="colorpublish"]\');\n'
                                                            "    for (const [tab, button] of [['home', "
                                                            "home], ['navigator', navigator], ['cover', "
                                                            "cover], ['publish', publish], ['pages', "
                                                            "coloringTab], ['color', coloringTools], "
                                                            "['colorpublish', coloringPublish]]) {")],
 'src/fable_realm/ui/coloring_book_frontend/index.html': [('</style>',
                                                           '.rr-color-canvas { max-width: 100%; max-height: '
                                                           '100%; width: auto; height: auto; object-fit: '
                                                           'contain; touch-action: none; cursor: crosshair; '
                                                           '}\n'
                                                           '#color-print-root { display: none; }\n'
                                                           '@media print {\n'
                                                           '    html, body { display: block !important; '
                                                           'margin: 0 !important; padding: 0 !important; '
                                                           'overflow: visible !important; height: auto '
                                                           '!important; background: white; '
                                                           'print-color-adjust: exact; '
                                                           '-webkit-print-color-adjust: exact; }\n'
                                                           '    body > :not(#color-print-root) { display: '
                                                           'none !important; }\n'
                                                           '    #color-print-root { display: block '
                                                           '!important; }\n'
                                                           '    #color-print-root .color-print-page { '
                                                           'position: relative; overflow: hidden; '
                                                           'box-sizing: border-box; break-after: page; '
                                                           'break-inside: avoid; background: white; color: '
                                                           'black; }\n'
                                                           '    #color-print-root '
                                                           '.color-print-page:last-child { break-after: '
                                                           'auto; }\n'
                                                           '    #color-print-root .color-print-inner { '
                                                           'display: flex; flex-direction: column; width: '
                                                           '100%; height: 100%; box-sizing: border-box; gap: '
                                                           '3mm; }\n'
                                                           '    #color-print-root .color-print-inner h1 { '
                                                           'font-size: 18pt; margin: 0; color: inherit; }\n'
                                                           '    #color-print-root .color-print-art { flex: '
                                                           '1; position: relative; min-height: 0; display: '
                                                           'flex; flex-direction: column; justify-content: '
                                                           'center; align-items: center; gap: 2mm; }\n'
                                                           '    #color-print-root .color-print-art > img { '
                                                           'max-width: 100%; min-height: 0; width: 100%; '
                                                           'flex: 1 1 0; object-fit: contain; }\n'
                                                           '    #color-print-root .color-print-art.framed { '
                                                           'border: .4mm solid #333; padding: 3mm; }\n'
                                                           '    #color-print-root .color-print-art '
                                                           '.reference-mini { position: absolute; width: '
                                                           '25%; height: 25%; flex: none; right: 2mm; top: '
                                                           '2mm; object-fit: contain; background: white; '
                                                           'border: .3mm solid black; }\n'
                                                           '    #color-print-root .color-print-text { '
                                                           'white-space: pre-wrap; overflow: hidden; '
                                                           'overflow-wrap: anywhere; line-height: 1.4; '
                                                           'max-height: 25%; }\n'
                                                           '    #color-print-root .color-print-text.full { '
                                                           'max-height: none; flex: 1; }\n'
                                                           '    #color-print-root .color-print-number { '
                                                           'position: absolute; bottom: 3mm; left: 0; right: '
                                                           '0; text-align: center; font: 9pt Georgia, serif; '
                                                           '}\n'
                                                           '    #color-print-root .color-print-extra { flex: '
                                                           '1; white-space: pre-wrap; text-align: center; '
                                                           'display: flex; flex-direction: column; '
                                                           'justify-content: center; overflow: hidden; }\n'
                                                           '    #color-print-root .color-print-swatches { '
                                                           'display: grid; grid-template-columns: '
                                                           'repeat(4,1fr); gap: 3mm; margin: 5mm auto; '
                                                           'width: 80%; }\n'
                                                           '    #color-print-root .color-print-swatches span '
                                                           '{ border: .3mm solid black; border-radius: 50%; '
                                                           'aspect-ratio: 1; }\n'
                                                           '    #color-print-root .color-cover-side { '
                                                           'position: absolute; display: flex; '
                                                           'flex-direction: column; text-align: center; '
                                                           'overflow: hidden; box-sizing: border-box; '
                                                           'padding: 8%; gap: 4mm; }\n'
                                                           '    #color-print-root .color-cover-side h1 { '
                                                           'font: bold 22pt Georgia,serif; color: inherit; '
                                                           '}\n'
                                                           '    #color-print-root .color-cover-side img { '
                                                           'flex: 1; min-height: 0; width: 100%; object-fit: '
                                                           'contain; }\n'
                                                           '    #color-print-root .color-cover-copy { '
                                                           'white-space: pre-wrap; overflow: hidden; font: '
                                                           '12pt Georgia, serif; }\n'
                                                           '}\n'
                                                           '</style>\n'
                                                           '<style id="color-print-size"></style>'),
                                                          ('<script src="workspace.js"></script>',
                                                           '<article id="color-print-root" '
                                                           'aria-label="Coloring book for '
                                                           'printing"></article>\n'
                                                           '<script src="workspace.js"></script>')],
 'src/fable_realm/ui/coloring_book_frontend/workspace.js': [('let openArchives = false;',
                                                             'let openArchives = false;\n'
                                                             'let publicationOptions = {colored:false, '
                                                             'dpi:300, spine:3, bleed:3};\n'
                                                             "let publicationStatus = '';\n"
                                                             'let publicationReport = [];'),
                                                            ('function request(op, fields = {}, control = '
                                                             'null) {\n'
                                                             "    if (['select', 'open', 'create', 'add', "
                                                             "'add_archive', 'add_extra', 'blank', "
                                                             "'duplicate'].includes(op)) {",
                                                             'function request(op, fields = {}, control = '
                                                             'null) {\n'
                                                             "    const changesPage = ['select', 'open', "
                                                             "'create', 'add', 'add_archive', 'add_extra', "
                                                             "'blank', 'duplicate', 'activate_outline', "
                                                             "'outline_save', 'remove'].includes(op);\n"
                                                             '    if (changesPage && colorSession?.dirty && '
                                                             "!host.confirm('This coloring has unsaved "
                                                             "changes. Continue without saving?')) return;\n"
                                                             '    if (changesPage && colorSession?.dirty) {\n'
                                                             '        colorSession = null;\n'
                                                             '        colorMode = false;\n'
                                                             '    }\n'
                                                             "    if (['select', 'open', 'create', 'add', "
                                                             "'add_archive', 'add_extra', 'blank', "
                                                             "'duplicate'].includes(op)) {"),
                                                            ('    const job = queue.jobs.find(item => '
                                                             "item.status === 'queued');\n"
                                                             '    if (!job) {',
                                                             '    const job = queue.jobs.find(item => '
                                                             "item.status === 'queued');\n"
                                                             '    if (job && colorSession?.dirty && '
                                                             'colorSession.page === job.page) {\n'
                                                             '        host.__fableColorQueue = null;\n'
                                                             "        request('queue_pause', {book: book.id, "
                                                             'queue: queue.id});\n'
                                                             "        colorStatus = 'Queue paused. Save the "
                                                             'coloring before generating a new outline for '
                                                             "this page.';\n"
                                                             '        renderColorPanel();\n'
                                                             '        return;\n'
                                                             '    }\n'
                                                             '    if (!job) {'),
                                                            ('    mounted.replaceChildren(status, '
                                                             'projectPanel(book));',
                                                             '    mounted.replaceChildren(status, '
                                                             'projectPanel(book));\n'
                                                             '    renderColorPanel();\n'
                                                             '    renderPublishingPanel();'),
                                                            ('    const design = applyPageDesign(book, '
                                                             'page);\n'
                                                             '    visual.replaceChildren();',
                                                             '    const design = applyPageDesign(book, '
                                                             'page);\n'
                                                             '    if (colorMode && colorSession && page && '
                                                             "colorSession.key === page.id + ':' + "
                                                             'page.active_outline) {\n'
                                                             '        updatePreviewModes(false, false);\n'
                                                             '        '
                                                             'visual.replaceChildren(colorSession.display);\n'
                                                             "        paper.classList.remove('empty');\n"
                                                             '        '
                                                             "own.getElementById('companion-paper').hidden = "
                                                             'true;\n'
                                                             '        '
                                                             "paper.classList.remove('has-companion');\n"
                                                             '        '
                                                             "own.getElementById('story-excerpt').hidden = "
                                                             'true;\n'
                                                             '        drawColorDisplay();\n'
                                                             '        '
                                                             "own.getElementById('caption').textContent = "
                                                             "colorSession.dirty ? 'Unsaved coloring' : "
                                                             "'Coloring studio';\n"
                                                             '        const index = '
                                                             'book.pages.indexOf(page);\n'
                                                             '        '
                                                             "own.getElementById('position').textContent = "
                                                             "(index + 1) + ' / ' + book.pages.length;\n"
                                                             '        '
                                                             "own.getElementById('previous').disabled = "
                                                             'index <= 0;\n'
                                                             "        own.getElementById('next').disabled = "
                                                             'index >= book.pages.length - 1;\n'
                                                             '        return;\n'
                                                             '    }\n'
                                                             '    if (colorMode && colorSession && page && '
                                                             "colorSession.key !== page.id + ':' + "
                                                             'page.active_outline) {\n'
                                                             '        colorMode = false;\n'
                                                             '        if (colorSession.dirty) colorStatus = '
                                                             "'Unsaved work remains on its original outline. "
                                                             "Reopen that variant to save it.';\n"
                                                             '    }\n'
                                                             '    visual.replaceChildren();'),
                                                            ('    if (coverView && book) { renderCover(); '
                                                             'return; }',
                                                             '    if (coverView && book) { colorMode = '
                                                             'false; renderCover(); return; }'),
                                                            ('    if (pending && data.ack === pending) {\n'
                                                             "        if (lastControl === 'art-settings' || "
                                                             "lastControl === 'art-reset') settingsDraft = "
                                                             'null;',
                                                             '    if (pending && data.ack === pending) {\n'
                                                             "        if (lastControl === 'color-save') {\n"
                                                             '            colorSaving = false;\n'
                                                             '            if (data.message) colorStatus = '
                                                             'data.message;\n'
                                                             '            else if (colorSession) {\n'
                                                             '                colorSession.dirty = false;\n'
                                                             "                colorStatus = 'Coloring "
                                                             "saved.';\n"
                                                             '            }\n'
                                                             '        }\n'
                                                             "        if (lastControl === 'art-settings' || "
                                                             "lastControl === 'art-reset') settingsDraft = "
                                                             'null;'),
                                                            ('    if (mounted === previous && panelChanged) '
                                                             'renderPanel();\n'
                                                             '    if (queueOwner()) {',
                                                             '    if (mounted === previous && panelChanged) '
                                                             'renderPanel();\n'
                                                             '    renderColorPanel();\n'
                                                             '    renderPublishingPanel();\n'
                                                             '    const exportRequest = '
                                                             'host.__colorPublication;\n'
                                                             '    if (exportRequest && exportRequest.scope '
                                                             '=== data.scope && exportRequest.request === '
                                                             'data.ack) {\n'
                                                             '        host.__colorPublication = null;\n'
                                                             '        if (data.message) {\n'
                                                             '            publicationStatus = data.message;\n'
                                                             '            renderPublishingPanel();\n'
                                                             '        } else {\n'
                                                             '            '
                                                             'performPublication(exportRequest.mode, '
                                                             'data.publication, '
                                                             'exportRequest.options).catch(error => {\n'
                                                             '                publicationStatus = '
                                                             "error.message || 'Could not prepare the "
                                                             "export.';\n"
                                                             '                renderPublishingPanel();\n'
                                                             '            });\n'
                                                             '        }\n'
                                                             '    }\n'
                                                             '    if (queueOwner()) {'),
                                                            ('const observer = new '
                                                             'MutationObserver(bindPanel);',
                                                             'let colorMode = false;\n'
                                                             'let colorSession = null;\n'
                                                             "let colorTool = 'fill';\n"
                                                             "let selectedColor = '#e6a845';\n"
                                                             'let colorSize = 12;\n'
                                                             'let clipBrush = true;\n'
                                                             "let paletteColors = ['#e6a845', '#d9635b', "
                                                             "'#a775bf', '#5978ba', '#4b9e8a', '#a5b35d', "
                                                             "'#a87455', '#383b4a'];\n"
                                                             "let colorStatus = '';\n"
                                                             'let colorSaving = false;\n'
                                                             'let colorLoadingToken = 0;\n'
                                                             '\n'
                                                             'function setColorStatus(value) {\n'
                                                             '    colorStatus = value;\n'
                                                             '    renderColorPanel();\n'
                                                             '}\n'
                                                             '\n'
                                                             'function loadImage(source) {\n'
                                                             '    return new Promise((resolve, reject) => {\n'
                                                             '        const image = new Image();\n'
                                                             '        image.onload = () => resolve(image);\n'
                                                             '        image.onerror = () => reject(new '
                                                             "Error('Could not load the illustration.'));\n"
                                                             '        image.src = source;\n'
                                                             '    });\n'
                                                             '}\n'
                                                             '\n'
                                                             'function createCanvas(width, height) {\n'
                                                             '    const canvas = '
                                                             "own.createElement('canvas');\n"
                                                             '    canvas.width = width;\n'
                                                             '    canvas.height = height;\n'
                                                             '    return canvas;\n'
                                                             '}\n'
                                                             '\n'
                                                             'async function openColorCanvas() {\n'
                                                             '    const page = selectedPage();\n'
                                                             '    if (!page?.active_outline || '
                                                             "!data.outlineImage) throw new Error('Save an "
                                                             "outline first.');\n"
                                                             "    const key = page.id + ':' + "
                                                             'page.active_outline;\n'
                                                             '    if (colorSession?.dirty && '
                                                             'colorSession.key !== key &&\n'
                                                             "        !host.confirm('This coloring has "
                                                             'unsaved changes. Discard them and open another '
                                                             "outline?')) {\n"
                                                             '        colorMode = false;\n'
                                                             '        renderColorPanel();\n'
                                                             '        return;\n'
                                                             '    }\n'
                                                             '    if (colorSession?.key === key) {\n'
                                                             '        renderPreview();\n'
                                                             '        renderColorPanel();\n'
                                                             '        return;\n'
                                                             '    }\n'
                                                             '    const token = ++colorLoadingToken;\n'
                                                             '    const image = await '
                                                             'loadImage(data.outlineImage);\n'
                                                             '    const scale = Math.min(1, 1200 / '
                                                             'Math.max(image.naturalWidth, '
                                                             'image.naturalHeight));\n'
                                                             '    const width = Math.max(1, '
                                                             'Math.round(image.naturalWidth * scale));\n'
                                                             '    const height = Math.max(1, '
                                                             'Math.round(image.naturalHeight * scale));\n'
                                                             '    const base = createCanvas(width, height);\n'
                                                             '    const paint = createCanvas(width, '
                                                             'height);\n'
                                                             '    const display = createCanvas(width, '
                                                             'height);\n'
                                                             "    base.getContext('2d').drawImage(image, 0, "
                                                             '0, width, height);\n'
                                                             "    const pixels = base.getContext('2d', "
                                                             '{willReadFrequently:true}).getImageData(0, 0, '
                                                             'width, height).data;\n'
                                                             '    const barriers = new Uint8Array(width * '
                                                             'height);\n'
                                                             '    for (let index = 0; index < '
                                                             'barriers.length; index++) {\n'
                                                             '        const offset = index * 4;\n'
                                                             '        const alpha = pixels[offset + 3] / '
                                                             '255;\n'
                                                             '        const luminance = (pixels[offset] * '
                                                             '.299 + pixels[offset + 1] * .587 + '
                                                             'pixels[offset + 2] * .114) * alpha + 255 * (1 '
                                                             '- alpha);\n'
                                                             '        barriers[index] = luminance < 155 ? 1 '
                                                             ': 0;\n'
                                                             '    }\n'
                                                             '    const saved = '
                                                             'page.color_layers?.[page.active_outline];\n'
                                                             '    if (saved?.image) {\n'
                                                             '        const layer = await '
                                                             'loadImage(saved.image);\n'
                                                             '        if (layer.naturalWidth !== width || '
                                                             'layer.naturalHeight !== height) {\n'
                                                             "            throw new Error('Saved coloring "
                                                             "dimensions do not match this outline.');\n"
                                                             '        }\n'
                                                             '        '
                                                             "paint.getContext('2d').drawImage(layer, 0, "
                                                             '0);\n'
                                                             '    }\n'
                                                             '    if (token !== colorLoadingToken || '
                                                             'selectedPage()?.id !== page.id || '
                                                             'selectedPage()?.active_outline !== '
                                                             'page.active_outline) return;\n'
                                                             "    display.className = 'rr-color-canvas';\n"
                                                             "    display.setAttribute('aria-label', "
                                                             "'Coloring canvas. Choose a tool and color in "
                                                             "TARS.');\n"
                                                             '    display.tabIndex = 0;\n'
                                                             '    colorSession = {\n'
                                                             '        key, page: page.id, variant: '
                                                             'page.active_outline, width, height, base, '
                                                             'paint, display, barriers,\n'
                                                             '        history: [], historyIndex: -1, dirty: '
                                                             'false, drawing: null,\n'
                                                             '    };\n'
                                                             '    addColorHistory(false);\n'
                                                             '    attachCanvasEvents(display);\n'
                                                             "    colorStatus = saved?.image ? 'Saved "
                                                             "coloring loaded.' : 'Ready to color.';\n"
                                                             '    renderPreview();\n'
                                                             '    renderColorPanel();\n'
                                                             '}\n'
                                                             '\n'
                                                             'function drawColorDisplay() {\n'
                                                             '    if (!colorSession) return;\n'
                                                             '    const {display, base, paint, width, '
                                                             'height} = colorSession;\n'
                                                             "    const ctx = display.getContext('2d');\n"
                                                             '    ctx.clearRect(0, 0, width, height);\n'
                                                             "    ctx.fillStyle = '#ffffff';\n"
                                                             '    ctx.fillRect(0, 0, width, height);\n'
                                                             '    ctx.drawImage(paint, 0, 0);\n'
                                                             '    ctx.globalCompositeOperation = '
                                                             "'multiply';\n"
                                                             '    ctx.drawImage(base, 0, 0);\n'
                                                             '    ctx.globalCompositeOperation = '
                                                             "'source-over';\n"
                                                             '}\n'
                                                             '\n'
                                                             'function connectedArea(x, y) {\n'
                                                             '    const {width, height, barriers} = '
                                                             'colorSession;\n'
                                                             '    x = Math.floor(x);\n'
                                                             '    y = Math.floor(y);\n'
                                                             '    if (x < 0 || y < 0 || x >= width || y >= '
                                                             'height) return null;\n'
                                                             '    const start = y * width + x;\n'
                                                             '    if (barriers[start]) return null;\n'
                                                             '    const seen = new Uint8Array(width * '
                                                             'height);\n'
                                                             '    const queue = new Int32Array(width * '
                                                             'height);\n'
                                                             '    let read = 0, write = 0;\n'
                                                             '    seen[start] = 1;\n'
                                                             '    queue[write++] = start;\n'
                                                             '    while (read < write) {\n'
                                                             '        const point = queue[read++];\n'
                                                             '        const px = point % width;\n'
                                                             '        const py = Math.floor(point / width);\n'
                                                             '        const neighbors = [];\n'
                                                             '        if (px) neighbors.push(point - 1);\n'
                                                             '        if (px + 1 < width) '
                                                             'neighbors.push(point + 1);\n'
                                                             '        if (py) neighbors.push(point - '
                                                             'width);\n'
                                                             '        if (py + 1 < height) '
                                                             'neighbors.push(point + width);\n'
                                                             '        for (const next of neighbors) {\n'
                                                             '            if (!seen[next] && '
                                                             '!barriers[next]) {\n'
                                                             '                seen[next] = 1;\n'
                                                             '                queue[write++] = next;\n'
                                                             '            }\n'
                                                             '        }\n'
                                                             '    }\n'
                                                             '    return seen;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function maskCanvas(area) {\n'
                                                             '    const {width, height} = colorSession;\n'
                                                             '    const mask = createCanvas(width, height);\n'
                                                             "    const ctx = mask.getContext('2d');\n"
                                                             '    const pixels = ctx.createImageData(width, '
                                                             'height);\n'
                                                             '    for (let index = 0; index < area.length; '
                                                             'index++) {\n'
                                                             '        if (area[index]) pixels.data[index * 4 '
                                                             '+ 3] = 255;\n'
                                                             '    }\n'
                                                             '    ctx.putImageData(pixels, 0, 0);\n'
                                                             '    return mask;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function fillArea(x, y) {\n'
                                                             '    const region = connectedArea(x, y);\n'
                                                             '    if (!region) return;\n'
                                                             '    const {width, height, paint} = '
                                                             'colorSession;\n'
                                                             '    const canvas = createCanvas(width, '
                                                             'height);\n'
                                                             "    const ctx = canvas.getContext('2d');\n"
                                                             '    ctx.fillStyle = selectedColor;\n'
                                                             '    ctx.fillRect(0, 0, width, height);\n'
                                                             '    ctx.globalCompositeOperation = '
                                                             "'destination-in';\n"
                                                             '    ctx.drawImage(maskCanvas(region), 0, 0);\n'
                                                             "    paint.getContext('2d').drawImage(canvas, "
                                                             '0, 0);\n'
                                                             '    addColorHistory(true);\n'
                                                             '    drawColorDisplay();\n'
                                                             '    renderColorPanel();\n'
                                                             '}\n'
                                                             '\n'
                                                             'function addColorHistory(changed) {\n'
                                                             '    const {paint, width, height} = '
                                                             'colorSession;\n'
                                                             "    const image = paint.getContext('2d', "
                                                             '{willReadFrequently:true}).getImageData(0, 0, '
                                                             'width, height);\n'
                                                             '    colorSession.history = '
                                                             'colorSession.history.slice(0, '
                                                             'colorSession.historyIndex + 1);\n'
                                                             '    colorSession.history.push(image);\n'
                                                             '    if (colorSession.history.length > 8) '
                                                             'colorSession.history.shift();\n'
                                                             '    colorSession.historyIndex = '
                                                             'colorSession.history.length - 1;\n'
                                                             '    if (changed) colorSession.dirty = true;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function colorUndo(direction) {\n'
                                                             '    if (!colorSession || colorSaving) return;\n'
                                                             '    const index = colorSession.historyIndex + '
                                                             'direction;\n'
                                                             '    if (index < 0 || index >= '
                                                             'colorSession.history.length) return;\n'
                                                             '    colorSession.historyIndex = index;\n'
                                                             '    '
                                                             "colorSession.paint.getContext('2d').putImageData(colorSession.history[index], "
                                                             '0, 0);\n'
                                                             '    colorSession.dirty = true;\n'
                                                             '    drawColorDisplay();\n'
                                                             '    renderColorPanel();\n'
                                                             '}\n'
                                                             '\n'
                                                             'function clearColor() {\n'
                                                             '    if (!colorSession || colorSaving) return;\n'
                                                             '    '
                                                             "colorSession.paint.getContext('2d').clearRect(0, "
                                                             '0, colorSession.width, colorSession.height);\n'
                                                             '    addColorHistory(true);\n'
                                                             '    drawColorDisplay();\n'
                                                             '    renderColorPanel();\n'
                                                             '}\n'
                                                             '\n'
                                                             'function canvasPoint(event, canvas) {\n'
                                                             '    const rect = '
                                                             'canvas.getBoundingClientRect();\n'
                                                             '    return {x:(event.clientX - rect.left) * '
                                                             'canvas.width / rect.width,\n'
                                                             '            y:(event.clientY - rect.top) * '
                                                             'canvas.height / rect.height};\n'
                                                             '}\n'
                                                             '\n'
                                                             'function drawSegment(x, y) {\n'
                                                             '    const {drawing, paint, width, height} = '
                                                             'colorSession;\n'
                                                             '    const temporary = createCanvas(width, '
                                                             'height);\n'
                                                             "    const ctx = temporary.getContext('2d');\n"
                                                             '    ctx.strokeStyle = selectedColor;\n'
                                                             '    ctx.fillStyle = selectedColor;\n'
                                                             '    ctx.lineWidth = colorSize * width / 1000;\n'
                                                             "    ctx.lineCap = 'round';\n"
                                                             "    ctx.lineJoin = 'round';\n"
                                                             "    if (colorTool === 'pencil') "
                                                             'ctx.globalAlpha = .5;\n'
                                                             "    if (colorTool === 'brush') ctx.globalAlpha "
                                                             '= .32;\n'
                                                             '    ctx.beginPath();\n'
                                                             '    ctx.moveTo(drawing.x, drawing.y);\n'
                                                             '    ctx.lineTo(x, y);\n'
                                                             '    if (drawing.x === x && drawing.y === y) '
                                                             'ctx.lineTo(x + .01, y + .01);\n'
                                                             '    ctx.stroke();\n'
                                                             '    if (drawing.mask) {\n'
                                                             '        ctx.globalCompositeOperation = '
                                                             "'destination-in';\n"
                                                             '        ctx.globalAlpha = 1;\n'
                                                             '        ctx.drawImage(drawing.mask, 0, 0);\n'
                                                             '    }\n'
                                                             "    const target = paint.getContext('2d');\n"
                                                             '    target.globalCompositeOperation = '
                                                             "colorTool === 'eraser' ? 'destination-out' : "
                                                             "'source-over';\n"
                                                             '    target.drawImage(temporary, 0, 0);\n'
                                                             '    target.globalCompositeOperation = '
                                                             "'source-over';\n"
                                                             '    drawing.x = x;\n'
                                                             '    drawing.y = y;\n'
                                                             '    drawColorDisplay();\n'
                                                             '}\n'
                                                             '\n'
                                                             'function attachCanvasEvents(canvas) {\n'
                                                             "    canvas.addEventListener('pointerdown', "
                                                             'event => {\n'
                                                             '        if (!colorSession || colorSaving || '
                                                             'event.button !== 0) return;\n'
                                                             '        event.preventDefault();\n'
                                                             '        const point = canvasPoint(event, '
                                                             'canvas);\n'
                                                             "        if (colorTool === 'eyedropper') {\n"
                                                             '            const x = Math.max(0, '
                                                             'Math.min(canvas.width - 1, '
                                                             'Math.floor(point.x)));\n'
                                                             '            const y = Math.max(0, '
                                                             'Math.min(canvas.height - 1, '
                                                             'Math.floor(point.y)));\n'
                                                             '            const pixel = '
                                                             "canvas.getContext('2d').getImageData(x, y, 1, "
                                                             '1).data;\n'
                                                             "            selectedColor = '#' + "
                                                             'Array.from(pixel.slice(0,3), value => '
                                                             'value.toString(16).padStart(2, '
                                                             "'0')).join('');\n"
                                                             '            renderColorPanel();\n'
                                                             '            return;\n'
                                                             '        }\n'
                                                             "        if (colorTool === 'fill') { "
                                                             'fillArea(point.x, point.y); return; }\n'
                                                             '        let mask = null;\n'
                                                             '        if (clipBrush) {\n'
                                                             '            const area = '
                                                             'connectedArea(point.x, point.y);\n'
                                                             '            if (!area) return;\n'
                                                             '            mask = maskCanvas(area);\n'
                                                             '        }\n'
                                                             '        colorSession.drawing = {x:point.x, '
                                                             'y:point.y, mask};\n'
                                                             '        '
                                                             'canvas.setPointerCapture(event.pointerId);\n'
                                                             '        drawSegment(point.x, point.y);\n'
                                                             '    });\n'
                                                             "    canvas.addEventListener('pointermove', "
                                                             'event => {\n'
                                                             '        if (!colorSession?.drawing || '
                                                             '!canvas.hasPointerCapture(event.pointerId)) '
                                                             'return;\n'
                                                             '        const point = canvasPoint(event, '
                                                             'canvas);\n'
                                                             '        drawSegment(point.x, point.y);\n'
                                                             '    });\n'
                                                             '    const finish = event => {\n'
                                                             '        if (!colorSession?.drawing) return;\n'
                                                             '        colorSession.drawing = null;\n'
                                                             '        if '
                                                             '(canvas.hasPointerCapture(event.pointerId)) '
                                                             'canvas.releasePointerCapture(event.pointerId);\n'
                                                             '        addColorHistory(true);\n'
                                                             '        renderColorPanel();\n'
                                                             '    };\n'
                                                             "    canvas.addEventListener('pointerup', "
                                                             'finish);\n'
                                                             "    canvas.addEventListener('pointercancel', "
                                                             'finish);\n'
                                                             '}\n'
                                                             '\n'
                                                             'function saveColor(control) {\n'
                                                             '    if (!colorSession || colorSaving) return;\n'
                                                             '    const page = selectedPage();\n'
                                                             '    if (!page || page.id !== colorSession.page '
                                                             '|| page.active_outline !== '
                                                             'colorSession.variant) return;\n'
                                                             '    const image = '
                                                             "colorSession.paint.toDataURL('image/png');\n"
                                                             "    if (pending) { setColorStatus('Wait for "
                                                             "the current action to finish.'); return; }\n"
                                                             '    colorSaving = true;\n'
                                                             "    request('save_coloring', {page: page.id, "
                                                             'variant: page.active_outline, image}, '
                                                             'control);\n'
                                                             "    setColorStatus('Saving coloring…');\n"
                                                             '}\n'
                                                             '\n'
                                                             'function downloadColored() {\n'
                                                             '    if (!colorSession) return;\n'
                                                             '    colorSession.display.toBlob(blob => {\n'
                                                             "        if (!blob) { setColorStatus('Could not "
                                                             "create PNG.'); return; }\n"
                                                             '        downloadBlob(blob, '
                                                             'safeFilename(selectedPage()?.title || '
                                                             "'coloring') + '.png');\n"
                                                             "    }, 'image/png');\n"
                                                             '}\n'
                                                             '\n'
                                                             'async function extractPalette() {\n'
                                                             '    try {\n'
                                                             '        const image = await '
                                                             'loadImage(data.image);\n'
                                                             '        const sample = createCanvas(64, 64);\n'
                                                             "        const ctx = sample.getContext('2d', "
                                                             '{willReadFrequently:true});\n'
                                                             '        ctx.drawImage(image, 0, 0, 64, 64);\n'
                                                             '        const pixels = ctx.getImageData(0, 0, '
                                                             '64, 64).data;\n'
                                                             '        const counts = new Map();\n'
                                                             '        for (let index = 0; index < '
                                                             'pixels.length; index += 4) {\n'
                                                             "            const color = '#' + "
                                                             '[pixels[index], pixels[index + 1], '
                                                             'pixels[index + 2]]\n'
                                                             '                .map(value => Math.min(255, '
                                                             'Math.floor(value / 32) * 32 + '
                                                             "16).toString(16).padStart(2, '0')).join('');\n"
                                                             '            counts.set(color, '
                                                             '(counts.get(color) || 0) + 1);\n'
                                                             '        }\n'
                                                             '        paletteColors = [...counts].sort((a,b) '
                                                             '=> b[1] - a[1]).slice(0, 8).map(([color]) => '
                                                             'color);\n'
                                                             "        setColorStatus('Palette sampled from "
                                                             "the original.');\n"
                                                             "    } catch (_) { setColorStatus('Could not "
                                                             "sample colors from the original.'); }\n"
                                                             '}\n'
                                                             '\n'
                                                             'function coloringPanel() {\n'
                                                             "    const panel = section('Coloring studio');\n"
                                                             '    const page = selectedPage();\n'
                                                             '    if (!page?.active_outline || '
                                                             '!data.outlineImage) {\n'
                                                             "        panel.append(node('p', 'Select a page "
                                                             "with a saved outline to start coloring.'));\n"
                                                             '        return panel;\n'
                                                             '    }\n'
                                                             "    const current = page.id + ':' + "
                                                             'page.active_outline;\n'
                                                             '    const active = colorSession?.key === '
                                                             'current && colorMode;\n'
                                                             "    const actions = node('div', '', "
                                                             "'rr-coloring-actions');\n"
                                                             '    actions.append(actionButton(active ? '
                                                             "'Return to page design' : 'Start coloring', "
                                                             "'color-start', () => {\n"
                                                             '        if (active) {\n'
                                                             '            colorMode = false;\n'
                                                             '            renderPreview();\n'
                                                             '            renderColorPanel();\n'
                                                             '        } else {\n'
                                                             "            coverView = '';\n"
                                                             '            colorMode = true;\n'
                                                             '            openColorCanvas().catch(error => '
                                                             'setColorStatus(error.message));\n'
                                                             '        }\n'
                                                             '    }));\n'
                                                             '    if (active) {\n'
                                                             '        const [toolLabel, tools] = '
                                                             "dropdown('Tool', [\n"
                                                             "            ['fill', 'Fill'], ['pencil', "
                                                             "'Pencil'], ['marker', 'Marker'],\n"
                                                             "            ['brush', 'Brush'], ['eraser', "
                                                             "'Eraser'], ['eyedropper', 'Eyedropper'],\n"
                                                             '        ], colorTool);\n'
                                                             "        tools.addEventListener('change', () => "
                                                             '{ colorTool = tools.value; });\n'
                                                             "        const colorLabel = node('label', "
                                                             "'Color');\n"
                                                             "        const color = node('input');\n"
                                                             "        color.type = 'color';\n"
                                                             '        color.value = selectedColor;\n'
                                                             "        color.addEventListener('input', () => "
                                                             '{ selectedColor = color.value; });\n'
                                                             '        colorLabel.append(color);\n'
                                                             "        const sizeLabel = node('label', 'Brush "
                                                             "size');\n"
                                                             "        const size = node('input');\n"
                                                             "        size.type = 'range';\n"
                                                             "        size.min = '1';\n"
                                                             "        size.max = '70';\n"
                                                             '        size.value = colorSize;\n'
                                                             "        size.setAttribute('aria-label', 'Brush "
                                                             "size');\n"
                                                             "        size.addEventListener('input', () => { "
                                                             'colorSize = Number(size.value); });\n'
                                                             '        sizeLabel.append(size);\n'
                                                             "        const clip = node('label', '', "
                                                             "'rr-coloring-choice');\n"
                                                             "        const checkbox = node('input');\n"
                                                             "        checkbox.type = 'checkbox';\n"
                                                             '        checkbox.checked = clipBrush;\n'
                                                             "        checkbox.addEventListener('change', () "
                                                             '=> { clipBrush = checkbox.checked; });\n'
                                                             "        clip.append(checkbox, node('span', "
                                                             "'Keep strokes in the starting area'));\n"
                                                             "        const palette = node('div', '', "
                                                             "'rr-color-palette');\n"
                                                             '        for (const swatch of paletteColors) {\n'
                                                             "            const button = node('button');\n"
                                                             "            button.type = 'button';\n"
                                                             '            button.style.backgroundColor = '
                                                             'swatch;\n'
                                                             "            button.setAttribute('aria-label', "
                                                             "'Select color ' + swatch);\n"
                                                             "            button.addEventListener('click', "
                                                             '() => { selectedColor = swatch; color.value = '
                                                             'swatch; });\n'
                                                             '            palette.append(button);\n'
                                                             '        }\n'
                                                             '        panel.append(toolLabel, colorLabel, '
                                                             'sizeLabel, clip, palette);\n'
                                                             "        const operations = node('div', '', "
                                                             "'rr-coloring-actions');\n"
                                                             '        operations.append(\n'
                                                             "            actionButton('Undo', 'color-undo', "
                                                             '() => colorUndo(-1), colorSession.historyIndex '
                                                             '<= 0),\n'
                                                             "            actionButton('Redo', 'color-redo', "
                                                             '() => colorUndo(1), colorSession.historyIndex '
                                                             '>= colorSession.history.length - 1),\n'
                                                             "            actionButton('Clear colors', "
                                                             "'color-clear', () => clearColor()),\n"
                                                             "            actionButton('Save coloring', "
                                                             "'color-save', control => saveColor(control), "
                                                             '!colorSession.dirty),\n'
                                                             "            actionButton('Download colored "
                                                             "PNG', 'color-download', () => "
                                                             'downloadColored()),\n'
                                                             '        );\n'
                                                             '        panel.append(operations);\n'
                                                             '        if (data.image) '
                                                             "panel.append(actionButton('Palette from "
                                                             "original', 'color-palette', () => "
                                                             'extractPalette()));\n'
                                                             '    }\n'
                                                             '    panel.append(actions);\n'
                                                             "    const status = node('p', colorStatus, "
                                                             "'rr-coloring-status');\n"
                                                             "    status.setAttribute('role', 'status');\n"
                                                             '    panel.append(status);\n'
                                                             '    return panel;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function renderColorPanel() {\n'
                                                             '    if (!data) return;\n'
                                                             '    const target = '
                                                             'shell.querySelector(\'.rr-coloring-tools[data-coloring-scope="\' '
                                                             '+ data.scope + \'"]\');\n'
                                                             '    if (!target) return;\n'
                                                             '    target.replaceChildren(coloringPanel());\n'
                                                             '}\n'
                                                             '\n'
                                                             'const publishEncoder = new TextEncoder();\n'
                                                             'const crcTable = Uint32Array.from({length: '
                                                             '256}, (_, index) => {\n'
                                                             '    let value = index;\n'
                                                             '    for (let bit = 0; bit < 8; bit++) {\n'
                                                             '        value = (value >>> 1) ^ ((value & 1) ? '
                                                             '0xedb88320 : 0);\n'
                                                             '    }\n'
                                                             '    return value;\n'
                                                             '});\n'
                                                             '\n'
                                                             'function publicationZip(entries, type) {\n'
                                                             '    const body = [];\n'
                                                             '    const directory = [];\n'
                                                             '    let offset = 0;\n'
                                                             '    let directoryLength = 0;\n'
                                                             '    if (entries.length >= 65535) throw new '
                                                             "Error('Too many files in this archive.');\n"
                                                             '    for (const [path, content] of entries) {\n'
                                                             '        const name = '
                                                             'publishEncoder.encode(path);\n'
                                                             '        const data = typeof content === '
                                                             "'string' ? publishEncoder.encode(content) : "
                                                             'content;\n'
                                                             '        let crc = 0xffffffff;\n'
                                                             '        for (const byte of data) crc = (crc '
                                                             '>>> 8) ^ crcTable[(crc ^ byte) & 255];\n'
                                                             '        crc = (crc ^ 0xffffffff) >>> 0;\n'
                                                             '        const local = new DataView(new '
                                                             'ArrayBuffer(30));\n'
                                                             '        const central = new DataView(new '
                                                             'ArrayBuffer(46));\n'
                                                             '        local.setUint32(0, 0x04034b50, true);\n'
                                                             '        central.setUint32(0, 0x02014b50, '
                                                             'true);\n'
                                                             '        central.setUint16(4, 20, true);\n'
                                                             '        for (const [header, start] of [[local, '
                                                             '4], [central, 6]]) {\n'
                                                             '            header.setUint16(start, 10, '
                                                             'true);\n'
                                                             '            header.setUint16(start + 2, 0x800, '
                                                             'true);\n'
                                                             '            header.setUint16(start + 8, 33, '
                                                             'true);\n'
                                                             '            header.setUint32(start + 10, crc, '
                                                             'true);\n'
                                                             '            header.setUint32(start + 14, '
                                                             'data.length, true);\n'
                                                             '            header.setUint32(start + 18, '
                                                             'data.length, true);\n'
                                                             '            header.setUint16(start + 22, '
                                                             'name.length, true);\n'
                                                             '        }\n'
                                                             '        central.setUint32(42, offset, true);\n'
                                                             '        body.push(local.buffer, name, data);\n'
                                                             '        directory.push(central.buffer, name);\n'
                                                             '        offset += 30 + name.length + '
                                                             'data.length;\n'
                                                             '        directoryLength += 46 + name.length;\n'
                                                             '        if (offset + directoryLength >= '
                                                             "0xffffffff) throw new Error('This archive is "
                                                             "too large.');\n"
                                                             '    }\n'
                                                             '    const end = new DataView(new '
                                                             'ArrayBuffer(22));\n'
                                                             '    end.setUint32(0, 0x06054b50, true);\n'
                                                             '    end.setUint16(8, entries.length, true);\n'
                                                             '    end.setUint16(10, entries.length, true);\n'
                                                             '    end.setUint32(12, directoryLength, true);\n'
                                                             '    end.setUint32(16, offset, true);\n'
                                                             '    return new Blob([...body, ...directory, '
                                                             'end.buffer], {type});\n'
                                                             '}\n'
                                                             '\n'
                                                             '\n'
                                                             'function publishingPanel() {\n'
                                                             "    const panel = section('Publishing "
                                                             "Center');\n"
                                                             '    const book = activeBook();\n'
                                                             '    if (!book) {\n'
                                                             "        panel.append(node('p', 'Create or open "
                                                             "a coloring book first.'));\n"
                                                             '        return panel;\n'
                                                             '    }\n'
                                                             '    const included = book.pages.filter(page => '
                                                             'page.included);\n'
                                                             '    const outlined = included.filter(page => '
                                                             'page.active_outline).length;\n'
                                                             "    panel.append(node('p', included.length + ' "
                                                             "included pages · ' + outlined + ' saved "
                                                             "outlines'));\n"
                                                             "    const settings = node('fieldset');\n"
                                                             "    settings.append(node('legend', 'Export "
                                                             "settings'));\n"
                                                             '    const [optionLabel, option] = '
                                                             "dropdown('Artwork', [\n"
                                                             "        ['outline', 'Saved outlines'], "
                                                             "['colored', 'Saved colored versions when "
                                                             "available'],\n"
                                                             "    ], publicationOptions.colored ? 'colored' "
                                                             ": 'outline');\n"
                                                             "    option.addEventListener('change', () => { "
                                                             'publicationOptions.colored = option.value === '
                                                             "'colored'; });\n"
                                                             '    settings.append(optionLabel);\n'
                                                             '    for (const [key, title, min, max, step] of '
                                                             '[\n'
                                                             "        ['dpi', 'Target DPI', 72, 600, 1],\n"
                                                             "        ['spine', 'Cover spine (mm)', 0.5, "
                                                             '100, .1],\n'
                                                             "        ['bleed', 'Cover bleed (mm)', 0, 10, "
                                                             '.1],\n'
                                                             '    ]) {\n'
                                                             "        const label = node('label', title);\n"
                                                             "        const input = node('input');\n"
                                                             "        input.type = 'number';\n"
                                                             '        input.min = String(min);\n'
                                                             '        input.max = String(max);\n'
                                                             '        input.step = String(step);\n'
                                                             '        input.value = '
                                                             'String(publicationOptions[key]);\n'
                                                             "        input.setAttribute('aria-label', "
                                                             'title);\n'
                                                             "        input.addEventListener('input', () => "
                                                             '{\n'
                                                             '            if (input.validity.valid && '
                                                             "input.value !== '') publicationOptions[key] = "
                                                             'Number(input.value);\n'
                                                             '        });\n'
                                                             '        label.append(input);\n'
                                                             '        settings.append(label);\n'
                                                             '    }\n'
                                                             '    panel.append(settings);\n'
                                                             "    const actions = node('div', '', "
                                                             "'rr-coloring-actions');\n"
                                                             '    const items = [\n'
                                                             "        ['Quality check', 'quality'],\n"
                                                             "        ['Printable PDF', 'printable'],\n"
                                                             "        ['Interior PDF', 'interior'],\n"
                                                             "        ['Cover PDF', 'cover'],\n"
                                                             "        ['Reference PDF', 'reference'],\n"
                                                             "        ['Current page PNG', 'png'],\n"
                                                             "        ['All outlines ZIP', 'zip'],\n"
                                                             '    ];\n'
                                                             '    for (const [label, mode] of items) {\n'
                                                             '        actions.append(actionButton(label, '
                                                             "'publication-' + mode, () => "
                                                             'preparePublication(mode), !included.length && '
                                                             "mode !== 'cover'));\n"
                                                             '    }\n'
                                                             '    panel.append(actions);\n'
                                                             "    panel.append(node('p', 'PDF opens the "
                                                             'browser print dialog. Choose Save as PDF at '
                                                             "100%, with headers and footers off.'));\n"
                                                             "    const status = node('p', "
                                                             "publicationStatus, 'rr-coloring-status');\n"
                                                             "    status.setAttribute('role', 'status');\n"
                                                             '    panel.append(status);\n'
                                                             '    if (publicationReport.length) {\n'
                                                             "        const list = node('ul', '', "
                                                             "'rr-quality-list');\n"
                                                             '        for (const issue of publicationReport) '
                                                             '{\n'
                                                             "            const row = node('li', "
                                                             'issue.text);\n'
                                                             '            if (issue.page) {\n'
                                                             "                row.append(' ', "
                                                             "actionButton('View page', 'quality-page', () "
                                                             '=> {\n'
                                                             '                    '
                                                             'shell.querySelector(\'[data-rr-tab="pages"]\')?.click();\n'
                                                             "                    request('select', {page: "
                                                             'issue.page});\n'
                                                             '                }));\n'
                                                             '            }\n'
                                                             '            list.append(row);\n'
                                                             '        }\n'
                                                             '        panel.append(list);\n'
                                                             '    }\n'
                                                             '    return panel;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function renderPublishingPanel() {\n'
                                                             '    if (!data) return;\n'
                                                             '    const target = '
                                                             'shell.querySelector(\'.rr-coloring-publish[data-coloring-scope="\' '
                                                             '+ data.scope + \'"]\');\n'
                                                             '    if (!target) return;\n'
                                                             '    '
                                                             'target.replaceChildren(publishingPanel());\n'
                                                             '}\n'
                                                             '\n'
                                                             'function preparePublication(mode) {\n'
                                                             '    if (pending) return;\n'
                                                             '    if (colorSession?.dirty && '
                                                             "!host.confirm('This coloring has unsaved "
                                                             "changes. Export the last saved version?')) "
                                                             'return;\n'
                                                             "    publicationStatus = 'Preparing "
                                                             "publication…';\n"
                                                             '    publicationReport = [];\n'
                                                             '    renderPublishingPanel();\n'
                                                             "    request('publication_prepare', {book: "
                                                             'activeBook().id});\n'
                                                             '    if (pending) host.__colorPublication = '
                                                             '{scope: data.scope, request: pending, mode, '
                                                             'options: {...publicationOptions}};\n'
                                                             '}\n'
                                                             '\n'
                                                             'function safeFilename(value) {\n'
                                                             '    return (value || '
                                                             '\'coloring-book\').replace(/[<>:"/\\\\|?*\\u0000-\\u001f]/g, '
                                                             "'_').slice(0, 100).trim() || 'coloring-book';\n"
                                                             '}\n'
                                                             '\n'
                                                             'function downloadBlob(blob, filename) {\n'
                                                             '    const url = URL.createObjectURL(blob);\n'
                                                             "    const link = own.createElement('a');\n"
                                                             '    link.href = url;\n'
                                                             '    link.download = filename;\n'
                                                             '    own.body.append(link);\n'
                                                             '    link.click();\n'
                                                             '    link.remove();\n'
                                                             '    setTimeout(() => URL.revokeObjectURL(url), '
                                                             '30000);\n'
                                                             '}\n'
                                                             '\n'
                                                             'function activeOutline(page) {\n'
                                                             '    return page.outline_variants?.find(item => '
                                                             'item.id === page.active_outline)?.image || '
                                                             "'';\n"
                                                             '}\n'
                                                             '\n'
                                                             'function publicationSource(page, publication) '
                                                             '{\n'
                                                             "    return page.source.kind === 'scene' ? "
                                                             "publication.images[page.source.id] || '' : "
                                                             "'';\n"
                                                             '}\n'
                                                             '\n'
                                                             'function publicationText(page, publication) {\n'
                                                             '    const source = page.source;\n'
                                                             "    const key = source.kind === 'scene' ? "
                                                             "source.id : source.kind + ':' + source.id;\n"
                                                             '    return page.page_text ?? '
                                                             "publication.texts[key] ?? '';\n"
                                                             '}\n'
                                                             '\n'
                                                             'function pageDimensions(design) {\n'
                                                             '    const formats = {a4:[210,297], '
                                                             'a5:[148,210], letter:[215.9,279.4], '
                                                             'square:[210,210]};\n'
                                                             '    let [width,height] = '
                                                             'formats[design.format] || formats.a4;\n'
                                                             "    if (design.orientation === 'landscape') "
                                                             '[width,height] = [height,width];\n'
                                                             '    return {width,height};\n'
                                                             '}\n'
                                                             '\n'
                                                             'async function coloredArtwork(page, useColors) '
                                                             '{\n'
                                                             '    const outline = activeOutline(page);\n'
                                                             "    if (!outline) return '';\n"
                                                             '    const layer = '
                                                             'page.color_layers?.[page.active_outline]?.image;\n'
                                                             '    if (!useColors || !layer) return outline;\n'
                                                             '    const [lineImage, colorImage] = await '
                                                             'Promise.all([loadImage(outline), '
                                                             'loadImage(layer)]);\n'
                                                             '    const canvas = '
                                                             'createCanvas(colorImage.naturalWidth, '
                                                             'colorImage.naturalHeight);\n'
                                                             "    const ctx = canvas.getContext('2d');\n"
                                                             "    ctx.fillStyle = '#fff';\n"
                                                             '    ctx.fillRect(0, 0, canvas.width, '
                                                             'canvas.height);\n'
                                                             '    ctx.drawImage(colorImage, 0, 0);\n'
                                                             '    ctx.globalCompositeOperation = '
                                                             "'multiply';\n"
                                                             '    ctx.drawImage(lineImage, 0, 0, '
                                                             'canvas.width, canvas.height);\n'
                                                             "    return canvas.toDataURL('image/png');\n"
                                                             '}\n'
                                                             '\n'
                                                             'function dataUrlBytes(source) {\n'
                                                             '    const encoded = '
                                                             "source.slice(source.indexOf(',') + 1);\n"
                                                             '    const binary = atob(encoded);\n'
                                                             '    return Uint8Array.from(binary, char => '
                                                             'char.charCodeAt(0));\n'
                                                             '}\n'
                                                             '\n'
                                                             'async function inspectOutline(page, settings, '
                                                             'targetDpi, optionsForDpi = false) {\n'
                                                             '    const image = await '
                                                             'loadImage(activeOutline(page));\n'
                                                             '    const {width,height} = '
                                                             'pageDimensions(settings);\n'
                                                             '    const availableWidth = Math.max(1, width - '
                                                             '2 * settings.margin);\n'
                                                             '    const availableHeight = Math.max(1, height '
                                                             '- 2 * settings.margin - (settings.title ? 13 : '
                                                             '0));\n'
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
                                                             '    }\n'
                                                             "    const ctx = canvas.getContext('2d', "
                                                             '{willReadFrequently:true});\n'
                                                             "    ctx.fillStyle = 'white';\n"
                                                             '    ctx.fillRect(0, 0, canvas.width, '
                                                             'canvas.height);\n'
                                                             '    ctx.drawImage(image, 0, 0, canvas.width, '
                                                             'canvas.height);\n'
                                                             '    const rgba = ctx.getImageData(0, 0, '
                                                             'canvas.width, canvas.height).data;\n'
                                                             '    let gray = 0, colored = 0, blackAtEdge = '
                                                             '0;\n'
                                                             '    const widthPx = canvas.width, heightPx = '
                                                             'canvas.height;\n'
                                                             '    const lines = new Uint8Array(widthPx * '
                                                             'heightPx);\n'
                                                             '    for (let i=0; i<lines.length; i++) {\n'
                                                             '        const offset=i*4;\n'
                                                             '        const r=rgba[offset], '
                                                             'g=rgba[offset+1], b=rgba[offset+2];\n'
                                                             '        const light=(r+g+b)/3;\n'
                                                             '        if (light > 45 && light < 220) '
                                                             'gray++;\n'
                                                             '        if (Math.max(r,g,b)-Math.min(r,g,b)>25 '
                                                             '&& light < 245) colored++;\n'
                                                             '        if (light < 155) {\n'
                                                             '            lines[i]=1;\n'
                                                             '            const x=i%widthPx, '
                                                             'y=Math.floor(i/widthPx);\n'
                                                             '            if (x===0 || y===0 || '
                                                             'x===widthPx-1 || y===heightPx-1) '
                                                             'blackAtEdge++;\n'
                                                             '        }\n'
                                                             '    }\n'
                                                             '    const seen = new '
                                                             'Uint8Array(lines.length);\n'
                                                             '    const fifo = new '
                                                             'Int32Array(lines.length);\n'
                                                             '    let tiny = 0, closed = 0;\n'
                                                             '    for (let i=0; i<lines.length; i++) {\n'
                                                             '        if (lines[i] || seen[i]) continue;\n'
                                                             '        let head=0, tail=0, onEdge=false;\n'
                                                             '        seen[i]=1; fifo[tail++]=i;\n'
                                                             '        while (head<tail) {\n'
                                                             '            const point=fifo[head++], '
                                                             'x=point%widthPx, y=Math.floor(point/widthPx);\n'
                                                             '            if (!x || !y || x===widthPx-1 || '
                                                             'y===heightPx-1) onEdge=true;\n'
                                                             '            const add = next => { if '
                                                             '(!seen[next] && !lines[next]) { seen[next]=1; '
                                                             'fifo[tail++]=next; } };\n'
                                                             '            if (x) add(point-1);\n'
                                                             '            if (x+1<widthPx) add(point+1);\n'
                                                             '            if (y) add(point-widthPx);\n'
                                                             '            if (y+1<heightPx) '
                                                             'add(point+widthPx);\n'
                                                             '        }\n'
                                                             '        if (!onEdge) {\n'
                                                             '            closed++;\n'
                                                             '            if (tail < 20) tiny++;\n'
                                                             '        }\n'
                                                             '    }\n'
                                                             '    const warnings = [];\n'
                                                             '    if (dpi < targetDpi) '
                                                             "warnings.push('Estimated ' + dpi + ' DPI at "
                                                             "page size, below ' + targetDpi + '.');\n"
                                                             '    if (gray > lines.length * .08 || colored > '
                                                             "lines.length * .01) warnings.push('The outline "
                                                             "contains significant gray or color areas.');\n"
                                                             "    if (tiny > 50) warnings.push('Many very "
                                                             "small areas may be difficult to color.');\n"
                                                             "    if (!closed) warnings.push('No closed "
                                                             'areas were detected at the sample resolution. '
                                                             "Check for open contours.');\n"
                                                             "    if (blackAtEdge > 3) warnings.push('Lines "
                                                             'touch the image edge. Check the trim and '
                                                             "contour boundaries.');\n"
                                                             '    return warnings;\n'
                                                             '}\n'
                                                             '\n'
                                                             'async function qualityCheck(publication, '
                                                             'options) {\n'
                                                             '    const book=activeBook();\n'
                                                             '    const pages=book.pages.filter(page => '
                                                             'page.included);\n'
                                                             '    const issues=[];\n'
                                                             '    const seen=new Map();\n'
                                                             '    for (const [index,page] of '
                                                             'pages.entries()) {\n'
                                                             '        const key=page.id;\n'
                                                             "        if (page.source.kind === 'blank' || "
                                                             "page.source.kind === 'extra') continue;\n"
                                                             '        const outline=activeOutline(page);\n'
                                                             '        if (!outline) {\n'
                                                             '            issues.push({page:key, '
                                                             "text:page.title + ' · No saved outline.'});\n"
                                                             '            continue;\n'
                                                             '        }\n'
                                                             '        if (seen.has(outline)) '
                                                             "issues.push({page:key, text:page.title + ' · "
                                                             "Duplicates ' + seen.get(outline) + '.'});\n"
                                                             '        else seen.set(outline, page.title);\n'
                                                             '        const '
                                                             'settings={...data.layoutDefaults, '
                                                             '...(book.design || {}), ...(page.design || '
                                                             '{})};\n'
                                                             '        const text = publicationText(page, '
                                                             'publication);\n'
                                                             "        if ((settings.layout === 'story' && "
                                                             'text.length > 700) || (settings.layout === '
                                                             "'read' && text.length > 1800)) {\n"
                                                             '            issues.push({page:key, '
                                                             "text:page.title + ' · Long text may overflow "
                                                             "the page. Check the PDF.'});\n"
                                                             '        }\n'
                                                             '        try {\n'
                                                             '            for (const warning of await '
                                                             'inspectOutline(page,settings,options.dpi,options.colored)) '
                                                             '{\n'
                                                             '                issues.push({page:key, '
                                                             "text:page.title + ' · ' + warning});\n"
                                                             '            }\n'
                                                             '            if '
                                                             "(['reference','mini_reference'].includes(settings.layout) "
                                                             '&& !publicationSource(page,publication)) {\n'
                                                             '                issues.push({page:key, '
                                                             "text:page.title + ' · Original reference is "
                                                             "unavailable.'});\n"
                                                             '            }\n'
                                                             '        } catch (_) {\n'
                                                             '            issues.push({page:key, '
                                                             "text:page.title + ' · The saved outline could "
                                                             "not be decoded.'});\n"
                                                             '        }\n'
                                                             '        if (index % 6 === 0) await new '
                                                             'Promise(resolve => setTimeout(resolve, 0));\n'
                                                             '    }\n'
                                                             "    if (!issues.length) issues.push({text:'No "
                                                             "issues detected by the available checks.'});\n"
                                                             '    return issues;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function coverArtwork(book, publication) {\n'
                                                             '    const cover=book.cover || {};\n'
                                                             "    if (!cover.art) return '';\n"
                                                             "    if (cover.art_mode === 'outline') {\n"
                                                             '        const page=book.pages.find(item => '
                                                             "item.source.kind === 'scene' && item.source.id "
                                                             '=== cover.art && item.active_outline);\n'
                                                             '        return page ? activeOutline(page) : '
                                                             "'';\n"
                                                             '    }\n'
                                                             '    return publication.images[cover.art] || '
                                                             "'';\n"
                                                             '}\n'
                                                             '\n'
                                                             'function printImage(source, alt, className = '
                                                             "'') {\n"
                                                             '    if (!source) return null;\n'
                                                             "    const image=node('img', '', className, "
                                                             'own);\n'
                                                             '    image.src=source;\n'
                                                             '    image.alt=alt;\n'
                                                             '    return image;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function printCoverSide(book, publication, '
                                                             'side, width, height, left, top) {\n'
                                                             '    const cover=book.cover || {};\n'
                                                             "    const element=node('div', '', "
                                                             "'color-cover-side', own);\n"
                                                             "    element.style.cssText='left:' + left + "
                                                             "'mm;top:' + top + 'mm;width:' + width + "
                                                             "'mm;height:' + height +\n"
                                                             "        'mm;color:' + (cover.ink || '#f8e9c9') "
                                                             "+ ';background:' + (cover.ground || '#17343b') "
                                                             '+\n'
                                                             "        ';border:0.4mm solid ' + (cover.accent "
                                                             "|| '#d2ae6c') + ';';\n"
                                                             "    if (cover.template === 'storybook') "
                                                             "element.style.borderStyle='double';\n"
                                                             "    if (cover.template === 'minimal') "
                                                             "element.style.textAlign='left';\n"
                                                             "    const title=node('h1', cover.title || "
                                                             "book.title, '', own);\n"
                                                             '    element.append(title);\n'
                                                             "    if (side === 'front') {\n"
                                                             '        const '
                                                             "image=printImage(coverArtwork(book,publication),'Cover "
                                                             "illustration');\n"
                                                             '        if (image) {\n'
                                                             "            if (cover.template === 'outline') "
                                                             "image.style.filter='grayscale(1)';\n"
                                                             '            element.append(image);\n'
                                                             '        } else '
                                                             "element.append(node('div','','color-cover-spacer',own));\n"
                                                             "        element.append(node('div', "
                                                             "cover.author || '', 'color-cover-copy', "
                                                             'own));\n'
                                                             '    } else {\n'
                                                             "        const body=node('div',cover.back || "
                                                             "'', 'color-cover-copy',own);\n"
                                                             "        body.style.flex='1';\n"
                                                             '        element.append(body);\n'
                                                             '    }\n'
                                                             '    return element;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function printCover(book, publication, '
                                                             'options, mode) {\n'
                                                             '    const design={...data.layoutDefaults, '
                                                             '...(book.design || {})};\n'
                                                             '    const '
                                                             '{width,height}=pageDimensions(design);\n'
                                                             '    const cover=book.cover || {};\n'
                                                             "    const wrap=mode === 'wrap';\n"
                                                             '    const bleed=wrap ? options.bleed : 0;\n'
                                                             '    const sheetWidth=wrap ? '
                                                             '2*width+options.spine+2*bleed : width;\n'
                                                             '    const sheetHeight=height+2*bleed;\n'
                                                             '    const '
                                                             "sheet=node('section','','color-print-page',own);\n"
                                                             '    sheet.style.background=cover.ground || '
                                                             "'#17343b';\n"
                                                             '    if (wrap) {\n'
                                                             '        '
                                                             "sheet.append(printCoverSide(book,publication,'back',width,height,bleed,bleed));\n"
                                                             "        const spine=node('div',cover.title || "
                                                             "book.title,'color-cover-spine',own);\n"
                                                             '        '
                                                             "spine.style.cssText='position:absolute;left:' "
                                                             "+ (bleed+width) + 'mm;top:' + bleed +\n"
                                                             "            'mm;width:' + options.spine + "
                                                             "'mm;height:' + height + 'mm;color:' + "
                                                             "(cover.ink || '#f8e9c9') +\n"
                                                             '            '
                                                             "';writing-mode:vertical-rl;display:flex;align-items:center;justify-content:center;overflow:hidden;font:9pt "
                                                             "Georgia,serif;';\n"
                                                             '        if (options.spine >= 5) '
                                                             'sheet.append(spine);\n'
                                                             '        '
                                                             "sheet.append(printCoverSide(book,publication,'front',width,height,bleed+width+options.spine,bleed));\n"
                                                             '    } else '
                                                             'sheet.append(printCoverSide(book,publication,mode,width,height,0,0));\n'
                                                             '    return '
                                                             '{element:sheet,width:sheetWidth,height:sheetHeight};\n'
                                                             '}\n'
                                                             '\n'
                                                             'function physicalSheet(design, number) {\n'
                                                             '    const '
                                                             '{width,height}=pageDimensions(design);\n'
                                                             '    const '
                                                             "sheet=node('section','','color-print-page',own);\n"
                                                             '    const '
                                                             "inner=node('div','','color-print-inner',own);\n"
                                                             "    inner.style.padding=design.margin+'mm';\n"
                                                             '    const '
                                                             "fonts={georgia:'Georgia,serif',cambria:'Cambria,Georgia,serif',arial:'Arial,sans-serif'};\n"
                                                             '    '
                                                             'inner.style.fontFamily=fonts[design.typeface] '
                                                             '|| fonts.georgia;\n'
                                                             '    '
                                                             "inner.style.fontSize=design.text_size+'pt';\n"
                                                             '    sheet.append(inner);\n'
                                                             '    if (design.page_number && number) '
                                                             "sheet.append(node('div',String(number),'color-print-number',own));\n"
                                                             '    return '
                                                             '{element:sheet,inner,width,height};\n'
                                                             '}\n'
                                                             '\n'
                                                             'async function makePrintPages(mode, '
                                                             'publication, options) {\n'
                                                             '    const book=activeBook();\n'
                                                             '    const '
                                                             'pages=book.pages.filter(page=>page.included);\n'
                                                             '    const sheets=[];\n'
                                                             '    let number=0;\n'
                                                             "    if (mode === 'cover') return "
                                                             "[printCover(book,publication,options,'wrap')];\n"
                                                             "    if (mode === 'printable') "
                                                             "sheets.push(printCover(book,publication,options,'front'));\n"
                                                             '    for (let index=0; index<pages.length; '
                                                             'index++) {\n'
                                                             '        const page=pages[index];\n'
                                                             '        const design={...data.layoutDefaults, '
                                                             '...(book.design || {}), ...(page.design || '
                                                             '{})};\n'
                                                             '        const outline=await '
                                                             'coloredArtwork(page, options.colored);\n'
                                                             '        const '
                                                             'original=publicationSource(page,publication);\n'
                                                             '        const '
                                                             'text=publicationText(page,publication);\n'
                                                             '        if '
                                                             "(['read','reference'].includes(design.layout) "
                                                             "&& page.source.kind !== 'blank' && "
                                                             "page.source.kind !== 'extra' && mode !== "
                                                             "'reference') {\n"
                                                             '            const '
                                                             'companion=physicalSheet(design,++number);\n'
                                                             "            if (design.layout === 'read') {\n"
                                                             '                const '
                                                             "copy=node('div',text,'color-print-text "
                                                             "full',own);\n"
                                                             '                companion.inner.append(copy);\n'
                                                             '            } else {\n'
                                                             '                const '
                                                             "art=node('div','','color-print-art',own);\n"
                                                             '                const '
                                                             "image=printImage(original,page.title + ' "
                                                             "reference');\n"
                                                             '                if (image) art.append(image);\n'
                                                             '                companion.inner.append(art);\n'
                                                             '            }\n'
                                                             '            sheets.push(companion);\n'
                                                             '        }\n'
                                                             '        const '
                                                             'sheet=physicalSheet(design,++number);\n'
                                                             "        if (page.source.id === 'blank' || "
                                                             "page.source.kind === 'blank') {\n"
                                                             '            const '
                                                             "folio=sheet.element.querySelector('.color-print-number');\n"
                                                             '            if (folio) folio.remove();\n'
                                                             '            sheets.push(sheet);\n'
                                                             '            continue;\n'
                                                             '        }\n'
                                                             '        if (design.title) '
                                                             "sheet.inner.append(node('h1',page.title,'',own));\n"
                                                             "        if (page.source.kind === 'extra') {\n"
                                                             '            const '
                                                             "extra=node('div',page.page_text || '', "
                                                             "'color-print-extra',own);\n"
                                                             '            if '
                                                             "(['test_colors','palette'].includes(page.source.id)) "
                                                             '{\n'
                                                             '                const '
                                                             "grid=node('div','','color-print-swatches',own);\n"
                                                             '                for (let n=0;n<12;n++) '
                                                             "grid.append(node('span','','',own));\n"
                                                             '                extra.append(grid);\n'
                                                             '            }\n'
                                                             '            sheet.inner.append(extra);\n'
                                                             '            sheets.push(sheet);\n'
                                                             '            continue;\n'
                                                             '        }\n'
                                                             "        const art=node('div','', "
                                                             "'color-print-art' + (design.border || "
                                                             "design.layout==='framed' ? ' framed' : ''), "
                                                             'own);\n'
                                                             "        const source = mode === 'reference' ? "
                                                             'original : outline;\n'
                                                             '        const image=printImage(source, '
                                                             'page.title);\n'
                                                             '        if (image) art.append(image);\n'
                                                             "        if (mode !== 'reference' && "
                                                             "design.layout === 'mini_reference') {\n"
                                                             '            const '
                                                             "reference=printImage(original,page.title+' "
                                                             "reference','reference-mini');\n"
                                                             '            if (reference) '
                                                             'art.append(reference);\n'
                                                             '        }\n'
                                                             "        if (mode !== 'reference' && "
                                                             "design.layout === 'two') {\n"
                                                             '            const next=pages[index+1];\n'
                                                             '            if (next && '
                                                             "!['blank','extra'].includes(next.source.kind)) "
                                                             '{\n'
                                                             '                const '
                                                             'nextDesign={...data.layoutDefaults, '
                                                             '...(book.design || {}), ...(next.design || '
                                                             '{})};\n'
                                                             '                const '
                                                             'nextSize=pageDimensions(nextDesign);\n'
                                                             '                const '
                                                             'size=pageDimensions(design);\n'
                                                             '                if '
                                                             '(nextSize.width===size.width && '
                                                             'nextSize.height===size.height) {\n'
                                                             '                    const nextSource=await '
                                                             'coloredArtwork(next,options.colored);\n'
                                                             '                    const '
                                                             'nextImage=printImage(nextSource,next.title);\n'
                                                             '                    if (nextImage) '
                                                             'art.append(nextImage);\n'
                                                             '                    index++;\n'
                                                             '                }\n'
                                                             '            }\n'
                                                             '        }\n'
                                                             '        sheet.inner.append(art);\n'
                                                             "        if (mode !== 'reference' && "
                                                             "design.layout === 'story') {\n"
                                                             '            '
                                                             "sheet.inner.append(node('div',text,'color-print-text',own));\n"
                                                             '        }\n'
                                                             '        sheets.push(sheet);\n'
                                                             '    }\n'
                                                             "    if (mode === 'printable') "
                                                             "sheets.push(printCover(book,publication,options,'back'));\n"
                                                             '    return sheets;\n'
                                                             '}\n'
                                                             '\n'
                                                             'async function printPublication(mode, '
                                                             'publication, options) {\n'
                                                             '    const sheets=await '
                                                             'makePrintPages(mode,publication,options);\n'
                                                             "    if (!sheets.length) throw new Error('There "
                                                             "are no included pages to print.');\n"
                                                             '    const '
                                                             "root=own.getElementById('color-print-root');\n"
                                                             '    const '
                                                             "pageStyle=own.getElementById('color-print-size');\n"
                                                             '    const rules=[];\n'
                                                             '    root.replaceChildren();\n'
                                                             '    for (const [index,sheet] of '
                                                             'sheets.entries()) {\n'
                                                             "        const name='color_sheet_' + index;\n"
                                                             '        sheet.element.style.width=sheet.width '
                                                             "+ 'mm';\n"
                                                             '        '
                                                             'sheet.element.style.height=sheet.height + '
                                                             "'mm';\n"
                                                             '        sheet.element.style.page=name;\n'
                                                             "        rules.push('@page ' + name + ' { "
                                                             "size:' + sheet.width + 'mm ' + sheet.height + "
                                                             "'mm; margin:0; }');\n"
                                                             '        root.append(sheet.element);\n'
                                                             '    }\n'
                                                             "    pageStyle.textContent=rules.join('\\n');\n"
                                                             '    const '
                                                             "images=Array.from(root.querySelectorAll('img'));\n"
                                                             '    await '
                                                             'Promise.all(images.map(image=>image.decode()));\n'
                                                             '    if (own.fonts) await own.fonts.ready;\n'
                                                             '    own.title=(activeBook()?.title || '
                                                             "'Coloring Book') + ' - ' + mode;\n"
                                                             '    window.print();\n'
                                                             '}\n'
                                                             '\n'
                                                             "window.addEventListener('afterprint', () => {\n"
                                                             '    '
                                                             "own.getElementById('color-print-root').replaceChildren();\n"
                                                             '    '
                                                             "own.getElementById('color-print-size').textContent='';\n"
                                                             '});\n'
                                                             '\n'
                                                             'async function performPublication(mode, '
                                                             'publication, options) {\n'
                                                             '    if (!publication || publication.revision '
                                                             '!== data.revision || publication.book !== '
                                                             'activeBook()?.id) {\n'
                                                             "        throw new Error('The project changed. "
                                                             "Prepare the publication again.');\n"
                                                             '    }\n'
                                                             "    if (mode === 'quality') {\n"
                                                             "        publicationStatus='Checking pages…';\n"
                                                             '        renderPublishingPanel();\n'
                                                             '        publicationReport=await '
                                                             'qualityCheck(publication, options);\n'
                                                             '        '
                                                             "publicationStatus=publicationReport.length + ' "
                                                             'result(s). Review the pages before '
                                                             "printing.';\n"
                                                             '    } else if '
                                                             "(['printable','interior','cover','reference'].includes(mode)) "
                                                             '{\n'
                                                             "        publicationStatus='Choose Save as PDF "
                                                             'at 100%. Enable background graphics for '
                                                             "covers.';\n"
                                                             '        renderPublishingPanel();\n'
                                                             '        await '
                                                             'printPublication(mode,publication,options);\n'
                                                             "    } else if (mode === 'png') {\n"
                                                             '        const page=selectedPage();\n'
                                                             '        const source=page && await '
                                                             'coloredArtwork(page,options.colored);\n'
                                                             "        if (!source) throw new Error('The "
                                                             "selected page has no saved outline.');\n"
                                                             '        downloadBlob(new '
                                                             "Blob([dataUrlBytes(source)],{type:'image/png'}),safeFilename(page.title)+'.png');\n"
                                                             "        publicationStatus='PNG prepared.';\n"
                                                             "    } else if (mode === 'zip') {\n"
                                                             '        const '
                                                             'pages=activeBook().pages.filter(page=>page.included '
                                                             '&& page.active_outline);\n'
                                                             '        if (!pages.length) throw new '
                                                             "Error('There are no included saved "
                                                             "outlines.');\n"
                                                             '        const entries=[];\n'
                                                             '        let size=0;\n'
                                                             '        for (const [index,page] of '
                                                             'pages.entries()) {\n'
                                                             '            const source=await '
                                                             'coloredArtwork(page,options.colored);\n'
                                                             '            if (!source) continue;\n'
                                                             '            const bytes=dataUrlBytes(source);\n'
                                                             '            size+=bytes.length;\n'
                                                             '            if (size>256*1024*1024) throw new '
                                                             "Error('The ZIP exceeds 256 MB. Export fewer "
                                                             "pages.');\n"
                                                             '            '
                                                             "entries.push([String(index+1).padStart(3,'0')+' "
                                                             "- '+safeFilename(page.title)+'.png',bytes]);\n"
                                                             '        }\n'
                                                             '        '
                                                             "downloadBlob(publicationZip(entries,'application/zip'),safeFilename(activeBook().title)+' "
                                                             "- outlines.zip');\n"
                                                             "        publicationStatus=entries.length + ' "
                                                             "PNG files prepared.';\n"
                                                             '    }\n'
                                                             '    renderPublishingPanel();\n'
                                                             '}\n'
                                                             '\n'
                                                             'const observer = new '
                                                             'MutationObserver(bindPanel);'),
                                                            ('    const panel = '
                                                             'shell.querySelector(\'.rr-coloring-panel[data-coloring-scope="\' '
                                                             '+ data.scope + \'"]\');',
                                                             '    const panel = '
                                                             'shell.querySelector(\'.rr-coloring-panel[data-color-view="pages"][data-coloring-scope="\' '
                                                             '+ data.scope + \'"]\');')],
 'src/fable_realm/ui/coloring_book_page.py': [('            sourceText=source_text, following=following, '
                                               'layoutDefaults=LAYOUT_DEFAULTS,',
                                               '            sourceText=source_text, following=following, '
                                               'layoutDefaults=LAYOUT_DEFAULTS,\n'
                                               '            publication=session.get("publication"),'),
                                              ('            if action.get("op") == "queue_step":',
                                               '            if action.get("op") == "publication_prepare":\n'
                                               '                result = _prepare_coloring_publication(\n'
                                               '                    project_id, user_id, action, session, '
                                               'scene_objects, load_image,\n'
                                               '                )\n'
                                               '            elif action.get("op") == "queue_step":'),
                                              ('\n'
                                               'def _process_queue_step(project_id, user_id, action, '
                                               'scene_titles, previous, sources, load_image, provider):',
                                               '\n'
                                               'def _prepare_coloring_publication(project_id, user_id, '
                                               'action, previous, sources, load_image):\n'
                                               '    """Prepare source art once without persisting copies in '
                                               'the project."""\n'
                                               '    try:\n'
                                               '        revision, state = coloring_book_drafts(project_id, '
                                               'user_id)\n'
                                               '        if revision != action.get("revision"):\n'
                                               '            return {"revision": revision, "state": state, '
                                               '"ack": action["id"],\n'
                                               '                    "message": "The project changed. Prepare '
                                               'the publication again."}\n'
                                               '        book = next((entry for entry in state["books"] if '
                                               'entry["id"] == action.get("book")), None)\n'
                                               '        if book is None:\n'
                                               '            raise ValueError("This coloring book is '
                                               'unavailable.")\n'
                                               '        keys = set()\n'
                                               '        for page in book["pages"]:\n'
                                               '            if page.get("included", True):\n'
                                               '                source = page["source"]\n'
                                               '                key = source["id"] if source["kind"] == '
                                               '"scene" else source["kind"] + ":" + str(source["id"])\n'
                                               '                keys.add(key)\n'
                                               '        cover_art = book.get("cover", {}).get("art")\n'
                                               '        if cover_art:\n'
                                               '            keys.add(cover_art)\n'
                                               '        images = {}\n'
                                               '        texts = {}\n'
                                               '        size = 0\n'
                                               '        for key in keys:\n'
                                               '            source = sources.get(key)\n'
                                               '            if source is None:\n'
                                               '                continue\n'
                                               '            texts[key] = (source.content or "")[:2000]\n'
                                               '            if hasattr(source, "illustration_id") and '
                                               'source.illustration_id is not None:\n'
                                               '                image = _book_image(load_image(source), '
                                               'max_size=(3600, 3600))\n'
                                               '                size += len(image)\n'
                                               '                if size > 96_000_000:\n'
                                               '                    raise ValueError("The reference images '
                                               'exceed 96 MB. Exclude some pages and try again.")\n'
                                               '                images[key] = image\n'
                                               '        result = dict(previous)\n'
                                               '        result.update(\n'
                                               '            revision=revision, state=state, '
                                               'ack=action["id"],\n'
                                               '            publication={"revision": revision, "book": '
                                               'book["id"], "images": images, "texts": texts},\n'
                                               '        )\n'
                                               '        result.pop("message", None)\n'
                                               '        return result\n'
                                               '    except ValueError as error:\n'
                                               '        result = _load_coloring_state(project_id, user_id)\n'
                                               '        result.update(ack=action["id"], message=str(error))\n'
                                               '        return result\n'
                                               '    except Exception:\n'
                                               '        logging.getLogger(__name__).exception("Could not '
                                               'prepare coloring publication.")\n'
                                               '        result = dict(previous, ack=action["id"], '
                                               'message="Could not prepare the publication.")\n'
                                               '        return result\n'
                                               '\n'
                                               '\n'
                                               'def _process_queue_step(project_id, user_id, action, '
                                               'scene_titles, previous, sources, load_image, provider):'),
                                              ('    return f\'<div class="rr-coloring-panel" '
                                               'data-coloring-scope="{scope}" aria-label="Coloring Book page '
                                               'collection"></div>\'',
                                               '    return (\n'
                                               '        f\'<div class="rr-coloring-workspace" '
                                               'data-coloring-scope="{scope}">\'\n'
                                               '        f\'<div class="rr-coloring-panel" '
                                               'data-coloring-scope="{scope}" data-color-view="pages" '
                                               'aria-label="Coloring Book page collection"></div>\'\n'
                                               '        f\'<div class="rr-coloring-panel rr-coloring-tools" '
                                               'data-coloring-scope="{scope}" data-color-view="color" '
                                               'aria-label="Coloring studio" hidden></div>\'\n'
                                               '        f\'<div class="rr-coloring-panel '
                                               'rr-coloring-publish" data-coloring-scope="{scope}" '
                                               'data-color-view="colorpublish" aria-label="Coloring book '
                                               'publishing" hidden></div>\'\n'
                                               "        '</div>'\n"
                                               '    )'),
                                              ('# Open BIOS, return to Pages, then switch to Book Preview '
                                               'and back.',
                                               '# Color two saved variants, save, reopen, undo and export '
                                               'PNG.\n'
                                               '# Check every included page, print interior and covers, and '
                                               'inspect the resulting PDF.\n'
                                               '# Open BIOS, return to Pages, then switch to Book Preview '
                                               'and back.')],
 'src/fable_realm/ui/final_story_page.py': [('        tabs = [("PAGES", "reading-coloring")]',
                                             '        tabs = [("PAGES", "reading-coloring"), ("COLOR", '
                                             '"reading-color-tools"), ("PUBLISH", "reading-color-publish")]'),
                                            ('        message = "COLORING BOOK\\n\\nOpen PAGES to create a '
                                             'coloring book and arrange its pages."',
                                             '        message = "COLORING BOOK\\n\\nOpen PAGES to arrange '
                                             'the book, COLOR to paint, and PUBLISH to export."')]}

new_files = {'src/fable_realm/application/coloring_layer_validation.py': '"""Validate saved coloring layers and their '
                                                             'outline association."""\n'
                                                             'import base64\n'
                                                             'import binascii\n'
                                                             'from io import BytesIO\n'
                                                             '\n'
                                                             'from PIL import Image, UnidentifiedImageError\n'
                                                             '\n'
                                                             '\n'
                                                             'def validate_color_layer(value):\n'
                                                             '    if not isinstance(value, str) or not '
                                                             'value.startswith("data:image/png;base64,") or '
                                                             'len(value) > 7_000_000:\n'
                                                             '        raise ValueError("Invalid coloring '
                                                             'image.")\n'
                                                             '    try:\n'
                                                             '        raw = '
                                                             'base64.b64decode(value.partition(",")[2], '
                                                             'validate=True)\n'
                                                             '        if len(raw) > 5_000_000:\n'
                                                             '            raise ValueError("The coloring '
                                                             'image exceeds 5 MB.")\n'
                                                             '        with Image.open(BytesIO(raw)) as '
                                                             'image:\n'
                                                             '            if image.format != "PNG" or '
                                                             'image.width < 1 or image.height < 1 or '
                                                             'max(image.size) > 1200:\n'
                                                             '                raise ValueError("Invalid '
                                                             'coloring image dimensions.")\n'
                                                             '            image.load()\n'
                                                             '            output = BytesIO()\n'
                                                             '            image.convert("RGBA").save(output, '
                                                             'format="PNG", optimize=True)\n'
                                                             '    except (binascii.Error, '
                                                             'UnidentifiedImageError, OSError, '
                                                             'Image.DecompressionBombError) as error:\n'
                                                             '        raise ValueError("The coloring image '
                                                             'could not be decoded.") from error\n'
                                                             '    return "data:image/png;base64," + '
                                                             'base64.b64encode(output.getvalue()).decode("ascii")\n'
                                                             '\n'
                                                             '\n'
                                                             '# MANUAL TESTS\n'
                                                             '# Save coloring on two variants and verify '
                                                             'switching variants restores the corresponding '
                                                             'work.\n'
                                                             '# Reject malformed PNGs, oversized images, and '
                                                             'coloring for an unavailable outline.\n'}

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
    backup=root / datetime.now().strftime("reading_room_10kl_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Coloring Book 10K + 10L. Kopia:",backup)

if __name__=="__main__":
    main()

