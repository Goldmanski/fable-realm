"""Fable Realm - Coloring Book 10U.1 and 10U.2."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/coloring_book_frontend/workspace.js': [('let settingsDraft = null;\n'
                                                             "let designPageKey = '';\n"
                                                             "let designScope = 'page';\n"
                                                             'let designDraft = null;\n'
                                                             'let pageTextDraft = null;\n'
                                                             'let openArchives = false;\n'
                                                             'let publicationOptions = {colored:false, '
                                                             'dpi:300, spine:3, bleed:3};\n'
                                                             "let publicationStatus = '';\n"
                                                             'let publicationReport = [];\n'
                                                             'const queueController = {};\n'
                                                             "let queueMethod = 'local';\n"
                                                             "let queueSelection = 'remaining';\n"
                                                             'let queueSelections = new Set();\n',
                                                             'let settingsDraft = null;\n'
                                                             "let designPageKey = '';\n"
                                                             "let designScope = 'page';\n"
                                                             'let designDraft = null;\n'
                                                             'let pageTextDraft = null;\n'
                                                             'let openArchives = false;\n'
                                                             'let publicationOptions = {colored:false, '
                                                             "dpi:300, spine:3, bleed:3, range:'all', "
                                                             "sides:'project'};\n"
                                                             "let publicationTab = 'check';\n"
                                                             "const publicationFormat = {print:'printable', "
                                                             "digital:'png'};\n"
                                                             'const publicationSelection = new Set();\n'
                                                             'let publicationReportRevision = -1;\n'
                                                             "let publicationReportBook = '';\n"
                                                             'let publicationReportDpi = 0;\n'
                                                             'let publicationReportColored = false;\n'
                                                             "let publicationStatus = '';\n"
                                                             'let publicationReport = [];\n'
                                                             'const queueController = {};\n'
                                                             "let queueMethod = 'local';\n"
                                                             "let queueSelection = 'remaining';\n"
                                                             'let queueSelections = new Set();\n'),
                                                            ('    end.setUint32(12, directoryLength, true);\n'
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
                                                             '\n',
                                                             '    end.setUint32(12, directoryLength, true);\n'
                                                             '    end.setUint32(16, offset, true);\n'
                                                             '    return new Blob([...body, ...directory, '
                                                             'end.buffer], {type});\n'
                                                             '}\n'
                                                             '\n'
                                                             '\n'
                                                             'function publicationPages(options) {\n'
                                                             '    const book = activeBook();\n'
                                                             '    const pages = book.pages.filter(page => '
                                                             'page.included);\n'
                                                             "    if (options.range === 'all') return "
                                                             'pages;\n'
                                                             '    const ids = new Set(options.pages || []);\n'
                                                             '    return pages.filter(page => '
                                                             'ids.has(page.id) || (page.reverse_of && '
                                                             'ids.has(page.reverse_of)));\n'
                                                             '}\n'
                                                             '\n'
                                                             'function publishingPanel() {\n'
                                                             '    const book = activeBook();\n'
                                                             "    const panel = node('div', '', "
                                                             "'rr-publish-shell');\n"
                                                             "    if (!book) { panel.append(section('Create "
                                                             "or open a coloring book first.')); return "
                                                             'panel; }\n'
                                                             '    const included = book.pages.filter(page => '
                                                             'page.included);\n'
                                                             '    const art = included.filter(page => '
                                                             '!page.reverse_of && '
                                                             "!['blank','extra'].includes(page.source.kind));\n"
                                                             '    const ready = art.filter(page => '
                                                             'activeOutline(page)).length;\n'
                                                             "    const header = node('div', '', "
                                                             "'rr-publish-header');\n"
                                                             "    header.append(node('div', 'PUBLICATION "
                                                             "STATUS                         BIOS // CH_01', "
                                                             "'rr-designer-label'));\n"
                                                             "    header.append(node('strong', "
                                                             'book.title));\n'
                                                             "    header.append(node('p', "
                                                             '`${ready}/${art.length} outlines ready · '
                                                             '${included.length} included items · '
                                                             '${(book.design?.format || '
                                                             'data.layoutDefaults.format).toUpperCase()}`));\n'
                                                             "    const progress = node('progress'); "
                                                             'progress.max = Math.max(art.length, 1); '
                                                             'progress.value = ready;\n'
                                                             "    progress.setAttribute('aria-label', "
                                                             "'Outlines ready'); header.append(progress);\n"
                                                             "    const tools = node('div', '', "
                                                             "'rr-publish-tools');\n"
                                                             "    tools.append(node('div', 'PUBLISHING "
                                                             "TOOLS                          BIOS // CH_02', "
                                                             "'rr-designer-label'));\n"
                                                             "    const nav = node('nav', '', "
                                                             "'rr-designer-tabs'); "
                                                             "nav.setAttribute('aria-label', 'Publishing "
                                                             "tools');\n"
                                                             '    for (const [key,label] of '
                                                             "[['check','CHECK'],['print','PRINT'],['digital','DIGITAL']]) "
                                                             '{\n'
                                                             '        const tab = actionButton(label, '
                                                             "'publish-tab-' + key, () => { "
                                                             'publicationTab=key; renderPublishingPanel(); '
                                                             '});\n'
                                                             "        tab.setAttribute('aria-pressed', "
                                                             'String(publicationTab===key)); '
                                                             'nav.append(tab);\n'
                                                             '    }\n'
                                                             '    tools.append(nav);\n'
                                                             "    const body = node('div', '', "
                                                             "'rr-publish-content');\n"
                                                             "    if (publicationTab === 'check') {\n"
                                                             "        const check = section('Quality "
                                                             "report');\n"
                                                             "        check.append(node('p', 'Checks are "
                                                             'estimates based on a reduced image sample. '
                                                             "Review your proof before printing.'));\n"
                                                             '        const [dpiLabel,dpi] = '
                                                             "publicationNumber('Target DPI', 'dpi', 72, "
                                                             '600, 1); check.append(dpiLabel);\n'
                                                             "        check.append(actionButton('Run quality "
                                                             "check', 'publication-quality', () => "
                                                             "preparePublication('quality'), "
                                                             '!included.length));\n'
                                                             '        if (publicationReport.length) {\n'
                                                             '            const stale = '
                                                             'publicationReportRevision !== data.revision || '
                                                             'publicationReportBook !== book.id || '
                                                             'publicationReportDpi !== '
                                                             'publicationOptions.dpi || '
                                                             'publicationReportColored !== '
                                                             'publicationOptions.colored;\n'
                                                             "            if (stale) check.append(node('p', "
                                                             "'The project or check settings changed. Run "
                                                             "the check again.', 'rr-publish-warning'));\n"
                                                             '            const '
                                                             "errors=publicationReport.filter(issue=>issue.severity==='error').length;\n"
                                                             '            const '
                                                             "warnings=publicationReport.filter(issue=>issue.severity==='warning').length;\n"
                                                             "            check.append(node('p', `${errors} "
                                                             'errors · ${warnings} warnings`));\n'
                                                             '            const '
                                                             "list=node('ul','','rr-quality-list');\n"
                                                             '            for (const issue of '
                                                             'publicationReport) {\n'
                                                             "                const row=node('li', '', "
                                                             "'rr-quality-' + issue.severity);\n"
                                                             "                row.append(node('strong', "
                                                             "issue.severity.toUpperCase() + ' · '), "
                                                             "node('span', issue.text));\n"
                                                             '                if (issue.page) '
                                                             "row.append(actionButton('View page', "
                                                             "'quality-page', () => {\n"
                                                             '                    '
                                                             'shell.querySelector(\'[data-rr-tab="pages"]\')?.click(); '
                                                             "request('select', {page:issue.page});\n"
                                                             '                }));\n'
                                                             '                list.append(row);\n'
                                                             '            }\n'
                                                             '            check.append(list);\n'
                                                             '        }\n'
                                                             '        body.append(check);\n'
                                                             '    } else {\n'
                                                             '        const controls = '
                                                             "section(publicationTab === 'print' ? 'Print "
                                                             "edition' : 'Digital edition');\n"
                                                             '        const '
                                                             "[artLabel,artSelect]=dropdown('Artwork', "
                                                             "[['outline','Outlines'],['colored','Colored "
                                                             'when '
                                                             "available']],publicationOptions.colored?'colored':'outline');\n"
                                                             '        '
                                                             "artSelect.setAttribute('aria-label','Artwork');\n"
                                                             '        '
                                                             "artSelect.addEventListener('change',()=>{publicationOptions.colored=artSelect.value==='colored';}); "
                                                             'controls.append(artLabel);\n'
                                                             '        const '
                                                             "[rangeLabel,range]=dropdown('Pages', "
                                                             "[['all','All included "
                                                             "pages'],['current','Current "
                                                             "page'],['selected','Selected "
                                                             "pages']],publicationOptions.range);\n"
                                                             '        '
                                                             "range.setAttribute('aria-label','Pages');\n"
                                                             '        '
                                                             "range.addEventListener('change',()=>{publicationOptions.range=range.value;renderPublishingPanel();}); "
                                                             'controls.append(rangeLabel);\n'
                                                             '        if '
                                                             "(publicationOptions.range==='selected') {\n"
                                                             "            const choice=node('fieldset'); "
                                                             "choice.append(node('legend','Choose pages'));\n"
                                                             '            for (const page of '
                                                             'included.filter(item=>!item.reverse_of)) {\n'
                                                             '                const '
                                                             "label=node('label','','rr-coloring-choice'); "
                                                             "const box=node('input'); box.type='checkbox';\n"
                                                             '                '
                                                             'box.checked=publicationSelection.has(page.id); '
                                                             "box.addEventListener('change',()=>{if(box.checked)publicationSelection.add(page.id);else "
                                                             'publicationSelection.delete(page.id);});\n'
                                                             '                '
                                                             "label.append(box,node('span',page.title)); "
                                                             'choice.append(label);\n'
                                                             '            }\n'
                                                             '            controls.append(choice);\n'
                                                             '        }\n'
                                                             "        if (publicationTab==='print') {\n"
                                                             '            const '
                                                             "[sidesLabel,sides]=dropdown('Page backs', "
                                                             "[['project','Use project "
                                                             "settings'],['single','Blank back after each "
                                                             "artwork sheet'],['double','No automatic blank "
                                                             "backs']],publicationOptions.sides);\n"
                                                             '            '
                                                             "sides.setAttribute('aria-label','Page "
                                                             "backs');\n"
                                                             '            '
                                                             "sides.addEventListener('change',()=>{publicationOptions.sides=sides.value;}); "
                                                             'controls.append(sidesLabel);\n'
                                                             '            for (const '
                                                             "[label,key,min,max,step] of [['Cover spine "
                                                             "(mm)','spine',.5,100,.1],['Cover bleed "
                                                             "(mm)','bleed',0,10,.1]]) "
                                                             'controls.append(publicationNumber(label,key,min,max,step)[0]);\n'
                                                             "            controls.append(node('p','Use your "
                                                             'printer’s duplex settings separately. PDF '
                                                             'opens the print dialog; choose Save as PDF at '
                                                             '100%, disable headers and footers, and enable '
                                                             "background graphics for covers.'));\n"
                                                             "        } else controls.append(node('p','PNG "
                                                             'and ZIP contain image files. Reference and '
                                                             'colored PDFs use the browser print '
                                                             "dialog.'));\n"
                                                             '        body.append(controls);\n'
                                                             '    }\n'
                                                             '    tools.append(body);\n'
                                                             '    const '
                                                             "footer=node('div','','rr-publish-footer'); "
                                                             "footer.append(node('div','EXPORT                                      "
                                                             "BIOS // CH_03','rr-designer-label'));\n"
                                                             '    const '
                                                             "status=node('p',publicationStatus,'rr-coloring-status');status.setAttribute('role','status');footer.append(status);\n"
                                                             "    if (publicationTab!=='check') {\n"
                                                             "        const choices=publicationTab==='print' "
                                                             "? [['printable','Complete coloring book "
                                                             "PDF'],['interior','Interior "
                                                             "PDF'],['cover','Full wrap cover PDF']] : "
                                                             "[['png','Current page PNG'],['zip','Artwork "
                                                             "PNG ZIP'],['reference','Reference "
                                                             "PDF'],['colored','Colored publication "
                                                             "PDF'],['package','Project materials ZIP']];\n"
                                                             "        const [label,select]=dropdown('Export "
                                                             "format',choices,publicationFormat[publicationTab]);\n"
                                                             '        '
                                                             "select.setAttribute('aria-label','Export "
                                                             "format');\n"
                                                             '        '
                                                             "select.addEventListener('change',()=>{publicationFormat[publicationTab]=select.value;});footer.append(label);\n"
                                                             "        footer.append(actionButton('Export', "
                                                             "'publication-export',()=>preparePublication(select.value),!included.length));\n"
                                                             '    }\n'
                                                             '    panel.append(header,tools,footer); return '
                                                             'panel;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function publicationNumber(title, key, min, '
                                                             'max, step) {\n'
                                                             "    const label=node('label',title); const "
                                                             "input=node('input'); input.type='number';\n"
                                                             '    '
                                                             'input.min=String(min);input.max=String(max);input.step=String(step);input.value=String(publicationOptions[key]);\n'
                                                             "    input.setAttribute('aria-label',title);\n"
                                                             '    '
                                                             "input.addEventListener('change',()=>{if(input.validity.valid "
                                                             "&& input.value!=='') "
                                                             'publicationOptions[key]=Number(input.value); '
                                                             'else '
                                                             'input.value=String(publicationOptions[key]); '
                                                             "if(key==='dpi') renderPublishingPanel();});\n"
                                                             '    label.append(input);return [label,input];\n'
                                                             '}\n'
                                                             '\n'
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
                                                             '    const pages = publicationOptions.range === '
                                                             "'current' ? "
                                                             '[selectedPage()?.id].filter(Boolean) : '
                                                             'Array.from(publicationSelection);\n'
                                                             '    const selectedOptions = '
                                                             '{...publicationOptions, pages};\n'
                                                             '    if '
                                                             "(!['quality','cover','png'].includes(mode) && "
                                                             '!publicationPages(selectedOptions).length) {\n'
                                                             "        publicationStatus = 'Choose at least "
                                                             "one included page.'; renderPublishingPanel(); "
                                                             'return;\n'
                                                             '    }\n'
                                                             "    if (mode === 'quality') publicationReport "
                                                             '= [];\n'
                                                             '    renderPublishingPanel();\n'
                                                             "    request('publication_prepare', {book: "
                                                             'activeBook().id});\n'
                                                             '    if (pending) host.__colorPublication = '
                                                             '{scope: data.scope, request: pending, mode, '
                                                             'options: selectedOptions};\n'
                                                             '}\n'
                                                             '\n'
                                                             'function safeFilename(value) {\n'
                                                             '    return (value || '
                                                             '\'coloring-book\').replace(/[<>:"/\\\\|?*\\u0000-\\u001f]/g, '
                                                             "'_').slice(0, 100).trim() || 'coloring-book';\n"
                                                             '}\n'
                                                             '\n'),
                                                            ('function dataUrlBytes(source) {\n'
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
                                                             '    const margins = designMargins(settings);\n'
                                                             '    const availableWidth = Math.max(1, width - '
                                                             'margins.inner - margins.outer);\n'
                                                             '    const availableHeight = Math.max(1, height '
                                                             '- margins.top - margins.bottom - '
                                                             '(settings.title ? 13 : 0));\n'
                                                             "    const factor = settings.layout === 'two' ? "
                                                             ".5 : settings.layout === 'story' ? .72 : 1;\n",
                                                             'function dataUrlBytes(source) {\n'
                                                             '    const encoded = '
                                                             "source.slice(source.indexOf(',') + 1);\n"
                                                             '    const binary = atob(encoded);\n'
                                                             '    return Uint8Array.from(binary, char => '
                                                             'char.charCodeAt(0));\n'
                                                             '}\n'
                                                             '\n'
                                                             'async function inspectOutline(page, settings, '
                                                             'targetDpi, optionsForDpi = false, difficulty = '
                                                             '"Standard") {\n'
                                                             '    const image = await '
                                                             'loadImage(activeOutline(page));\n'
                                                             '    const {width,height} = '
                                                             'pageDimensions(settings);\n'
                                                             '    const margins = designMargins(settings);\n'
                                                             '    const availableWidth = Math.max(1, width - '
                                                             'margins.inner - margins.outer);\n'
                                                             '    const availableHeight = Math.max(1, height '
                                                             '- margins.top - margins.bottom - '
                                                             '(settings.title ? 13 : 0));\n'
                                                             "    const factor = settings.layout === 'two' ? "
                                                             ".5 : settings.layout === 'story' ? .72 : 1;\n"),
                                                            ('    }\n'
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
                                                             '        if (lines[i] || seen[i]) continue;\n',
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
                                                             '0, dark = 0, thin = 0;\n'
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
                                                             '            lines[i]=1; dark++;\n'
                                                             '            const x=i%widthPx, '
                                                             'y=Math.floor(i/widthPx);\n'
                                                             '            if (x===0 || y===0 || '
                                                             'x===widthPx-1 || y===heightPx-1) '
                                                             'blackAtEdge++;\n'
                                                             '        }\n'
                                                             '    }\n'
                                                             '    // A single-pixel cross-section in the '
                                                             'reduced sample is a rough thin-line '
                                                             'indicator.\n'
                                                             '    for (let y=1;y<heightPx-1;y++) for (let '
                                                             'x=1;x<widthPx-1;x++) {\n'
                                                             '        const i=y*widthPx+x;\n'
                                                             '        if (lines[i] && ((!lines[i-1] && '
                                                             '!lines[i+1]) || (!lines[i-widthPx] && '
                                                             '!lines[i+widthPx]))) thin++;\n'
                                                             '    }\n'
                                                             '    const seen = new '
                                                             'Uint8Array(lines.length);\n'
                                                             '    const fifo = new '
                                                             'Int32Array(lines.length);\n'
                                                             '    let tiny = 0, closed = 0;\n'
                                                             '    for (let i=0; i<lines.length; i++) {\n'
                                                             '        if (lines[i] || seen[i]) continue;\n'),
                                                            ('        if (!onEdge) {\n'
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
                                                             "    if (cover.art_mode === 'outline' || "
                                                             "cover.art_mode === 'colored') {\n"
                                                             '        const page=book.pages.find(item => '
                                                             "item.source.kind === 'scene' && item.source.id "
                                                             '=== cover.art && item.active_outline);\n',
                                                             '        if (!onEdge) {\n'
                                                             '            closed++;\n'
                                                             '            if (tail < 20) tiny++;\n'
                                                             '        }\n'
                                                             '    }\n'
                                                             '    const warnings = [];\n'
                                                             "    const warn = (text, severity='warning') => "
                                                             'warnings.push({severity,text});\n'
                                                             "    if (dpi < targetDpi) warn('Estimated ' + "
                                                             "dpi + ' DPI at page size, below ' + targetDpi "
                                                             "+ '.');\n"
                                                             '    if (gray > lines.length * .08 || colored > '
                                                             "lines.length * .01) warn('The outline contains "
                                                             "significant gray or color areas.');\n"
                                                             "    if (dark < lines.length * .002) warn('The "
                                                             "illustration appears almost blank.');\n"
                                                             "    if (dark > lines.length * .45) warn('The "
                                                             "illustration contains a large dark area.');\n"
                                                             '    if (dark > 100 && thin / dark > .35) '
                                                             "warn('Many lines appear thin in the sample; "
                                                             "inspect a printed proof.');\n"
                                                             "    const tinyLimit = ['Little "
                                                             "Artists','Kids','Junior'].includes(page.difficulty "
                                                             '|| difficulty) ? 15 : 50;\n'
                                                             "    if (tiny > tinyLimit) warn('Many very "
                                                             'small areas may be difficult to color at this '
                                                             "difficulty.');\n"
                                                             "    if (!closed) warn('No closed areas were "
                                                             'detected in the sample. Check for open '
                                                             "contours.');\n"
                                                             "    if (blackAtEdge > 3) warn('Lines touch the "
                                                             'image edge. Check the trim and contour '
                                                             "boundaries.');\n"
                                                             '    return warnings;\n'
                                                             '}\n'
                                                             '\n'
                                                             'async function qualityCheck(publication, '
                                                             'options) {\n'
                                                             '    const book=activeBook();\n'
                                                             '    const '
                                                             'pages=book.pages.filter(page=>page.included);\n'
                                                             '    const issues=[];\n'
                                                             '    const seen=new Map();\n'
                                                             '    const '
                                                             'firstSize=pageDimensions({...data.layoutDefaults,...(book.design '
                                                             '|| {})});\n'
                                                             '    const '
                                                             'issue=(severity,page,text)=>issues.push({severity,page:page?.id '
                                                             "|| '',text:(page ? page.title + ' · ' : '') + "
                                                             'text});\n'
                                                             '    for (const [index,page] of '
                                                             'pages.entries()) {\n'
                                                             '        const '
                                                             'settings={...data.layoutDefaults,...(book.design '
                                                             '|| {}),...(page.design || {})};\n'
                                                             '        const '
                                                             'dimensions=pageDimensions(settings);\n'
                                                             '        const '
                                                             'margins=designMargins(settings);\n'
                                                             '        if (dimensions.width!==firstSize.width '
                                                             '|| dimensions.height!==firstSize.height) '
                                                             "issue('warning',page,'Page format or "
                                                             "orientation differs from the book format.');\n"
                                                             '        if '
                                                             '(margins.inner+margins.outer>=dimensions.width '
                                                             '|| '
                                                             'margins.top+margins.bottom>=dimensions.height) '
                                                             "issue('error',page,'Margins leave no printable "
                                                             "area.');\n"
                                                             '        else if '
                                                             '(Math.min(margins.inner,margins.outer,margins.top,margins.bottom)<5) '
                                                             "issue('warning',page,'A margin is below 5 mm. "
                                                             "Check your printer requirements.');\n"
                                                             '        if (page.reverse_of) {\n'
                                                             '            const previous=pages[index-1];\n'
                                                             '            if (!previous || '
                                                             'previous.id!==page.reverse_of) '
                                                             "issue('warning',page,'Automatic blank back is "
                                                             "not directly after its artwork.');\n"
                                                             '            continue;\n'
                                                             '        }\n'
                                                             '        if '
                                                             "(['blank','extra'].includes(page.source.kind)) "
                                                             'continue;\n'
                                                             '        const outline=activeOutline(page);\n'
                                                             "        if (!outline) { issue('error',page,'No "
                                                             "saved outline.'); continue; }\n"
                                                             '        if (seen.has(outline)) '
                                                             "issue('warning',page,'Identical outline also "
                                                             "used on ' + seen.get(outline) + '.');\n"
                                                             '        else seen.set(outline,page.title);\n'
                                                             '        if (book.blank_reverse && '
                                                             'pages[index+1]?.reverse_of!==page.id) '
                                                             "issue('warning',page,'Automatic blank back is "
                                                             "missing or excluded.');\n"
                                                             '        const '
                                                             'text=publicationText(page,publication);\n'
                                                             "        if ((settings.layout==='story' && "
                                                             "text.length>700) || (settings.layout==='read' "
                                                             '&& text.length>1800)) '
                                                             "issue('warning',page,'Long text may overflow. "
                                                             "Check the PDF proof.');\n"
                                                             '        if ((settings.crop_zoom || 100)>100 || '
                                                             "settings.crop_fit==='cover') "
                                                             "issue('warning',page,'The artwork is cropped "
                                                             'or enlarged. Inspect its position in the '
                                                             "proof.');\n"
                                                             '        try {\n'
                                                             '            for (const warning of await '
                                                             'inspectOutline(page,settings,options.dpi,options.colored,book.difficulty)) '
                                                             'issue(warning.severity,page,warning.text);\n'
                                                             '            if '
                                                             "(['reference','mini_reference'].includes(settings.layout) "
                                                             '&& !publicationSource(page,publication)) '
                                                             "issue('warning',page,'Original reference is "
                                                             "unavailable.');\n"
                                                             "        } catch (_) { issue('error',page,'The "
                                                             "saved outline could not be decoded.'); }\n"
                                                             '        if (index%6===0) await new '
                                                             'Promise(resolve=>setTimeout(resolve,0));\n'
                                                             '    }\n'
                                                             '    if (!issues.length) '
                                                             "issues.push({severity:'ok',text:'No issues "
                                                             "detected by the available checks.'});\n"
                                                             '    return issues;\n'
                                                             '}\n'
                                                             '\n'
                                                             '\n'
                                                             'function coverArtwork(book, publication) {\n'
                                                             '    const cover=book.cover || {};\n'
                                                             "    if (!cover.art) return '';\n"
                                                             "    if (cover.art_mode === 'outline' || "
                                                             "cover.art_mode === 'colored') {\n"
                                                             '        const page=book.pages.find(item => '
                                                             "item.source.kind === 'scene' && item.source.id "
                                                             '=== cover.art && item.active_outline);\n'),
                                                            ('    if (design.page_number && number) '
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
                                                             '        const page=pages[index];\n',
                                                             '    if (design.page_number && number) '
                                                             "sheet.append(node('div',String(number),'color-print-number',own));\n"
                                                             '    return '
                                                             '{element:sheet,inner,width,height};\n'
                                                             '}\n'
                                                             '\n'
                                                             'async function makePrintPages(mode, '
                                                             'publication, options) {\n'
                                                             '    const book=activeBook();\n'
                                                             '    let pages=publicationPages(options);\n'
                                                             "    if (options.sides === 'double' || "
                                                             "options.sides === 'single') "
                                                             'pages=pages.filter(page=>!page.reverse_of);\n'
                                                             '    const sheets=[];\n'
                                                             '    let number=0;\n'
                                                             "    if (mode === 'cover') return "
                                                             "[printCover(book,publication,options,'wrap')];\n"
                                                             "    if (mode === 'printable') "
                                                             "sheets.push(printCover(book,publication,options,'front'));\n"
                                                             '    for (let index=0; index<pages.length; '
                                                             'index++) {\n'
                                                             '        const page=pages[index];\n'),
                                                            ('        }\n'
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
                                                             'publication, options) {\n',
                                                             '        }\n'
                                                             '        sheet.inner.append(art);\n'
                                                             "        if (mode !== 'reference' && "
                                                             "design.layout === 'story') {\n"
                                                             '            '
                                                             "sheet.inner.append(node('div',text,'color-print-text',own));\n"
                                                             '        }\n'
                                                             '        sheets.push(sheet);\n'
                                                             "        if (options.sides === 'single' && mode "
                                                             "!== 'reference') {\n"
                                                             '            const '
                                                             'blank=physicalSheet(design,++number);\n'
                                                             '            '
                                                             "blank.element.querySelector('.color-print-number')?.remove();\n"
                                                             '            sheets.push(blank);\n'
                                                             '        }\n'
                                                             '    }\n'
                                                             "    if (mode === 'printable') "
                                                             "sheets.push(printCover(book,publication,options,'back'));\n"
                                                             '    return sheets;\n'
                                                             '}\n'
                                                             '\n'
                                                             'async function printPublication(mode, '
                                                             'publication, options) {\n'),
                                                            ('        const '
                                                             'selected=activeBook().pages.find(item => '
                                                             "item.source.kind === 'scene' && item.source.id "
                                                             '=== cover.art && item.active_outline);\n'
                                                             '        publication.coverColored=selected ? '
                                                             "await coloredArtwork(selected,true) : '';\n"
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
                                                             '            if (!source) continue;\n',
                                                             '        const '
                                                             'selected=activeBook().pages.find(item => '
                                                             "item.source.kind === 'scene' && item.source.id "
                                                             '=== cover.art && item.active_outline);\n'
                                                             '        publication.coverColored=selected ? '
                                                             "await coloredArtwork(selected,true) : '';\n"
                                                             '    }\n'
                                                             "    if (mode === 'quality') {\n"
                                                             "        publicationStatus='Checking pages…';\n"
                                                             '        renderPublishingPanel();\n'
                                                             '        const report=await '
                                                             'qualityCheck(publication, options);\n'
                                                             '        if '
                                                             '(data.revision!==publication.revision || '
                                                             'activeBook()?.id!==publication.book) throw new '
                                                             "Error('The project changed during the check. "
                                                             "Run it again.');\n"
                                                             '        publicationReport=report;\n'
                                                             '        '
                                                             'publicationReportRevision=publication.revision;\n'
                                                             '        '
                                                             'publicationReportBook=publication.book;\n'
                                                             '        publicationReportDpi=options.dpi;\n'
                                                             '        '
                                                             'publicationReportColored=options.colored;\n'
                                                             "        publicationStatus='Quality check "
                                                             "completed. Review the report.';\n"
                                                             '    } else if '
                                                             "(['printable','interior','cover','reference','colored'].includes(mode)) "
                                                             '{\n'
                                                             "        if (mode === 'colored') "
                                                             'options={...options,colored:true};\n'
                                                             '        const '
                                                             "missing=publicationPages(options).filter(page=>!['blank','extra'].includes(page.source.kind) "
                                                             '&& !activeOutline(page));\n'
                                                             "        if (mode !== 'cover' && mode !== "
                                                             "'reference' && missing.length && "
                                                             "!host.confirm(missing.length + ' included "
                                                             'artwork(s) have no saved outline and will be '
                                                             "blank. Continue?')) {\n"
                                                             "            publicationStatus='Export "
                                                             "cancelled.'; renderPublishingPanel(); return;\n"
                                                             '        }\n'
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
                                                             'pages=publicationPages(options).filter(page=>page.active_outline);\n'
                                                             '        if (!pages.length) throw new '
                                                             "Error('There are no included saved "
                                                             "outlines.');\n"
                                                             '        const entries=[];\n'
                                                             '        let size=0;\n'
                                                             '        for (const [index,page] of '
                                                             'pages.entries()) {\n'
                                                             '            const source=await '
                                                             'coloredArtwork(page,options.colored);\n'
                                                             '            if (!source) continue;\n'),
                                                            ('            size+=bytes.length;\n'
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
                                                             'MutationObserver(bindPanel);\n'
                                                             'observer.observe(shell.body, {subtree: true, '
                                                             'childList: true});\n',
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
                                                             "    } else if (mode === 'package') {\n"
                                                             '        const '
                                                             'pages=publicationPages(options).filter(page=>!page.reverse_of);\n'
                                                             '        const entries=[]; let total=0;\n'
                                                             '        const add=(name,bytes)=>{total+=typeof '
                                                             "bytes==='string' ? "
                                                             'publishEncoder.encode(bytes).length : '
                                                             'bytes.length; if(total>256*1024*1024) throw '
                                                             "new Error('The ZIP exceeds 256 MB. Export "
                                                             "fewer pages.'); entries.push([name,bytes]);};\n"
                                                             '        const '
                                                             'manifest={title:activeBook().title, '
                                                             "format:'Fable Realm coloring materials', "
                                                             'pages:[]};\n'
                                                             '        for (const [index,page] of '
                                                             'pages.entries()) {\n'
                                                             '            const '
                                                             "stem=String(index+1).padStart(3,'0')+' - "
                                                             "'+safeFilename(page.title);\n"
                                                             '            const '
                                                             'record={title:page.title,source:page.source.kind,outline:null,colored:null,reference:null,text:null};\n'
                                                             '            const '
                                                             'outline=activeOutline(page);\n'
                                                             '            if (outline) { '
                                                             "record.outline='outlines/'+stem+'.png'; "
                                                             'add(record.outline,dataUrlBytes(outline)); }\n'
                                                             '            if (outline && '
                                                             'page.color_layers?.[page.active_outline]?.image) '
                                                             "{ record.colored='colored/'+stem+'.png'; "
                                                             'add(record.colored,dataUrlBytes(await '
                                                             'coloredArtwork(page,true))); }\n'
                                                             '            const '
                                                             'reference=publicationSource(page,publication);\n'
                                                             '            if (reference) { const '
                                                             "ext=reference.startsWith('data:image/jpeg')?'jpg':'png'; "
                                                             "record.reference='references/'+stem+'.'+ext; "
                                                             'add(record.reference,dataUrlBytes(reference)); '
                                                             '}\n'
                                                             '            const '
                                                             'copy=publicationText(page,publication);\n'
                                                             '            if (copy) { '
                                                             "record.text='text/'+stem+'.txt'; "
                                                             'add(record.text,copy); }\n'
                                                             '            manifest.pages.push(record);\n'
                                                             '        }\n'
                                                             '        '
                                                             "add('manifest.json',JSON.stringify(manifest,null,2));\n"
                                                             "        add('README.txt','Coloring project "
                                                             'materials. PDF files are exported separately '
                                                             "through the browser print dialog.');\n"
                                                             '        if '
                                                             '(publicationReportRevision===publication.revision '
                                                             '&& publicationReportBook===publication.book && '
                                                             'publicationReportDpi===options.dpi && '
                                                             'publicationReportColored===options.colored) '
                                                             "add('quality-report.json',JSON.stringify(publicationReport,null,2));\n"
                                                             '        '
                                                             "downloadBlob(publicationZip(entries,'application/zip'),safeFilename(activeBook().title)+' "
                                                             "- materials.zip');\n"
                                                             "        publicationStatus='Project materials "
                                                             "prepared. Export PDF files separately.';\n"
                                                             '    }\n'
                                                             '    renderPublishingPanel();\n'
                                                             '}\n'
                                                             '\n'
                                                             'const observer = new '
                                                             'MutationObserver(bindPanel);\n'
                                                             'observer.observe(shell.body, {subtree: true, '
                                                             'childList: true});\n')],
 'src/fable_realm/ui/assets/interface/coloring_book_layout.html': [('.rr-color-tool-buttons svg '
                                                                    '{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round;}\n'
                                                                    '.rr-color-tool-select '
                                                                    '{position:absolute!important;width:1px!important;height:1px!important;overflow:hidden!important;clip-path:inset(50%);white-space:nowrap;}\n'
                                                                    '.rr-gallery-tabs '
                                                                    '{display:flex;gap:4px;padding:6px;}\n'
                                                                    '.rr-gallery-tabs '
                                                                    'button[aria-pressed="true"] '
                                                                    '{background:#263779;color:#fff;}\n'
                                                                    '.rr-colored-library '
                                                                    '{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:8px;}\n'
                                                                    '.rr-colored-card {min-width:0;}\n'
                                                                    '</style>\n',
                                                                    '.rr-color-tool-buttons svg '
                                                                    '{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round;}\n'
                                                                    '.rr-color-tool-select '
                                                                    '{position:absolute!important;width:1px!important;height:1px!important;overflow:hidden!important;clip-path:inset(50%);white-space:nowrap;}\n'
                                                                    '.rr-gallery-tabs '
                                                                    '{display:flex;gap:4px;padding:6px;}\n'
                                                                    '.rr-gallery-tabs '
                                                                    'button[aria-pressed="true"] '
                                                                    '{background:#263779;color:#fff;}\n'
                                                                    '.rr-colored-library '
                                                                    '{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:8px;}\n'
                                                                    '.rr-colored-card {min-width:0;}\n'
                                                                    '\n'
                                                                    '.rr-coloring-panel[data-color-view="colorpublish"] '
                                                                    '{display:flex;flex-direction:column;overflow:hidden;font:14px '
                                                                    'monospace;color:#c5cbd6;}\n'
                                                                    '.rr-publish-shell '
                                                                    '{display:flex;flex-direction:column;min-height:0;flex:1;gap:7px;}\n'
                                                                    '.rr-publish-header,.rr-publish-footer '
                                                                    '{flex:none;padding:6px;background:#20212b;border:1px '
                                                                    'solid #465069;}\n'
                                                                    '.rr-publish-header strong '
                                                                    '{color:#e2e8fb;overflow-wrap:anywhere;}\n'
                                                                    '.rr-publish-tools '
                                                                    '{display:flex;flex-direction:column;flex:1;min-height:0;padding:6px;}\n'
                                                                    '.rr-publish-content '
                                                                    '{overflow:auto;min-height:0;flex:1;}\n'
                                                                    '.rr-publish-content section {font:14px '
                                                                    'monospace;background:#20212b;color:#d4d7df;}\n'
                                                                    '.rr-publish-warning,.rr-quality-warning '
                                                                    'strong {color:#edbf6c;}\n'
                                                                    '.rr-quality-error strong '
                                                                    '{color:#ff8585;}\n'
                                                                    '.rr-quality-ok strong {color:#75df91;}\n'
                                                                    '.rr-publish-footer label {margin:4px '
                                                                    '0;}\n'
                                                                    '.rr-publish-footer select '
                                                                    '{width:100%;}\n'
                                                                    '</style>\n')]}
new_files = {}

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
    backup=root / datetime.now().strftime("reading_room_10u_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Coloring Book 10U.1 + 10U.2. Kopia:",backup)

if __name__=="__main__":
    main()

