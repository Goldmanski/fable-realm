"""Fable Realm - Publishing Center 09L."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/infrastructure/book_edition_repository.py': [('SELECT event_id::text, edition, note, '
                                                                'created_at',
                                                                'SELECT event_id::text, edition, note, '
                                                                'created_at,\n'
                                                                '                       snapshot ? '
                                                                "'frozenBook' AS frozen"),
                                                               ('for identifier, name, note, timestamp in '
                                                                'cursor.fetchall():',
                                                                'for identifier, name, note, timestamp, '
                                                                'frozen in cursor.fetchall():'),
                                                               ('"id": identifier, "name": name, "note": '
                                                                'note, "at": timestamp.isoformat(),',
                                                                '"id": identifier, "name": name, "note": '
                                                                'note, "at": timestamp.isoformat(), '
                                                                '"frozen": frozen,')],
 'src/fable_realm/ui/assets/interface/book_preview.html': [('function syncDesigner() {\n',
                                                            'function syncDesigner() {\n'
                                                            '    syncPublish();\n'),
                                                           ('detail: {scope: book.preferenceKey, ...detail}',
                                                            'detail: {scope: book.storageScope, ...detail}'),
                                                           ('if (state.scope !== book.preferenceKey) return;',
                                                            'if (state.scope !== book.storageScope) return;'),
                                                           ('        const variants = [...new '
                                                            'Set(editionState.revisions.map(revision => '
                                                            'revision.name))];',
                                                            '        const drafts = '
                                                            'editionState.revisions.filter(revision => '
                                                            '!revision.frozen);\n'
                                                            '        const variants = [...new '
                                                            'Set(drafts.map(revision => revision.name))];'),
                                                           ('const history = '
                                                            'editionState.revisions.filter(revision => '
                                                            'revision.name === currentVariant);',
                                                            'const history = drafts.filter(revision => '
                                                            'revision.name === currentVariant);'),
                                                           ('    syncEditionPanel();\n    if (state.loaded)',
                                                            '    syncEditionPanel();\n'
                                                            '    if (state.ack === publishingRequest) '
                                                            "publishingRequest = '';\n"
                                                            '    if (state.error) publishingMessage = '
                                                            'state.error;\n'
                                                            "    else if (state.op === 'freeze') "
                                                            "publishingMessage = 'Frozen edition saved.';\n"
                                                            "    else publishingMessage = '';\n"
                                                            '    syncPublish();\n'
                                                            '    if (state.loaded)'),
                                                           ('if (!button || pendingEdition || !editionState) '
                                                            'return;',
                                                            'if (!button || book.frozen || pendingEdition || '
                                                            '!editionState) return;'),
                                                           ('\n'
                                                            'drawCovers();\n'
                                                            'applyDesign();\n'
                                                            'compose();\n'
                                                            'show(0);\n'
                                                            "editionEvent('request', {});",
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
                                                            '        for (const byte of data) crc = (crc >>> '
                                                            '8) ^ crcTable[(crc ^ byte) & 255];\n'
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
                                                            '            header.setUint16(start, 10, true);\n'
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
                                                            'function xmlText(value) {\n'
                                                            '    return String(value ?? '
                                                            "'').replace(/[\\u0000-\\u0008\\u000b\\u000c\\u000e-\\u001f\\ufffe\\uffff]/g, "
                                                            "'')\n"
                                                            '        .replace(/[&<>"\']/g, char => '
                                                            '({\'&\':\'&amp;\',\'<\':\'&lt;\',\'>\':\'&gt;\',\'"\':\'&quot;\',"\'":\'&apos;\'}[char]));\n'
                                                            '}\n'
                                                            '\n'
                                                            'function epubParagraphs(value) {\n'
                                                            '    return '
                                                            'String(value).split(/\\n\\s*\\n/).filter(text '
                                                            '=> text.trim())\n'
                                                            "        .map(text => '<p>' + "
                                                            "xmlText(text).replace(/\\r?\\n/g, '<br/>') + "
                                                            "'</p>').join('');\n"
                                                            '}\n'
                                                            '\n'
                                                            'function createEpub(language) {\n'
                                                            '    const entries = [\n'
                                                            "        ['mimetype', 'application/epub+zip'],\n"
                                                            "        ['META-INF/container.xml', '<?xml "
                                                            'version="1.0"?><container version="1.0" '
                                                            'xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile '
                                                            'full-path="EPUB/book.opf" '
                                                            'media-type="application/oebps-package+xml"/></rootfiles></container>\']\n'
                                                            '    ];\n'
                                                            '    const assets = new Map();\n'
                                                            '    const sections = [];\n'
                                                            "    const title = displayCoverText('title') || "
                                                            'book.title;\n'
                                                            "    const author = displayCoverText('author') "
                                                            '|| book.author;\n'
                                                            "    const id = 'urn:uuid:' + (book.frozen?.id "
                                                            '|| editionRequestId());\n'
                                                            '    const time = new Date(book.frozen?.savedAt '
                                                            '|| '
                                                            'Date.now()).toISOString().replace(/\\.\\d{3}Z$/, '
                                                            "'Z');\n"
                                                            '\n'
                                                            '    function picture(source, alt, cover = '
                                                            'false) {\n'
                                                            '        if '
                                                            "(!source?.startsWith('data:image/jpeg;base64,')) "
                                                            "return '';\n"
                                                            '        if (!assets.has(source)) {\n'
                                                            "            const name = 'image-' + "
                                                            'assets.size;\n'
                                                            '            assets.set(source, {name, cover});\n'
                                                            "            entries.push(['EPUB/' + name + "
                                                            "'.jpg', "
                                                            "Uint8Array.from(atob(source.split(',')[1]), "
                                                            'byte => byte.charCodeAt(0))]);\n'
                                                            '        }\n'
                                                            '        return \'<img src="\' + '
                                                            'assets.get(source).name + \'.jpg" alt="\' + '
                                                            'xmlText(alt) + \'"/>\';\n'
                                                            '    }\n'
                                                            '\n'
                                                            '    function xhtml(label, content) {\n'
                                                            '        return \'<?xml version="1.0" '
                                                            'encoding="UTF-8"?><html '
                                                            'xmlns="http://www.w3.org/1999/xhtml" '
                                                            'xmlns:epub="http://www.idpf.org/2007/ops" '
                                                            'xml:lang="\' +\n'
                                                            '            xmlText(language) + \'" lang="\' + '
                                                            'xmlText(language) + \'"><head><title>\' + '
                                                            'xmlText(label) +\n'
                                                            '            '
                                                            "'</title><style>body{margin:1em;line-height:1.55}img{max-width:100%;height:auto}figure{margin:1em "
                                                            "0}</style></head><body>' +\n"
                                                            "            content + '</body></html>';\n"
                                                            '    }\n'
                                                            '\n'
                                                            '    function add(label, content) {\n'
                                                            "        const name = 'section-' + "
                                                            'sections.length;\n'
                                                            "        entries.push(['EPUB/' + name + "
                                                            "'.xhtml', xhtml(label, content)]);\n"
                                                            '        sections.push({name, label});\n'
                                                            '    }\n'
                                                            '\n'
                                                            "    add(title, '<section "
                                                            'epub:type="cover"><h1>\' + xmlText(title) + '
                                                            "'</h1><p>' + xmlText(author) + '</p>' +\n"
                                                            "        picture(coverImageSource('front'), "
                                                            "title, true) + '</section>');\n"
                                                            '    function addMatter(position) {\n'
                                                            '        for (const section of matterSections) '
                                                            '{\n'
                                                            '            const value = matter[section.key];\n'
                                                            '            if (section.where === position && '
                                                            'value?.trim()) {\n'
                                                            "                add(section.title, '<h1>' + "
                                                            "xmlText(section.title) + '</h1>' + "
                                                            'epubParagraphs(value));\n'
                                                            '            }\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '\n'
                                                            "    addMatter('front');\n"
                                                            '    for (const chapter of book.chapters) {\n'
                                                            "        let content = '<h1>' + "
                                                            "xmlText(chapter.title) + '</h1>';\n"
                                                            '        for (const scene of chapter.scenes) {\n'
                                                            "            content += '<section><h2>' + "
                                                            "xmlText(scene.title) + '</h2>';\n"
                                                            "            if (sceneLayout(scene) !== 'text') "
                                                            "content += '<figure>' + picture(scene.image, "
                                                            "scene.title) + '</figure>';\n"
                                                            '            for (const passage of '
                                                            'scene.passages) {\n'
                                                            '                if (passage.speaker) content += '
                                                            "'<p><strong>' + xmlText(passage.speaker) + "
                                                            "'</strong></p>';\n"
                                                            '                content += '
                                                            'epubParagraphs(passage.text);\n'
                                                            '            }\n'
                                                            "            content += '</section>';\n"
                                                            '        }\n'
                                                            '        add(chapter.title, content);\n'
                                                            '    }\n'
                                                            "    addMatter('back');\n"
                                                            '\n'
                                                            '    const links = sections.map(section => '
                                                            '\'<li><a href="\' + section.name + \'.xhtml">\' '
                                                            "+ xmlText(section.label) + '</a></li>');\n"
                                                            "    entries.push(['EPUB/toc.xhtml', "
                                                            'xhtml(\'Contents\', \'<nav epub:type="toc" '
                                                            'id="toc"><h1>Contents</h1><ol>\' + '
                                                            "links.join('') + '</ol></nav>')]);\n"
                                                            '    let manifest = \'<item id="toc" '
                                                            'href="toc.xhtml" '
                                                            'media-type="application/xhtml+xml" '
                                                            'properties="nav"/>\';\n'
                                                            "    let spine = '';\n"
                                                            '    for (const {name} of sections) {\n'
                                                            '        manifest += \'<item id="\' + name + \'" '
                                                            'href="\' + name + \'.xhtml" '
                                                            'media-type="application/xhtml+xml"/>\';\n'
                                                            '        spine += \'<itemref idref="\' + name + '
                                                            '\'"/>\';\n'
                                                            '    }\n'
                                                            '    for (const {name, cover} of '
                                                            'assets.values()) {\n'
                                                            '        manifest += \'<item id="\' + name + \'" '
                                                            'href="\' + name + \'.jpg" '
                                                            'media-type="image/jpeg"\' + (cover ? \' '
                                                            'properties="cover-image"\' : \'\') + \'/>\';\n'
                                                            '    }\n'
                                                            "    entries.push(['EPUB/book.opf', '<?xml "
                                                            'version="1.0"?><package '
                                                            'xmlns="http://www.idpf.org/2007/opf" '
                                                            'version="3.0" unique-identifier="book-id">\' +\n'
                                                            "        '<metadata "
                                                            'xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier '
                                                            'id="book-id">\' + id + '
                                                            "'</dc:identifier><dc:title>' +\n"
                                                            '        xmlText(title) + '
                                                            "'</dc:title><dc:language>' + xmlText(language) "
                                                            "+ '</dc:language><dc:creator>' + "
                                                            'xmlText(author) +\n'
                                                            "        '</dc:creator><meta "
                                                            'property="dcterms:modified">\' + time + '
                                                            "'</meta></metadata><manifest>' + manifest +\n"
                                                            "        '</manifest><spine>' + spine + "
                                                            "'</spine></package>']);\n"
                                                            '    return publicationZip(entries, '
                                                            "'application/epub+zip');\n"
                                                            '}\n'
                                                            '\n'
                                                            'let publishBusy = false;\n'
                                                            "let publishingMessage = '';\n"
                                                            "let publishingRequest = '';\n"
                                                            '\n'
                                                            'function syncPublish() {\n'
                                                            '    const panel = '
                                                            "shell?.querySelector('.rr-publish');\n"
                                                            '    if (!panel) return;\n'
                                                            '    if (panel.rrBook !== book) {\n'
                                                            '        panel.rrBook = book;\n'
                                                            '        const settings = '
                                                            'book.frozen?.snapshot.production;\n'
                                                            '        if (settings) {\n'
                                                            '            '
                                                            "panel.querySelector('[data-print-bleed]').value "
                                                            '= settings.bleed;\n'
                                                            '            '
                                                            "panel.querySelector('[data-print-dpi]').value = "
                                                            'settings.dpi;\n'
                                                            '            '
                                                            "panel.querySelector('[data-print-marks]').checked "
                                                            '= settings.marks;\n'
                                                            '            '
                                                            "panel.querySelector('[data-publish-language]').value "
                                                            '= settings.language;\n'
                                                            '        }\n'
                                                            '        '
                                                            "panel.querySelector('[data-publish-report]').replaceChildren();\n"
                                                            '    }\n'
                                                            '    const format = bookFormat(design);\n'
                                                            '    const illustrated = '
                                                            'artScenes.filter(({scene}) => '
                                                            "sceneLayout(scene) !== 'text').length;\n"
                                                            '    '
                                                            "panel.querySelector('[data-publish-summary]').textContent "
                                                            "= format.paperWidth + ' × ' + "
                                                            'format.paperHeight +\n'
                                                            "        ' mm · ' + (pages.length - 3) + ' "
                                                            "interior pages · ' + illustrated + ' "
                                                            "illustrated scenes · ' +\n"
                                                            "        Number(spineWidthMm().toFixed(2)) + ' "
                                                            "mm spine';\n"
                                                            '    '
                                                            "panel.querySelector('[data-publish-edition]').textContent "
                                                            '= book.frozen ?\n'
                                                            "        'Frozen edition · ' + book.frozen.name "
                                                            ": 'Live book';\n"
                                                            '    '
                                                            "panel.querySelector('[data-publish-storage]').textContent "
                                                            '= publishingMessage;\n'
                                                            '    const history = '
                                                            "panel.querySelector('[data-publish-history]');\n"
                                                            '    const revisions = '
                                                            'editionState?.revisions.filter(item => '
                                                            'item.frozen) || [];\n'
                                                            '    replaceOptions(history, revisions.map(item '
                                                            "=> [item.id, item.name + ' · ' + new "
                                                            'Date(item.at).toLocaleString()]));\n'
                                                            '    '
                                                            'panel.querySelector(\'[data-publish-action="open"]\').disabled '
                                                            '= !history.value || !!publishingRequest;\n'
                                                            '    '
                                                            'panel.querySelector(\'[data-publish-action="freeze"]\').disabled '
                                                            '= !editionState || !!publishingRequest;\n'
                                                            '    '
                                                            'panel.querySelector(\'[data-publish-action="freeze"]\').hidden '
                                                            '= Boolean(book.frozen);\n'
                                                            '    '
                                                            "panel.querySelector('[data-publish-draft]').hidden "
                                                            '= Boolean(book.frozen);\n'
                                                            '    '
                                                            'panel.querySelector(\'[data-publish-action="live"]\').hidden '
                                                            '= !book.frozen;\n'
                                                            '    '
                                                            'panel.querySelector(\'[data-publish-action="live"]\').disabled '
                                                            '= !!publishingRequest;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function downloadPublication(blob, filename) {\n'
                                                            '    const url = URL.createObjectURL(blob);\n'
                                                            "    const link = node('a');\n"
                                                            '    link.href = url;\n'
                                                            '    link.download = filename;\n'
                                                            '    document.body.append(link);\n'
                                                            '    link.click();\n'
                                                            '    link.remove();\n'
                                                            '    setTimeout(() => URL.revokeObjectURL(url), '
                                                            '30000);\n'
                                                            '}\n'
                                                            '\n'
                                                            'function publicationSettings(panel) {\n'
                                                            '    const settings = '
                                                            'productionSettings(panel);\n'
                                                            '    const language = '
                                                            "panel.querySelector('[data-publish-language]').value.trim();\n"
                                                            '    if '
                                                            '(!/^[a-z]{2,8}(-[a-z0-9]{1,8})*$/i.test(language)) '
                                                            '{\n'
                                                            "        throw new Error('Enter a language tag "
                                                            "such as en or pl.');\n"
                                                            '    }\n'
                                                            '    return {...settings, language};\n'
                                                            '}\n'
                                                            '\n'
                                                            'function showPublishReport(report, result) {\n'
                                                            "    report.replaceChildren(node('p', "
                                                            'result.dimensions));\n'
                                                            '    if (!result.warnings.length) {\n'
                                                            "        report.append(node('p', 'No issues "
                                                            "detected by these checks.'));\n"
                                                            '        return;\n'
                                                            '    }\n'
                                                            "    const list = node('ul');\n"
                                                            '    for (const warning of result.warnings) {\n'
                                                            "        const row = node('li', warning);\n"
                                                            '        const destination = '
                                                            'result.locations.get(warning);\n'
                                                            '        if (Number.isInteger(destination)) {\n'
                                                            "            const link = node('button', 'View "
                                                            "page');\n"
                                                            "            link.type = 'button';\n"
                                                            '            link.dataset.publishPage = '
                                                            'String(destination);\n'
                                                            "            row.append(' ', link);\n"
                                                            '        }\n'
                                                            '        list.append(row);\n'
                                                            '    }\n'
                                                            '    report.append(list);\n'
                                                            '}\n'
                                                            '\n'
                                                            'async function makePublishingPackage(panel, '
                                                            'settings, epub, status) {\n'
                                                            '    const files = [];\n'
                                                            '    let totalSize = 0;\n'
                                                            "    for (const key of ['digital', 'interior', "
                                                            "'cover']) {\n"
                                                            '        const file = '
                                                            'panel.querySelector(\'[data-package-file="\' + '
                                                            'key + \'"]\').files[0];\n'
                                                            "        if (!file) throw new Error('Select the "
                                                            "digital, interior and cover PDFs.');\n"
                                                            '        const header = await file.slice(0, '
                                                            '5).text();\n'
                                                            "        if (header !== '%PDF-') throw new "
                                                            "Error(file.name + ' is not a PDF.');\n"
                                                            '        totalSize += file.size;\n'
                                                            "        files.push([key + '.pdf', file]);\n"
                                                            '    }\n'
                                                            '    if (totalSize + epub.size > 256 * 1024 * '
                                                            "1024) throw new Error('The publication package "
                                                            "exceeds 256 MB.');\n"
                                                            "    status.textContent = 'Preparing package…';\n"
                                                            '    const result = await '
                                                            'inspectProduction(settings);\n'
                                                            "    const report = [displayCoverText('title'), "
                                                            "panel.querySelector('[data-publish-edition]').textContent,\n"
                                                            "        result.dimensions, 'Cover bleed ' + "
                                                            "settings.bleed + ' mm · crop marks ' + "
                                                            "(settings.marks ? 'on' : 'off'),\n"
                                                            "        'Image threshold ' + settings.dpi + ' "
                                                            "DPI', '', ...result.warnings,\n"
                                                            "        '', 'The three PDFs were supplied by "
                                                            'the user. This report describes the book '
                                                            "preview.'].join('\\n');\n"
                                                            "    const entries = [['book.epub', new "
                                                            'Uint8Array(await epub.arrayBuffer())], '
                                                            "['publication-report.txt', report]];\n"
                                                            '    for (const [name, file] of files) '
                                                            'entries.push([name, new Uint8Array(await '
                                                            'file.arrayBuffer())]);\n'
                                                            '    return publicationZip(entries, '
                                                            "'application/zip');\n"
                                                            '}\n'
                                                            '\n'
                                                            "shell?.addEventListener('click', async event => "
                                                            '{\n'
                                                            '    const pageButton = '
                                                            "event.target.closest('[data-publish-page]');\n"
                                                            '    if (pageButton && bookHost?.isConnected) {\n'
                                                            '        '
                                                            'show(Number(pageButton.dataset.publishPage), '
                                                            'true);\n'
                                                            '        return;\n'
                                                            '    }\n'
                                                            '    const button = '
                                                            "event.target.closest('[data-publish-action]');\n"
                                                            '    if (!button || !bookHost?.isConnected || '
                                                            'publishBusy || printing) return;\n'
                                                            '    const panel = '
                                                            "button.closest('.rr-publish');\n"
                                                            '    const status = '
                                                            "panel.querySelector('[data-publish-status]');\n"
                                                            '    const action = '
                                                            'button.dataset.publishAction;\n'
                                                            '    try {\n'
                                                            "        if (['open', 'live', "
                                                            "'freeze'].includes(action)) {\n"
                                                            '            const request = {id: '
                                                            "editionRequestId(), op: action === 'open' ? "
                                                            "'load' : action};\n"
                                                            "            if (action === 'open') "
                                                            'request.revision = '
                                                            "panel.querySelector('[data-publish-history]').value;\n"
                                                            "            if (action === 'freeze') {\n"
                                                            '                request.name = '
                                                            "panel.querySelector('[data-publish-name]').value.trim();\n"
                                                            '                if (!request.name) throw new '
                                                            "Error('Enter a name for the frozen edition.');\n"
                                                            "                request.note = 'Frozen "
                                                            "publication';\n"
                                                            '                request.snapshot = {schema: 1, '
                                                            'design: nextDesign || design, cover: '
                                                            'coverDesign,\n'
                                                            '                    matter, art: '
                                                            'Object.fromEntries(sceneArt), production: '
                                                            'publicationSettings(panel)};\n'
                                                            '            }\n'
                                                            '            publishingRequest = request.id;\n'
                                                            "            publishingMessage = 'Contacting "
                                                            "project storage…';\n"
                                                            '            syncPublish();\n'
                                                            "            editionEvent('action', request);\n"
                                                            '            setTimeout(() => {\n'
                                                            '                if (publishingRequest !== '
                                                            'request.id) return;\n'
                                                            "                publishingRequest = '';\n"
                                                            "                publishingMessage = 'No "
                                                            "response from project storage.';\n"
                                                            '                syncPublish();\n'
                                                            '            }, 20000);\n'
                                                            '            return;\n'
                                                            '        }\n'
                                                            '\n'
                                                            '        publishBusy = true;\n'
                                                            '        await settleBookLayout();\n'
                                                            '        const settings = '
                                                            'productionSettings(panel);\n'
                                                            "        if (action === 'check') {\n"
                                                            "            status.textContent = '';\n"
                                                            '            const report = '
                                                            "panel.querySelector('[data-publish-report]');\n"
                                                            "            report.textContent = 'Checking "
                                                            "book…';\n"
                                                            '            try {\n'
                                                            '                showPublishReport(report, await '
                                                            'inspectProduction(settings));\n'
                                                            '            } catch (error) {\n'
                                                            '                report.replaceChildren();\n'
                                                            '                throw error;\n'
                                                            '            }\n'
                                                            "        } else if (['digital', 'interior', "
                                                            "'cover'].includes(action)) {\n"
                                                            "            status.textContent = 'Choose Save "
                                                            'as PDF at 100% and turn off browser headers and '
                                                            "footers.';\n"
                                                            "            const names = {digital: 'Digital', "
                                                            "interior: 'Interior', cover: 'Cover'};\n"
                                                            "            await exportPdf(action === 'cover', "
                                                            "action === 'digital' ? null : settings, "
                                                            'names[action]);\n'
                                                            '        } else {\n'
                                                            '            const {language} = '
                                                            'publicationSettings(panel);\n'
                                                            '            const epub = createEpub(language);\n'
                                                            '            const filename = '
                                                            "(displayCoverText('title') || "
                                                            'book.title).replace(/[<>:"/\\\\|?*\\u0000-\\u001f]/g, '
                                                            "'_').slice(0, 100);\n"
                                                            "            if (action === 'epub') {\n"
                                                            '                downloadPublication(epub, '
                                                            "filename + '.epub');\n"
                                                            "                status.textContent = 'EPUB "
                                                            "prepared.';\n"
                                                            '            } else {\n'
                                                            '                const zip = await '
                                                            'makePublishingPackage(panel, settings, epub, '
                                                            'status);\n'
                                                            '                downloadPublication(zip, '
                                                            "filename + '.zip');\n"
                                                            '                status.textContent = '
                                                            "'Publishing package prepared.';\n"
                                                            '            }\n'
                                                            '        }\n'
                                                            '    } catch (error) {\n'
                                                            '        status.textContent = error.message || '
                                                            "'Publishing could not complete.';\n"
                                                            '    } finally {\n'
                                                            '        publishBusy = false;\n'
                                                            '    }\n'
                                                            '}, listenerOptions);\n'
                                                            '\n'
                                                            'if (book.frozen) '
                                                            'restoreBookSnapshot(book.frozen.snapshot);\n'
                                                            'else {\n'
                                                            '    drawCovers();\n'
                                                            '    applyDesign();\n'
                                                            '    compose();\n'
                                                            '    show(0);\n'
                                                            '}\n'
                                                            "editionEvent('request', {});"),
                                                           ('    const imagesBelowTarget = new Map();',
                                                            '    const locations = new Map();\n'
                                                            '    const imagesBelowTarget = new Map();\n'
                                                            '    function warn(message, pageIndex) {\n'
                                                            '        warnings.push(message);\n'
                                                            '        if (Number.isInteger(pageIndex)) '
                                                            'locations.set(message, pageIndex);\n'
                                                            '    }'),
                                                           ("warnings.push('Unreadable image: ' + name + "
                                                            "'.');",
                                                            "warn('Unreadable image: ' + name + '.', "
                                                            'Number(sheetNumber) - 1);'),
                                                           ('if (dpi < settings.dpi) '
                                                            'imagesBelowTarget.set(name, Math.min(dpi, '
                                                            'imagesBelowTarget.get(name) || Infinity));',
                                                            'const previous = imagesBelowTarget.get(name);\n'
                                                            '                if (dpi < settings.dpi && '
                                                            '(!previous || dpi < previous.dpi)) {\n'
                                                            '                    imagesBelowTarget.set(name, '
                                                            '{dpi, index: Number(sheetNumber) - 1});\n'
                                                            '                }'),
                                                           ('    for (const [name, dpi] of '
                                                            "imagesBelowTarget) warnings.push(name + ': "
                                                            "about ' + dpi + ' DPI at print size.');\n"
                                                            "    if (clipped.length) warnings.push('Check "
                                                            "text overflow on proof sheets ' + "
                                                            "clipped.join(', ') + '.');\n"
                                                            "    if (unsafe.size) warnings.push('Check the "
                                                            "text safe area on the ' + [...unsafe].join(' "
                                                            "and ') + ' cover.');",
                                                            '    for (const [name, issue] of '
                                                            "imagesBelowTarget) warn(name + ': about ' + "
                                                            "issue.dpi + ' DPI at print size.', "
                                                            'issue.index);\n'
                                                            "    for (const number of clipped) warn('Check "
                                                            "text overflow on proof sheet ' + number + '.', "
                                                            'Number(number) - 1);\n'
                                                            "    for (const side of unsafe) warn('Check the "
                                                            "text safe area on the ' + side + ' cover.', "
                                                            "side === 'front' ? 0 : last);"),
                                                           ('        warnings,\n        dimensions:',
                                                            '        warnings,\n'
                                                            '        locations,\n'
                                                            '        dimensions:'),
                                                           ('        if (production && report) '
                                                            "report.textContent = 'Could not prepare the "
                                                            "print PDF.';",
                                                            '        if (production && report) '
                                                            "report.textContent = 'Could not prepare the "
                                                            "print PDF.';\n"
                                                            '        const publishStatus = '
                                                            "shell?.querySelector('[data-publish-status]');\n"
                                                            '        if (publishStatus) '
                                                            "publishStatus.textContent = 'Could not prepare "
                                                            "the PDF.';"),
                                                           ("    frame.setAttribute('role', 'button');\n"
                                                            "    frame.setAttribute('aria-label', 'Edit "
                                                            "illustration: ' + scene.title);\n"
                                                            '    frame.tabIndex = 0;',
                                                            '    if (!book.frozen) {\n'
                                                            "        frame.setAttribute('role', 'button');\n"
                                                            "        frame.setAttribute('aria-label', 'Edit "
                                                            "illustration: ' + scene.title);\n"
                                                            '        frame.tabIndex = 0;\n'
                                                            '    }'),
                                                           ('function openCropEditor(frame) {\n',
                                                            'function openCropEditor(frame) {\n'
                                                            '    if (book.frozen) return;\n'),
                                                           ('async function exportPdf(coverOnly = false, '
                                                            'production = null) {',
                                                            'async function exportPdf(coverOnly = false, '
                                                            "production = null, publicationName = '') {"),
                                                           ('        window.print();\n',
                                                            '        if (publicationName) document.title = '
                                                            "(displayCoverText('title') || book.title) + ' - "
                                                            "' + publicationName;\n"
                                                            '        window.print();\n')],
 'src/fable_realm/ui/assets/interface/book_preview_layout.html': [('</style>',
                                                                   '.rr-publish {\n'
                                                                   '    height: 100%;\n'
                                                                   '    box-sizing: border-box;\n'
                                                                   '    overflow: auto;\n'
                                                                   '    padding: 10px;\n'
                                                                   '    display: grid;\n'
                                                                   '    gap: 12px;\n'
                                                                   '    align-content: start;\n'
                                                                   '}\n'
                                                                   '.rr-publish-box { display: grid; gap: '
                                                                   '7px; padding: 10px; border: 1px solid '
                                                                   '#485067; }\n'
                                                                   '.rr-publish-box p { margin: 0; }\n'
                                                                   '.rr-publish-box label { display: grid; '
                                                                   'grid-template-columns: minmax(100px, '
                                                                   '1fr) minmax(80px, 1.4fr); gap: 8px; '
                                                                   'align-items: center; }\n'
                                                                   '.rr-publish-box input, .rr-publish-box '
                                                                   'select, .rr-publish-box button {\n'
                                                                   '    background: #161a26; color: #e6edff; '
                                                                   'border: 1px solid #515a73;\n'
                                                                   '    border-radius: 3px; font: inherit; '
                                                                   'padding: 5px 8px; min-width: 0;\n'
                                                                   '}\n'
                                                                   '.rr-publish-box button { cursor: '
                                                                   'pointer; }\n'
                                                                   '.rr-publish-box button:disabled { '
                                                                   'opacity: .48; cursor: default; }\n'
                                                                   '.rr-publish-actions { display: flex; '
                                                                   'flex-wrap: wrap; gap: 6px; }\n'
                                                                   '.rr-publish-box details[open] { display: '
                                                                   'grid; padding: 5px 0; }\n'
                                                                   '.rr-publish-box details label { margin: '
                                                                   '5px 0; }\n'
                                                                   '.rr-publish-box ul { margin: 6px 0; '
                                                                   'padding-left: 18px; }\n'
                                                                   '.rr-publish-box [hidden] { display: none '
                                                                   '!important; }\n'
                                                                   '</style>')],
 'src/fable_realm/ui/assets/interface/final_story.html': [('.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"]) .st-key-rr_path { '
                                                           'visibility: visible; }',
                                                           '.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"]) .st-key-rr_path { '
                                                           'visibility: visible; }'),
                                                          ('.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"]) '
                                                           '.st-key-fable-coauthor-workspace-reading-main { '
                                                           'visibility: hidden; }',
                                                           '.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"]) '
                                                           '.st-key-fable-coauthor-workspace-reading-main { '
                                                           'visibility: hidden; }'),
                                                          ('.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"]):has(.bios-toggle[aria-expanded="true"]) '
                                                           '.st-key-rr_path {',
                                                           '.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"]):has(.bios-toggle[aria-expanded="true"]) '
                                                           '.st-key-rr_path {'),
                                                          ('.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"]):has(.bios-toggle[aria-expanded="true"]) '
                                                           '.st-key-fable-coauthor-workspace-reading-main {',
                                                           '.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"]):has(.bios-toggle[aria-expanded="true"]) '
                                                           '.st-key-fable-coauthor-workspace-reading-main '
                                                           '{')],
 'src/fable_realm/ui/assets/interface/reading_path.html': [('    if (terminal) terminal.inert',
                                                            '    const publishing = '
                                                            "frame.querySelector('.rr-book-panels > "
                                                            ".rr-publish');\n"
                                                            '    if (publishing && publishing.hidden !== '
                                                            "(tab !== 'publish')) publishing.hidden = tab "
                                                            "!== 'publish';\n"
                                                            '    if (terminal) terminal.inert'),
                                                           ("    for (const [tab, button] of [['home', "
                                                            "home], ['navigator', navigator], ['cover', "
                                                            'cover]]) {',
                                                            '    const publish = '
                                                            'frame.querySelector(\'[data-tars-target="reading-publish"], '
                                                            '[data-rr-tab="publish"]\');\n'
                                                            "    for (const [tab, button] of [['home', "
                                                            "home], ['navigator', navigator], ['cover', "
                                                            "cover], ['publish', publish]]) {"),
                                                           ('    const selected = frame.dataset.rrView || '
                                                            "'home';\n"
                                                            '    setReaderTab(selected);',
                                                            '    const frozen = '
                                                            "Boolean(frame.querySelector('.rr-book-panels[data-frozen-edition]'));\n"
                                                            '    const controls = [[navigator, frozen], '
                                                            '[cover, frozen]];\n'
                                                            '    for (const [button, disabled] of controls) '
                                                            '{\n'
                                                            '        if (button && button.disabled !== '
                                                            'disabled) button.disabled = disabled;\n'
                                                            '    }\n'
                                                            '    const selected = frame.dataset.rrView || '
                                                            "'home';\n"
                                                            "    if (frozen && (selected === 'navigator' || "
                                                            "selected === 'cover')) "
                                                            "setReaderTab('publish');\n"
                                                            '    else setReaderTab(selected);')],
 'src/fable_realm/ui/book_preview.py': [('    document = json.dumps({\n'
                                         '        "title": title, "author": name, "cover": cover, '
                                         '"chapters": chapters,\n'
                                         '        "preferenceKey": preference_key, "presetKey": preset_key,\n'
                                         '    })',
                                         '    live_book = {"title": title, "author": name, "cover": cover, '
                                         '"chapters": chapters}\n'
                                         '    frozen = '
                                         'st.session_state.get(f"book_frozen_{preference_key}")\n'
                                         '    if frozen:\n'
                                         '        snapshot = frozen["snapshot"]\n'
                                         '        book_data = dict(snapshot["frozenBook"])\n'
                                         '        book_data["frozen"] = {\n'
                                         '            "id": frozen["id"], "name": frozen["name"], "savedAt": '
                                         'frozen["savedAt"],\n'
                                         '            "snapshot": {key: snapshot[key] for key in ("design", '
                                         '"cover", "art", "matter", "production")},\n'
                                         '        }\n'
                                         '        book_data.update(preferenceKey="", presetKey="", '
                                         'storageScope=preference_key)\n'
                                         '    else:\n'
                                         '        book_data = dict(live_book, preferenceKey=preference_key, '
                                         'presetKey=preset_key, storageScope=preference_key)\n'
                                         '    document = json.dumps(book_data)'),
                                        ('    _render_book_editions(preference_key, project_id, user_id)\n'
                                         '    return \'<div class="rr-book-panels">\' + '
                                         "_book_structure(chapters) + _cover_designer(chapters) + '</div>'",
                                         '    _render_book_editions(preference_key, project_id, user_id, '
                                         'live_book)\n'
                                         '    active_chapters = book_data["chapters"]\n'
                                         '    flag = " data-frozen-edition" if frozen else ""\n'
                                         '    return (f\'<div class="rr-book-panels"{flag}>\' + '
                                         '_book_structure(active_chapters)\n'
                                         '            + _cover_designer(active_chapters) + '
                                         'read_ui_asset("book_publishing.html") + \'</div>\')'),
                                        ('def _render_book_editions(scope, project_id, user_id):',
                                         'def _render_book_editions(scope, project_id, user_id, live_book):'),
                                        ('        if operation == "save":\n            name',
                                         '        if operation in {"save", "freeze"}:\n            name'),
                                        ('            action = {**action, "name": name.strip(), "note": '
                                         'note.strip()}\n'
                                         '        elif operation not in {"load", "refresh"}:\n'
                                         '            raise ValueError("Invalid edition action.")\n'
                                         '        revisions, loaded = book_editions(project_id, user_id, '
                                         'action)\n'
                                         '        updated.update(revisions=revisions, loaded=loaded, '
                                         'op=operation)',
                                         '            snapshot = {key: snapshot[key] for key in ("schema", '
                                         '"design", "cover", "art", "matter")}\n'
                                         '            if operation == "freeze":\n'
                                         '                settings = action["snapshot"].get("production")\n'
                                         '                if not isinstance(settings, dict):\n'
                                         '                    raise ValueError("Invalid publication '
                                         'settings.")\n'
                                         '                import re\n'
                                         '                language = settings.get("language")\n'
                                         '                bleed = settings.get("bleed")\n'
                                         '                dpi = settings.get("dpi")\n'
                                         '                marks = settings.get("marks")\n'
                                         '                if not isinstance(language, str) or not '
                                         're.fullmatch(r"[a-zA-Z]{2,8}(?:-[a-zA-Z0-9]{1,8})*", language):\n'
                                         '                    raise ValueError("Enter a language tag such as '
                                         'en or pl.")\n'
                                         '                if not isinstance(bleed, (float, int)) or not 0 <= '
                                         'bleed <= 10:\n'
                                         '                    raise ValueError("Cover bleed must be between '
                                         '0 and 10 mm.")\n'
                                         '                if not isinstance(dpi, (float, int)) or not 72 <= '
                                         'dpi <= 600 or not isinstance(marks, bool):\n'
                                         '                    raise ValueError("Invalid print settings.")\n'
                                         '                if len(json.dumps(live_book).encode("utf-8")) > 64 '
                                         '* 1024 * 1024:\n'
                                         '                    raise ValueError("Freezing this book would '
                                         'exceed 64 MB of publication content.")\n'
                                         '                snapshot["frozenBook"] = live_book\n'
                                         '                snapshot["production"] = {"language": language, '
                                         '"bleed": bleed, "dpi": dpi, "marks": marks}\n'
                                         '            action = {**action, "op": "save", "name": '
                                         'name.strip(), "note": note.strip(), "snapshot": snapshot}\n'
                                         '        elif operation == "live":\n'
                                         '            action = {"op": "refresh"}\n'
                                         '        elif operation not in {"load", "refresh"}:\n'
                                         '            raise ValueError("Invalid edition action.")\n'
                                         '\n'
                                         '        revisions, loaded = book_editions(project_id, user_id, '
                                         'action)\n'
                                         '        frozen_key = f"book_frozen_{scope}"\n'
                                         '        if operation == "freeze":\n'
                                         '            metadata = next((item for item in revisions if '
                                         'item["id"] == identifier), None)\n'
                                         '            if metadata is None:\n'
                                         '                raise ValueError("Could not confirm the frozen '
                                         'revision.")\n'
                                         '            st.session_state[frozen_key] = {\n'
                                         '                "id": identifier, "name": metadata["name"], '
                                         '"savedAt": metadata["at"], "snapshot": action["snapshot"],\n'
                                         '            }\n'
                                         '        elif operation == "load" and loaded and "frozenBook" in '
                                         'loaded["snapshot"]:\n'
                                         '            metadata = next(item for item in revisions if '
                                         'item["id"] == action["revision"])\n'
                                         '            st.session_state[frozen_key] = {\n'
                                         '                "id": metadata["id"], "name": loaded["name"], '
                                         '"savedAt": metadata["at"], "snapshot": loaded["snapshot"],\n'
                                         '            }\n'
                                         '            loaded = None\n'
                                         '        elif operation in {"live", "load"}:\n'
                                         '            st.session_state.pop(frozen_key, None)\n'
                                         '        updated.update(revisions=revisions, loaded=loaded, '
                                         'op=operation)'),
                                        ('# Return to Reading Mode and verify playback can start again.',
                                         '# Freeze a book from PUBLISH, change its live story, and reopen '
                                         'the saved edition.\n'
                                         '# Check the archived text and images, then return to the live book '
                                         'without overwriting its design.\n'
                                         '# Download an EPUB and ZIP, open the EPUB contents and check each '
                                         'PDF in the package.\n'
                                         '# Return to Reading Mode and verify playback can start again.')],
 'src/fable_realm/ui/final_story_page.py': [('("COVER DESIGNER", "reading-cover")]',
                                             '("COVER DESIGNER", "reading-cover"), ("PUBLISH", '
                                             '"reading-publish")]')]}

new_files = {'src/fable_realm/ui/assets/interface/book_publishing.html': '<div class="rr-publish" hidden>\n'
                                                             '    <section class="rr-bios-channel">\n'
                                                             '        <h3>PUBLICATION SUMMARY</h3>\n'
                                                             '        <div class="rr-publish-box">\n'
                                                             '            <p data-publish-summary></p>\n'
                                                             '            <p data-publish-edition></p>\n'
                                                             '            <label>Frozen edition <select '
                                                             'data-publish-history aria-label="Frozen '
                                                             'edition"></select></label>\n'
                                                             '            <div class="rr-publish-actions">\n'
                                                             '                <button type="button" '
                                                             'data-publish-action="open">Open frozen '
                                                             'edition</button>\n'
                                                             '                <button type="button" '
                                                             'data-publish-action="live" hidden>Return to '
                                                             'live book</button>\n'
                                                             '            </div>\n'
                                                             '            <label data-publish-draft>Edition '
                                                             'name <input data-publish-name '
                                                             'maxlength="80"></label>\n'
                                                             '            <button type="button" '
                                                             'data-publish-action="freeze">Freeze '
                                                             'edition</button>\n'
                                                             '            <p data-publish-storage '
                                                             'role="status"></p>\n'
                                                             '        </div>\n'
                                                             '    </section>\n'
                                                             '    <section class="rr-bios-channel">\n'
                                                             '        <h3>QUALITY CHECK</h3>\n'
                                                             '        <div class="rr-publish-box">\n'
                                                             '            <label>Target image DPI <input '
                                                             'type="number" min="72" max="600" step="1" '
                                                             'value="300" data-print-dpi></label>\n'
                                                             '            <button type="button" '
                                                             'data-publish-action="check">Run quality '
                                                             'check</button>\n'
                                                             '            <div data-publish-report '
                                                             'aria-live="polite"></div>\n'
                                                             '        </div>\n'
                                                             '    </section>\n'
                                                             '    <section class="rr-bios-channel">\n'
                                                             '        <h3>EXPORT</h3>\n'
                                                             '        <div class="rr-publish-box">\n'
                                                             '            <label>Cover bleed (mm) <input '
                                                             'data-print-bleed type="number" min="0" '
                                                             'max="10" value="3" step=".1"></label>\n'
                                                             '            <label>Cover crop marks <input '
                                                             'data-print-marks type="checkbox" '
                                                             'checked></label>\n'
                                                             '            <label>Book language <input '
                                                             'data-publish-language value="en" '
                                                             'maxlength="35" placeholder="en or '
                                                             'pl"></label>\n'
                                                             '            <div class="rr-publish-actions">\n'
                                                             '                <button type="button" '
                                                             'data-publish-action="digital">Digital '
                                                             'PDF</button>\n'
                                                             '                <button type="button" '
                                                             'data-publish-action="interior">Interior '
                                                             'PDF</button>\n'
                                                             '                <button type="button" '
                                                             'data-publish-action="cover">Cover wrap '
                                                             'PDF</button>\n'
                                                             '                <button type="button" '
                                                             'data-publish-action="epub">Download '
                                                             'EPUB</button>\n'
                                                             '            </div>\n'
                                                             '            <details>\n'
                                                             '                <summary>Publishing '
                                                             'package</summary>\n'
                                                             '                <p>Save the PDFs above, then '
                                                             'select those files to bundle them with the '
                                                             'EPUB and publication report.</p>\n'
                                                             '                <label>Digital PDF <input '
                                                             'data-package-file="digital" type="file" '
                                                             'accept=".pdf,application/pdf"></label>\n'
                                                             '                <label>Interior PDF <input '
                                                             'data-package-file="interior" type="file" '
                                                             'accept=".pdf,application/pdf"></label>\n'
                                                             '                <label>Cover PDF <input '
                                                             'data-package-file="cover" type="file" '
                                                             'accept=".pdf,application/pdf"></label>\n'
                                                             '                <button type="button" '
                                                             'data-publish-action="zip">Download '
                                                             'ZIP</button>\n'
                                                             '            </details>\n'
                                                             '            <p data-publish-status '
                                                             'role="status"></p>\n'
                                                             '        </div>\n'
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
        data = content.encode()
        if path.exists():
            if path.read_bytes() != data:
                raise SystemExit(f"Plik {path} juz istnieje i ma inna tresc. Przerwano bez zmian.")
        else:
            pending[path] = (None, data)
    if not pending:
        print("Patch jest juz wdrozony.")
        return
    backup=root / datetime.now().strftime("reading_room_09l_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Reading Room 09L. Kopia:",backup)

if __name__=="__main__":
    main()

