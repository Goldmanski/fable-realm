"""Fable Realm - Book Design 09F.2 and 09F.3."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/assets/interface/book_designer.html': [('        <div class="rr-design-fields" '
                                                             'role="tabpanel" id="rr-design-page-panel" '
                                                             'data-design-panel="page" '
                                                             'aria-labelledby="rr-design-page">\n'
                                                             '            <label><span>Format</span><select '
                                                             'data-book-design="format">\n'
                                                             '                <option value="a5">A5 · 148 × '
                                                             '210 mm</option>\n'
                                                             '                <option value="trade">Trade · 6 '
                                                             '× 9 in</option>\n'
                                                             '                <option value="a4">A4 · 210 × '
                                                             '297 mm</option>\n'
                                                             '            </select></label>\n'
                                                             '            <label><span>Margins <output '
                                                             'data-book-value="margin">43 px</output></span>\n'
                                                             '                <input data-book-design="margin" '
                                                             'type="range" min="30" max="62" step="1" '
                                                             'value="43"></label>\n'
                                                             '        </div>\n',
                                                             '        <div class="rr-design-fields '
                                                             'rr-page-fields" role="tabpanel" '
                                                             'id="rr-design-page-panel" '
                                                             'data-design-panel="page" '
                                                             'aria-labelledby="rr-design-page">\n'
                                                             '            <label><span>Format</span><select '
                                                             'data-book-design="format">\n'
                                                             '                <option value="a5">A5 · 148 × '
                                                             '210 mm</option>\n'
                                                             '                <option value="a4">A4 · 210 × '
                                                             '297 mm</option>\n'
                                                             '                <option value="a6">A6 · 105 × '
                                                             '148 mm</option>\n'
                                                             '                <option value="b5">B5 · 176 × '
                                                             '250 mm</option>\n'
                                                             '                <option value="b6">B6 · 125 × '
                                                             '176 mm</option>\n'
                                                             '                <option value="trade">Trade · 6 '
                                                             '× 9 in</option>\n'
                                                             '                <option value="pocket">Pocket · '
                                                             '5 × 8 in</option>\n'
                                                             '                <option value="digest">Digest · '
                                                             '5.5 × 8.5 in</option>\n'
                                                             '                <option value="square">Square · '
                                                             '210 × 210 mm</option>\n'
                                                             '                <option value="landscape">A5 '
                                                             'Landscape · 210 × 148 mm</option>\n'
                                                             '                <option '
                                                             'value="custom">Custom</option>\n'
                                                             '            </select></label>\n'
                                                             '            <label data-custom-format '
                                                             'hidden><span>Width (mm)</span><input '
                                                             'data-book-design="customWidth" type="number" '
                                                             'min="105" max="340" step="any" '
                                                             'required></label>\n'
                                                             '            <label data-custom-format '
                                                             'hidden><span>Height (mm)</span><input '
                                                             'data-book-design="customHeight" type="number" '
                                                             'min="105" max="340" step="any" '
                                                             'required></label>\n'
                                                             '            <label><span>Paper</span><select '
                                                             'data-book-design="paper">\n'
                                                             '                <option '
                                                             'value="original">Original Cream</option>\n'
                                                             '                <option value="white">Pure '
                                                             'White</option>\n'
                                                             '                <option value="natural">Natural '
                                                             'White</option>\n'
                                                             '                <option '
                                                             'value="ivory">Ivory</option>\n'
                                                             '                <option value="cream">Warm '
                                                             'Cream</option>\n'
                                                             '                <option '
                                                             'value="antique">Antique</option>\n'
                                                             '                <option '
                                                             'value="parchment">Parchment</option>\n'
                                                             '                <option '
                                                             'value="recycled">Recycled</option>\n'
                                                             '                <option '
                                                             'value="midnight">Midnight</option>\n'
                                                             '                <option '
                                                             'value="custom">Custom</option>\n'
                                                             '            </select></label>\n'
                                                             '            <label data-custom-paper '
                                                             'hidden><span>Paper color</span><input '
                                                             'data-book-design="paperTint" '
                                                             'type="color"></label>\n'
                                                             '            <label class="rr-book-check"><input '
                                                             'data-book-design="printPaper" type="checkbox">\n'
                                                             '                <span>Include paper color in '
                                                             'PDF</span></label>\n'
                                                             '            <fieldset class="rr-margin-fields">\n'
                                                             '                <legend>Margins (mm)</legend>\n'
                                                             '                <label><span>Top</span><input '
                                                             'data-book-design="marginTop" type="number" '
                                                             'min="0" step="any" required></label>\n'
                                                             '                <label><span>Bottom</span><input '
                                                             'data-book-design="marginBottom" type="number" '
                                                             'min="8" step="any" required></label>\n'
                                                             '                <label><span>Inner</span><input '
                                                             'data-book-design="marginInner" type="number" '
                                                             'min="0" step="any" required></label>\n'
                                                             '                <label><span>Outer</span><input '
                                                             'data-book-design="marginOuter" type="number" '
                                                             'min="0" step="any" required></label>\n'
                                                             '            </fieldset>\n'
                                                             '        </div>\n'
                                                             '        <div class="rr-design-fields '
                                                             'rr-style-fields" role="tabpanel" '
                                                             'id="rr-design-style-panel" '
                                                             'data-design-panel="style" '
                                                             'aria-labelledby="rr-design-style" hidden>\n'
                                                             '            <label><span>Publication '
                                                             'style</span><select data-style-picker>\n'
                                                             '                <option value="classic">Classic '
                                                             'Novel</option>\n'
                                                             '                <option value="modern">Modern '
                                                             'Fiction</option>\n'
                                                             '                <option value="fantasy">Dark '
                                                             'Fantasy</option>\n'
                                                             '                <option value="epic">Epic '
                                                             'Fantasy</option>\n'
                                                             '                <option value="scifi">Science '
                                                             'Fiction</option>\n'
                                                             '                <option '
                                                             'value="cyberpunk">Cyberpunk</option>\n'
                                                             '                <option '
                                                             'value="victorian">Victorian</option>\n'
                                                             '                <option '
                                                             'value="fairytale">Fairytale</option>\n'
                                                             '                <option '
                                                             'value="children">Children’s Book</option>\n'
                                                             '                <option '
                                                             'value="artbook">Artbook</option>\n'
                                                             '                <option '
                                                             'value="noir">Noir</option>\n'
                                                             '            </select></label>\n'
                                                             '            <div '
                                                             'class="rr-preset-actions"><button type="button" '
                                                             'data-preset-action="apply">Apply '
                                                             'style</button></div>\n'
                                                             '            <label><span>My '
                                                             'presets</span><select data-preset-picker '
                                                             'aria-label="My presets"></select></label>\n'
                                                             '            <div class="rr-preset-actions">\n'
                                                             '                <button type="button" '
                                                             'data-preset-action="load" disabled>Apply '
                                                             'preset</button>\n'
                                                             '                <button type="button" '
                                                             'data-preset-action="delete" disabled>Delete '
                                                             'preset</button>\n'
                                                             '            </div>\n'
                                                             '            <label><span>Preset '
                                                             'name</span><input data-preset-name type="text" '
                                                             'maxlength="48"></label>\n'
                                                             '            <div '
                                                             'class="rr-preset-actions"><button type="button" '
                                                             'data-preset-action="save">Save current '
                                                             'design</button></div>\n'
                                                             '            <span class="rr-preset-feedback" '
                                                             'data-preset-status role="status"></span>\n'
                                                             '        </div>\n'),
                                                            ('            <button type="button" role="tab" '
                                                             'id="rr-design-art"',
                                                             '            <button type="button" role="tab" '
                                                             'id="rr-design-style" data-design-tab="style" '
                                                             'aria-selected="false" '
                                                             'aria-controls="rr-design-style-panel" '
                                                             'tabindex="-1">STYLE</button>\n'
                                                             '            <button type="button" role="tab" '
                                                             'id="rr-design-art"')],
 'src/fable_realm/ui/assets/interface/book_preview.html': [('const formats = {\n'
                                                            "    a5: {width: 420, height: 596, label: 'A5', "
                                                            'paperWidth: 148, paperHeight: 210},\n'
                                                            "    trade: {width: 432, height: 648, label: '6 × "
                                                            "9 in', paperWidth: 152.4, paperHeight: 228.6},\n"
                                                            "    a4: {width: 480, height: 679, label: 'A4', "
                                                            'paperWidth: 210, paperHeight: 297}\n'
                                                            '};\n',
                                                            'function trim(label, paperWidth, paperHeight) {\n'
                                                            '    const scale = 620 / Math.max(paperWidth, '
                                                            'paperHeight);\n'
                                                            '    return {label, paperWidth, paperHeight, '
                                                            'width: Math.round(paperWidth * scale),\n'
                                                            '        height: Math.round(paperHeight * '
                                                            'scale)};\n'
                                                            '}\n'
                                                            '\n'
                                                            'const formats = {\n'
                                                            "    a5: {width: 420, height: 596, label: 'A5', "
                                                            'paperWidth: 148, paperHeight: 210},\n'
                                                            "    trade: {width: 432, height: 648, label: '6 × "
                                                            "9 in', paperWidth: 152.4, paperHeight: 228.6},\n"
                                                            "    a4: {width: 480, height: 679, label: 'A4', "
                                                            'paperWidth: 210, paperHeight: 297},\n'
                                                            "    a6: trim('A6', 105, 148),\n"
                                                            "    b5: trim('B5', 176, 250),\n"
                                                            "    b6: trim('B6', 125, 176),\n"
                                                            "    pocket: trim('5 × 8 in', 127, 203.2),\n"
                                                            "    digest: trim('5.5 × 8.5 in', 139.7, 215.9),\n"
                                                            "    square: trim('Square', 210, 210),\n"
                                                            "    landscape: trim('A5 Landscape', 210, 148),\n"
                                                            "    custom: trim('Custom', 148, 210)\n"
                                                            '};\n'
                                                            '\n'
                                                            'const papers = {\n'
                                                            "    original: '#f8efde', white: '#ffffff', "
                                                            "natural: '#faf9f5', ivory: '#fff8e7',\n"
                                                            "    cream: '#f5ebd7', antique: '#e9d8b5', "
                                                            "parchment: '#e4cca1',\n"
                                                            "    recycled: '#ddd7c9', midnight: '#151a24'\n"
                                                            '};\n'
                                                            "const marginSides = ['Top', 'Bottom', 'Inner', "
                                                            "'Outer'];\n"
                                                            '\n'
                                                            'function bookFormat(settings) {\n'
                                                            "    if (settings.format === 'custom') return "
                                                            "trim('Custom', settings.customWidth, "
                                                            'settings.customHeight);\n'
                                                            '    return formats[settings.format];\n'
                                                            '}\n'
                                                            '\n'
                                                            'function millimetersPerPixel(format, vertical) {\n'
                                                            '    if (vertical) return (format.paperHeight - '
                                                            '.2) / format.height;\n'
                                                            '    return format.paperWidth / format.width;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function marginLimit(format, side) {\n'
                                                            "    const vertical = side === 'Top' || side === "
                                                            "'Bottom';\n"
                                                            '    const dimension = vertical ? '
                                                            'format.paperHeight : format.paperWidth;\n'
                                                            '    return Math.floor(dimension * .23);\n'
                                                            '}\n'
                                                            '\n'
                                                            'function effectiveMargin(settings, side) {\n'
                                                            '    const format = bookFormat(settings);\n'
                                                            "    const vertical = side === 'Top' || side === "
                                                            "'Bottom';\n"
                                                            '    let original = settings.margin;\n'
                                                            "    if (side === 'Top') original += 2;\n"
                                                            "    if (side === 'Bottom') original += 5;\n"
                                                            "    const value = settings['margin' + side] ?? "
                                                            'original * millimetersPerPixel(format, '
                                                            'vertical);\n'
                                                            "    const minimum = side === 'Bottom' ? 8 : 0;\n"
                                                            '    return Math.max(minimum, '
                                                            'Math.min(marginLimit(format, side), value));\n'
                                                            '}\n'
                                                            '\n'
                                                            'function paperColor(settings) {\n'
                                                            "    if (settings.paper === 'custom') return "
                                                            'settings.paperTint;\n'
                                                            '    return papers[settings.paper];\n'
                                                            '}\n'
                                                            '\n'
                                                            'function darkInk(background) {\n'
                                                            '    const channels = '
                                                            'background.slice(1).match(/../g).map(channel => '
                                                            '{\n'
                                                            '        const value = parseInt(channel, 16) / '
                                                            '255;\n'
                                                            '        return value <= .04045 ? value / 12.92 : '
                                                            '((value + .055) / 1.055) ** 2.4;\n'
                                                            '    });\n'
                                                            '    const brightness = .2126 * channels[0] + '
                                                            '.7152 * channels[1] + .0722 * channels[2];\n'
                                                            '    return brightness >= .18;\n'
                                                            '}\n'
                                                            '\n'),
                                                           ("const defaults = {format: 'a5', font: 'georgia', "
                                                            'fontSize: 16, leading: 1.48, margin: 43, layout: '
                                                            "'balanced', illustrations: true};",
                                                            'const defaults = {\n'
                                                            "    format: 'a5', font: 'georgia', fontSize: 16, "
                                                            'leading: 1.48, margin: 43,\n'
                                                            "    layout: 'balanced', illustrations: true, "
                                                            "paper: 'original', paperTint: '#f8efde',\n"
                                                            '    printPaper: true, customWidth: 148, '
                                                            "customHeight: 210, finish: 'classic'\n"
                                                            '};'),
                                                           ('    return {\n'
                                                            '        format: Object.hasOwn(formats, '
                                                            'candidate.format)',
                                                            '    const normalized = {\n'
                                                            "        customWidth: number('customWidth', 105, "
                                                            '340),\n'
                                                            "        customHeight: number('customHeight', 105, "
                                                            '340),\n'
                                                            '        format: Object.hasOwn(formats, '
                                                            'candidate.format)'),
                                                           ('        typography: '
                                                            'normalizeType(candidate.typography)\n'
                                                            '    };\n'
                                                            '}',
                                                            '        typography: '
                                                            'normalizeType(candidate.typography),\n'
                                                            "        paper: candidate.paper === 'custom' || "
                                                            'Object.hasOwn(papers, candidate.paper) ? '
                                                            'candidate.paper : defaults.paper,\n'
                                                            '        paperTint: '
                                                            '/^#[a-f\\d]{6}$/i.test(candidate.paperTint) ? '
                                                            'candidate.paperTint : defaults.paperTint,\n'
                                                            '        printPaper: typeof candidate.printPaper '
                                                            "=== 'boolean' ? candidate.printPaper : "
                                                            'defaults.printPaper,\n'
                                                            "        finish: ['classic', 'ornament', 'plain', "
                                                            "'rule'].includes(candidate.finish) ? "
                                                            'candidate.finish : defaults.finish\n'
                                                            '    };\n'
                                                            '    for (const side of marginSides) {\n'
                                                            "        const key = 'margin' + side;\n"
                                                            '        const value = candidate[key];\n'
                                                            "        if (typeof value === 'number' && "
                                                            'Number.isFinite(value) && value >= 0) '
                                                            'normalized[key] = value;\n'
                                                            '    }\n'
                                                            '    return normalized;\n'
                                                            '}'),
                                                           ('const points = '
                                                            'pointsPerSheetPixel(formats[design.format]);',
                                                            'const points = '
                                                            'pointsPerSheetPixel(bookFormat(design));'),
                                                           ('        format: formats[design.format].label,',
                                                            '        format: bookFormat(design).label,'),
                                                           ('function fit() {\n'
                                                            '    const format = formats[design.format];',
                                                            'function fit() {\n'
                                                            '    const format = bookFormat(design);'),
                                                           ('function applyDesign() {\n'
                                                            '    const format = formats[design.format];',
                                                            'function applyDesign() {\n'
                                                            '    const format = bookFormat(design);'),
                                                           ('function preparePrintPages() {\n'
                                                            '    const format = formats[design.format];',
                                                            'function preparePrintPages() {\n'
                                                            '    const format = bookFormat(design);'),
                                                           ('const tocSize = 10;\n'
                                                            'const afterContents = tocStart + '
                                                            'Math.ceil(book.chapters.length / tocSize);',
                                                            'let afterContents;'),
                                                           ("    const page = sheet('', blank ? 'Blank page' : "
                                                            "'Page ' + number);\n"
                                                            '    content',
                                                            "    const page = sheet('', blank ? 'Blank page' : "
                                                            "'Page ' + number);\n"
                                                            '    page.dataset.sheetSide = (bodyStart + '
                                                            "body.length) % 2 === 0 ? 'right' : 'left';\n"
                                                            '    content'),
                                                           ('function compose() {\n    const startsWithPlate',
                                                            'function compose() {\n'
                                                            '    const format = bookFormat(design);\n'
                                                            '    const verticalMm = '
                                                            'millimetersPerPixel(format, true);\n'
                                                            '    const textHeight = format.height - '
                                                            "(effectiveMargin(design, 'Top') + "
                                                            "effectiveMargin(design, 'Bottom')) / verticalMm;\n"
                                                            '    const tocSize = Math.max(1, Math.min(10, '
                                                            'Math.floor((textHeight - 55) / 42)));\n'
                                                            '    afterContents = tocStart + '
                                                            'Math.ceil(book.chapters.length / tocSize);\n'
                                                            '    const startsWithPlate'),
                                                           ('    pages.push(back);\n'
                                                            '    last = pages.length - 1;',
                                                            '    pages.push(back);\n'
                                                            '    for (let index = 1; index < bodyStart; '
                                                            'index++) {\n'
                                                            '        pages[index].dataset.sheetSide = index % '
                                                            "2 === 0 ? 'right' : 'left';\n"
                                                            '    }\n'
                                                            '    last = pages.length - 1;'),
                                                           ('margin: -20px 0 15px calc(-1 * '
                                                            'var(--page-margin)); background: #e9dbc0;',
                                                            'margin: max(-20px, calc(-1 * var(--margin-top))) '
                                                            '0 15px calc(-1 * var(--pad-left)); background: '
                                                            '#e9dbc0;'),
                                                           ('width: var(--sheet-width); height: 208px;',
                                                            'width: var(--sheet-width); height: min(208px, '
                                                            'calc(var(--sheet-height) * .35));'),
                                                           ('#book-print { display: none; }',
                                                            '.page:not(.cover) {\n'
                                                            '    --pad-left: var(--margin-outer);\n'
                                                            '    --pad-right: var(--margin-inner);\n'
                                                            '    padding: var(--margin-top) var(--pad-right) '
                                                            'var(--margin-bottom) var(--pad-left);\n'
                                                            '}\n'
                                                            '.page:not(.cover)[data-sheet-side="right"] {\n'
                                                            '    --pad-left: var(--margin-inner);\n'
                                                            '    --pad-right: var(--margin-outer);\n'
                                                            '}\n'
                                                            ':root:not([data-original-paper]) '
                                                            '.page:not(.cover) { background: '
                                                            'var(--paper-color); }\n'
                                                            ':root:not([data-original-paper]) '
                                                            '.page.left:not(.cover) {\n'
                                                            '    background: linear-gradient(90deg, '
                                                            'transparent 82%, #0003), var(--paper-color);\n'
                                                            '}\n'
                                                            ':root:not([data-original-paper]) '
                                                            '.page.right:not(.cover) {\n'
                                                            '    background: linear-gradient(90deg, #0003, '
                                                            'transparent 16%), var(--paper-color);\n'
                                                            '}\n'
                                                            '.page:not(.cover) {\n'
                                                            '    color: var(--paper-ink, #272019);\n'
                                                            '}\n'
                                                            '.chapter-label, .initial::first-letter, .folio, '
                                                            '.speaker, .page:not(.cover) .toc button {\n'
                                                            '    color: var(--paper-accent, #654b33);\n'
                                                            '}\n'
                                                            ':root[data-edition-finish="plain"] '
                                                            '.initial::first-letter {\n'
                                                            '    font-size: inherit; line-height: inherit; '
                                                            'color: inherit;\n'
                                                            '}\n'
                                                            ':root[data-edition-finish="plain"] '
                                                            '.scene-opening.follows-scene { border-top-color: '
                                                            'transparent; }\n'
                                                            ':root[data-edition-finish="ornament"] '
                                                            '.scene-opening.follows-scene {\n'
                                                            '    border-top: 3px double var(--paper-accent);\n'
                                                            '}\n'
                                                            ':root[data-edition-finish="ornament"] '
                                                            '.chapter-heading { letter-spacing: .035em; }\n'
                                                            ':root[data-edition-finish="rule"] '
                                                            '.chapter-heading {\n'
                                                            '    border-left: 3px solid var(--paper-accent); '
                                                            'padding-left: .5em;\n'
                                                            '}\n'
                                                            ':root[data-edition-finish="rule"] .folio { '
                                                            'inset-inline: var(--pad-left) var(--pad-right); '
                                                            'text-align: left; }\n'
                                                            ':root[data-edition-finish="rule"] '
                                                            '[data-sheet-side="right"] .folio { text-align: '
                                                            'right; }\n'
                                                            '#book-print { display: none; }'),
                                                           ('    #book-print .page:not(.cover) { background: '
                                                            '#f8efde; }',
                                                            '    #book-print .print-sheet .page:not(.cover) { '
                                                            'background: var(--paper-color); }\n'
                                                            '    #book-print[data-no-paper] {\n'
                                                            '        --paper-color: #ffffff;\n'
                                                            '        --paper-ink: #272019;\n'
                                                            '        --paper-accent: #654b33;\n'
                                                            '    }'),
                                                           ('        color: #36281e;\n'
                                                            '        border-bottom: 1px solid #95775155;',
                                                            '        color: var(--paper-accent, #36281e);\n'
                                                            '        border-bottom: 1px solid #95775155;'),
                                                           ("    vars.setProperty('--page-margin', "
                                                            "design.margin + 'px');",
                                                            "    vars.setProperty('--page-margin', "
                                                            "design.margin + 'px');\n"
                                                            '    for (const side of marginSides) {\n'
                                                            "        const vertical = side === 'Top' || side "
                                                            "=== 'Bottom';\n"
                                                            '        const pixels = effectiveMargin(design, '
                                                            'side) / millimetersPerPixel(format, vertical);\n'
                                                            "        vars.setProperty('--margin-' + "
                                                            "side.toLowerCase(), pixels + 'px');\n"
                                                            '    }\n'
                                                            '    const color = paperColor(design);\n'
                                                            '    const useDarkInk = darkInk(color);\n'
                                                            "    vars.setProperty('--paper-color', color);\n"
                                                            "    vars.setProperty('--paper-ink', useDarkInk ? "
                                                            "'#272019' : '#fff8ec');\n"
                                                            "    vars.setProperty('--paper-accent', useDarkInk "
                                                            "? '#513d30' : '#e8d2ac');\n"
                                                            '    '
                                                            "document.documentElement.toggleAttribute('data-original-paper', "
                                                            "design.paper === 'original');\n"
                                                            '    '
                                                            'document.documentElement.dataset.editionFinish = '
                                                            'design.finish;'),
                                                           ("        if (field.type === 'checkbox') "
                                                            'field.checked = design[key];\n'
                                                            '        else if (Number(field.value) !== '
                                                            'design[key] && field.value !== '
                                                            'String(design[key])) {\n'
                                                            '            field.value = design[key];\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '    syncType(panel);',
                                                            "        if (field.type === 'checkbox') "
                                                            'field.checked = design[key];\n'
                                                            "        else if (field.type === 'number' && "
                                                            'field.ownerDocument.activeElement === field) '
                                                            'continue;\n'
                                                            "        else if (key.startsWith('margin')) {\n"
                                                            '            const side = key.slice(6);\n'
                                                            '            field.max = '
                                                            'marginLimit(bookFormat(design), side);\n'
                                                            '            field.value = '
                                                            'String(Number(effectiveMargin(design, '
                                                            'side).toFixed(2)));\n'
                                                            '        } else if (field.value !== '
                                                            'String(design[key])) {\n'
                                                            '            field.value = design[key];\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '    for (const field of '
                                                            "panel.querySelectorAll('[data-custom-format]')) "
                                                            "field.hidden = design.format !== 'custom';\n"
                                                            '    '
                                                            "panel.querySelector('[data-custom-paper]').hidden "
                                                            "= design.paper !== 'custom';\n"
                                                            '    if '
                                                            "(!panel.querySelector('[data-preset-picker]').options.length) "
                                                            'syncPresets(panel);\n'
                                                            '    syncType(panel);'),
                                                           ('    for (const output of '
                                                            "panel.querySelectorAll('[data-book-value]')) {\n"
                                                            '        const key = output.dataset.bookValue;\n'
                                                            "        const value = design[key] + ' px'; // "
                                                            'Page geometry uses logical preview pixels.\n'
                                                            '        if (output.textContent !== value) '
                                                            'output.textContent = value;\n'
                                                            '    }\n'
                                                            '}\n'
                                                            '\n'
                                                            'let nextDesign;',
                                                            '}\n'
                                                            '\n'
                                                            '// Coalesce settings before measuring the next '
                                                            'layout.\n'
                                                            'let nextDesign;'),
                                                           ('function queueDesign(changes, reset = false) {',
                                                            'function queueDesign(changes, reset = false, '
                                                            'previewInterior = false) {'),
                                                           ('        else if (sceneIndex >= 0) destination = '
                                                            'bodyStart + sceneStarts[sceneIndex];\n'
                                                            '        show(destination);',
                                                            '        else if (sceneIndex >= 0) destination = '
                                                            'bodyStart + sceneStarts[sceneIndex];\n'
                                                            '        if (previewInterior && (onBackCover || '
                                                            'previousPage < bodyStart)) destination = '
                                                            'bodyStart + chapterStarts[0];\n'
                                                            '        show(destination);'),
                                                           ("    if (event.type === 'input' && input.type !== "
                                                            "'range') return;\n"
                                                            '    queueDesign({[input.dataset.bookDesign]: '
                                                            "input.type === 'checkbox' ? input.checked : "
                                                            'input.value});',
                                                            "    if (event.type === 'input') return;\n"
                                                            '    const key = input.dataset.bookDesign;\n'
                                                            '    let value = input.value;\n'
                                                            "    if (input.type === 'checkbox') value = "
                                                            'input.checked;\n'
                                                            "    if (input.type === 'number') {\n"
                                                            '        if (!input.checkValidity() || '
                                                            '!Number.isFinite(input.valueAsNumber)) {\n'
                                                            '            input.reportValidity();\n'
                                                            '            return;\n'
                                                            '        }\n'
                                                            '        value = input.valueAsNumber;\n'
                                                            '    }\n'
                                                            '    queueDesign({[key]: value}, false, key === '
                                                            "'paper' || key === 'paperTint');"),
                                                           ("shell?.addEventListener('input', designerChanged, "
                                                            'listenerOptions);\n'
                                                            "shell?.addEventListener('change', "
                                                            'designerChanged, listenerOptions);',
                                                            '// Page geometry uses committed values so typing '
                                                            'does not interrupt pagination.\n'
                                                            "shell?.addEventListener('change', "
                                                            'designerChanged, listenerOptions);\n'
                                                            "shell?.addEventListener('change', event => {\n"
                                                            '    const picker = '
                                                            "event.target.closest('.rr-book-design "
                                                            "[data-preset-picker]');\n"
                                                            '    if (picker && bookHost?.isConnected) '
                                                            'syncPresets(picker.closest(\'[data-design-panel="style"]\'));\n'
                                                            '}, listenerOptions);'),
                                                           ("let activeTypeRole = 'body';",
                                                            'const styleDefinitions = {\n'
                                                            "    classic: {paper: 'original', font: 'georgia', "
                                                            'size: 10.5, leading: 1.45, chapter: 21, scene: '
                                                            "14, margin: [16, 18, 19, 15], layout: 'balanced', "
                                                            "finish: 'classic'},\n"
                                                            "    modern: {paper: 'natural', font: "
                                                            "'constantia', size: 10, leading: 1.4, titleFont: "
                                                            "'calibri', chapter: 21, scene: 13, margin: [15, "
                                                            "17, 18, 14], layout: 'balanced', finish: "
                                                            "'plain'},\n"
                                                            "    fantasy: {paper: 'antique', font: 'palatino', "
                                                            'size: 11, leading: 1.48, chapter: 25, scene: 16, '
                                                            "margin: [17, 19, 20, 16], layout: 'illustrated', "
                                                            "finish: 'ornament'},\n"
                                                            "    epic: {paper: 'cream', font: 'sitka', size: "
                                                            '11, leading: 1.5, chapter: 27, scene: 17, margin: '
                                                            "[18, 20, 20, 17], layout: 'illustrated', finish: "
                                                            "'ornament'},\n"
                                                            "    scifi: {paper: 'natural', font: 'cambria', "
                                                            "size: 10.5, leading: 1.42, titleFont: 'tahoma', "
                                                            'chapter: 22, scene: 14, margin: [15, 17, 18, 14], '
                                                            "layout: 'cinematic', finish: 'rule'},\n"
                                                            "    cyberpunk: {paper: 'midnight', font: "
                                                            "'calibri', size: 11, leading: 1.42, titleFont: "
                                                            "'consolas', chapter: 21, scene: 14, margin: [15, "
                                                            "18, 17, 14], layout: 'cinematic', finish: "
                                                            "'rule'},\n"
                                                            "    victorian: {paper: 'parchment', font: "
                                                            "'times', size: 10.5, leading: 1.42, chapter: 22, "
                                                            'scene: 14, margin: [17, 19, 20, 16], layout: '
                                                            "'balanced', finish: 'ornament'},\n"
                                                            "    fairytale: {paper: 'ivory', font: 'palatino', "
                                                            'size: 12, leading: 1.5, chapter: 24, scene: 17, '
                                                            "margin: [15, 18, 18, 15], layout: 'illustrated', "
                                                            "finish: 'ornament'},\n"
                                                            "    children: {paper: 'white', font: 'candara', "
                                                            'size: 14, leading: 1.55, chapter: 24, scene: 18, '
                                                            "margin: [14, 17, 16, 14], layout: 'illustrated', "
                                                            "finish: 'plain'},\n"
                                                            "    artbook: {paper: 'natural', font: 'cambria', "
                                                            "size: 10, leading: 1.5, titleFont: 'candara', "
                                                            'chapter: 21, scene: 14, margin: [15, 18, 18, 15], '
                                                            "layout: 'illustrated', finish: 'plain'},\n"
                                                            "    noir: {paper: 'recycled', font: 'times', "
                                                            "size: 10.5, leading: 1.42, titleFont: 'arial', "
                                                            'chapter: 23, scene: 15, margin: [16, 19, 18, 15], '
                                                            "layout: 'balanced', finish: 'rule'}\n"
                                                            '};\n'
                                                            '\n'
                                                            'const presetStorageKey = book.presetKey ? '
                                                            "'fable.book.presets.' + book.presetKey : '';\n"
                                                            'let library = [];\n'
                                                            'try {\n'
                                                            '    const savedLibrary = presetStorageKey && '
                                                            'JSON.parse(localStorage.getItem(presetStorageKey));\n'
                                                            '    if (Array.isArray(savedLibrary)) {\n'
                                                            '        for (const preset of '
                                                            'savedLibrary.slice(0, 30)) {\n'
                                                            "            if (typeof preset?.name === 'string' "
                                                            '&& preset.name.trim() && preset.name.length <= 48 '
                                                            '&&\n'
                                                            '                preset.design && typeof '
                                                            "preset.design === 'object') {\n"
                                                            '                library.push({name: preset.name, '
                                                            'design: normalizeDesign(preset.design)});\n'
                                                            '            }\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '} catch (_) { /* A missing or unreadable library '
                                                            'starts empty. */ }\n'
                                                            '\n'
                                                            'function styleSettings(style) {\n'
                                                            '    const settings = {paper: style.paper, finish: '
                                                            'style.finish, layout: style.layout, '
                                                            'illustrations: true,\n'
                                                            '        typography: {\n'
                                                            '            body: {font: style.font, size: '
                                                            'style.size, leading: style.leading},\n'
                                                            '            chapter: {font: style.titleFont || '
                                                            'style.font, size: style.chapter},\n'
                                                            '            scene: {font: style.titleFont || '
                                                            'style.font, size: style.scene}\n'
                                                            '        }};\n'
                                                            '    for (const [index, side] of '
                                                            "marginSides.entries()) settings['margin' + side] "
                                                            '= style.margin[index];\n'
                                                            '    return settings;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function syncPresets(panel, selectedName) {\n'
                                                            '    const picker = '
                                                            "panel.querySelector('[data-preset-picker]');\n"
                                                            '    if (!picker) return;\n'
                                                            '    if (selectedName === undefined) selectedName '
                                                            '= picker.value;\n'
                                                            '    const doc = picker.ownerDocument;\n'
                                                            '    const options = [];\n'
                                                            "    for (const name of ['', ...library.map(preset "
                                                            '=> preset.name)]) {\n'
                                                            '        const option = '
                                                            "doc.createElement('option');\n"
                                                            '        option.value = name;\n'
                                                            "        option.textContent = name || 'Choose a "
                                                            "saved preset';\n"
                                                            '        options.push(option);\n'
                                                            '    }\n'
                                                            '    picker.replaceChildren(...options);\n'
                                                            '    picker.value = selectedName;\n'
                                                            '    if (picker.selectedIndex < 0) '
                                                            'picker.selectedIndex = 0;\n'
                                                            '    for (const button of '
                                                            'panel.querySelectorAll(\'[data-preset-action="load"], '
                                                            '[data-preset-action="delete"]\')) {\n'
                                                            '        button.disabled = !picker.value;\n'
                                                            '    }\n'
                                                            '}\n'
                                                            '\n'
                                                            'function handlePreset(button) {\n'
                                                            '    const panel = '
                                                            'button.closest(\'[data-design-panel="style"]\');\n'
                                                            '    const picker = '
                                                            "panel.querySelector('[data-preset-picker]');\n"
                                                            '    const input = '
                                                            "panel.querySelector('[data-preset-name]');\n"
                                                            '    const status = '
                                                            "panel.querySelector('[data-preset-status]');\n"
                                                            '    const action = button.dataset.presetAction;\n'
                                                            "    if (action === 'apply') {\n"
                                                            '        const style = '
                                                            "styleDefinitions[panel.querySelector('[data-style-picker]').value];\n"
                                                            '        if (style) {\n'
                                                            '            queueDesign(styleSettings(style), '
                                                            'false, true);\n'
                                                            "            status.textContent = 'Publication "
                                                            "style applied.';\n"
                                                            '        }\n'
                                                            '        return;\n'
                                                            '    }\n'
                                                            '    const selected = library.find(preset => '
                                                            'preset.name === picker.value);\n'
                                                            "    if (action === 'load' && selected) {\n"
                                                            '        queueDesign(selected.design, false, '
                                                            'true);\n'
                                                            "        status.textContent = 'Preset applied.';\n"
                                                            '        return;\n'
                                                            '    }\n'
                                                            '    let updated = library.slice();\n'
                                                            '    let selectedName = picker.value;\n'
                                                            "    if (action === 'delete' && selected) {\n"
                                                            '        updated = updated.filter(preset => preset '
                                                            '!== selected);\n'
                                                            "        selectedName = '';\n"
                                                            "    } else if (action === 'save') {\n"
                                                            '        const name = input.value.trim();\n'
                                                            '        if (!name) {\n'
                                                            "            status.textContent = 'Enter a preset "
                                                            "name.';\n"
                                                            '            input.focus();\n'
                                                            '            return;\n'
                                                            '        }\n'
                                                            '        const index = updated.findIndex(preset => '
                                                            'preset.name.toLowerCase() === '
                                                            'name.toLowerCase());\n'
                                                            '        const snapshot = {name, design: '
                                                            'normalizeDesign(nextDesign || design)};\n'
                                                            '        if (index >= 0) updated[index] = '
                                                            'snapshot;\n'
                                                            '        else if (updated.length < 30) '
                                                            'updated.push(snapshot);\n'
                                                            '        else {\n'
                                                            "            status.textContent = 'Remove a preset "
                                                            "before saving another.';\n"
                                                            '            return;\n'
                                                            '        }\n'
                                                            '        selectedName = name;\n'
                                                            '    } else return;\n'
                                                            '    try {\n'
                                                            '        if (!presetStorageKey) throw new '
                                                            "Error('Missing preset scope');\n"
                                                            '        localStorage.setItem(presetStorageKey, '
                                                            'JSON.stringify(updated));\n'
                                                            '    } catch (_) {\n'
                                                            "        status.textContent = 'Preset storage is "
                                                            "unavailable in this browser.';\n"
                                                            '        return;\n'
                                                            '    }\n'
                                                            '    library = updated;\n'
                                                            '    syncPresets(panel, selectedName);\n'
                                                            "    status.textContent = action === 'save' ? "
                                                            "'Preset saved.' : 'Preset removed.';\n"
                                                            '}\n'
                                                            '\n'
                                                            "let activeTypeRole = 'body';"),
                                                           ("    if (event.target.closest('.rr-book-design "
                                                            "[data-type-reset]')) updateType({}, true);",
                                                            '    const presetButton = '
                                                            "event.target.closest('.rr-book-design "
                                                            "[data-preset-action]');\n"
                                                            '    if (presetButton) '
                                                            'handlePreset(presetButton);\n'
                                                            "    if (event.target.closest('.rr-book-design "
                                                            "[data-type-reset]')) updateType({}, true);"),
                                                           ("    printRoot.style.setProperty('--trim-width', "
                                                            "format.paperWidth + 'mm');",
                                                            "    printRoot.toggleAttribute('data-no-paper', "
                                                            '!design.printPaper);\n'
                                                            "    printRoot.style.setProperty('--trim-width', "
                                                            "format.paperWidth + 'mm');"),
                                                           ('        await preparePrintPages();',
                                                            '        if (designFrame) await new '
                                                            'Promise(resolve => '
                                                            'requestAnimationFrame(resolve));\n'
                                                            '        await preparePrintPages();')],
 'src/fable_realm/ui/assets/interface/book_preview_layout.html': [('.rr-type-fields input:invalid { '
                                                                   'border-color: #db7763; }',
                                                                   '.rr-type-fields input:invalid { '
                                                                   'border-color: #db7763; }\n'
                                                                   '.rr-page-fields input[type="number"], '
                                                                   '.rr-style-fields input[type="text"] {\n'
                                                                   '    min-height: 28px; padding: 2px 6px; '
                                                                   'border: 1px solid #575c68;\n'
                                                                   '    border-radius: 3px; color: #d3dae2; '
                                                                   'background: #171d29; font: inherit;\n'
                                                                   '}\n'
                                                                   '.rr-page-fields input:invalid { '
                                                                   'border-color: #db7763; }\n'
                                                                   '.rr-page-fields input[type="color"] {\n'
                                                                   '    min-height: 28px; padding: 2px 5px; '
                                                                   'background: #171d29;\n'
                                                                   '    border: 1px solid #575c68; '
                                                                   'border-radius: 3px;\n'
                                                                   '}\n'
                                                                   '.rr-margin-fields {\n'
                                                                   '    grid-column: 1 / -1; display: grid;\n'
                                                                   '    grid-template-columns: '
                                                                   'repeat(auto-fit, minmax(min(88px, 100%), '
                                                                   '1fr));\n'
                                                                   '    min-width: 0; gap: 6px 10px; padding: '
                                                                   '6px; margin: 0; border: 1px solid '
                                                                   '#444955;\n'
                                                                   '}\n'
                                                                   '.rr-book-design .rr-style-fields {\n'
                                                                   '    grid-template-columns: minmax(0, 1fr) '
                                                                   'minmax(0, 1.15fr);\n'
                                                                   '}\n'
                                                                   '.rr-style-fields .rr-preset-actions {\n'
                                                                   '    align-self: end; display: flex; '
                                                                   'flex-wrap: wrap; gap: 4px;\n'
                                                                   '}\n'
                                                                   '.rr-style-fields .rr-preset-actions button '
                                                                   '{ padding: 4px 8px; border-color: #575c68; '
                                                                   '}\n'
                                                                   '.rr-style-fields .rr-preset-actions '
                                                                   'button:disabled { opacity: .48; cursor: '
                                                                   'default; }\n'
                                                                   '.rr-style-fields .rr-preset-feedback { '
                                                                   'grid-column: 1 / -1; color: #a4dfa9; }\n'
                                                                   '.rr-style-fields .rr-preset-feedback:empty '
                                                                   '{ display: none; }')],
 'src/fable_realm/ui/book_preview.py': [('def render_book_preview(title, scenes, story, load_image, '
                                         'preference_key):',
                                         'def render_book_preview(title, scenes, story, load_image, '
                                         'preference_key, preset_key=None):'),
                                        ('        "preferenceKey": preference_key,',
                                         '        "preferenceKey": preference_key, "presetKey": preset_key,')],
 'src/fable_realm/ui/final_story_page.py': [('        structure = render_book_preview(\n'
                                             '            title, scenes, story, lambda item: '
                                             '_scene_image(studio, story, item), preference_key,\n'
                                             '        )',
                                             '        preset_key = '
                                             'sha256(repr(user_id).encode("utf-8")).hexdigest()\n'
                                             '        structure = render_book_preview(\n'
                                             '            title, scenes, story, lambda item: '
                                             '_scene_image(studio, story, item), preference_key, preset_key,\n'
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
    backup=root / datetime.now().strftime("reading_room_09f23_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Reading Room 09F.2 and 09F.3. Kopia:",backup)

if __name__=="__main__":
    main()

