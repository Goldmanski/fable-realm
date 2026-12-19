"""Fable Realm - Coloring Book 10E and 10F."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/application/coloring_book_state.py': [('from uuid import uuid4\n',
                                                         'from uuid import uuid4\n'
                                                         'from .coloring_art_settings import '
                                                         'normalized_art_settings\n'),
                                                        ('    elif operation == "book_difficulty":',
                                                         '    elif operation == "book_art_settings":\n'
                                                         '        book["art_settings"] = '
                                                         'normalized_art_settings(action.get("settings"), '
                                                         'partial=True)\n'
                                                         '        return updated\n'
                                                         '    elif operation == "book_difficulty":'),
                                                        ('            if not isinstance(variant, dict) or '
                                                         'set(variant) != {"id", "method", "image"}:',
                                                         '            required = {"id", "method", "image"}\n'
                                                         '            allowed = required | {"settings", '
                                                         '"difficulty", "created_at"}\n'
                                                         '            if not isinstance(variant, dict) or '
                                                         'not required.issubset(variant) or not '
                                                         'set(variant).issubset(allowed):'),
                                                        ('            # Keep previous candidates available '
                                                         'in the data model for later history tools.\n'
                                                         '            '
                                                         'page["outline_variants"].append(variant)',
                                                         '            if "settings" in variant:\n'
                                                         '                variant["settings"] = '
                                                         'normalized_art_settings(variant["settings"])\n'
                                                         '            if "difficulty" in variant and '
                                                         'variant["difficulty"] not in DIFFICULTIES:\n'
                                                         '                raise ValueError("Invalid outline '
                                                         'difficulty.")\n'
                                                         '            if "created_at" in variant and (not '
                                                         'isinstance(variant["created_at"], str) or '
                                                         'len(variant["created_at"]) > 40):\n'
                                                         '                raise ValueError("Invalid outline '
                                                         'date.")\n'
                                                         '            '
                                                         'page["outline_variants"].append(variant)'),
                                                        ('        elif operation == "page_difficulty":',
                                                         '        elif operation == "activate_outline":\n'
                                                         '            variant_id = action.get("variant")\n'
                                                         '            if not any(item.get("id") == '
                                                         'variant_id for item in '
                                                         'page.get("outline_variants", [])):\n'
                                                         '                raise ValueError("This outline is '
                                                         'unavailable.")\n'
                                                         '            page["active_outline"] = variant_id\n'
                                                         '        elif operation == "page_art_settings":\n'
                                                         '            page["art_settings"] = '
                                                         'normalized_art_settings(action.get("settings"), '
                                                         'partial=True)\n'
                                                         '        elif operation == "page_difficulty":')],
 'src/fable_realm/application/coloring_outline.py': [('from ..ai.image_provider import ImageRequest\n',
                                                      'from ..ai.image_provider import ImageRequest\n'
                                                      'from .coloring_art_settings import STYLES, '
                                                      'normalized_art_settings\n'),
                                                     ('def local_outline(source, sensitivity=45):',
                                                      'def local_outline(source, sensitivity=45, '
                                                      'settings=None):'),
                                                     ('        original = '
                                                      'ImageOps.autocontrast(original.filter(ImageFilter.GaussianBlur(1.0)))\n'
                                                      '        pixels',
                                                      '        values = normalized_art_settings(settings or '
                                                      '{})\n'
                                                      '        blur = 0.6 + (100 - values["detail"]) * '
                                                      '0.018\n'
                                                      '        original = '
                                                      'ImageOps.autocontrast(original.filter(ImageFilter.GaussianBlur(blur)))\n'
                                                      '        pixels'),
                                                     ('        threshold = max(8, min(80, 68 - '
                                                      'int(sensitivity) // 2))\n'
                                                      '        edges = np.where(gx + gy >= threshold, 0, '
                                                      '255).astype(np.uint8)\n'
                                                      '        outline = Image.fromarray(edges, '
                                                      '"L").filter(ImageFilter.MinFilter(3))',
                                                      '        threshold = max(8, min(90, 72 - '
                                                      'values["detail"] * 0.55))\n'
                                                      '        edges = np.where(gx + gy >= threshold, 0, '
                                                      '255).astype(np.uint8)\n'
                                                      '        outline = Image.fromarray(edges, "L")\n'
                                                      '        if values["line"] >= 35:\n'
                                                      '            outline = '
                                                      'outline.filter(ImageFilter.MinFilter(3))\n'
                                                      '        if values["line"] >= 70:\n'
                                                      '            outline = '
                                                      'outline.filter(ImageFilter.MinFilter(3))'),
                                                     ('def ai_outline(provider, scene, difficulty, method, '
                                                      'source=None):',
                                                      'def ai_outline(provider, scene, difficulty, method, '
                                                      'source=None, settings=None):'),
                                                     ('    prompt = (\n'
                                                      '        "Create a printable coloring book page in '
                                                      'black ink on a pure white background. "\n'
                                                      '        "Use clean continuous outlines and open white '
                                                      'areas suitable for coloring. "\n'
                                                      '        "No text, lettering, grayscale shading, '
                                                      'crosshatching or solid black backgrounds. "\n'
                                                      '        f"Complexity level: {difficulty}. Scene: '
                                                      '{scene.title or \'Untitled scene\'}. "\n'
                                                      '        f"Story context: {text} {dialogue}"\n'
                                                      '    )',
                                                      '    values = normalized_art_settings(settings or {})\n'
                                                      '    instructions = [\n'
                                                      '        "Create a printable coloring book page with '
                                                      'clean outlines and areas suitable for coloring.",\n'
                                                      '        "Do not add text or lettering.",\n'
                                                      '        f"Illustration style: '
                                                      '{STYLES[values[\'style\']]}.",\n'
                                                      '        f"Complexity: {difficulty}.",\n'
                                                      '        f"Line thickness: {values[\'line\']} out of '
                                                      '100.",\n'
                                                      '        f"Detail level: {values[\'detail\']} out of '
                                                      '100.",\n'
                                                      '        f"Background detail: {values[\'background\']} '
                                                      'out of 100.",\n'
                                                      '    ]\n'
                                                      '    if values["closed"]:\n'
                                                      '        instructions.append("Prefer closed areas for '
                                                      'coloring.")\n'
                                                      '    if values["white"]:\n'
                                                      '        instructions.append("Use a pure white '
                                                      'background.")\n'
                                                      '    if values["no_shading"]:\n'
                                                      '        instructions.append("Avoid grayscale shading, '
                                                      'crosshatching and solid black backgrounds.")\n'
                                                      '    if values["preserve"]:\n'
                                                      '        instructions.append("Preserve the '
                                                      'recognizable appearance of story characters.")\n'
                                                      '    if values["border"]:\n'
                                                      '        instructions.append("Include a decorative '
                                                      'border.")\n'
                                                      '    if values["remove_background"]:\n'
                                                      '        instructions.append("Remove the surrounding '
                                                      'background and isolate the subjects.")\n'
                                                      '    instructions.append(f"Scene: {scene.title or '
                                                      '\'Untitled scene\'}.")\n'
                                                      '    instructions.append(f"Story context: {text} '
                                                      '{dialogue}")\n'
                                                      '    prompt = " ".join(instructions)')],
 'src/fable_realm/ui/assets/interface/coloring_book_layout.html': [('</style>',
                                                                    '.rr-coloring-panel .rr-art-controls { '
                                                                    'display: grid; gap: 4px; }\n'
                                                                    '.rr-coloring-panel .rr-art-controls '
                                                                    'label { display: grid; '
                                                                    'grid-template-columns: minmax(110px, '
                                                                    '1fr) minmax(90px, 2fr) 32px; '
                                                                    'align-items: center; gap: 5px; }\n'
                                                                    '.rr-coloring-panel .rr-art-controls '
                                                                    'input[type=range] { width: 100%; '
                                                                    'padding: 0; accent-color: #d7ba81; }\n'
                                                                    '.rr-coloring-panel fieldset { border: '
                                                                    '1px solid #465069; margin: 8px 0; '
                                                                    'padding: 6px; }\n'
                                                                    '.rr-variant-list { padding: 0; margin: '
                                                                    '0; list-style: none; display: grid; '
                                                                    'grid-template-columns: '
                                                                    'repeat(auto-fill,minmax(115px,1fr)); '
                                                                    'gap: 6px; }\n'
                                                                    '.rr-variant-list button { width: 100%; '
                                                                    'display: grid; gap: 4px; text-align: '
                                                                    'left; }\n'
                                                                    '.rr-variant-list img { width: 100%; '
                                                                    'height: 85px; object-fit: contain; '
                                                                    'background: white; }\n'
                                                                    '.rr-variant-list small { overflow-wrap: '
                                                                    'anywhere; }\n'
                                                                    '</style>')],
 'src/fable_realm/ui/coloring_book_frontend/index.html': [('</style>',
                                                           '#visual { position: relative; }\n'
                                                           '#visual .rr-comparison { position: relative; '
                                                           'width: 100%; height: 100%; min-height: 0; '
                                                           'overflow: hidden; }\n'
                                                           '#visual .rr-comparison img { position: absolute; '
                                                           'inset: 0; width: 100%; height: 100%; object-fit: '
                                                           'contain; }\n'
                                                           '#visual .rr-comparison img.rr-comparison-outline '
                                                           '{ clip-path: inset(0 0 0 var(--compare-split, '
                                                           '50%)); }\n'
                                                           '#compare-controls { display: flex; flex-wrap: '
                                                           'wrap; align-items: center; gap: 5px; '
                                                           'justify-content: center; }\n'
                                                           '#compare-controls[hidden], '
                                                           '#compare-split[hidden] { display: none; }\n'
                                                           '#compare-controls button[aria-pressed="true"] { '
                                                           'border-color: #e3b976; background: #39425a; }\n'
                                                           '#compare-split { max-width: 105px; }\n'
                                                           '</style>'),
                                                          ('    <button id="fit" type="button" '
                                                           'aria-pressed="true">Fit</button>',
                                                           '    <div id="compare-controls" '
                                                           'aria-label="Illustration preview" hidden>\n'
                                                           '        <button type="button" '
                                                           'data-preview-mode="original" '
                                                           'aria-pressed="false">Original</button>\n'
                                                           '        <button type="button" '
                                                           'data-preview-mode="outline" '
                                                           'aria-pressed="true">Outline</button>\n'
                                                           '        <button type="button" '
                                                           'data-preview-mode="compare" '
                                                           'aria-pressed="false">Compare</button>\n'
                                                           '        <input id="compare-split" type="range" '
                                                           'min="0" max="100" value="50" '
                                                           'aria-label="Comparison split" hidden>\n'
                                                           '    </div>\n'
                                                           '    <button id="fit" type="button" '
                                                           'aria-pressed="true">Fit</button>')],
 'src/fable_realm/ui/coloring_book_frontend/workspace.js': [('let openAddScenes = false;',
                                                             'let openAddScenes = false;\n'
                                                             "let artEditorKey = '';\n"
                                                             "let artScope = 'page';\n"
                                                             "let artMethod = 'local';\n"
                                                             'let settingsDraft = null;'),
                                                            ('function artPanel(book, page) {\n'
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
                                                             '}\n',
                                                             'function artPanel(book, page) {\n'
                                                             "    const panel = section('Create outline');\n"
                                                             '    const scene = data.scenes.find(item => '
                                                             'item.id === page.source.id);\n'
                                                             "    const pageKey = book.id + ':' + page.id;\n"
                                                             '    if (artEditorKey !== pageKey) {\n'
                                                             '        artEditorKey = pageKey;\n'
                                                             "        artScope = 'page';\n"
                                                             "        artMethod = 'local';\n"
                                                             '        settingsDraft = null;\n'
                                                             '    }\n'
                                                             '    const defaults = data.artDefaults;\n'
                                                             '    const project = '
                                                             '{...data.projectArtDefaults, '
                                                             '...(book.art_settings || {})};\n'
                                                             '    const override = page.art_settings || {};\n'
                                                             '    const effective = {...defaults, '
                                                             '...(book.art_settings || {}), ...override};\n'
                                                             '    const [scopeLabel, scope] = '
                                                             "dropdown('Settings scope', [\n"
                                                             "        ['page', 'This page'], ['project', "
                                                             "'Whole coloring book'],\n"
                                                             '    ], artScope);\n'
                                                             "    scope.addEventListener('change', () => {\n"
                                                             '        artScope = scope.value;\n'
                                                             '        settingsDraft = null;\n'
                                                             '        renderPanel();\n'
                                                             '    });\n'
                                                             '    const [methodLabel, method] = '
                                                             "dropdown('Method', [\n"
                                                             "        ['local', 'Local conversion'],\n"
                                                             "        ['redraw', 'AI Redraw · paid API'],\n"
                                                             "        ['generate', 'AI Generate · paid "
                                                             "API'],\n"
                                                             '    ], artMethod);\n'
                                                             "    method.addEventListener('change', () => {\n"
                                                             '        artMethod = method.value;\n'
                                                             '        updateMethod();\n'
                                                             '    });\n'
                                                             '    const source = settingsDraft || (artScope '
                                                             "=== 'project' ? project : effective);\n"
                                                             '    const settings = {...source};\n'
                                                             '    const [styleLabel, style] = '
                                                             "dropdown('Style · AI', data.artStyles.map(item "
                                                             '=> [item.key, item.label]), settings.style);\n'
                                                             "    style.addEventListener('change', () => { "
                                                             'settings.style = style.value; settingsDraft = '
                                                             '{...settings}; });\n'
                                                             "    const controls = node('div', '', "
                                                             "'rr-art-controls');\n"
                                                             '    const ranges = [\n'
                                                             "        ['line', 'Line thickness', 'Local and "
                                                             "AI'],\n"
                                                             "        ['detail', 'Detail level', 'Local and "
                                                             "AI'],\n"
                                                             "        ['background', 'Background detail', "
                                                             "'AI'],\n"
                                                             '    ];\n'
                                                             '    for (const [key, caption, methods] of '
                                                             'ranges) {\n'
                                                             "        const label = node('label', caption + "
                                                             "' · ' + methods);\n"
                                                             "        const input = node('input');\n"
                                                             "        input.type = 'range';\n"
                                                             "        input.min = '0';\n"
                                                             "        input.max = '100';\n"
                                                             '        input.value = settings[key];\n'
                                                             "        input.setAttribute('aria-label', "
                                                             'caption);\n'
                                                             "        const value = node('output', "
                                                             'String(settings[key]));\n'
                                                             "        input.addEventListener('input', () => "
                                                             '{\n'
                                                             '            settings[key] = '
                                                             'Number(input.value);\n'
                                                             '            settingsDraft = {...settings};\n'
                                                             '            value.textContent = input.value;\n'
                                                             '        });\n'
                                                             '        label.append(input, value);\n'
                                                             '        controls.append(label);\n'
                                                             '    }\n'
                                                             '    const toggles = [\n'
                                                             "        ['closed', 'Closed coloring areas'],\n"
                                                             "        ['no_shading', 'Remove shading'],\n"
                                                             "        ['white', 'Pure white background'],\n"
                                                             "        ['preserve', 'Preserve character "
                                                             "appearance'],\n"
                                                             "        ['border', 'Decorative border'],\n"
                                                             "        ['remove_background', 'Remove "
                                                             "background'],\n"
                                                             '    ];\n'
                                                             "    const aiOptions = node('fieldset');\n"
                                                             "    aiOptions.append(node('legend', 'AI "
                                                             "instructions'));\n"
                                                             '    for (const [key, caption] of toggles) {\n'
                                                             "        const label = node('label', '', "
                                                             "'rr-coloring-choice');\n"
                                                             "        const input = node('input');\n"
                                                             "        input.type = 'checkbox';\n"
                                                             '        input.checked = settings[key];\n'
                                                             "        input.addEventListener('change', () => "
                                                             '{\n'
                                                             '            settings[key] = input.checked;\n'
                                                             '            settingsDraft = {...settings};\n'
                                                             '        });\n'
                                                             "        label.append(input, node('span', "
                                                             'caption));\n'
                                                             '        aiOptions.append(label);\n'
                                                             '    }\n'
                                                             "    const save = actionButton('Save settings', "
                                                             "'art-settings', control => {\n"
                                                             "        request(artScope === 'project' ? "
                                                             "'book_art_settings' : 'page_art_settings',\n"
                                                             '            {page: page.id, settings}, '
                                                             'control);\n'
                                                             '    });\n'
                                                             "    const reset = actionButton('Use project "
                                                             "settings', 'art-reset', control => {\n"
                                                             "        request('page_art_settings', {page: "
                                                             'page.id, settings: {}}, control);\n'
                                                             '    });\n'
                                                             "    reset.hidden = artScope !== 'page';\n"
                                                             "    const detail = node('p', 'AI requests use "
                                                             'the configured OpenAI account and may incur '
                                                             "charges.');\n"
                                                             "    const preview = actionButton('Generate "
                                                             "preview', 'outline-preview', control => {\n"
                                                             "        request('outline_preview', {page: "
                                                             'page.id, method: method.value, settings}, '
                                                             'control);\n'
                                                             '    });\n'
                                                             '    function updateMethod() {\n'
                                                             '        const local = method.value === '
                                                             "'local';\n"
                                                             '        styleLabel.hidden = local;\n'
                                                             '        aiOptions.hidden = local;\n'
                                                             '        detail.hidden = local;\n'
                                                             '        controls.lastElementChild.hidden = '
                                                             'local;\n'
                                                             '        const needsImage = method.value !== '
                                                             "'generate';\n"
                                                             '        preview.disabled = data.unavailable || '
                                                             '!scene || (needsImage && !scene.illustrated);\n'
                                                             '    }\n'
                                                             '    updateMethod();\n'
                                                             '    panel.append(scopeLabel, methodLabel, '
                                                             'styleLabel, controls, aiOptions, detail, save, '
                                                             'reset, preview);\n'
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
                                                             'function variantPanel(book, page) {\n'
                                                             "    const panel = section('Outline history');\n"
                                                             '    const variants = page.outline_variants || '
                                                             '[];\n'
                                                             '    if (!variants.length) {\n'
                                                             "        panel.append(node('p', 'No saved "
                                                             "outlines yet.'));\n"
                                                             '        return panel;\n'
                                                             '    }\n'
                                                             "    const list = node('ol', '', "
                                                             "'rr-variant-list');\n"
                                                             '    for (const [index, variant] of '
                                                             'variants.entries()) {\n'
                                                             "        const item = node('li');\n"
                                                             "        const button = actionButton('Variant ' "
                                                             "+ (index + 1), 'variant', control => {\n"
                                                             "            request('activate_outline', {page: "
                                                             'page.id, variant: variant.id}, control);\n'
                                                             '        });\n'
                                                             "        const image = node('img');\n"
                                                             '        image.src = variant.image;\n'
                                                             "        image.alt = '';\n"
                                                             "        image.loading = 'lazy';\n"
                                                             '        button.prepend(image);\n'
                                                             '        const metadata = variant.settings || '
                                                             '{};\n'
                                                             '        const style = data.artStyles.find(item '
                                                             '=> item.key === metadata.style)?.label || '
                                                             "'Earlier settings';\n"
                                                             '        const date = variant.created_at ? new '
                                                             'Date(variant.created_at).toLocaleString() : '
                                                             "'Earlier version';\n"
                                                             "        button.append(node('small', "
                                                             "(variant.method || 'outline') + ' · ' + style "
                                                             "+ ' · ' + date));\n"
                                                             '        if (variant.id === '
                                                             'page.active_outline) '
                                                             "button.setAttribute('aria-current', 'page');\n"
                                                             '        item.append(button);\n'
                                                             '        list.append(item);\n'
                                                             '    }\n'
                                                             '    panel.append(list);\n'
                                                             '    return panel;\n'
                                                             '}'),
                                                            ('        if (page) '
                                                             'mounted.append(artPanel(book, page));',
                                                             '        if (page) '
                                                             'mounted.append(artPanel(book, page), '
                                                             'variantPanel(book, page));'),
                                                            ('    if (pending && data.ack === pending) {\n'
                                                             '        clearTimeout(timeout);',
                                                             '    if (pending && data.ack === pending) {\n'
                                                             "        if (lastControl === 'art-settings' || "
                                                             "lastControl === 'art-reset') settingsDraft = "
                                                             'null;\n'
                                                             '        clearTimeout(timeout);'),
                                                            ('    const candidate = data.outlineCandidate && '
                                                             'data.outlineCandidate.page === page?.id && '
                                                             'data.outlineCandidate.book === book?.id\n'
                                                             "        ? data.outlineCandidate.image : '';\n"
                                                             '    const displayImage = candidate || '
                                                             'data.outlineImage || data.image;\n'
                                                             "    paper.classList.toggle('empty', "
                                                             '!displayImage);\n'
                                                             '    if (displayImage && page) {\n'
                                                             "        const image = node('img', '', '', "
                                                             'own);\n'
                                                             '        image.src = displayImage;\n'
                                                             "        image.alt = (candidate ? 'Outline "
                                                             "preview for ' : data.outlineImage ? 'Saved "
                                                             "outline for ' : 'Original illustration for ') "
                                                             '+ page.title;\n'
                                                             '        visual.append(image);\n'
                                                             '    } else {\n'
                                                             "        let description = 'Create a coloring "
                                                             "book from the Pages tab in TARS.';\n"
                                                             "        if (book && !page) description = 'Add "
                                                             "a scene or blank page in TARS.';\n"
                                                             "        if (page?.source.kind === 'scene') "
                                                             "description = scene ? 'No illustration is "
                                                             "available for this scene.' : 'The source scene "
                                                             "is unavailable.';\n"
                                                             "        if (page?.source.kind === 'blank') "
                                                             "description = '';\n"
                                                             '        if (description) '
                                                             "visual.append(node('p', description, '', "
                                                             'own));\n'
                                                             '    }\n'
                                                             "    const caption = candidate ? 'Outline "
                                                             "preview · not yet saved' : data.outlineImage ? "
                                                             "'Saved outline' : data.image ? 'Original "
                                                             "illustration' : '';\n"
                                                             "    own.getElementById('caption').textContent "
                                                             '= page ? caption +\n'
                                                             "        (!page.included ? (caption ? ' · ' : "
                                                             "'') + 'Excluded' : '') : '';\n",
                                                             '    const candidate = data.outlineCandidate && '
                                                             'data.outlineCandidate.page === page?.id && '
                                                             'data.outlineCandidate.book === book?.id\n'
                                                             "        ? data.outlineCandidate.image : '';\n"
                                                             '    const outline = candidate || '
                                                             'data.outlineImage;\n'
                                                             '    updatePreviewModes(Boolean(data.image), '
                                                             'Boolean(outline));\n'
                                                             '    visual.replaceChildren();\n'
                                                             "    paper.classList.toggle('empty', "
                                                             '!data.image && !outline);\n'
                                                             "    if (previewMode === 'compare' && "
                                                             'data.image && outline) {\n'
                                                             "        const comparison = node('div', '', "
                                                             "'rr-comparison', own);\n"
                                                             "        const original = node('img', '', '', "
                                                             'own);\n'
                                                             '        original.src = data.image;\n'
                                                             "        original.alt = 'Original "
                                                             "illustration';\n"
                                                             "        const overlay = node('img', '', "
                                                             "'rr-comparison-outline', own);\n"
                                                             '        overlay.src = outline;\n'
                                                             "        overlay.alt = 'Outline';\n"
                                                             '        comparison.append(original, overlay);\n'
                                                             '        '
                                                             "visual.style.setProperty('--compare-split', "
                                                             "splitControl.value + '%');\n"
                                                             '        visual.append(comparison);\n'
                                                             '    } else {\n'
                                                             '        const source = previewMode === '
                                                             "'original' ? data.image : outline;\n"
                                                             '        if (source && page) {\n'
                                                             "            const image = node('img', '', '', "
                                                             'own);\n'
                                                             '            image.src = source;\n'
                                                             '            image.alt = (previewMode === '
                                                             "'original' ? 'Original illustration for ' : "
                                                             "'Outline for ') + page.title;\n"
                                                             '            visual.append(image);\n'
                                                             '        } else {\n'
                                                             "            let description = 'Create a "
                                                             "coloring book from the Pages tab in TARS.';\n"
                                                             '            if (book && !page) description = '
                                                             "'Add a scene or blank page in TARS.';\n"
                                                             "            if (page?.source.kind === 'scene') "
                                                             "description = scene ? 'No illustration is "
                                                             "available for this scene.' : 'The source scene "
                                                             "is unavailable.';\n"
                                                             "            if (page?.source.kind === 'blank') "
                                                             "description = '';\n"
                                                             '            if (description) '
                                                             "visual.append(node('p', description, '', "
                                                             'own));\n'
                                                             '        }\n'
                                                             '    }\n'
                                                             "    const caption = previewMode === 'compare' "
                                                             "? 'Original · Outline' :\n"
                                                             "        previewMode === 'original' && "
                                                             "data.image ? 'Original illustration' :\n"
                                                             "        candidate ? 'Outline preview · not yet "
                                                             "saved' : data.outlineImage ? 'Saved outline' : "
                                                             "'';\n"
                                                             "    own.getElementById('caption').textContent "
                                                             '= page ? caption +\n'
                                                             "        (!page.included ? (caption ? ' · ' : "
                                                             "'') + 'Excluded' : '') : '';\n"),
                                                            ('    if (pending && data.ack === pending) {\n'
                                                             "        if (lastControl === 'art-settings' || "
                                                             "lastControl === 'art-reset') settingsDraft = "
                                                             'null;',
                                                             '    if (data.outlineCandidate?.id && '
                                                             'data.outlineCandidate.id !== '
                                                             'previousData?.outlineCandidate?.id) {\n'
                                                             "        previewMode = 'outline';\n"
                                                             '    }\n'
                                                             '    if (pending && data.ack === pending) {\n'
                                                             "        if (lastControl === 'art-settings' || "
                                                             "lastControl === 'art-reset') settingsDraft = "
                                                             'null;'),
                                                            ("own.getElementById('previous').onclick = () => "
                                                             'turn(-1);',
                                                             'const previewModes = '
                                                             "document.getElementById('compare-controls');\n"
                                                             'const splitControl = '
                                                             "document.getElementById('compare-split');\n"
                                                             "let previewMode = 'outline';\n"
                                                             '\n'
                                                             'function updatePreviewModes(hasOriginal, '
                                                             'hasOutline) {\n'
                                                             '    previewModes.hidden = !hasOriginal && '
                                                             '!hasOutline;\n'
                                                             '    for (const button of '
                                                             "previewModes.querySelectorAll('button[data-preview-mode]')) "
                                                             '{\n'
                                                             '        const mode = '
                                                             'button.dataset.previewMode;\n'
                                                             "        button.disabled = mode === 'original' "
                                                             "? !hasOriginal : mode === 'outline' ? "
                                                             '!hasOutline : !(hasOriginal && hasOutline);\n'
                                                             '    }\n'
                                                             '    const selected = '
                                                             'previewModes.querySelector(\'[data-preview-mode="\' '
                                                             '+ previewMode + \'"]\');\n'
                                                             '    if (!selected || selected.disabled) '
                                                             "previewMode = hasOutline ? 'outline' : "
                                                             "'original';\n"
                                                             '    for (const button of '
                                                             "previewModes.querySelectorAll('button[data-preview-mode]')) "
                                                             '{\n'
                                                             "        button.setAttribute('aria-pressed', "
                                                             'String(button.dataset.previewMode === '
                                                             'previewMode));\n'
                                                             '    }\n'
                                                             '    splitControl.hidden = previewMode !== '
                                                             "'compare';\n"
                                                             '}\n'
                                                             '\n'
                                                             "previewModes.addEventListener('click', event "
                                                             '=> {\n'
                                                             '    const button = '
                                                             "event.target.closest('button[data-preview-mode]');\n"
                                                             '    if (!button || button.disabled) return;\n'
                                                             '    previewMode = button.dataset.previewMode;\n'
                                                             '    renderPreview();\n'
                                                             '});\n'
                                                             "splitControl.addEventListener('input', () => "
                                                             '{\n'
                                                             '    '
                                                             "document.getElementById('visual').style.setProperty('--compare-split', "
                                                             "splitControl.value + '%');\n"
                                                             '});\n'
                                                             '\n'
                                                             "own.getElementById('previous').onclick = () => "
                                                             'turn(-1);')],
 'src/fable_realm/ui/coloring_book_page.py': [('from uuid import uuid4\n',
                                               'from uuid import uuid4\n'
                                               'from datetime import datetime, timezone\n'),
                                              ('from ..application.coloring_book_state import DIFFICULTIES, '
                                               'new_coloring_state\n',
                                               'from ..application.coloring_book_state import DIFFICULTIES, '
                                               'new_coloring_state\n'
                                               'from ..application.coloring_art_settings import STYLES, '
                                               'DEFAULTS, DIFFICULTY_VALUES, normalized_art_settings\n'),
                                              ('    st.html(read_ui_asset("book_preview_layout.html"))',
                                               '    difficulty = current_page.get("difficulty") or '
                                               'book["difficulty"] if book and current_page else "Standard"\n'
                                               '    project_difficulty = book["difficulty"] if book else '
                                               '"Standard"\n'
                                               '    def presets(level):\n'
                                               '        line, detail, background = '
                                               'DIFFICULTY_VALUES.get(level, DIFFICULTY_VALUES["Standard"])\n'
                                               '        return dict(DEFAULTS, line=line, detail=detail, '
                                               'background=background)\n'
                                               '\n'
                                               '    st.html(read_ui_asset("book_preview_layout.html"))'),
                                              ('            outlineCandidate=session.get("candidate"), '
                                               'difficulties=DIFFICULTIES,',
                                               '            outlineCandidate=session.get("candidate"), '
                                               'difficulties=DIFFICULTIES,\n'
                                               '            artStyles=[{"key": key, "label": label} for key, '
                                               'label in STYLES.items()],\n'
                                               '            artDefaults=presets(difficulty), '
                                               'projectArtDefaults=presets(project_difficulty),'),
                                              ('                if action.get("op") not in ("select", '
                                               '"open"):',
                                               '                if action.get("op") not in ("select", '
                                               '"open", "activate_outline"):'),
                                              ('            variant = {key: candidate[key] for key in ("id", '
                                               '"method", "image")}',
                                               '            variant = {key: candidate[key] for key in ("id", '
                                               '"method", "image", "settings", "difficulty", "created_at")}'),
                                              ('        if method == "local":\n'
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
                                               '        }',
                                               '        settings = '
                                               'normalized_art_settings(action.get("settings"))\n'
                                               '        difficulty = page.get("difficulty") or '
                                               'book["difficulty"]\n'
                                               '        if method == "local":\n'
                                               '            result_bytes = local_outline(source, '
                                               'settings=settings)\n'
                                               '        else:\n'
                                               '            if provider is None:\n'
                                               '                raise ValueError("The image provider is '
                                               'unavailable.")\n'
                                               '            result_bytes = ai_outline(provider, scene, '
                                               'difficulty, method, source, settings)\n'
                                               '        result["candidate"] = {\n'
                                               '            "id": uuid4().hex, "book": book["id"], "page": '
                                               'page["id"], "method": method,\n'
                                               '            "image": "data:image/png;base64," + '
                                               'base64.b64encode(result_bytes).decode("ascii"),\n'
                                               '            "settings": settings, "difficulty": difficulty,\n'
                                               '            "created_at": '
                                               'datetime.now(timezone.utc).isoformat(),\n'
                                               '        }')]}

new_files = {'src/fable_realm/application/coloring_art_settings.py': '"""Validate illustration settings shared by '
                                                         'coloring books and pages."""\n'
                                                         '\n'
                                                         'STYLES = {\n'
                                                         '    "classic": "Classic Coloring",\n'
                                                         '    "cartoon": "Cartoon",\n'
                                                         '    "storybook": "Storybook",\n'
                                                         '    "comic": "Comic",\n'
                                                         '    "manga": "Manga",\n'
                                                         '    "fantasy": "Fantasy",\n'
                                                         '    "realistic": "Realistic Outline",\n'
                                                         '    "mandala": "Mandala",\n'
                                                         '    "stained_glass": "Stained Glass",\n'
                                                         '    "geometric": "Geometric",\n'
                                                         '    "botanical": "Botanical",\n'
                                                         '    "zentangle": "Zentangle",\n'
                                                         '}\n'
                                                         'DEFAULTS = {\n'
                                                         '    "style": "classic",\n'
                                                         '    "line": 50,\n'
                                                         '    "detail": 50,\n'
                                                         '    "background": 50,\n'
                                                         '    "closed": True,\n'
                                                         '    "white": True,\n'
                                                         '    "no_shading": True,\n'
                                                         '    "preserve": True,\n'
                                                         '    "border": False,\n'
                                                         '    "remove_background": False,\n'
                                                         '}\n'
                                                         'DIFFICULTY_VALUES = {\n'
                                                         '    "Little Artists": (80, 15, 10),\n'
                                                         '    "Kids": (72, 25, 20),\n'
                                                         '    "Junior": (62, 38, 32),\n'
                                                         '    "Standard": (50, 50, 50),\n'
                                                         '    "Advanced": (40, 70, 70),\n'
                                                         '    "Expert": (30, 88, 85),\n'
                                                         '}\n'
                                                         '\n'
                                                         '\n'
                                                         'def normalized_art_settings(value, '
                                                         'partial=False):\n'
                                                         '    if not isinstance(value, dict):\n'
                                                         '        raise ValueError("Invalid illustration '
                                                         'settings.")\n'
                                                         '    if any(key not in DEFAULTS for key in value):\n'
                                                         '        raise ValueError("Unknown illustration '
                                                         'setting.")\n'
                                                         '    normalized = {} if partial else '
                                                         'dict(DEFAULTS)\n'
                                                         '    for key, item in value.items():\n'
                                                         '        if key == "style":\n'
                                                         '            if item not in STYLES:\n'
                                                         '                raise ValueError("Choose a valid '
                                                         'illustration style.")\n'
                                                         '        elif key in ("line", "detail", '
                                                         '"background"):\n'
                                                         '            if isinstance(item, bool) or not '
                                                         'isinstance(item, int) or not 0 <= item <= 100:\n'
                                                         '                raise ValueError("Illustration '
                                                         'sliders must be between 0 and 100.")\n'
                                                         '        elif not isinstance(item, bool):\n'
                                                         '            raise ValueError("Invalid illustration '
                                                         'option.")\n'
                                                         '        normalized[key] = item\n'
                                                         '    return normalized\n'
                                                         '\n'
                                                         '\n'
                                                         'def effective_art_settings(book, page):\n'
                                                         '    difficulty = page.get("difficulty") or '
                                                         'book.get("difficulty", "Standard")\n'
                                                         '    line, detail, background = '
                                                         'DIFFICULTY_VALUES.get(difficulty, '
                                                         'DIFFICULTY_VALUES["Standard"])\n'
                                                         '    defaults = dict(DEFAULTS, line=line, '
                                                         'detail=detail, background=background)\n'
                                                         '    global_values = '
                                                         'normalized_art_settings(book.get("art_settings", '
                                                         '{}), partial=True)\n'
                                                         '    page_values = '
                                                         'normalized_art_settings(page.get("art_settings", '
                                                         '{}), partial=True)\n'
                                                         '    defaults.update(global_values)\n'
                                                         '    defaults.update(page_values)\n'
                                                         '    return defaults\n'
                                                         '\n'
                                                         '\n'
                                                         '# MANUAL TESTS\n'
                                                         '# Save project settings, override a single page '
                                                         'and clear the override.\n'
                                                         '# Check every difficulty preset and reject invalid '
                                                         'slider and style values.\n'}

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
    backup=root / datetime.now().strftime("reading_room_10ef_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Coloring Book 10E + 10F. Kopia:",backup)

if __name__=="__main__":
    main()

