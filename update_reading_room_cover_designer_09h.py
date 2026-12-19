"""Fable Realm - Cover Designer 09H.1 through 09H.3."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/assets/interface/book_preview.html': [("const templates = ['classic', 'cinematic', "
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
                                                            "'fable.book.cover.' + book.preferenceKey : '';\n"
                                                            'function normalizeCover(settings) {\n'
                                                            '    const text = (value, limit) => typeof value '
                                                            "=== 'string' ? value.slice(0, limit) : '';\n"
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
                                                            '    const author = coverDesign.author.trim() || '
                                                            'book.author;\n'
                                                            "    const image = coverDesign.art === 'none' ? '' "
                                                            ': artChoices.get(coverDesign.art) || book.cover;\n'
                                                            '    const placement = coverDesign.placement === '
                                                            "'auto' && coverDesign.template === 'cinematic'\n"
                                                            "        ? 'bottom' : coverDesign.placement;\n"
                                                            '    front.dataset.coverTemplate = '
                                                            'coverDesign.template;\n'
                                                            '    front.dataset.placement = placement;\n'
                                                            '    back.dataset.coverTemplate = '
                                                            'coverDesign.template;\n'
                                                            '    front.style.setProperty("--cover-title-size", '
                                                            'title.length > 60 ? "26px" : "34px");\n'
                                                            '    const frontContent = '
                                                            'front.firstElementChild;\n'
                                                            '    const backContent = back.firstElementChild;\n'
                                                            "    frontContent.replaceChildren(node('h1', "
                                                            "title, 'cover-heading'), node('div', author, "
                                                            "'cover-author byline'));\n"
                                                            "    backContent.replaceChildren(node('h2', title, "
                                                            "'cover-heading'), node('div', author, "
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
                                                            '        else frontContent.insertBefore(frontArt, '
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
                                                            "panel.querySelectorAll('[data-cover-field]')) {\n"
                                                            '        const key = field.dataset.coverField;\n'
                                                            '        if (field.value !== coverDesign[key]) '
                                                            'field.value = coverDesign[key];\n'
                                                            "        if (key === 'title' || key === 'author') "
                                                            "field.placeholder = key === 'title' ? book.title "
                                                            ': book.author;\n'
                                                            '    }\n'
                                                            '    for (const button of '
                                                            "panel.querySelectorAll('[data-cover-view]')) {\n"
                                                            '        const visible = button.dataset.coverView '
                                                            "=== 'front' ? current === 0 : current === last;\n"
                                                            "        button.setAttribute('aria-pressed', "
                                                            'String(visible));\n'
                                                            '    }\n'
                                                            '}\n'
                                                            '\n'
                                                            'function updateCover(changes, showBack = false, '
                                                            'reset = false) {\n'
                                                            '    coverDesign = normalizeCover(reset ? '
                                                            'coverDefaults : {...coverDesign, ...changes});\n'
                                                            '    try {\n'
                                                            '        if (coverKey) '
                                                            'localStorage.setItem(coverKey, '
                                                            'JSON.stringify(coverDesign));\n'
                                                            '    } catch (_) { /* Editing remains available. '
                                                            '*/ }\n'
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
                                                            "    if (event.target.closest('.rr-cover-reset')) "
                                                            'updateCover({}, false, true);\n'
                                                            '    const target = '
                                                            "event.target.closest('.rr-cover-designer "
                                                            "[data-cover-view]');\n"
                                                            '    if (target) show(target.dataset.coverView === '
                                                            "'back' ? last : 0);\n"
                                                            '    if '
                                                            '(event.target.closest(\'[data-rr-tab="cover"]\')) '
                                                            'show(0);\n'
                                                            '}, listenerOptions);\n',
                                                            'const artChoices = new Map();\n'
                                                            'for (const chapter of book.chapters) {\n'
                                                            '    for (const scene of chapter.scenes) {\n'
                                                            '        if (scene.image && scene.imageKey) '
                                                            'artChoices.set(scene.imageKey, scene.image);\n'
                                                            '    }\n'
                                                            '}\n'
                                                            '\n'
                                                            '// Templates share the editable elements, and '
                                                            'give each side its own composition.\n'
                                                            'const coverTemplates = {\n'
                                                            "    classic: {label:'Classic', font:'georgia', "
                                                            "front:['#18272b','#fae9c7','#bb975b'], "
                                                            "back:['#142022','#fae9c7','#bb975b'], "
                                                            'image:[50,51,80,40], title:[50,18,80,8], '
                                                            'subtitle:[50,27,78,3], author:[50,90,80,3], '
                                                            'backArt:[50,82,74,22], backOpacity:55, '
                                                            "frame:'rule'},\n"
                                                            "    cinematic: {label:'Cinematic', font:'sans', "
                                                            "front:['#121b2a','#f3f6ff','#b9d1ef'], "
                                                            "back:['#121b2a','#f3f6ff','#b9d1ef'], "
                                                            'image:[50,50,100,100], title:[50,73,84,8], '
                                                            'subtitle:[50,83,82,3], author:[50,93,82,3], '
                                                            'backArt:[50,50,100,100], backOpacity:30, '
                                                            "shade:68, frame:'plain'},\n"
                                                            "    enchanted: {label:'Enchanted', "
                                                            "font:'palatino', "
                                                            "front:['#302241','#f8eaca','#d7ad75'], "
                                                            "back:['#241a35','#f8eaca','#d7ad75'], "
                                                            'image:[50,49,78,49], title:[50,15,84,8], '
                                                            'subtitle:[50,78,80,3], author:[50,92,80,3], '
                                                            'backArt:[50,82,47,24], backOpacity:72, '
                                                            "frame:'arch'},\n"
                                                            "    storybook: {label:'Storybook', "
                                                            "font:'trebuchet', "
                                                            "front:['#f7e0b7','#4a2d24','#b96450'], "
                                                            "back:['#fff0ce','#4a2d24','#b96450'], "
                                                            'image:[50,53,82,55], title:[50,12,84,7], '
                                                            'subtitle:[50,85,80,3], author:[50,94,80,3], '
                                                            'backArt:[50,77,62,28], backOpacity:85, '
                                                            "frame:'round'},\n"
                                                            "    minimalist: {label:'Minimalist', font:'sans', "
                                                            "align:'left', "
                                                            "front:['#efede2','#242927','#777e70'], "
                                                            "back:['#e4e3d6','#242927','#777e70'], "
                                                            'image:[34,28,47,30], title:[50,63,80,8], '
                                                            'subtitle:[50,76,80,3], author:[50,92,80,3], '
                                                            'backArt:[32,83,42,19], backOpacity:60, '
                                                            "frame:'plain'},\n"
                                                            "    editorial: {label:'Editorial', font:'times', "
                                                            "align:'left', "
                                                            "front:['#e6e3db','#1e282b','#a23126'], "
                                                            "back:['#ece9e1','#1e282b','#a23126'], "
                                                            'image:[55,64,70,43], title:[50,19,78,9], '
                                                            'subtitle:[50,32,78,3], author:[50,91,78,3], '
                                                            'backArt:[62,80,55,24], backOpacity:80, '
                                                            "frame:'stripe'},\n"
                                                            "    monograph: {label:'Monograph', "
                                                            "font:'constantia', align:'left', "
                                                            "front:['#141a18','#eeeece','#acc478'], "
                                                            "back:['#1b241e','#eeeece','#acc478'], "
                                                            'image:[55,57,67,46], title:[50,14,78,8], '
                                                            'subtitle:[50,26,78,3], author:[50,91,78,3], '
                                                            'backArt:[60,79,58,27], backOpacity:72, '
                                                            "frame:'stripe'},\n"
                                                            "    noir: {label:'Noir', font:'cambria', "
                                                            "front:['#201a24','#fff5e0','#cb4d44'], "
                                                            "back:['#241e29','#fff5e0','#cb4d44'], "
                                                            'image:[50,50,100,100], title:[50,20,80,9], '
                                                            'subtitle:[50,33,78,3], author:[50,91,78,3], '
                                                            'backArt:[50,61,100,78], backOpacity:22, shade:72, '
                                                            "frame:'rule', saturation:32},\n"
                                                            "    folio: {label:'Folio', font:'sitka', "
                                                            "front:['#f3ece0','#362722','#7b3b32'], "
                                                            "back:['#f3ece0','#362722','#7b3b32'], "
                                                            'image:[50,49,65,41], title:[50,17,75,7], '
                                                            'subtitle:[50,76,74,3], author:[50,90,74,3], '
                                                            'backArt:[50,82,54,23], backOpacity:75, '
                                                            "frame:'double'}\n"
                                                            '};\n'
                                                            '\n'
                                                            "const coverTextKeys = ['title', 'subtitle', "
                                                            "'author', 'backTitle', 'blurb', 'backAuthor'];\n"
                                                            'const coverTextLimits = {title:120, subtitle:140, '
                                                            'author:80, backTitle:120, blurb:650, '
                                                            'backAuthor:80};\n'
                                                            'const coverDefaults = {version:2, '
                                                            "template:'classic', art:'auto', placement:'auto', "
                                                            'text:{}, images:{}, colors:{}, spine:{}};\n'
                                                            'const coverKey = book.preferenceKey ? '
                                                            "'fable.book.cover.' + book.preferenceKey : '';\n"
                                                            "let coverView = '';\n"
                                                            "let coverEditorTab = 'text';\n"
                                                            "let coverTextTarget = 'title';\n"
                                                            "let coverArtSide = 'front';\n"
                                                            "let coverColorSide = 'front';\n"
                                                            'let coverFrame = 0;\n'
                                                            'let coverDirty = false;\n'
                                                            '\n'
                                                            'function storedText(value, limit) {\n'
                                                            "    return typeof value === 'string' ? "
                                                            "value.slice(0, limit) : '';\n"
                                                            '}\n'
                                                            '\n'
                                                            'function cleanCoverNumber(value, min, max) {\n'
                                                            "    return typeof value === 'number' && "
                                                            'Number.isFinite(value) && value >= min && value '
                                                            '<= max;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function coverColor(value) {\n'
                                                            "    return typeof value === 'string' && "
                                                            '/^#[\\da-f]{6}$/i.test(value);\n'
                                                            '}\n'
                                                            '\n'
                                                            'function coverNumberFields(source, bounds) {\n'
                                                            '    const output = {};\n'
                                                            '    for (const [key, [min,max]] of '
                                                            'Object.entries(bounds)) {\n'
                                                            '        if '
                                                            '(cleanCoverNumber(source?.[key],min,max)) '
                                                            'output[key]=source[key];\n'
                                                            '    }\n'
                                                            '    return output;\n'
                                                            '}\n'
                                                            '\n'
                                                            'const textBounds = {x:[0,100], y:[0,100], '
                                                            'size:[50,170]};\n'
                                                            'const imageBounds = '
                                                            '{x:[0,100],y:[0,100],size:[30,160],zoom:[100,300],focusX:[0,100],focusY:[0,100],\n'
                                                            '    '
                                                            'brightness:[40,160],contrast:[50,175],saturation:[0,180],opacity:[0,100]};\n'
                                                            '\n'
                                                            'function validCoverSource(value) {\n'
                                                            '    return '
                                                            "['none','auto','first','front'].includes(value) "
                                                            '|| artChoices.has(value);\n'
                                                            '}\n'
                                                            '\n'
                                                            'function normalizeCover(settings) {\n'
                                                            '    const result = {...coverDefaults, text:{}, '
                                                            'images:{}, colors:{}, spine:{}};\n'
                                                            '    result.version = settings.version === 2 ? 2 : '
                                                            '1;\n'
                                                            '    if (Object.hasOwn(coverTemplates, '
                                                            'settings.template)) result.template = '
                                                            'settings.template;\n'
                                                            '    if (validCoverSource(settings.art)) '
                                                            'result.art = settings.art;\n'
                                                            '    if '
                                                            "(['top','middle','bottom'].includes(settings.placement)) "
                                                            'result.placement = settings.placement;\n'
                                                            '    for (const key of coverTextKeys) {\n'
                                                            '        result[key] = storedText(settings[key], '
                                                            'coverTextLimits[key]);\n'
                                                            '        const source = settings.text?.[key];\n'
                                                            '        if (!source) continue;\n'
                                                            '        const values = coverNumberFields(source, '
                                                            'textBounds);\n'
                                                            '        if '
                                                            "(['left','center','right'].includes(source.align)) "
                                                            'values.align=source.align;\n'
                                                            '        if '
                                                            '(Object.hasOwn(fontOptions,source.font)) '
                                                            'values.font=source.font;\n'
                                                            "        if (typeof source.shadow==='boolean') "
                                                            'values.shadow=source.shadow;\n'
                                                            '        if (Object.keys(values).length) '
                                                            'result.text[key]=values;\n'
                                                            '    }\n'
                                                            "    for (const side of ['front','back']) {\n"
                                                            '        const image = settings.images?.[side];\n'
                                                            '        if (image) {\n'
                                                            '            const values = '
                                                            'coverNumberFields(image,imageBounds);\n'
                                                            '            if (validCoverSource(image.source) && '
                                                            "!(side==='front' && image.source==='front')) "
                                                            'values.source=image.source;\n'
                                                            '            if '
                                                            "(['inset','full'].includes(image.frame)) "
                                                            'values.frame=image.frame;\n'
                                                            '            if '
                                                            "(['fill','fit'].includes(image.fit)) "
                                                            'values.fit=image.fit;\n'
                                                            '            if (Object.keys(values).length) '
                                                            'result.images[side]=values;\n'
                                                            '        }\n'
                                                            '        const palette = settings.colors?.[side];\n'
                                                            '        if (palette) {\n'
                                                            '            const values = '
                                                            'coverNumberFields(palette,{shade:[0,90]});\n'
                                                            '            for (const key of '
                                                            "['ground','ink','accent']) if "
                                                            '(coverColor(palette[key])) '
                                                            'values[key]=palette[key];\n'
                                                            '            if (Object.keys(values).length) '
                                                            'result.colors[side]=values;\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '    const spine = settings.spine || {};\n'
                                                            '    result.spine = '
                                                            'coverNumberFields(spine,{caliper:[.05,.5], '
                                                            'width:[.5,100]});\n'
                                                            "    if (spine.mode==='manual') "
                                                            "result.spine.mode='manual';\n"
                                                            "    for (const key of ['ground','ink']) if "
                                                            '(coverColor(spine[key])) '
                                                            'result.spine[key]=spine[key];\n'
                                                            '    '
                                                            'result.spine.title=storedText(spine.title,120);\n'
                                                            '    '
                                                            'result.spine.author=storedText(spine.author,80);\n'
                                                            '    return result;\n'
                                                            '}\n'
                                                            '\n'
                                                            'let coverDesign = normalizeCover(coverDefaults);\n'
                                                            'try {\n'
                                                            '    const savedCover = coverKey && '
                                                            'JSON.parse(localStorage.getItem(coverKey));\n'
                                                            '    if (savedCover && typeof savedCover === '
                                                            "'object') coverDesign = "
                                                            'normalizeCover(savedCover);\n'
                                                            '} catch (_) { /* Editing works in memory when '
                                                            'storage is unavailable. */ }\n'
                                                            '\n'
                                                            'function coverTemplate() { return '
                                                            'coverTemplates[coverDesign.template]; }\n'
                                                            'function backTextKey(key) { return '
                                                            "['backTitle','blurb','backAuthor'].includes(key); "
                                                            '}\n'
                                                            '\n'
                                                            'function displayCoverText(key) {\n'
                                                            "    if (key==='title' || key==='backTitle') "
                                                            'return coverDesign[key].trim() || '
                                                            'coverDesign.title.trim() || book.title;\n'
                                                            "    if (key==='author' || key==='backAuthor') "
                                                            'return coverDesign[key].trim() || '
                                                            'coverDesign.author.trim() || book.author;\n'
                                                            '    return coverDesign[key].trim();\n'
                                                            '}\n'
                                                            '\n'
                                                            'function textStyle(key) {\n'
                                                            '    const template=coverTemplate();\n'
                                                            '    const '
                                                            'backBoxes={backTitle:[50,15,80,5],blurb:[50,43,78,3.1],backAuthor:[50,92,78,2.7]};\n'
                                                            '    const box=template[key] || backBoxes[key];\n'
                                                            '    let y=box[1];\n'
                                                            "    if (key==='title' && "
                                                            "coverDesign.placement!=='auto') {\n"
                                                            '        '
                                                            'y={top:14,middle:50,bottom:78}[coverDesign.placement];\n'
                                                            '    }\n'
                                                            '    return {x:box[0], y, width:box[2], '
                                                            'relativeSize:box[3], size:100,\n'
                                                            "        font:'auto', align:'auto', "
                                                            'shadow:template.shade>=60, '
                                                            '...coverDesign.text[key]};\n'
                                                            '}\n'
                                                            '\n'
                                                            'function imageStyle(side) {\n'
                                                            '    const template=coverTemplate();\n'
                                                            "    const box=side==='front' ? template.image : "
                                                            'template.backArt;\n'
                                                            '    return '
                                                            "{x:box[0],y:box[1],width:box[2],height:box[3],frame:'auto',fit:'fill', "
                                                            'size:100,\n'
                                                            '        '
                                                            'zoom:100,focusX:50,focusY:50,brightness:100,contrast:100,saturation:template.saturation '
                                                            '?? 100,\n'
                                                            "        opacity:side==='front' ? 100 : "
                                                            "template.backOpacity,source:'auto',...coverDesign.images[side]};\n"
                                                            '}\n'
                                                            '\n'
                                                            'function paletteStyle(side) {\n'
                                                            '    const template=coverTemplate();\n'
                                                            '    const [ground,ink,accent]=template[side];\n'
                                                            '    return '
                                                            "{ground,ink,accent,shade:side==='front' ? "
                                                            'template.shade || 0 : Math.min(20,template.shade '
                                                            '|| 0),\n'
                                                            '        ...coverDesign.colors[side]};\n'
                                                            '}\n'
                                                            '\n'
                                                            'function coverImageSource(side) {\n'
                                                            '    const style=imageStyle(side);\n'
                                                            '    let source=style.source;\n'
                                                            "    if (source==='auto') source=side==='front' ? "
                                                            "coverDesign.art : 'front';\n"
                                                            "    if (source==='none') return '';\n"
                                                            "    if (source==='front') return side==='back' ? "
                                                            "coverImageSource('front') : book.cover;\n"
                                                            '    return artChoices.get(source) || book.cover;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function setCoverBox(element,x,y,width,height) {\n'
                                                            "    element.style.left=x+'%';\n"
                                                            "    element.style.top=y+'%';\n"
                                                            "    element.style.width=width+'%';\n"
                                                            '    if (height!==undefined) '
                                                            "element.style.height=height+'%';\n"
                                                            '}\n'
                                                            '\n'
                                                            'function drawCoverSide(page,side) {\n'
                                                            '    const template=coverTemplate();\n'
                                                            '    const palette=paletteStyle(side);\n'
                                                            "    page.dataset.coverVersion='2';\n"
                                                            '    '
                                                            'page.dataset.coverTemplate=coverDesign.template;\n'
                                                            '    page.dataset.coverFrame=template.frame;\n'
                                                            "    page.removeAttribute('data-placement');\n"
                                                            '    const content=page.firstElementChild;\n'
                                                            '    '
                                                            "page.style.setProperty('--cover-ground',palette.ground);\n"
                                                            '    '
                                                            "page.style.setProperty('--cover-ink',palette.ink);\n"
                                                            '    '
                                                            "page.style.setProperty('--cover-border',palette.accent);\n"
                                                            '    content.replaceChildren();\n'
                                                            '    const source=coverImageSource(side);\n'
                                                            '    if (source) {\n'
                                                            '        const style=imageStyle(side);\n'
                                                            '        const '
                                                            "frame=node('div','','rr-cover-artwork');\n"
                                                            "        const full=style.frame==='full' || "
                                                            "(style.frame==='auto' && style.width===100 && "
                                                            'style.height===100);\n'
                                                            "        const width=style.frame==='inset' ? "
                                                            'Math.min(style.width,82) : style.width;\n'
                                                            "        const height=style.frame==='inset' ? "
                                                            'Math.min(style.height,62) : style.height;\n'
                                                            '        if (full) '
                                                            'setCoverBox(frame,50,50,100,100);\n'
                                                            '        else '
                                                            'setCoverBox(frame,style.x,style.y,width*style.size/100,height*style.size/100);\n'
                                                            '        frame.dataset.full=String(full);\n'
                                                            "        const image=artwork(source,'','');\n"
                                                            "        image.style.objectFit=style.fit==='fit' ? "
                                                            "'contain' : 'cover';\n"
                                                            '        '
                                                            "image.style.objectPosition=style.focusX+'% "
                                                            "'+style.focusY+'%';\n"
                                                            '        '
                                                            'image.style.transformOrigin=image.style.objectPosition;\n'
                                                            '        '
                                                            "image.style.transform='scale('+style.zoom/100+')';\n"
                                                            '        '
                                                            "image.style.filter='brightness('+style.brightness+'%) "
                                                            "contrast('+style.contrast+'%) "
                                                            "saturate('+style.saturation+'%)';\n"
                                                            '        frame.style.opacity=style.opacity/100;\n'
                                                            '        '
                                                            "frame.style.setProperty('--cover-shade',palette.shade/100);\n"
                                                            '        frame.append(image);\n'
                                                            '        content.append(frame);\n'
                                                            '    }\n'
                                                            "    const elements=side==='front' ? "
                                                            "['title','subtitle','author'] : "
                                                            "['backTitle','blurb','backAuthor'];\n"
                                                            '    const format=bookFormat(design);\n'
                                                            '    for (const key of elements) {\n'
                                                            '        const text=displayCoverText(key);\n'
                                                            '        if (!text) continue;\n'
                                                            '        const style=textStyle(key);\n'
                                                            '        const '
                                                            "element=node('div',text,'rr-cover-text-layer');\n"
                                                            '        element.dataset.coverElement=key;\n'
                                                            "        if (key==='title' || key==='backTitle') "
                                                            "element.setAttribute('role','heading');\n"
                                                            '        '
                                                            'setCoverBox(element,style.x,style.y,style.width);\n'
                                                            '        '
                                                            "element.style.fontFamily=fontOptions[style.font==='auto' "
                                                            '? template.font : style.font][1];\n'
                                                            '        const adapt=text.length>90 && '
                                                            "key!=='blurb' ? .74 : 1;\n"
                                                            '        '
                                                            "element.style.fontSize=Math.min(format.width,format.height)*style.relativeSize*style.size*adapt/10000+'px';\n"
                                                            '        '
                                                            "element.style.textAlign=style.align==='auto' ? "
                                                            "template.align || 'center' : style.align;\n"
                                                            '        if (style.shadow) '
                                                            "element.dataset.shadow='';\n"
                                                            '        content.append(element);\n'
                                                            '    }\n'
                                                            '}\n'
                                                            '\n'
                                                            'function spineSettings() {\n'
                                                            "    const palette=paletteStyle('front');\n"
                                                            '    return '
                                                            "{mode:'auto',caliper:.1,width:12,ground:palette.ground,ink:palette.ink,\n"
                                                            '        ...coverDesign.spine};\n'
                                                            '}\n'
                                                            '\n'
                                                            'function spineWidthMm() {\n'
                                                            '    const spine=spineSettings();\n'
                                                            "    if (spine.mode==='manual') return "
                                                            'spine.width;\n'
                                                            '    return '
                                                            'Math.max(.5,Math.ceil(Math.max(0,pages.length-2)/2)*spine.caliper);\n'
                                                            '}\n'
                                                            '\n'
                                                            'function renderSpine() {\n'
                                                            '    const format=bookFormat(design);\n'
                                                            '    const settings=spineSettings();\n'
                                                            '    const '
                                                            'width=spineWidthMm()*format.width/format.paperWidth;\n'
                                                            '    const '
                                                            "spine=node('section','','rr-cover-spine');\n"
                                                            "    spine.setAttribute('aria-label','Spine');\n"
                                                            "    spine.style.width=width+'px';\n"
                                                            '    spine.style.background=settings.ground;\n'
                                                            '    spine.style.color=settings.ink;\n'
                                                            '    '
                                                            'spine.style.fontFamily=fontOptions[coverTemplate().font][1];\n'
                                                            '    '
                                                            "spine.style.fontSize=Math.min(width*.57,format.height*.038)+'px';\n"
                                                            '    const title=settings.title.trim() || '
                                                            "displayCoverText('title');\n"
                                                            '    const author=settings.author.trim() || '
                                                            "displayCoverText('author');\n"
                                                            '    '
                                                            "spine.append(node('b',title,'rr-spine-title'),node('span',author,'rr-spine-author'));\n"
                                                            '    return spine;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function drawLegacyCovers() {\n'
                                                            '    const title = coverDesign.title.trim() || '
                                                            'book.title;\n'
                                                            '    const author = coverDesign.author.trim() || '
                                                            'book.author;\n'
                                                            "    const image = coverDesign.art === 'none' ? '' "
                                                            ': artChoices.get(coverDesign.art) || book.cover;\n'
                                                            '    const placement = coverDesign.placement === '
                                                            "'auto' && coverDesign.template === 'cinematic'\n"
                                                            "        ? 'bottom' : coverDesign.placement;\n"
                                                            '    front.dataset.coverTemplate = '
                                                            'coverDesign.template;\n'
                                                            '    front.dataset.placement = placement;\n'
                                                            '    back.dataset.coverTemplate = '
                                                            'coverDesign.template;\n'
                                                            '    front.style.setProperty("--cover-title-size", '
                                                            'title.length > 60 ? "26px" : "34px");\n'
                                                            '    const frontContent = '
                                                            'front.firstElementChild;\n'
                                                            '    const backContent = back.firstElementChild;\n'
                                                            "    frontContent.replaceChildren(node('h1', "
                                                            "title, 'cover-heading'), node('div', author, "
                                                            "'cover-author byline'));\n"
                                                            "    backContent.replaceChildren(node('h2', title, "
                                                            "'cover-heading'), node('div', author, "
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
                                                            '        else frontContent.insertBefore(frontArt, '
                                                            'frontContent.lastElementChild);\n'
                                                            '        backContent.prepend(artwork(image, '
                                                            "'cover-art', ''));\n"
                                                            '    }\n'
                                                            '}\n'
                                                            '\n'
                                                            'function drawCovers() {\n'
                                                            "    const title = displayCoverText('title');\n"
                                                            "    const author = displayCoverText('author');\n"
                                                            '    if (coverDesign.version===1) '
                                                            'drawLegacyCovers();\n'
                                                            '    else {\n'
                                                            "        drawCoverSide(front,'front');\n"
                                                            "        drawCoverSide(back,'back');\n"
                                                            '    }\n'
                                                            '    '
                                                            "titlePage.firstElementChild.replaceChildren(node('h1',title),node('div',author,'byline'));\n"
                                                            '}\n'
                                                            '\n'
                                                            'function setCoverControl(field,value) {\n'
                                                            "    if (field.type==='checkbox') "
                                                            'field.checked=Boolean(value);\n'
                                                            '    else if (field.value!==String(value)) '
                                                            'field.value=value;\n'
                                                            '    const '
                                                            "output=field.parentElement.querySelector('output');\n"
                                                            '    if (output && '
                                                            "output.textContent!==Math.round(value)+'%') "
                                                            "output.textContent=Math.round(value)+'%';\n"
                                                            '}\n'
                                                            '\n'
                                                            'function syncCoverTemplates(panel) {\n'
                                                            '    const '
                                                            "gallery=panel.querySelector('[data-cover-templates]');\n"
                                                            '    if (!gallery.children.length) {\n'
                                                            '        const doc=gallery.ownerDocument;\n'
                                                            '        for (const [key,template] of '
                                                            'Object.entries(coverTemplates)) {\n'
                                                            '            const '
                                                            "button=doc.createElement('button');\n"
                                                            "            button.type='button';\n"
                                                            '            '
                                                            'button.dataset.coverTemplateChoice=key;\n'
                                                            '            const '
                                                            "sample=doc.createElement('span');\n"
                                                            '            '
                                                            "sample.className='rr-cover-miniature';\n"
                                                            '            '
                                                            "sample.setAttribute('aria-hidden','true');\n"
                                                            '            '
                                                            'sample.style.background=template.front[0];\n'
                                                            '            '
                                                            'sample.style.color=template.front[1];\n'
                                                            '            '
                                                            'sample.style.borderColor=template.front[2];\n'
                                                            '            if (book.cover) {\n'
                                                            '                const '
                                                            "image=doc.createElement('img');\n"
                                                            '                image.src=book.cover;\n'
                                                            "                image.alt='';\n"
                                                            '                '
                                                            'setCoverBox(image,...template.image);\n'
                                                            '                if (template.shade) '
                                                            "image.style.filter='brightness(.62)';\n"
                                                            '                sample.append(image);\n'
                                                            '            }\n'
                                                            '            const '
                                                            "miniTitle=doc.createElement('span');\n"
                                                            "            miniTitle.textContent='Aa';\n"
                                                            '            '
                                                            'miniTitle.style.fontFamily=fontOptions[template.font][1];\n'
                                                            '            '
                                                            'setCoverBox(miniTitle,...template.title.slice(0,3));\n'
                                                            '            sample.append(miniTitle);\n'
                                                            '            const '
                                                            "label=doc.createElement('span');\n"
                                                            '            label.textContent=template.label;\n'
                                                            '            button.append(sample,label);\n'
                                                            '            gallery.append(button);\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '    for (const button of gallery.children) {\n'
                                                            '        '
                                                            "button.setAttribute('aria-pressed',String(button.dataset.coverTemplateChoice===coverDesign.template));\n"
                                                            '    }\n'
                                                            '}\n'
                                                            '\n'
                                                            'function syncCoverPanel() {\n'
                                                            '    const '
                                                            "panel=shell?.querySelector('.rr-cover-designer');\n"
                                                            '    if (!panel) return;\n'
                                                            '    syncCoverTemplates(panel);\n'
                                                            '    for (const button of '
                                                            "panel.querySelectorAll('[data-cover-tab]')) {\n"
                                                            '        '
                                                            "button.setAttribute('aria-pressed',String(button.dataset.coverTab===coverEditorTab));\n"
                                                            '    }\n'
                                                            '    for (const section of '
                                                            "panel.querySelectorAll('[data-cover-panel]')) {\n"
                                                            '        '
                                                            'section.hidden=section.dataset.coverPanel!==coverEditorTab;\n'
                                                            '    }\n'
                                                            '    '
                                                            "panel.querySelector('[data-cover-text-target]').value=coverTextTarget;\n"
                                                            '    const '
                                                            'fontPicker=panel.querySelector(\'[data-cover-text="font"]\');\n'
                                                            '    if (!fontPicker.options.length) {\n'
                                                            '        for (const [value,[label,family]] of '
                                                            "[['auto',['Template "
                                                            "default','inherit']],...Object.entries(fontOptions)]) "
                                                            '{\n'
                                                            '            const '
                                                            "option=fontPicker.ownerDocument.createElement('option');\n"
                                                            '            option.value=value;\n'
                                                            '            option.textContent=label;\n'
                                                            '            option.style.fontFamily=family;\n'
                                                            '            fontPicker.add(option);\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '    const '
                                                            "content=panel.querySelector('[data-cover-text-content]');\n"
                                                            '    '
                                                            'content.maxLength=coverTextLimits[coverTextTarget];\n'
                                                            '    '
                                                            'content.placeholder=displayCoverText(coverTextTarget);\n'
                                                            '    '
                                                            'setCoverControl(content,coverDesign[coverTextTarget]);\n'
                                                            '    const text=textStyle(coverTextTarget);\n'
                                                            '    for (const field of '
                                                            "panel.querySelectorAll('[data-cover-text]')) "
                                                            'setCoverControl(field,text[field.dataset.coverText]);\n'
                                                            '    '
                                                            'panel.querySelector(\'[data-cover-side="art"]\').value=coverArtSide;\n'
                                                            '    '
                                                            'panel.querySelector(\'[data-cover-side="colors"]\').value=coverColorSide;\n'
                                                            '    const image=imageStyle(coverArtSide);\n'
                                                            '    const '
                                                            'artPicker=panel.querySelector(\'[data-cover-art="source"]\');\n'
                                                            '    '
                                                            'artPicker.querySelector(\'option[value="front"]\').hidden=coverArtSide===\'front\';\n'
                                                            '    const templateFull=image.width===100 && '
                                                            'image.height===100;\n'
                                                            "    const full=image.frame==='full' || "
                                                            "(image.frame==='auto' && templateFull);\n"
                                                            '    for (const field of '
                                                            "panel.querySelectorAll('[data-cover-art]')) {\n"
                                                            '        const key=field.dataset.coverArt;\n'
                                                            '        setCoverControl(field,image[key]);\n'
                                                            '        field.disabled=full && '
                                                            "['x','y','size'].includes(key);\n"
                                                            '    }\n'
                                                            '    const palette=paletteStyle(coverColorSide);\n'
                                                            '    for (const field of '
                                                            "panel.querySelectorAll('[data-cover-colors]')) "
                                                            'setCoverControl(field,palette[field.dataset.coverColors]);\n'
                                                            '    const spine=spineSettings();\n'
                                                            '    for (const field of '
                                                            "panel.querySelectorAll('[data-cover-spine]')) {\n"
                                                            '        const key=field.dataset.coverSpine;\n'
                                                            "        if (field.type!=='number' || "
                                                            'field!==panel.ownerDocument.activeElement) '
                                                            'setCoverControl(field,spine[key]);\n'
                                                            "        field.disabled=(key==='width' && "
                                                            "spine.mode!=='manual') || (key==='caliper' && "
                                                            "spine.mode==='manual');\n"
                                                            "        if (key==='title' || key==='author') "
                                                            'field.placeholder=displayCoverText(key);\n'
                                                            '    }\n'
                                                            '    for (const button of '
                                                            "panel.querySelectorAll('[data-cover-view]')) {\n"
                                                            '        const active=coverView || (current===0 ? '
                                                            "'front' : current===last ? 'back' : '');\n"
                                                            '        '
                                                            "button.setAttribute('aria-pressed',String(button.dataset.coverView===active));\n"
                                                            '    }\n'
                                                            '    const format=bookFormat(design);\n'
                                                            '    const '
                                                            'millimeters=value=>Number(value.toFixed(2));\n'
                                                            '    const thickness=spineWidthMm();\n'
                                                            '    '
                                                            "panel.querySelector('[data-cover-dimensions]').textContent='Spine "
                                                            "'+millimeters(thickness)+' mm · Wrap '+\n"
                                                            '        '
                                                            "millimeters(format.paperWidth*2+thickness)+' × "
                                                            "'+format.paperHeight+' mm';\n"
                                                            '}\n'
                                                            '\n'
                                                            'function showCoverView(side) {\n'
                                                            "    if (side==='front' || side==='back') {\n"
                                                            "        show(side==='front' ? 0 : last);\n"
                                                            '        return;\n'
                                                            '    }\n'
                                                            '    stopTurn();\n'
                                                            '    coverView=side;\n'
                                                            "    bookObject.dataset.shape='cover-flat';\n"
                                                            '    const spine=renderSpine();\n'
                                                            "    const parts=side==='wrap' ? "
                                                            '[back,spine,front] : [spine];\n'
                                                            '    for (const page of [front,back]) '
                                                            "page.classList.remove('solo','left','right');\n"
                                                            '    spread.replaceChildren(...parts);\n'
                                                            "    position.value=side==='wrap' ? 'Full cover' : "
                                                            "'Spine';\n"
                                                            "    folio.value='';\n"
                                                            '    previous.disabled=true;\n'
                                                            '    next.disabled=true;\n'
                                                            '    first.disabled=false;\n'
                                                            '    final.disabled=false;\n'
                                                            '    view.disabled=true;\n'
                                                            '    syncCoverPanel();\n'
                                                            '    fit();\n'
                                                            '}\n'
                                                            '\n'
                                                            'function previewCoverSide(side, keepWrap = true) '
                                                            '{\n'
                                                            "    if (keepWrap && coverView==='wrap') "
                                                            "showCoverView('wrap');\n"
                                                            '    else showCoverView(side);\n'
                                                            '}\n'
                                                            '\n'
                                                            'function persistCover() {\n'
                                                            '    if (!coverDirty || !coverKey) return;\n'
                                                            '    try {\n'
                                                            '        '
                                                            'localStorage.setItem(coverKey,JSON.stringify(coverDesign));\n'
                                                            '        coverDirty=false;\n'
                                                            '    } catch (_) { /* Editing works in memory when '
                                                            'storage is unavailable. */ }\n'
                                                            '}\n'
                                                            '\n'
                                                            'function redrawCover(side) {\n'
                                                            '    cancelAnimationFrame(coverFrame);\n'
                                                            '    coverFrame=0;\n'
                                                            '    drawCovers();\n'
                                                            '    previewCoverSide(side);\n'
                                                            '}\n'
                                                            '\n'
                                                            'function '
                                                            'updateCover(changes,side,commit=false,reset=false) '
                                                            '{\n'
                                                            '    coverDesign=normalizeCover(reset ? '
                                                            'coverDefaults : {...coverDesign,...changes});\n'
                                                            '    coverDirty=true;\n'
                                                            '    if (commit) {\n'
                                                            '        persistCover();\n'
                                                            '        redrawCover(side);\n'
                                                            '    } else {\n'
                                                            '        cancelAnimationFrame(coverFrame);\n'
                                                            '        '
                                                            'coverFrame=requestAnimationFrame(()=>redrawCover(side));\n'
                                                            '    }\n'
                                                            '}\n'
                                                            '\n'
                                                            'function coverFieldChanged(event) {\n'
                                                            '    const '
                                                            "field=event.target.closest('.rr-cover-fields "
                                                            ":is(input,textarea,select)');\n"
                                                            '    if (!field || !bookHost?.isConnected) '
                                                            'return;\n'
                                                            '    const '
                                                            '{coverTextTarget:target,coverSide:sidePicker,coverText:textKey,coverArt:artKey,\n'
                                                            '        '
                                                            'coverColors:colorKey,coverSpine:spineKey}=field.dataset;\n'
                                                            "    const commit=event.type==='change';\n"
                                                            "    if ((field.tagName==='SELECT' || "
                                                            "field.type==='number' || field.type==='checkbox') "
                                                            '&& !commit) return;\n'
                                                            '    if (target!==undefined) {\n'
                                                            '        coverTextTarget=field.value;\n'
                                                            '        '
                                                            'previewCoverSide(backTextKey(coverTextTarget) ? '
                                                            "'back' : 'front');\n"
                                                            '        return;\n'
                                                            '    }\n'
                                                            '    if (sidePicker) {\n'
                                                            "        if (sidePicker==='art') "
                                                            'coverArtSide=field.value;\n'
                                                            '        else coverColorSide=field.value;\n'
                                                            '        previewCoverSide(field.value);\n'
                                                            '        return;\n'
                                                            '    }\n'
                                                            '    let value=field.value;\n'
                                                            "    if (field.type==='range' || "
                                                            "field.type==='number') {\n"
                                                            '        if (!field.checkValidity() || '
                                                            '!Number.isFinite(field.valueAsNumber)) {\n'
                                                            '            field.reportValidity();\n'
                                                            '            return;\n'
                                                            '        }\n'
                                                            '        value=field.valueAsNumber;\n'
                                                            '    }\n'
                                                            "    if (field.type==='checkbox') "
                                                            'value=field.checked;\n'
                                                            '\n'
                                                            '    if '
                                                            "(field.hasAttribute('data-cover-text-content')) "
                                                            '{\n'
                                                            '        const side=backTextKey(coverTextTarget) ? '
                                                            "'back' : 'front';\n"
                                                            '        const '
                                                            "version=['title','author','blurb'].includes(coverTextTarget) "
                                                            '? coverDesign.version : 2;\n'
                                                            '        '
                                                            'updateCover({version,[coverTextTarget]:value},side,commit);\n'
                                                            '    } else if (textKey) {\n'
                                                            '        const '
                                                            'text={...coverDesign.text,[coverTextTarget]:{...coverDesign.text[coverTextTarget],[textKey]:value}};\n'
                                                            '        '
                                                            'updateCover({version:2,text},backTextKey(coverTextTarget) '
                                                            "? 'back' : 'front',commit);\n"
                                                            '    } else if (artKey) {\n'
                                                            '        const '
                                                            'images={...coverDesign.images,[coverArtSide]:{...coverDesign.images[coverArtSide],[artKey]:value}};\n'
                                                            '        '
                                                            'updateCover({version:2,images},coverArtSide,commit);\n'
                                                            '    } else if (colorKey) {\n'
                                                            '        const '
                                                            'colors={...coverDesign.colors,[coverColorSide]:{...coverDesign.colors[coverColorSide],[colorKey]:value}};\n'
                                                            '        '
                                                            'updateCover({version:2,colors},coverColorSide,commit);\n'
                                                            '    } else if (spineKey) {\n'
                                                            '        '
                                                            "updateCover({spine:{...coverDesign.spine,[spineKey]:value}},'spine',commit);\n"
                                                            '    }\n'
                                                            '}\n'
                                                            '\n'
                                                            'function resetCoverPart(part) {\n'
                                                            "    if (part==='text') {\n"
                                                            '        const text={...coverDesign.text};\n'
                                                            '        delete text[coverTextTarget];\n'
                                                            '        '
                                                            'updateCover({text},backTextKey(coverTextTarget) ? '
                                                            "'back' : 'front',true);\n"
                                                            '    }\n'
                                                            "    if (part==='art') {\n"
                                                            '        const images={...coverDesign.images};\n'
                                                            '        delete images[coverArtSide];\n'
                                                            "        const changes=coverArtSide==='front' ? "
                                                            "{images,art:'auto'} : {images};\n"
                                                            '        updateCover(changes,coverArtSide,true);\n'
                                                            '    }\n'
                                                            "    if (part==='colors') {\n"
                                                            '        const colors={...coverDesign.colors};\n'
                                                            '        delete colors[coverColorSide];\n'
                                                            '        '
                                                            'updateCover({colors},coverColorSide,true);\n'
                                                            '    }\n'
                                                            "    if (part==='spine') "
                                                            "updateCover({spine:{}},'spine',true);\n"
                                                            '}\n'
                                                            '\n'
                                                            "shell?.addEventListener('input',coverFieldChanged,listenerOptions);\n"
                                                            "shell?.addEventListener('change',coverFieldChanged,listenerOptions);\n"
                                                            "window.addEventListener('pagehide',persistCover,{once:true});\n"
                                                            "shell?.addEventListener('click',event=>{\n"
                                                            '    if (!bookHost?.isConnected) return;\n'
                                                            '    const '
                                                            "choice=event.target.closest('[data-cover-template-choice]');\n"
                                                            '    if (choice && '
                                                            'Object.hasOwn(coverTemplates,choice.dataset.coverTemplateChoice)) '
                                                            '{\n'
                                                            '        // Typography, images and colors return '
                                                            'to the new template; text and spine settings '
                                                            'stay.\n'
                                                            '        const images={};\n'
                                                            "        for (const side of ['front','back']) {\n"
                                                            '            const '
                                                            'source=coverDesign.images[side]?.source;\n'
                                                            '            if (source) images[side]={source};\n'
                                                            '        }\n'
                                                            '        '
                                                            "updateCover({version:2,template:choice.dataset.coverTemplateChoice,placement:'auto',text:{},images,colors:{}},'front',true);\n"
                                                            '    }\n'
                                                            '    const '
                                                            "tool=event.target.closest('[data-cover-tab]');\n"
                                                            '    if (tool) {\n'
                                                            '        coverEditorTab=tool.dataset.coverTab;\n'
                                                            "        if (coverEditorTab==='spine') "
                                                            "previewCoverSide('spine');\n"
                                                            '        else syncCoverPanel();\n'
                                                            '    }\n'
                                                            '    const '
                                                            "side=event.target.closest('[data-cover-view]');\n"
                                                            '    if (side) '
                                                            'showCoverView(side.dataset.coverView);\n'
                                                            '    const '
                                                            "resetPart=event.target.closest('[data-cover-reset-part]');\n"
                                                            '    if (resetPart) '
                                                            'resetCoverPart(resetPart.dataset.coverResetPart);\n'
                                                            "    if (event.target.closest('.rr-cover-reset')) "
                                                            "updateCover({},'front',true,true);\n"
                                                            '    const '
                                                            "tab=event.target.closest('[data-rr-tab]');\n"
                                                            "    if (tab?.dataset.rrTab==='cover' || (tab && "
                                                            'coverView)) show(0);\n'
                                                            '},listenerOptions);\n'),
                                                           ('.page:not(.cover) {\n'
                                                            '    --pad-left: var(--margin-outer);',
                                                            '.cover[data-cover-version="2"] {\n'
                                                            '    padding: 0;\n'
                                                            '    color: var(--cover-ink);\n'
                                                            '    background: var(--cover-ground);\n'
                                                            '}\n'
                                                            '.cover[data-cover-version="2"] .page-content {\n'
                                                            '    position: absolute; inset: 0; display: block; '
                                                            'padding: 0;\n'
                                                            '    overflow: hidden; isolation: isolate;\n'
                                                            '}\n'
                                                            '.cover[data-cover-version="2"] '
                                                            '.page-content::before { content: none; }\n'
                                                            '.cover[data-cover-version="2"][data-cover-frame="plain"]::after '
                                                            '{ display: none; }\n'
                                                            '.cover[data-cover-version="2"][data-cover-frame="double"]::after '
                                                            '{ border: 3px double var(--cover-border); }\n'
                                                            '.cover[data-cover-version="2"][data-cover-frame="stripe"]::after '
                                                            '{\n'
                                                            '    inset: 0 auto 0 0; width: 2%; border: 0; '
                                                            'border-radius: 0; background: '
                                                            'var(--cover-border);\n'
                                                            '}\n'
                                                            '.rr-cover-artwork, .rr-cover-text-layer {\n'
                                                            '    position: absolute; transform: '
                                                            'translate(-50%, -50%);\n'
                                                            '}\n'
                                                            '.rr-cover-artwork { overflow: hidden; }\n'
                                                            '.rr-cover-artwork[data-full="false"] { outline: '
                                                            '1px solid var(--cover-border); outline-offset: '
                                                            '-1px; }\n'
                                                            '[data-cover-frame="arch"] '
                                                            '.rr-cover-artwork[data-full="false"] { '
                                                            'border-radius: 50% 50% 4px 4px / 25% 25% 4px 4px; '
                                                            '}\n'
                                                            '[data-cover-frame="round"] '
                                                            '.rr-cover-artwork[data-full="false"] { '
                                                            'border-radius: 7%; }\n'
                                                            '.cover[data-cover-version="2"] .rr-cover-artwork '
                                                            'img {\n'
                                                            '    display: block; width: 100%; height: 100%; '
                                                            'max-height: none; border: 0;\n'
                                                            '}\n'
                                                            '.rr-cover-artwork::after {\n'
                                                            '    content: ""; position: absolute; inset: 0;\n'
                                                            '    background: linear-gradient(180deg, #0008, '
                                                            'transparent 38%, #000);\n'
                                                            '    opacity: var(--cover-shade, 0); '
                                                            'pointer-events: none;\n'
                                                            '}\n'
                                                            '.rr-cover-text-layer {\n'
                                                            '    z-index: 1; white-space: pre-wrap; '
                                                            'overflow-wrap: anywhere;\n'
                                                            '    line-height: 1.15;\n'
                                                            '}\n'
                                                            '.rr-cover-text-layer[data-shadow] { text-shadow: '
                                                            '0 1px 5px #000b; }\n'
                                                            '.rr-cover-text-layer:is([data-cover-element="title"],[data-cover-element="backTitle"]) '
                                                            '{ font-weight: 750; }\n'
                                                            '.rr-cover-text-layer:is([data-cover-element="author"],[data-cover-element="backAuthor"]) '
                                                            '{ font-weight: 600; }\n'
                                                            '.rr-cover-text-layer[data-cover-element="blurb"] '
                                                            '{ line-height: 1.42; }\n'
                                                            '.rr-cover-spine {\n'
                                                            '    flex: none; height: var(--sheet-height); '
                                                            'overflow: hidden;\n'
                                                            '    display: flex; flex-direction: column; '
                                                            'align-items: center; justify-content: center;\n'
                                                            '    gap: 5%; border-inline: 1px solid #0004; '
                                                            'text-align: center;\n'
                                                            '}\n'
                                                            '.rr-cover-spine > * {\n'
                                                            '    writing-mode: vertical-rl; white-space: '
                                                            'nowrap; overflow: hidden; text-overflow: '
                                                            'ellipsis;\n'
                                                            '    max-height: 65%; line-height: 1.1;\n'
                                                            '}\n'
                                                            '.rr-cover-spine .rr-spine-author { font-size: '
                                                            '.75em; max-height: 22%; }\n'
                                                            '#book-object[data-shape="cover-flat"] '
                                                            ':is(.book-binding,.paper-edge) { display: none; '
                                                            '}\n'
                                                            '#book-object[data-shape="cover-flat"] #spread { '
                                                            'box-shadow: 0 12px 23px #0008; }\n'
                                                            '#book-object[data-shape="cover-flat"] .page { '
                                                            'border-radius: 0; }\n'
                                                            '.page:not(.cover) {\n'
                                                            '    --pad-left: var(--margin-outer);'),
                                                           ('    const width = spread.children.length * '
                                                            'format.width;',
                                                            '    const width = coverView ? spread.offsetWidth '
                                                            ': spread.children.length * format.width;'),
                                                           ('function show(target, animate = false) {\n'
                                                            '    stopTurn();',
                                                            'function show(target, animate = false) {\n'
                                                            '    const leavingCover = Boolean(coverView);\n'
                                                            "    coverView = '';\n"
                                                            '    view.disabled = false;\n'
                                                            '    if (leavingCover) animate = false;\n'
                                                            '    stopTurn();'),
                                                           ('        single = narrow;\n        show(current);',
                                                            '        single = narrow;\n'
                                                            '        if (coverView) fit();\n'
                                                            '        else show(current);'),
                                                           ('        applyDesign();\n'
                                                            '        compose();\n'
                                                            '        let destination',
                                                            '        applyDesign();\n'
                                                            '        compose();\n'
                                                            '        drawCovers();\n'
                                                            '        let destination'),
                                                           ('        show(destination);\n'
                                                            '        stage.scrollTo(0, 0);',
                                                            '        if (coverView) showCoverView(coverView);\n'
                                                            '        else show(destination);\n'
                                                            '        stage.scrollTo(0, 0);'),
                                                           ('    #book-print .print-sheet:last-child { '
                                                            'break-after: auto; }',
                                                            '    #book-print .print-sheet:last-child { '
                                                            'break-after: auto; }\n'
                                                            '    #book-print .rr-wrap-print {\n'
                                                            '        position: absolute; inset: 0 auto auto 0; '
                                                            'display: flex; width: max-content;\n'
                                                            '        transform: scale(var(--print-scale-x), '
                                                            'var(--print-scale-y));\n'
                                                            '        transform-origin: top left;\n'
                                                            '    }\n'
                                                            '    #book-print .rr-wrap-print > .page {\n'
                                                            '        position: relative; inset: auto; '
                                                            'transform: none;\n'
                                                            '    }'),
                                                           ('function updatePdfStatus(message) {\n'
                                                            '    const status',
                                                            'function updatePdfStatus(message, coverOnly = '
                                                            'false) {\n'
                                                            '    const status'),
                                                           ('    if (status) status.textContent = message;\n'
                                                            '    if (button) button.disabled = printing;\n'
                                                            '}',
                                                            '    if (status) status.textContent = coverOnly ? '
                                                            "'' : message;\n"
                                                            '    if (button) button.disabled = printing;\n'
                                                            '    const coverStatus = '
                                                            "shell?.querySelector('[data-cover-pdf-status]');\n"
                                                            '    const coverButton = '
                                                            "shell?.querySelector('[data-cover-export]');\n"
                                                            '    if (coverStatus) coverStatus.textContent = '
                                                            "coverOnly ? message : '';\n"
                                                            '    if (coverButton) coverButton.disabled = '
                                                            'printing;\n'
                                                            '}'),
                                                           ('let printing = false;\n'
                                                            "function finishPrint(message = '') {",
                                                            'function prepareCoverPdf() {\n'
                                                            '    const format = bookFormat(design);\n'
                                                            '    const width = format.paperWidth * 2 + '
                                                            'spineWidthMm();\n'
                                                            '    const scale = 96 / 25.4;\n'
                                                            "    printSize.textContent = '@page { size: ' + "
                                                            "width + 'mm ' + format.paperHeight + 'mm; margin: "
                                                            "0; }';\n"
                                                            "    printRoot.style.setProperty('--trim-width', "
                                                            "width + 'mm');\n"
                                                            "    printRoot.style.setProperty('--trim-height', "
                                                            "format.paperHeight + 'mm');\n"
                                                            '    '
                                                            "printRoot.style.setProperty('--print-scale-x', "
                                                            'format.paperWidth * scale / format.width);\n'
                                                            '    '
                                                            "printRoot.style.setProperty('--print-scale-y', "
                                                            '(format.paperHeight - .2) * scale / '
                                                            'format.height);\n'
                                                            "    document.title = displayCoverText('title') + "
                                                            "' - Cover';\n"
                                                            '    const container = '
                                                            "node('div','','print-sheet');\n"
                                                            "    const wrap = node('div','','rr-wrap-print');\n"
                                                            '    const reverse = back.cloneNode(true);\n'
                                                            '    const face = front.cloneNode(true);\n'
                                                            '    for (const page of [reverse, face]) '
                                                            "page.classList.remove('solo','left','right');\n"
                                                            '    wrap.append(reverse,renderSpine(),face);\n'
                                                            '    container.append(wrap);\n'
                                                            '    printRoot.replaceChildren(container);\n'
                                                            '    return '
                                                            "Promise.all(Array.from(wrap.querySelectorAll('img'), "
                                                            'image => image.decode()));\n'
                                                            '}\n'
                                                            '\n'
                                                            'let printing = false;\n'
                                                            'let printingCover = false;\n'
                                                            "function finishPrint(message = '') {"),
                                                           ('    updatePdfStatus(message);\n'
                                                            '}\n'
                                                            'async function exportPdf() {',
                                                            '    updatePdfStatus(message, printingCover);\n'
                                                            '    printingCover = false;\n'
                                                            '}\n'
                                                            'async function exportPdf(coverOnly = false) {'),
                                                           ('    printing = true;\n'
                                                            "    updatePdfStatus('Preparing PDF…');",
                                                            '    printing = true;\n'
                                                            '    printingCover = coverOnly;\n'
                                                            "    updatePdfStatus('Preparing PDF…', "
                                                            'coverOnly);'),
                                                           ('        await preparePrintPages();\n'
                                                            '        if (document.fonts) await '
                                                            'document.fonts.ready;\n'
                                                            "        updatePdfStatus('Choose Save as PDF in "
                                                            "the print dialog.');",
                                                            '        if (coverFrame) redrawCover(coverView || '
                                                            "(current === last ? 'back' : 'front'));\n"
                                                            '        if (coverOnly) await prepareCoverPdf();\n'
                                                            '        else await preparePrintPages();\n'
                                                            '        if (document.fonts) await '
                                                            'document.fonts.ready;\n'
                                                            "        updatePdfStatus('Choose Save as PDF in "
                                                            "the print dialog.', coverOnly);"),
                                                           ('// The Book Status button is the sole entry point '
                                                            'inside the book workspace.\n'
                                                            "shell?.addEventListener('click', event => {\n"
                                                            '    if (bookHost?.isConnected && '
                                                            "event.target.closest('.rr-book-structure "
                                                            ".rr-book-pdf')) exportPdf();\n"
                                                            '}, listenerOptions);',
                                                            "shell?.addEventListener('click', event => {\n"
                                                            '    if (!bookHost?.isConnected) return;\n'
                                                            "    if (event.target.closest('.rr-book-structure "
                                                            ".rr-book-pdf')) exportPdf();\n"
                                                            '    else if '
                                                            "(event.target.closest('.rr-cover-designer "
                                                            "[data-cover-export]')) exportPdf(true);\n"
                                                            '}, listenerOptions);')],
 'src/fable_realm/ui/assets/interface/book_preview_layout.html': [('.rr-cover-designer.rr-tree {\n'
                                                                   '    grid-template-rows: minmax(85px, 1fr) '
                                                                   'minmax(106px, 1.4fr) auto;\n'
                                                                   '    overflow: auto;\n'
                                                                   '}\n'
                                                                   '.rr-cover-fields {\n'
                                                                   '    display: grid;\n'
                                                                   '    grid-template-columns: '
                                                                   'repeat(auto-fit, minmax(min(150px, 100%), '
                                                                   '1fr));\n'
                                                                   '    align-content: start; gap: 8px 10px;\n'
                                                                   '}\n'
                                                                   '.rr-cover-fields label { display: grid; '
                                                                   'min-width: 0; gap: 4px; }\n'
                                                                   '.rr-cover-fields .rr-cover-blurb { '
                                                                   'grid-column: 1 / -1; }\n'
                                                                   '.rr-cover-fields :is(input, select, '
                                                                   'textarea), .rr-cover-designer button {\n'
                                                                   '    min-width: 0; padding: 5px 7px; color: '
                                                                   '#d3dae2; background: #171d29;\n'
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
                                                                   '.rr-cover-preview > div { display: flex; '
                                                                   'flex-wrap: wrap; gap: 8px; }\n'
                                                                   '.rr-cover-preview '
                                                                   'button[aria-pressed="true"] { color: '
                                                                   '#e4e9ff; background: #292f79; '
                                                                   'border-color: #424a98; }',
                                                                   '.rr-cover-designer.rr-tree {\n'
                                                                   '    grid-template-rows: minmax(114px, '
                                                                   '23fr) minmax(115px, 59fr) minmax(105px, '
                                                                   '18fr);\n'
                                                                   '    gap: 8px; overflow: auto;\n'
                                                                   '}\n'
                                                                   '.rr-cover-templates {\n'
                                                                   '    display: flex; align-items: start; '
                                                                   'gap: 6px; overflow-x: auto;\n'
                                                                   '}\n'
                                                                   '.rr-cover-designer .rr-cover-templates > '
                                                                   'button {\n'
                                                                   '    display: grid; flex: 0 0 72px; '
                                                                   'justify-items: center; gap: 3px;\n'
                                                                   '    min-height: 78px; padding: 4px 3px; '
                                                                   'white-space: nowrap; font-size: 10px;\n'
                                                                   '}\n'
                                                                   '.rr-cover-templates > button > '
                                                                   'span:last-child { white-space: normal; '
                                                                   'text-align: center; }\n'
                                                                   '.rr-cover-miniature {\n'
                                                                   '    position: relative; display: block; '
                                                                   'width: 37px; aspect-ratio: .7;\n'
                                                                   '    border: 1px solid; overflow: hidden;\n'
                                                                   '}\n'
                                                                   '.rr-cover-miniature > * {\n'
                                                                   '    position: absolute; transform: '
                                                                   'translate(-50%, -50%);\n'
                                                                   '    object-fit: cover; text-align: '
                                                                   'center;\n'
                                                                   '}\n'
                                                                   '.rr-cover-editor { display: grid; '
                                                                   'align-content: start; gap: 8px; }\n'
                                                                   '.rr-cover-fields {\n'
                                                                   '    display: grid; grid-template-columns: '
                                                                   'repeat(auto-fit,minmax(min(150px,100%),1fr));\n'
                                                                   '    align-items: end; gap: 7px 10px;\n'
                                                                   '}\n'
                                                                   '.rr-cover-fields label { display: grid; '
                                                                   'min-width: 0; gap: 3px; }\n'
                                                                   '.rr-cover-fields .rr-cover-check { '
                                                                   'display: flex; gap: 5px; align-items: '
                                                                   'center; }\n'
                                                                   '.rr-cover-fields .rr-cover-wide { '
                                                                   'grid-column: 1 / -1; }\n'
                                                                   '.rr-cover-fields '
                                                                   ':is(input,select,textarea), '
                                                                   '.rr-cover-designer button {\n'
                                                                   '    min-width: 0; padding: 4px 6px; color: '
                                                                   '#d3dae2; background: #171d29;\n'
                                                                   '    border: 1px solid #575c68; '
                                                                   'border-radius: 3px; font-family: inherit;\n'
                                                                   '}\n'
                                                                   '.rr-cover-fields select, .rr-cover-fields '
                                                                   'input { min-height: 27px; }\n'
                                                                   '.rr-cover-fields textarea { resize: '
                                                                   'vertical; font: inherit; }\n'
                                                                   '.rr-cover-fields input[type="color"] { '
                                                                   'width: 100%; padding: 2px 6px; }\n'
                                                                   '.rr-cover-fields '
                                                                   ':is(input[type="range"],input[type="checkbox"]) '
                                                                   '{ accent-color: #70dc86; }\n'
                                                                   '.rr-cover-fields input[type="range"] { '
                                                                   'width: 100%; padding: 0; }\n'
                                                                   '.rr-cover-metric { display: flex; '
                                                                   'align-items: center; gap: 4px; }\n'
                                                                   '.rr-cover-metric output { min-width: 4ch; '
                                                                   'color: #a4dfa9; font-size: 11px; }\n'
                                                                   '.rr-cover-designer button { color: '
                                                                   '#70dc86; cursor: pointer; font-size: '
                                                                   'inherit; }\n'
                                                                   '.rr-cover-designer button:hover { '
                                                                   'background: #293044; }\n'
                                                                   '.rr-cover-designer '
                                                                   'button[aria-pressed="true"] { color: '
                                                                   '#e4e9ff; background: #292f79; '
                                                                   'border-color: #424a98; }\n'
                                                                   '.rr-cover-designer button:disabled { '
                                                                   'opacity: .48; cursor: default; }\n'
                                                                   '.rr-cover-preview .rr-cover-view-controls '
                                                                   '{ display: flex; flex-wrap: wrap; '
                                                                   'align-items: center; gap: 5px; }\n'
                                                                   '.rr-cover-preview .rr-cover-view-controls '
                                                                   '+ .rr-cover-view-controls { margin-top: '
                                                                   '5px; }\n'
                                                                   '.rr-cover-view-controls output { '
                                                                   'font-size: 11px; color: #d3dae2; }\n'
                                                                   '[data-cover-pdf-status]:empty { display: '
                                                                   'none; }')],
 'src/fable_realm/ui/assets/interface/cover_designer.html': [('<div class="rr-cover-designer rr-tree" hidden>\n'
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
                                                              '                    <option value="auto">First '
                                                              'available illustration</option>\n'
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
                                                              '            <label class="rr-cover-blurb">Back '
                                                              'cover description\n'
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
                                                              '</div>',
                                                              '<div class="rr-cover-designer rr-tree" hidden>\n'
                                                              '    <section class="rr-bios-channel">\n'
                                                              '        <h3>COVER TEMPLATES <span>BIOS // '
                                                              'CH_01</span></h3>\n'
                                                              '        <div class="rr-cover-templates" '
                                                              'data-cover-templates aria-label="Cover '
                                                              'templates"></div>\n'
                                                              '    </section>\n'
                                                              '    <section class="rr-bios-channel">\n'
                                                              '        <h3>COVER EDITOR <span>BIOS // '
                                                              'CH_02</span></h3>\n'
                                                              '        <div class="rr-cover-editor">\n'
                                                              '            <div class="rr-design-tabs" '
                                                              'role="group" aria-label="Cover editor tools">\n'
                                                              '                <button type="button" '
                                                              'data-cover-tab="text" '
                                                              'aria-pressed="true">TEXT</button>\n'
                                                              '                <button type="button" '
                                                              'data-cover-tab="art" '
                                                              'aria-pressed="false">ART</button>\n'
                                                              '                <button type="button" '
                                                              'data-cover-tab="colors" '
                                                              'aria-pressed="false">COLORS</button>\n'
                                                              '                <button type="button" '
                                                              'data-cover-tab="spine" '
                                                              'aria-pressed="false">SPINE</button>\n'
                                                              '            </div>\n'
                                                              '            <div class="rr-cover-fields" '
                                                              'data-cover-panel="text">\n'
                                                              '                <label>Text element <select '
                                                              'data-cover-text-target>\n'
                                                              '                    <option value="title">Front '
                                                              '· Title</option>\n'
                                                              '                    <option '
                                                              'value="subtitle">Front · Subtitle</option>\n'
                                                              '                    <option '
                                                              'value="author">Front · Author</option>\n'
                                                              '                    <option '
                                                              'value="backTitle">Back · Heading</option>\n'
                                                              '                    <option value="blurb">Back '
                                                              '· Description</option>\n'
                                                              '                    <option '
                                                              'value="backAuthor">Back · Author</option>\n'
                                                              '                </select></label>\n'
                                                              '                <label>Alignment <select '
                                                              'data-cover-text="align">\n'
                                                              '                    <option '
                                                              'value="auto">Template default</option><option '
                                                              'value="left">Left</option>\n'
                                                              '                    <option '
                                                              'value="center">Center</option><option '
                                                              'value="right">Right</option>\n'
                                                              '                </select></label>\n'
                                                              '                <label '
                                                              'class="rr-cover-wide">Content <textarea '
                                                              'rows="2" '
                                                              'data-cover-text-content></textarea></label>\n'
                                                              '                <label>Typeface <select '
                                                              'data-cover-text="font"></select></label>\n'
                                                              '                <label>Size <span '
                                                              'class="rr-cover-metric"><input '
                                                              'data-cover-text="size" type="range" min="50" '
                                                              'max="170" value="100"><output '
                                                              'data-cover-value="size">100%</output></span></label>\n'
                                                              '                <label>Horizontal <span '
                                                              'class="rr-cover-metric"><input '
                                                              'data-cover-text="x" type="range" min="0" '
                                                              'max="100" step="1"><output '
                                                              'data-cover-value="x">50%</output></span></label>\n'
                                                              '                <label>Vertical <span '
                                                              'class="rr-cover-metric"><input '
                                                              'data-cover-text="y" type="range" min="0" '
                                                              'max="100" step="1"><output '
                                                              'data-cover-value="y">50%</output></span></label>\n'
                                                              '                <label '
                                                              'class="rr-cover-check"><input '
                                                              'data-cover-text="shadow" type="checkbox"> Text '
                                                              'shadow</label>\n'
                                                              '                <button type="button" '
                                                              'data-cover-reset-part="text">Reset text '
                                                              'styling</button>\n'
                                                              '            </div>\n'
                                                              '            <div class="rr-cover-fields" '
                                                              'data-cover-panel="art" hidden>\n'
                                                              '                <label>Side <select '
                                                              'data-cover-side="art"><option '
                                                              'value="front">Front</option><option '
                                                              'value="back">Back</option></select></label>\n'
                                                              '                <label>Illustration <select '
                                                              'data-cover-art="source">\n'
                                                              '                    <option '
                                                              'value="auto">Template default</option><option '
                                                              'value="first">First available '
                                                              'illustration</option>\n'
                                                              '                    <option value="front">Use '
                                                              'front illustration</option><option '
                                                              'value="none">No illustration</option>\n'
                                                              '                    <!-- COVER_IMAGE_OPTIONS '
                                                              '-->\n'
                                                              '                </select></label>\n'
                                                              '                <label>Frame <select '
                                                              'data-cover-art="frame"><option '
                                                              'value="auto">Template default</option><option '
                                                              'value="inset">Inset</option><option '
                                                              'value="full">Full '
                                                              'cover</option></select></label>\n'
                                                              '                <label>Image fit <select '
                                                              'data-cover-art="fit"><option '
                                                              'value="fill">Fill</option><option '
                                                              'value="fit">Fit</option></select></label>\n'
                                                              '                <label>Frame size <span '
                                                              'class="rr-cover-metric"><input '
                                                              'data-cover-art="size" type="range" min="30" '
                                                              'max="160" value="100"><output '
                                                              'data-cover-value="size">100%</output></span></label>\n'
                                                              '                <label>Zoom <span '
                                                              'class="rr-cover-metric"><input '
                                                              'data-cover-art="zoom" type="range" min="100" '
                                                              'max="300"><output '
                                                              'data-cover-value="zoom">100%</output></span></label>\n'
                                                              '                <label>Frame horizontal <span '
                                                              'class="rr-cover-metric"><input '
                                                              'data-cover-art="x" type="range" min="0" '
                                                              'max="100"><output '
                                                              'data-cover-value="x">50%</output></span></label>\n'
                                                              '                <label>Frame vertical <span '
                                                              'class="rr-cover-metric"><input '
                                                              'data-cover-art="y" type="range" min="0" '
                                                              'max="100"><output '
                                                              'data-cover-value="y">50%</output></span></label>\n'
                                                              '                <label>Crop horizontal <span '
                                                              'class="rr-cover-metric"><input '
                                                              'data-cover-art="focusX" type="range" min="0" '
                                                              'max="100"><output '
                                                              'data-cover-value="focusX">50%</output></span></label>\n'
                                                              '                <label>Crop vertical <span '
                                                              'class="rr-cover-metric"><input '
                                                              'data-cover-art="focusY" type="range" min="0" '
                                                              'max="100"><output '
                                                              'data-cover-value="focusY">50%</output></span></label>\n'
                                                              '                <label>Brightness <span '
                                                              'class="rr-cover-metric"><input '
                                                              'data-cover-art="brightness" type="range" '
                                                              'min="40" max="160"><output '
                                                              'data-cover-value="brightness">100%</output></span></label>\n'
                                                              '                <label>Contrast <span '
                                                              'class="rr-cover-metric"><input '
                                                              'data-cover-art="contrast" type="range" min="50" '
                                                              'max="175"><output '
                                                              'data-cover-value="contrast">100%</output></span></label>\n'
                                                              '                <label>Saturation <span '
                                                              'class="rr-cover-metric"><input '
                                                              'data-cover-art="saturation" type="range" '
                                                              'min="0" max="180"><output '
                                                              'data-cover-value="saturation">100%</output></span></label>\n'
                                                              '                <label>Opacity <span '
                                                              'class="rr-cover-metric"><input '
                                                              'data-cover-art="opacity" type="range" min="0" '
                                                              'max="100"><output '
                                                              'data-cover-value="opacity">100%</output></span></label>\n'
                                                              '                <button type="button" '
                                                              'data-cover-reset-part="art">Reset '
                                                              'illustration</button>\n'
                                                              '            </div>\n'
                                                              '            <div class="rr-cover-fields" '
                                                              'data-cover-panel="colors" hidden>\n'
                                                              '                <label>Side <select '
                                                              'data-cover-side="colors"><option '
                                                              'value="front">Front</option><option '
                                                              'value="back">Back</option></select></label>\n'
                                                              '                <label>Background <input '
                                                              'type="color" '
                                                              'data-cover-colors="ground"></label>\n'
                                                              '                <label>Text <input type="color" '
                                                              'data-cover-colors="ink"></label>\n'
                                                              '                <label>Accent <input '
                                                              'type="color" '
                                                              'data-cover-colors="accent"></label>\n'
                                                              '                <label>Image shading <span '
                                                              'class="rr-cover-metric"><input type="range" '
                                                              'data-cover-colors="shade" min="0" '
                                                              'max="90"><output '
                                                              'data-cover-value="shade">0%</output></span></label>\n'
                                                              '                <button type="button" '
                                                              'data-cover-reset-part="colors">Use template '
                                                              'colors</button>\n'
                                                              '            </div>\n'
                                                              '            <div class="rr-cover-fields" '
                                                              'data-cover-panel="spine" hidden>\n'
                                                              '                <label>Width <select '
                                                              'data-cover-spine="mode"><option '
                                                              'value="auto">From page count</option><option '
                                                              'value="manual">Manual</option></select></label>\n'
                                                              '                <label>Sheet thickness (mm) '
                                                              '<input type="number" step="any" min="0.05" '
                                                              'max="0.5" data-cover-spine="caliper"></label>\n'
                                                              '                <label>Manual width (mm) <input '
                                                              'type="number" step="any" min="0.5" max="100" '
                                                              'data-cover-spine="width"></label>\n'
                                                              '                <label>Background <input '
                                                              'type="color" '
                                                              'data-cover-spine="ground"></label>\n'
                                                              '                <label>Text color <input '
                                                              'type="color" data-cover-spine="ink"></label>\n'
                                                              '                <label>Title <input type="text" '
                                                              'maxlength="120" '
                                                              'data-cover-spine="title"></label>\n'
                                                              '                <label>Author <input '
                                                              'type="text" maxlength="80" '
                                                              'data-cover-spine="author"></label>\n'
                                                              '                <button type="button" '
                                                              'data-cover-reset-part="spine">Reset '
                                                              'spine</button>\n'
                                                              '            </div>\n'
                                                              '        </div>\n'
                                                              '    </section>\n'
                                                              '    <section class="rr-bios-channel '
                                                              'rr-cover-preview">\n'
                                                              '        <h3>COVER PREVIEW <span>BIOS // '
                                                              'CH_03</span></h3>\n'
                                                              '        <div>\n'
                                                              '            <div '
                                                              'class="rr-cover-view-controls">\n'
                                                              '                <button type="button" '
                                                              'data-cover-view="front">Front</button>\n'
                                                              '                <button type="button" '
                                                              'data-cover-view="back">Back</button>\n'
                                                              '                <button type="button" '
                                                              'data-cover-view="spine">Spine</button>\n'
                                                              '                <button type="button" '
                                                              'data-cover-view="wrap">Full wrap</button>\n'
                                                              '                <button type="button" '
                                                              'class="rr-cover-reset">Reset cover</button>\n'
                                                              '            </div>\n'
                                                              '            <div '
                                                              'class="rr-cover-view-controls">\n'
                                                              '                <output '
                                                              'data-cover-dimensions></output>\n'
                                                              '                <button type="button" '
                                                              'data-cover-export>Export cover PDF</button>\n'
                                                              '            </div>\n'
                                                              '            <span data-cover-pdf-status '
                                                              'role="status"></span>\n'
                                                              '        </div>\n'
                                                              '    </section>\n'
                                                              '</div>')],
 'src/fable_realm/ui/book_preview.py': [('# Switch between front/back, reload to check project settings, and '
                                         'reset the cover.',
                                         '# Adjust text, image and colors on both sides, then reload to check '
                                         'project settings.\n'
                                         '# Preview the spine and full wrap. Export the wrap and check '
                                         'back–spine–front on one PDF page.\n'
                                         '# Export the book and check its first and last pages against the '
                                         'cover preview.')]}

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
    backup=root / datetime.now().strftime("reading_room_09h_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Reading Room 09H.1 through 09H.3. Kopia:",backup)

if __name__=="__main__":
    main()

