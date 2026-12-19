"""Fable Realm - Publishing Details 09I."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/assets/interface/book_designer.html': [('            <button type="button" role="tab" '
                                                             'id="rr-design-art" data-design-tab="art" '
                                                             'aria-selected="false" '
                                                             'aria-controls="rr-design-art-panel" '
                                                             'tabindex="-1">ART</button>',
                                                             '            <button type="button" role="tab" '
                                                             'id="rr-design-art" data-design-tab="art" '
                                                             'aria-selected="false" '
                                                             'aria-controls="rr-design-art-panel" '
                                                             'tabindex="-1">ART</button>\n'
                                                             '            <button type="button" role="tab" '
                                                             'id="rr-design-details" data-design-tab="details" '
                                                             'aria-selected="false" '
                                                             'aria-controls="rr-design-details-panel" '
                                                             'tabindex="-1">DETAILS</button>'),
                                                            ('        <button type="button" '
                                                             'class="rr-book-reset">Reset design</button>',
                                                             '        <div class="rr-design-fields '
                                                             'rr-edition-details" role="tabpanel" '
                                                             'id="rr-design-details-panel" '
                                                             'data-design-panel="details" '
                                                             'aria-labelledby="rr-design-details" hidden>\n'
                                                             '            <div class="rr-edition-switch" '
                                                             'role="group" aria-label="Publishing details">\n'
                                                             '                <button type="button" '
                                                             'data-edition-tool="layout" '
                                                             'aria-pressed="true">Page details</button>\n'
                                                             '                <button type="button" '
                                                             'data-edition-tool="matter" '
                                                             'aria-pressed="false">Extra pages</button>\n'
                                                             '            </div>\n'
                                                             '            <div class="rr-edition-fields" '
                                                             'data-edition-section="layout">\n'
                                                             '                <label><span>Chapter '
                                                             'ornament</span><select '
                                                             'data-book-design="chapterOrnament">\n'
                                                             '                    <option '
                                                             'value="none">None</option><option '
                                                             'value="diamond">Diamonds</option>\n'
                                                             '                    <option '
                                                             'value="stars">Stars</option><option '
                                                             'value="flourish">Flourish</option><option '
                                                             'value="rule">Rule</option>\n'
                                                             '                </select></label>\n'
                                                             '                <label><span>Scene '
                                                             'separator</span><select '
                                                             'data-book-design="sceneSeparator">\n'
                                                             '                    <option '
                                                             'value="auto">Publication style</option><option '
                                                             'value="none">None</option>\n'
                                                             '                    <option '
                                                             'value="diamond">Diamonds</option><option '
                                                             'value="stars">Stars</option>\n'
                                                             '                    <option '
                                                             'value="flourish">Flourish</option><option '
                                                             'value="rule">Rule</option>\n'
                                                             '                </select></label>\n'
                                                             '                <label><span>Drop '
                                                             'caps</span><select data-book-design="dropCaps">\n'
                                                             '                    <option '
                                                             'value="auto">Publication style</option><option '
                                                             'value="on">On</option><option '
                                                             'value="off">Off</option>\n'
                                                             '                </select></label>\n'
                                                             '                <label><span>Page '
                                                             'numbers</span><select '
                                                             'data-book-design="folioStyle">\n'
                                                             '                    <option '
                                                             'value="auto">Publication style</option><option '
                                                             'value="center">Centered</option>\n'
                                                             '                    <option '
                                                             'value="outside">Outer edges</option><option '
                                                             'value="none">Hidden</option>\n'
                                                             '                </select></label>\n'
                                                             '                <label><span>Front matter '
                                                             'numbers</span><select '
                                                             'data-book-design="frontNumbers">\n'
                                                             '                    <option '
                                                             'value="none">Hidden</option><option '
                                                             'value="roman">Roman numerals</option>\n'
                                                             '                </select></label>\n'
                                                             '                <label><span>Running '
                                                             'heads</span><select '
                                                             'data-book-design="runningHeads">\n'
                                                             '                    <option '
                                                             'value="none">None</option><option '
                                                             'value="book">Book title</option>\n'
                                                             '                    <option '
                                                             'value="chapter">Chapter title</option><option '
                                                             'value="alternating">Book and chapter '
                                                             'titles</option>\n'
                                                             '                </select></label>\n'
                                                             '            </div>\n'
                                                             '            <div class="rr-edition-fields" '
                                                             'data-edition-section="matter" hidden>\n'
                                                             '                <label><span>Extra '
                                                             'page</span><select data-matter-picker>\n'
                                                             '                    <option '
                                                             'value="credits">Copyright &amp; '
                                                             'credits</option>\n'
                                                             '                    <option '
                                                             'value="dedication">Dedication</option>\n'
                                                             '                    <option '
                                                             'value="foreword">Foreword</option>\n'
                                                             '                    <option '
                                                             'value="thanks">Acknowledgments</option>\n'
                                                             '                    <option value="author">About '
                                                             'the author</option>\n'
                                                             '                </select></label>\n'
                                                             '                <button type="button" '
                                                             'data-matter-show>Preview page</button>\n'
                                                             '                <label '
                                                             'class="rr-matter-text"><span '
                                                             'data-matter-label>Page text</span>\n'
                                                             '                    <textarea data-matter-text '
                                                             'rows="5" spellcheck="true" '
                                                             'maxlength="4000"></textarea>\n'
                                                             '                </label>\n'
                                                             '                <span class="rr-matter-note" '
                                                             'data-matter-status role="status">Leave blank to '
                                                             'omit this page.</span>\n'
                                                             '            </div>\n'
                                                             '        </div>\n'
                                                             '        <button type="button" '
                                                             'class="rr-book-reset">Reset design</button>'),
                                                            ('<div><dt>Story pages</dt><dd '
                                                             'data-book-status="pages">—</dd></div>',
                                                             '<div><dt>Story pages</dt><dd '
                                                             'data-book-status="pages">—</dd></div>\n'
                                                             '            <div><dt>Extra pages</dt><dd '
                                                             'data-book-status="extra">—</dd></div>')],
 'src/fable_realm/ui/assets/interface/book_preview.html': [('const designKey = book.preferenceKey ? '
                                                            "'fable.book.design.' + book.preferenceKey : '';",
                                                            'const editionChoices = {\n'
                                                            '    chapterOrnament: '
                                                            "['none','diamond','stars','flourish','rule'],\n"
                                                            '    sceneSeparator: '
                                                            "['auto','none','diamond','stars','flourish','rule'],\n"
                                                            "    dropCaps: ['auto','on','off'],\n"
                                                            '    folioStyle: '
                                                            "['auto','center','outside','none'],\n"
                                                            "    frontNumbers: ['none','roman'],\n"
                                                            '    runningHeads: '
                                                            "['none','book','chapter','alternating']\n"
                                                            '};\n'
                                                            "const ornaments={diamond:'◆ ◇ ◆',stars:'✦ ✧ "
                                                            "✦',flourish:'❦',rule:''};\n"
                                                            'const matterSections=[\n'
                                                            "    {key:'credits',title:'Copyright & "
                                                            "credits',where:'front',hint:'Copyright notice, "
                                                            "edition, publisher, ISBN or credits'},\n"
                                                            '    '
                                                            "{key:'dedication',title:'Dedication',where:'front',hint:'For…'},\n"
                                                            '    '
                                                            "{key:'foreword',title:'Foreword',where:'front',hint:'Introduce "
                                                            "this edition'},\n"
                                                            '    '
                                                            "{key:'thanks',title:'Acknowledgments',where:'back',hint:'Thank "
                                                            "the people who helped with this book'},\n"
                                                            "    {key:'author',title:'About the "
                                                            "author',where:'back',hint:'Author biography'}\n"
                                                            '];\n'
                                                            'const matterStorageKey=book.preferenceKey ? '
                                                            "'fable.book.matter.'+book.preferenceKey : '';\n"
                                                            'let matter={};\n'
                                                            'try {\n'
                                                            '    const saved=matterStorageKey && '
                                                            'JSON.parse(localStorage.getItem(matterStorageKey));\n'
                                                            "    if (saved && typeof saved==='object') {\n"
                                                            '        for (const {key} of matterSections) {\n'
                                                            "            if (typeof saved[key]==='string') "
                                                            'matter[key]=saved[key].slice(0,4000);\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '} catch (_) { /* Extra pages are optional. */ }\n'
                                                            'const matterStarts=new Map();\n'
                                                            "let selectedMatter='credits';\n"
                                                            "let editionTool='layout';\n"
                                                            'let matterTimer=0;\n'
                                                            'let matterDirty=false;\n'
                                                            'let storyPageCount=0;\n'
                                                            '\n'
                                                            '\n'
                                                            'const designKey = book.preferenceKey ? '
                                                            "'fable.book.design.' + book.preferenceKey : '';"),
                                                           ("        finish: ['classic', 'ornament', 'plain', "
                                                            "'rule'].includes(candidate.finish) ? "
                                                            'candidate.finish : defaults.finish\n'
                                                            '    };',
                                                            "        finish: ['classic', 'ornament', 'plain', "
                                                            "'rule'].includes(candidate.finish) ? "
                                                            'candidate.finish : defaults.finish\n'
                                                            '    };\n'
                                                            '    for (const [key, choices] of '
                                                            'Object.entries(editionChoices)) {\n'
                                                            '        '
                                                            'normalized[key]=choices.includes(candidate[key]) '
                                                            '? candidate[key] : choices[0];\n'
                                                            '    }'),
                                                           ('const tocStart = 3;\nlet afterContents;',
                                                            'let tocStart = 3;\nlet afterContents;'),
                                                           ('function beginPage(blank = false) {\n'
                                                            '    const number = body.length + 1;\n'
                                                            "    const page = sheet('', blank ? 'Blank page' : "
                                                            "'Page ' + number);\n"
                                                            '    page.dataset.sheetSide = (bodyStart + '
                                                            "body.length) % 2 === 0 ? 'right' : 'left';\n"
                                                            '    content = page.firstElementChild;\n'
                                                            "    if (!blank) page.append(node('footer', "
                                                            "String(number), 'folio'));",
                                                            'function numberBookPage(page, number, '
                                                            'absoluteIndex) {\n'
                                                            '    page.dataset.sheetSide = absoluteIndex % 2 '
                                                            "=== 0 ? 'right' : 'left';\n"
                                                            '    page.dataset.numberedPage = String(number);\n'
                                                            "    page.append(node('footer', String(number), "
                                                            "'folio'));\n"
                                                            '}\n'
                                                            '\n'
                                                            'function beginPage(blank = false) {\n'
                                                            '    const number = body.length + 1;\n'
                                                            "    const page = sheet('', blank ? 'Blank page' : "
                                                            "'Page ' + number);\n"
                                                            '    page.dataset.sheetSide = (bodyStart + '
                                                            "body.length) % 2 === 0 ? 'right' : 'left';\n"
                                                            '    content = page.firstElementChild;\n'
                                                            '    if (!blank) '
                                                            'numberBookPage(page,number,bodyStart+body.length);'),
                                                           ('        if (chapter.label !== chapter.title) '
                                                            "heading.append(node('div', chapter.label, "
                                                            "'chapter-label'));",
                                                            '        if (chapter.label !== chapter.title) '
                                                            "heading.append(node('div', chapter.label, "
                                                            "'chapter-label'));\n"
                                                            "        if (design.chapterOrnament!=='none') "
                                                            "heading.append(ornament(design.chapterOrnament,'rr-chapter-ornament'));"),
                                                           ("    heading.append(node('h2', scene.title, "
                                                            "'scene-heading'));",
                                                            '    if (followsScene && '
                                                            'Object.hasOwn(ornaments,design.sceneSeparator)) '
                                                            '{\n'
                                                            '        '
                                                            "heading.append(ornament(design.sceneSeparator,'rr-scene-ornament'));\n"
                                                            '    }\n'
                                                            "    heading.append(node('h2', scene.title, "
                                                            "'scene-heading'));"),
                                                           ('function compose() {\n'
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
                                                            '    const startsWithPlate = '
                                                            'sceneLayout(book.chapters[0]?.scenes[0]) === '
                                                            "'illustrated';\n"
                                                            '    const parity = startsWithPlate ? 1 : 0;\n'
                                                            '    bodyStart = afterContents + (afterContents % '
                                                            '2 !== parity ? 1 : 0);\n'
                                                            '    layOutBook();\n'
                                                            "    pages = [front, sheet('', 'Blank page'), "
                                                            'titlePage];\n'
                                                            '    for (let start = 0; start < '
                                                            'book.chapters.length; start += tocSize) {\n'
                                                            "        const page = sheet('', 'Table of "
                                                            "contents');\n"
                                                            "        const list = node('ol', '', 'toc');\n"
                                                            "        page.firstElementChild.append(node('h2', "
                                                            "'Contents'), list);\n"
                                                            '        for (let index = start; index < '
                                                            'Math.min(start + tocSize, book.chapters.length); '
                                                            'index++) {\n'
                                                            '            const chapter = '
                                                            'book.chapters[index];\n'
                                                            '            const target = chapterStarts[index];\n'
                                                            '            const label = chapter.label === '
                                                            "chapter.title ? chapter.title : chapter.label + ' "
                                                            "· ' + chapter.title;\n"
                                                            "            const button = node('button');\n"
                                                            "            button.type = 'button';\n"
                                                            '            button.title = label;\n'
                                                            '            button.dataset.printChapter = '
                                                            'String(index);\n'
                                                            "            button.append(node('span', label), "
                                                            "node('span', String(target + 1)));\n"
                                                            "            button.addEventListener('click', () "
                                                            '=> show(bodyStart + target, true));\n'
                                                            "            const item = node('li');\n"
                                                            '            item.append(button);\n'
                                                            '            list.append(item);\n'
                                                            '        }\n'
                                                            '        pages.push(page);\n'
                                                            '    }\n'
                                                            '    while (pages.length < bodyStart) '
                                                            "pages.push(sheet('', 'Blank page'));\n"
                                                            '    pages.push(...body);\n'
                                                            '    if (pages.length % 2 === 0) '
                                                            "pages.push(sheet('', 'Blank page'));\n"
                                                            '    // Keep the editable back cover when the '
                                                            'interior is recomposed.\n'
                                                            '    pages.push(back);\n'
                                                            '    for (let index = 1; index < bodyStart; '
                                                            'index++) {\n'
                                                            '        pages[index].dataset.sheetSide = index % '
                                                            "2 === 0 ? 'right' : 'left';\n"
                                                            '    }\n'
                                                            '    last = pages.length - 1;\n'
                                                            '}\n',
                                                            'function compose() {\n'
                                                            '    const format = bookFormat(design);\n'
                                                            '    const verticalMm = '
                                                            'millimetersPerPixel(format, true);\n'
                                                            '    const textHeight = format.height - '
                                                            "(effectiveMargin(design, 'Top') + "
                                                            "effectiveMargin(design, 'Bottom')) / verticalMm;\n"
                                                            '    const tocSize = Math.max(1, Math.min(10, '
                                                            'Math.floor((textHeight - 55) / 42)));\n'
                                                            '\n'
                                                            '    matterStarts.clear();\n'
                                                            "    pages = [front, sheet('', 'Blank page'), "
                                                            'titlePage];\n'
                                                            '    for (const section of '
                                                            'matterSections.filter(item => '
                                                            "item.where==='front')) {\n"
                                                            '        const extra = makeMatterPages(section);\n'
                                                            '        if (!extra.length) continue;\n'
                                                            '        // The credits usually face the title '
                                                            'page. Dedication and foreword open on the right.\n'
                                                            "        if (section.key!=='credits' && "
                                                            "pages.length%2!==0) pages.push(sheet('', 'Blank "
                                                            "page'));\n"
                                                            '        '
                                                            'matterStarts.set(section.key,pages.length);\n'
                                                            '        pages.push(...extra);\n'
                                                            '    }\n'
                                                            '    const frontSections = '
                                                            'matterSections.filter(item => '
                                                            "item.where==='front' && "
                                                            'matterStarts.has(item.key));\n'
                                                            '    const backSections = '
                                                            "matterSections.filter(item => item.where==='back' "
                                                            "&& (matter[item.key] || '').trim());\n"
                                                            '    tocStart = pages.length;\n'
                                                            '    const entryCount = frontSections.length + '
                                                            'book.chapters.length + backSections.length;\n'
                                                            '    afterContents = tocStart + '
                                                            'Math.ceil(entryCount / tocSize);\n'
                                                            '    const startsWithPlate = '
                                                            'sceneLayout(book.chapters[0]?.scenes[0]) === '
                                                            "'illustrated';\n"
                                                            '    const parity = startsWithPlate ? 1 : 0;\n'
                                                            '    bodyStart = afterContents + (afterContents % '
                                                            '2 !== parity ? 1 : 0);\n'
                                                            '    layOutBook();\n'
                                                            '    storyPageCount=body.length;\n'
                                                            '    for (const section of backSections) {\n'
                                                            '        const extra=makeMatterPages(section);\n'
                                                            '        if ((bodyStart+body.length)%2!==0) '
                                                            'beginPage(true);\n'
                                                            '        '
                                                            'matterStarts.set(section.key,bodyStart+body.length);\n'
                                                            '        for (const page of extra) {\n'
                                                            '            '
                                                            'numberBookPage(page,body.length+1,bodyStart+body.length);\n'
                                                            '            body.push(page);\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '    measure.replaceChildren();\n'
                                                            '    appendRunningHeads();\n'
                                                            '\n'
                                                            '    const entries=[];\n'
                                                            '    for (const section of frontSections) {\n'
                                                            '        const '
                                                            'target=matterStarts.get(section.key);\n'
                                                            '        const '
                                                            "number=design.frontNumbers==='roman' ? "
                                                            "romanPage(target-1) : '';\n"
                                                            '        '
                                                            'entries.push({label:section.title,target,number});\n'
                                                            '    }\n'
                                                            '    for (const [index,chapter] of '
                                                            'book.chapters.entries()) {\n'
                                                            '        const start=chapterStarts[index];\n'
                                                            '        const label=chapter.label===chapter.title '
                                                            "? chapter.title : chapter.label+' · "
                                                            "'+chapter.title;\n"
                                                            '        '
                                                            'entries.push({label,target:bodyStart+start,number:String(start+1)});\n'
                                                            '    }\n'
                                                            '    for (const section of backSections) {\n'
                                                            '        const '
                                                            'target=matterStarts.get(section.key);\n'
                                                            '        '
                                                            'entries.push({label:section.title,target,number:String(target-bodyStart+1)});\n'
                                                            '    }\n'
                                                            '    for (let start=0; start<entries.length; '
                                                            'start+=tocSize) {\n'
                                                            "        const page=sheet('','Table of "
                                                            "contents');\n"
                                                            "        const list=node('ol','','toc');\n"
                                                            '        '
                                                            "page.firstElementChild.append(node('h2','Contents'),list);\n"
                                                            '        for (const entry of '
                                                            'entries.slice(start,start+tocSize)) {\n'
                                                            "            const button=node('button');\n"
                                                            "            button.type='button';\n"
                                                            '            button.title=entry.label;\n'
                                                            '            '
                                                            'button.dataset.printPage=String(entry.target);\n'
                                                            '            '
                                                            "button.append(node('span',entry.label),node('span',entry.number));\n"
                                                            '            '
                                                            "button.addEventListener('click',()=>show(entry.target,true));\n"
                                                            "            const item=node('li');\n"
                                                            '            item.append(button);\n'
                                                            '            list.append(item);\n'
                                                            '        }\n'
                                                            '        pages.push(page);\n'
                                                            '    }\n'
                                                            '    while (pages.length<bodyStart) '
                                                            "pages.push(sheet('','Blank page'));\n"
                                                            '    pages.push(...body);\n'
                                                            '    if (pages.length%2===0) '
                                                            "pages.push(sheet('','Blank page'));\n"
                                                            '    pages.push(back);\n'
                                                            '    for (let index=1; index<bodyStart; index++) '
                                                            '{\n'
                                                            '        const page=pages[index];\n'
                                                            '        page.dataset.sheetSide=index%2===0 ? '
                                                            "'right' : 'left';\n"
                                                            '        if (index>2 && '
                                                            "design.frontNumbers==='roman' && "
                                                            "page.getAttribute('aria-label')!=='Blank page') "
                                                            '{\n'
                                                            '            '
                                                            "page.append(node('footer',romanPage(index-1),'folio "
                                                            "rr-front-folio'));\n"
                                                            '        }\n'
                                                            '    }\n'
                                                            '    last=pages.length-1;\n'
                                                            '}\n'
                                                            '\n'),
                                                           ("        if (key === 'contents') active = start < "
                                                            'afterContents && end >= tocStart;',
                                                            "        if (key === 'contents') active = start < "
                                                            'afterContents && end >= tocStart;\n'
                                                            "        if (key.startsWith('extra-')) {\n"
                                                            '            const section=key.slice(6);\n'
                                                            '            const '
                                                            'first=matterStarts.get(section);\n'
                                                            '            '
                                                            "button.closest('li').hidden=first===undefined;\n"
                                                            '            active=first!==undefined && '
                                                            'pages.slice(start,end+1).some(page=>page.dataset.extraSection===section);\n'
                                                            '        }'),
                                                           ('    const folios = visible.map(page => '
                                                            "page.querySelector('.folio')?.textContent).filter(Boolean);",
                                                            '    const folios = visible.map(page => '
                                                            'page.dataset.numberedPage).filter(Boolean);'),
                                                           ("    else if (key === 'contents') show(tocStart, "
                                                            'true);',
                                                            "    else if (key === 'contents') show(tocStart, "
                                                            'true);\n'
                                                            "    else if (key.startsWith('extra-')) {\n"
                                                            '        const '
                                                            'destination=matterStarts.get(key.slice(6));\n'
                                                            '        if (destination!==undefined) '
                                                            'show(destination,true);\n'
                                                            '    }'),
                                                           ('    '
                                                            'document.documentElement.dataset.editionFinish = '
                                                            'design.finish;',
                                                            '    '
                                                            'document.documentElement.dataset.editionFinish = '
                                                            'design.finish;\n'
                                                            '    document.documentElement.dataset.dropCaps = '
                                                            'design.dropCaps;\n'
                                                            '    '
                                                            'document.documentElement.dataset.sceneSeparator = '
                                                            'design.sceneSeparator;\n'
                                                            '    document.documentElement.dataset.folioStyle = '
                                                            'design.folioStyle;'),
                                                           ('    syncArt(panel);\n    const statuses = {',
                                                            '    syncArt(panel);\n'
                                                            '    syncMatter(panel);\n'
                                                            '    const statuses = {'),
                                                           ('        pages: String(body.length),',
                                                            '        pages: String(storyPageCount),\n'
                                                            '        extra: '
                                                            'String(pages.filter(page=>page.dataset.extraSection).length),'),
                                                           ('        const onBackCover = current === last;\n'
                                                            '        const chapterOpener',
                                                            '        const onBackCover = current === last;\n'
                                                            '        const section = '
                                                            'pages[current]?.dataset.extraSection;\n'
                                                            '        const contentsIndex = current>=tocStart '
                                                            '&& current<afterContents ? current-tocStart : '
                                                            '-1;\n'
                                                            '        const chapterOpener'),
                                                           ('        if (onBackCover) destination = last;\n'
                                                            '        else if (chapterOpener',
                                                            '        if (onBackCover) destination = last;\n'
                                                            '        else if (section && '
                                                            'matterStarts.has(section)) '
                                                            'destination=matterStarts.get(section);\n'
                                                            '        else if (contentsIndex>=0) '
                                                            'destination=Math.min(afterContents-1,tocStart+contentsIndex);\n'
                                                            '        else if (chapterOpener'),
                                                           ('    '
                                                            "titlePage.firstElementChild.replaceChildren(node('h1',title),node('div',author,'byline'));",
                                                            '    '
                                                            "titlePage.firstElementChild.replaceChildren(node('h1',title),node('div',author,'byline'));\n"
                                                            '    syncRunningTitles();'),
                                                           ('#book-print { display: none; }',
                                                            '.rr-chapter-ornament, .rr-scene-ornament {\n'
                                                            '    color: var(--paper-accent, #654b33);\n'
                                                            '    text-align: center;\n'
                                                            '    font: 16px/1.1 Georgia, serif;\n'
                                                            '    letter-spacing: .24em;\n'
                                                            '    margin: 0 0 8px;\n'
                                                            '}\n'
                                                            ':is(.rr-chapter-ornament,.rr-scene-ornament)[data-ornament="rule"] '
                                                            '{\n'
                                                            '    width: 28%; margin: 0 auto 10px; border-top: '
                                                            '1px solid currentColor;\n'
                                                            '}\n'
                                                            '.scene-opening:not(.follows-scene) > '
                                                            '.rr-scene-ornament { display: none; }\n'
                                                            ':root[data-scene-separator]:not([data-scene-separator="auto"]) '
                                                            '.scene-opening.follows-scene {\n'
                                                            '    border-top: 0;\n'
                                                            '}\n'
                                                            ':root[data-drop-caps="off"] '
                                                            '.initial::first-letter {\n'
                                                            '    font-size: inherit; line-height: inherit; '
                                                            'color: inherit;\n'
                                                            '}\n'
                                                            ':root[data-drop-caps="on"] .initial::first-letter '
                                                            '{\n'
                                                            '    font-size: 1.65em; color: var(--paper-accent, '
                                                            '#785638); line-height: .8;\n'
                                                            '}\n'
                                                            '.rr-matter-page .rr-matter-paragraph {\n'
                                                            '    font-family: var(--type-body-family);\n'
                                                            '    font-size: var(--type-body-size); '
                                                            'line-height: var(--type-body-leading);\n'
                                                            '    font-weight: var(--type-body-weight); '
                                                            'font-style: var(--type-body-style);\n'
                                                            '}\n'
                                                            '.rr-dedication-centered .page-content {\n'
                                                            '    display: flex; flex-direction: column; '
                                                            'justify-content: center; text-align: center;\n'
                                                            '}\n'
                                                            '.rr-running-head {\n'
                                                            '    position: absolute; top: max(0px, '
                                                            'calc((var(--margin-top) - 13px) / 2));\n'
                                                            '    inset-inline: var(--pad-left) '
                                                            'var(--pad-right);\n'
                                                            '    overflow: hidden; white-space: nowrap; '
                                                            'text-overflow: ellipsis;\n'
                                                            '    color: var(--paper-accent, #654b33); font: '
                                                            '600 10px/13px var(--book-typeface);\n'
                                                            '    text-align: center;\n'
                                                            '}\n'
                                                            '.folio { bottom: min(16px, max(0px, '
                                                            'calc(var(--margin-bottom) - 15px))); line-height: '
                                                            '1.15; }\n'
                                                            ':root[data-folio-style="center"] .page .folio {\n'
                                                            '    inset-inline: 0; text-align: center;\n'
                                                            '}\n'
                                                            ':root[data-folio-style="outside"] .page .folio {\n'
                                                            '    inset-inline: var(--pad-left) '
                                                            'var(--pad-right); text-align: left;\n'
                                                            '}\n'
                                                            ':root[data-folio-style="outside"] '
                                                            '.page[data-sheet-side="right"] .folio { '
                                                            'text-align: right; }\n'
                                                            ':root[data-folio-style="none"] '
                                                            '.folio:not(.rr-front-folio) { display: none; }\n'
                                                            '#book-print { display: none; }'),
                                                           ('drawCovers();\n'
                                                            'applyDesign();\n'
                                                            'compose();\n'
                                                            'show(0);',
                                                            'function matterSection(key) {\n'
                                                            '    return '
                                                            'matterSections.find(section=>section.key===key);\n'
                                                            '}\n'
                                                            '\n'
                                                            'function persistMatter() {\n'
                                                            '    if (!matterDirty || !matterStorageKey) '
                                                            'return;\n'
                                                            '    try {\n'
                                                            '        '
                                                            'localStorage.setItem(matterStorageKey,JSON.stringify(matter));\n'
                                                            '        matterDirty=false;\n'
                                                            '    } catch (_) { /* The editor remains usable '
                                                            'during this visit. */ }\n'
                                                            '}\n'
                                                            '\n'
                                                            'function ornament(kind,className) {\n'
                                                            '    const '
                                                            "decoration=node('div',ornaments[kind],className);\n"
                                                            '    decoration.dataset.ornament=kind;\n'
                                                            '    '
                                                            "decoration.setAttribute('aria-hidden','true');\n"
                                                            '    return decoration;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function romanPage(value) {\n'
                                                            '    const '
                                                            "symbols=[[1000,'M'],[900,'CM'],[500,'D'],[400,'CD'],[100,'C'],[90,'XC'],\n"
                                                            '        '
                                                            "[50,'L'],[40,'XL'],[10,'X'],[9,'IX'],[5,'V'],[4,'IV'],[1,'I']];\n"
                                                            "    let result='';\n"
                                                            '    for (const [amount,mark] of symbols) {\n'
                                                            '        while (value>=amount) {\n'
                                                            '            result+=mark;\n'
                                                            '            value-=amount;\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '    return result.toLowerCase();\n'
                                                            '}\n'
                                                            '\n'
                                                            'function makeMatterPages(section) {\n'
                                                            '    const text=(matter[section.key] || '
                                                            "'').trim();\n"
                                                            '    if (!text) return [];\n'
                                                            '    const result=[];\n'
                                                            '    let pageContent;\n'
                                                            '    function addPage() {\n'
                                                            '        const first=result.length===0;\n'
                                                            '        const '
                                                            "page=sheet('rr-matter-page',section.title+(first "
                                                            "? '' : ' · '+(result.length+1)));\n"
                                                            '        page.dataset.extraSection=section.key;\n'
                                                            '        pageContent=page.firstElementChild;\n'
                                                            "        if (first && section.key!=='dedication') "
                                                            "pageContent.append(node('h2',section.title));\n"
                                                            '        result.push(page);\n'
                                                            '        measure.replaceChildren(page);\n'
                                                            '    }\n'
                                                            '    addPage();\n'
                                                            '    for (const block of '
                                                            'text.split(/\\r?\\n\\s*\\r?\\n/)) {\n'
                                                            '        let rest=block.trim();\n'
                                                            '        while (rest) {\n'
                                                            '            const '
                                                            "paragraph=node('p',rest,'rr-matter-paragraph');\n"
                                                            '            const '
                                                            'hasContent=Boolean(pageContent.firstElementChild);\n'
                                                            '            pageContent.append(paragraph);\n'
                                                            '            if '
                                                            '(pageContent.scrollHeight<=pageContent.clientHeight) '
                                                            'break;\n'
                                                            '            const cut=largestCut(rest,part=>{\n'
                                                            '                paragraph.textContent=part;\n'
                                                            '                return '
                                                            'pageContent.scrollHeight<=pageContent.clientHeight;\n'
                                                            '            });\n'
                                                            '            if (cut===0 && hasContent) {\n'
                                                            '                paragraph.remove();\n'
                                                            '                addPage();\n'
                                                            '                continue;\n'
                                                            '            }\n'
                                                            '            // Keep progressing even if extreme '
                                                            'typography leaves no room for one full word.\n'
                                                            '            const end=cut || '
                                                            'Array.from(rest)[0].length;\n'
                                                            '            '
                                                            'paragraph.textContent=rest.slice(0,end).trimEnd();\n'
                                                            '            rest=rest.slice(end).trimStart();\n'
                                                            '            if (rest) addPage();\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            "    if (section.key==='dedication' && "
                                                            'result.length===1) '
                                                            "result[0].classList.add('rr-dedication-centered');\n"
                                                            '    measure.replaceChildren();\n'
                                                            '    return result;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function appendRunningHeads() {\n'
                                                            "    if (design.runningHeads==='none' || "
                                                            "effectiveMargin(design,'Top')<8) return;\n"
                                                            '    const opening=new '
                                                            'Map(chapterStarts.map((start,index)=>[start,book.chapters[index].title]));\n'
                                                            "    let chapter='';\n"
                                                            '    for (const [index,page] of body.entries()) {\n'
                                                            '        if (opening.has(index)) {\n'
                                                            '            chapter=opening.get(index);\n'
                                                            '            continue;\n'
                                                            '        }\n'
                                                            '        if (!chapter || '
                                                            '!page.dataset.numberedPage || '
                                                            'page.dataset.extraSection ||\n'
                                                            "            page.querySelector('.plate, "
                                                            ".panorama')) continue;\n"
                                                            '        const '
                                                            "bookTitle=design.runningHeads==='book' ||\n"
                                                            "            (design.runningHeads==='alternating' "
                                                            "&& page.dataset.sheetSide==='left');\n"
                                                            '        const text=bookTitle ? '
                                                            "displayCoverText('title') : chapter;\n"
                                                            '        const '
                                                            "head=node('header',text,'rr-running-head');\n"
                                                            '        if (bookTitle) '
                                                            "head.dataset.runningBook='';\n"
                                                            '        page.append(head);\n'
                                                            '    }\n'
                                                            '}\n'
                                                            '\n'
                                                            'function syncRunningTitles() {\n'
                                                            '    for (const page of body) {\n'
                                                            '        const '
                                                            "head=page.querySelector('[data-running-book]');\n"
                                                            '        if (head) '
                                                            "head.textContent=displayCoverText('title');\n"
                                                            '    }\n'
                                                            '}\n'
                                                            '\n'
                                                            'function syncMatter(panel) {\n'
                                                            '    const '
                                                            "picker=panel.querySelector('[data-matter-picker]');\n"
                                                            '    if (!picker) return;\n'
                                                            '    picker.value=selectedMatter;\n'
                                                            '    for (const button of '
                                                            "panel.querySelectorAll('[data-edition-tool]')) {\n"
                                                            '        '
                                                            "button.setAttribute('aria-pressed',String(button.dataset.editionTool===editionTool));\n"
                                                            '    }\n'
                                                            '    for (const section of '
                                                            "panel.querySelectorAll('[data-edition-section]')) "
                                                            '{\n'
                                                            '        '
                                                            'section.hidden=section.dataset.editionSection!==editionTool;\n'
                                                            '    }\n'
                                                            '    const '
                                                            "input=panel.querySelector('[data-matter-text]');\n"
                                                            "    const value=matter[selectedMatter] || '';\n"
                                                            '    if (input.value!==value) input.value=value;\n'
                                                            '    '
                                                            'input.placeholder=matterSection(selectedMatter).hint;\n'
                                                            '    '
                                                            "panel.querySelector('[data-matter-label]').textContent=matterSection(selectedMatter).title;\n"
                                                            '    '
                                                            "panel.querySelector('[data-matter-show]').disabled=!value.trim();\n"
                                                            '    const '
                                                            "status=panel.querySelector('[data-matter-status]');\n"
                                                            "    status.textContent=value.trim() ? 'Included "
                                                            "in book and PDF.' : 'Leave blank to omit this "
                                                            "page.';\n"
                                                            '}\n'
                                                            '\n'
                                                            'function refreshMatter(previewKey) {\n'
                                                            '    clearTimeout(matterTimer);\n'
                                                            '    matterTimer=0;\n'
                                                            '    persistMatter();\n'
                                                            '    const oldPage=pages[current];\n'
                                                            '    const '
                                                            'currentSection=oldPage?.dataset.extraSection;\n'
                                                            '    const '
                                                            'oldSectionStart=matterStarts.get(currentSection);\n'
                                                            '    const '
                                                            'sectionOffset=oldSectionStart===undefined ? 0 : '
                                                            'current-oldSectionStart;\n'
                                                            '    const oldLast=last;\n'
                                                            '    const oldBodyStart=bodyStart;\n'
                                                            '    const oldTocStart=tocStart;\n'
                                                            '    const wasContents=current>=tocStart && '
                                                            'current<afterContents;\n'
                                                            '    stopTurn();\n'
                                                            '    compose();\n'
                                                            '    let destination=current;\n'
                                                            '    if (current===oldLast) destination=last;\n'
                                                            '    else if (currentSection && '
                                                            'matterStarts.has(currentSection)) {\n'
                                                            '        '
                                                            'destination=matterStarts.get(currentSection);\n'
                                                            '        if '
                                                            '(pages[destination+sectionOffset]?.dataset.extraSection===currentSection) '
                                                            'destination+=sectionOffset;\n'
                                                            '    } else if (currentSection) destination=2;\n'
                                                            '    else if (wasContents) '
                                                            'destination=Math.min(afterContents-1,tocStart+(current-oldTocStart));\n'
                                                            '    else if (current>=oldBodyStart) '
                                                            'destination=bodyStart+current-oldBodyStart;\n'
                                                            '    if (matterStarts.has(previewKey)) '
                                                            'destination=matterStarts.get(previewKey);\n'
                                                            '    show(destination);\n'
                                                            '}\n'
                                                            '\n'
                                                            'function matterInput(event) {\n'
                                                            '    const '
                                                            "input=event.target.closest('.rr-book-design "
                                                            "[data-matter-text]');\n"
                                                            '    if (!input || !bookHost?.isConnected) '
                                                            'return;\n'
                                                            '    const value=input.value.slice(0,4000);\n'
                                                            '    if (matter[selectedMatter]!==value) {\n'
                                                            '        matter[selectedMatter]=value;\n'
                                                            '        matterDirty=true;\n'
                                                            '    }\n'
                                                            '    const key=selectedMatter;\n'
                                                            '    clearTimeout(matterTimer);\n'
                                                            "    if (event.type==='change') "
                                                            'refreshMatter(key);\n'
                                                            '    else '
                                                            'matterTimer=setTimeout(()=>refreshMatter(key),220);\n'
                                                            '}\n'
                                                            '\n'
                                                            "shell?.addEventListener('input',matterInput,listenerOptions);\n"
                                                            "shell?.addEventListener('change',matterInput,listenerOptions);\n"
                                                            "shell?.addEventListener('change',event=>{\n"
                                                            '    const '
                                                            "picker=event.target.closest('.rr-book-design "
                                                            "[data-matter-picker]');\n"
                                                            '    if (!picker || !bookHost?.isConnected || '
                                                            '!matterSection(picker.value)) return;\n'
                                                            '    if (matterTimer) '
                                                            'refreshMatter(selectedMatter);\n'
                                                            '    selectedMatter=picker.value;\n'
                                                            '    '
                                                            "syncMatter(picker.closest('.rr-book-structure'));\n"
                                                            '    if (matterStarts.has(selectedMatter)) '
                                                            'show(matterStarts.get(selectedMatter));\n'
                                                            '},listenerOptions);\n'
                                                            "shell?.addEventListener('click',event=>{\n"
                                                            '    if (!bookHost?.isConnected) return;\n'
                                                            '    const '
                                                            "tool=event.target.closest('.rr-book-design "
                                                            "[data-edition-tool]');\n"
                                                            '    if (tool) {\n'
                                                            '        editionTool=tool.dataset.editionTool;\n'
                                                            '        '
                                                            "syncMatter(tool.closest('.rr-book-structure'));\n"
                                                            '    }\n'
                                                            "    if (event.target.closest('.rr-book-design "
                                                            "[data-matter-show]')) "
                                                            'refreshMatter(selectedMatter);\n'
                                                            '},listenerOptions);\n'
                                                            "window.addEventListener('pagehide',()=>{\n"
                                                            '    clearTimeout(matterTimer);\n'
                                                            '    persistMatter();\n'
                                                            '},{once:true});\n'
                                                            '\n'
                                                            'drawCovers();\n'
                                                            'applyDesign();\n'
                                                            'compose();\n'
                                                            'show(0);'),
                                                           ('        for (const item of '
                                                            "clone.querySelectorAll('button[data-print-chapter]')) "
                                                            '{\n'
                                                            "            const link = node('a');\n"
                                                            "            link.href = '#print-sheet-' + "
                                                            '(bodyStart + '
                                                            'chapterStarts[Number(item.dataset.printChapter)]);',
                                                            '        for (const item of '
                                                            "clone.querySelectorAll('button[data-print-page]')) "
                                                            '{\n'
                                                            "            const link = node('a');\n"
                                                            "            link.href = '#print-sheet-' + "
                                                            'item.dataset.printPage;'),
                                                           ('        if (designFrame) await new '
                                                            'Promise(resolve => '
                                                            'requestAnimationFrame(resolve));',
                                                            '        if (designFrame) await new '
                                                            'Promise(resolve => '
                                                            'requestAnimationFrame(resolve));\n'
                                                            '        if (matterTimer) refreshMatter();')],
 'src/fable_realm/ui/assets/interface/book_preview_layout.html': [('</style>',
                                                                   '.rr-book-design .rr-edition-details { '
                                                                   'display: grid; grid-template-columns: '
                                                                   'minmax(0, 1fr); gap: 8px; }\n'
                                                                   '.rr-edition-switch { display: flex; gap: '
                                                                   '5px; flex-wrap: wrap; }\n'
                                                                   '.rr-edition-switch button, '
                                                                   '.rr-edition-fields button {\n'
                                                                   '    border-color: #575c68; padding: 4px '
                                                                   '8px;\n'
                                                                   '}\n'
                                                                   '.rr-edition-switch '
                                                                   'button[aria-pressed="true"] { color: '
                                                                   '#e4e9ff; background: #292f79; '
                                                                   'border-color: #424a98; }\n'
                                                                   '.rr-edition-fields button { justify-self: '
                                                                   'start; align-self: end; }\n'
                                                                   '.rr-edition-fields button:disabled { '
                                                                   'opacity: .48; cursor: default; }\n'
                                                                   '.rr-edition-fields {\n'
                                                                   '    display: grid; grid-template-columns: '
                                                                   'repeat(auto-fit,minmax(min(150px,100%),1fr));\n'
                                                                   '    align-items: end; gap: 7px 10px;\n'
                                                                   '}\n'
                                                                   '.rr-matter-text, .rr-matter-note { '
                                                                   'grid-column: 1 / -1; }\n'
                                                                   '.rr-matter-text textarea {\n'
                                                                   '    min-width: 0; padding: 5px 7px; color: '
                                                                   '#d3dae2; background: #171d29;\n'
                                                                   '    border: 1px solid #575c68; '
                                                                   'border-radius: 3px; font: inherit; resize: '
                                                                   'vertical;\n'
                                                                   '}\n'
                                                                   '.rr-matter-note { color: #a4dfa9; '
                                                                   'font-size: 11px; }\n'
                                                                   '</style>')],
 'src/fable_realm/ui/book_preview.py': [('    for key, label in (("front", "Front cover"), ("title", "Title '
                                         'page"), ("contents", "Contents")):\n'
                                         '        markup.append(f\'<li><button type="button" '
                                         'data-book-target="{key}">{label}</button></li>\')',
                                         '    for key, label in (("front", "Front cover"), ("title", "Title '
                                         'page")):\n'
                                         '        markup.append(f\'<li><button type="button" '
                                         'data-book-target="{key}">{label}</button></li>\')\n'
                                         '    for key, label in (("credits", "Copyright & credits"), '
                                         '("dedication", "Dedication"),\n'
                                         '                       ("foreword", "Foreword")):\n'
                                         '        markup.append(f\'<li hidden><button type="button" '
                                         'data-book-target="extra-{key}">{escape(label)}</button></li>\')\n'
                                         '    markup.append(\'<li><button type="button" '
                                         'data-book-target="contents">Contents</button></li>\')'),
                                        ('    markup.append(\'<li><button type="button" '
                                         'data-book-target="back">Back cover</button></li>\')',
                                         '    for key, label in (("thanks", "Acknowledgments"), ("author", '
                                         '"About the author")):\n'
                                         '        markup.append(f\'<li hidden><button type="button" '
                                         'data-book-target="extra-{key}">{escape(label)}</button></li>\')\n'
                                         '    markup.append(\'<li><button type="button" '
                                         'data-book-target="back">Back cover</button></li>\')'),
                                        ('# Check long passages, scenes without artwork, and a narrow window.',
                                         '# Add extra pages before and after the story, and verify navigation '
                                         'and Contents links in the PDF.\n'
                                         '# Paste a long foreword, remove an extra page, and check pagination '
                                         'and numbered pages.\n'
                                         '# Check long passages, scenes without artwork, and a narrow '
                                         'window.')]}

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
    backup=root / datetime.now().strftime("reading_room_09i_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Reading Room 09I. Kopia:",backup)

if __name__=="__main__":
    main()

