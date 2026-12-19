"""Fable Realm - Coloring Book 10R.1 + 10R.2."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/application/coloring_publication.py': [('    "art": "", "art_mode": "original",',
                                                          '    "art": "", "art_mode": "original",\n'
                                                          '    "crop_x": 50, "crop_y": 50, "crop_zoom": 100, '
                                                          '"image_fit": "contain",\n'
                                                          '    "title_size": 24, "title_position": "top",'),
                                                         ('    if not isinstance(value, dict) or set(value) '
                                                          '!= set(COVER_DEFAULTS):',
                                                          '    if not isinstance(value, dict) or set(value) '
                                                          '- set(COVER_DEFAULTS):'),
                                                         ('    cover = dict(value)',
                                                          '    cover = {**COVER_DEFAULTS, **value}'),
                                                         ('    if cover["template"] not in ("classic", '
                                                          '"storybook", "minimal", "outline"):',
                                                          '    if cover["template"] not in ("classic", '
                                                          '"storybook", "minimal", "outline", "half", '
                                                          '"splash", "kids", "relax", "fantasy", "mosaic", '
                                                          '"premium"):'),
                                                         ('    if cover["art_mode"] not in ("original", '
                                                          '"outline"):',
                                                          '    if cover["art_mode"] not in ("original", '
                                                          '"outline", "colored"):'),
                                                         ('    for key, limit in (("title", 120), ("author", '
                                                          '100), ("back", 2000)):',
                                                          '    if cover["image_fit"] not in ("contain", '
                                                          '"cover") or cover["title_position"] not in '
                                                          '("top", "middle", "bottom"):\n'
                                                          '        raise ValueError("Invalid cover '
                                                          'layout.")\n'
                                                          '    for key, minimum, maximum in '
                                                          '(("crop_x",0,100), ("crop_y",0,100), '
                                                          '("crop_zoom",100,200), ("title_size",12,48)):\n'
                                                          '        item = cover[key]\n'
                                                          '        if not isinstance(item, int) or '
                                                          'isinstance(item, bool) or not minimum <= item <= '
                                                          'maximum:\n'
                                                          '            raise ValueError("Invalid cover '
                                                          'setting: " + key)\n'
                                                          '    for key, limit in (("title", 120), ("author", '
                                                          '100), ("back", 2000)):')],
 'src/fable_realm/ui/assets/interface/coloring_book_layout.html': [('</style>',
                                                                    '.rr-cover-presets '
                                                                    '{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px;margin:6px '
                                                                    '0;}\n'
                                                                    '.rr-cover-presets button '
                                                                    '{min-height:48px;white-space:normal;}\n'
                                                                    '.rr-cover-presets '
                                                                    'button[aria-pressed="true"] '
                                                                    '{background:#263779;color:#fff;}\n'
                                                                    '</style>')],
 'src/fable_realm/ui/coloring_book_frontend/index.html': [('#paper[data-cover] h1 { text-align: center; '
                                                           'color: var(--cover-ink); }',
                                                           '#paper[data-cover] h1 { text-align: center; '
                                                           'color: var(--cover-ink); '
                                                           'font-size:var(--cover-title-size,24px); }'),
                                                          ('#paper[data-cover="storybook"] {',
                                                           '#paper[data-cover] #visual '
                                                           '{position:relative;overflow:hidden;}\n'
                                                           '#paper[data-cover] .rr-cover-art-stack '
                                                           '{position:relative;overflow:hidden;width:100%;height:65%;flex:none;}\n'
                                                           '#paper[data-cover] #visual .rr-cover-art-stack > '
                                                           'img '
                                                           '{position:absolute;inset:0;width:100%;height:100%;max-height:none;object-fit:contain;}\n'
                                                           '#paper[data-cover] .rr-cover-half '
                                                           '{clip-path:inset(0 0 0 '
                                                           '50%);pointer-events:none;}\n'
                                                           '#paper[data-cover] .rr-cover-mosaic '
                                                           '{display:grid;grid-template-columns:1fr '
                                                           '1fr;grid-template-rows:1fr 1fr;gap:3px;}\n'
                                                           '#paper[data-cover] #visual .rr-cover-mosaic > '
                                                           'img '
                                                           '{position:static;min-width:0;min-height:0;object-fit:cover;}\n'
                                                           '#cover-spine-preview '
                                                           '{flex:none;writing-mode:vertical-rl;overflow:hidden;text-align:center;border:1px '
                                                           'solid;display:flex;align-items:center;justify-content:center;}\n'
                                                           '#paper[data-cover="kids"] '
                                                           '{border-width:7px;border-radius:20px;}\n'
                                                           '#paper[data-cover="fantasy"] {border:5px double '
                                                           'var(--cover-accent);}\n'
                                                           '#paper[data-cover="premium"] {border:1px solid '
                                                           'var(--cover-accent);}\n'
                                                           '#paper[data-cover="relax"] .rr-cover-image '
                                                           '{border-radius:50%;}\n'
                                                           '#paper[data-cover="splash"] .rr-cover-image '
                                                           '{border:6px solid var(--cover-accent);}\n'
                                                           '#paper[data-title-position="bottom"] h1 '
                                                           '{order:2;}\n'
                                                           '#paper[data-title-position="middle"] h1 '
                                                           '{order:1;}\n'
                                                           '#paper[data-cover="storybook"] {'),
                                                          ('    #color-print-root .color-cover-side h1 {',
                                                           '    #color-print-root .color-cover-half-frame '
                                                           '{flex:1;min-height:0;position:relative;overflow:hidden;width:100%;}\n'
                                                           '    #color-print-root .color-cover-half-frame '
                                                           'img '
                                                           '{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;}\n'
                                                           '    #color-print-root .color-cover-half-overlay '
                                                           '{clip-path:inset(0 0 0 50%);}\n'
                                                           '    #color-print-root .color-cover-mosaic '
                                                           '{display:grid;grid-template-columns:1fr '
                                                           '1fr;grid-template-rows:1fr '
                                                           '1fr;gap:2mm;flex:1;min-height:0;overflow:hidden;}\n'
                                                           '    #color-print-root .color-cover-mosaic img '
                                                           '{min-width:0;min-height:0;width:100%;height:100%;object-fit:cover;}\n'
                                                           '    #color-print-root '
                                                           '.color-cover-side[data-cover-template="kids"] '
                                                           '{border-width:2mm!important;border-radius:4mm;}\n'
                                                           '    #color-print-root '
                                                           '.color-cover-side[data-cover-template="fantasy"] '
                                                           '{border-style:double!important;border-width:2mm!important;}\n'
                                                           '    #color-print-root '
                                                           '.color-cover-side[data-cover-template="relax"] '
                                                           'img {border-radius:50%;}\n'
                                                           '    #color-print-root '
                                                           '.color-cover-side[data-cover-template="splash"] '
                                                           'img {border:1mm solid currentColor;}\n'
                                                           '    #color-print-root '
                                                           '.color-cover-side[data-title-position="bottom"] '
                                                           'h1 {order:2;}\n'
                                                           '    #color-print-root .color-cover-side h1 {')],
 'src/fable_realm/ui/coloring_book_frontend/workspace.js': [("        ink:'#f8e9c9', accent:'#d2ae6c', "
                                                             "art:'', art_mode:'original'};",
                                                             "        ink:'#f8e9c9', accent:'#d2ae6c', "
                                                             "art:'', art_mode:'original', "
                                                             "crop_x:50,crop_y:50,crop_zoom:100,image_fit:'contain',title_size:24,title_position:'top'};"),
                                                            ("        ink:'#f8e9c9', accent:'#d2ae6c', "
                                                             "art:'', art_mode:'original', ...(book.cover || "
                                                             '{}), ...(coverDraft || {})};',
                                                             "        ink:'#f8e9c9', accent:'#d2ae6c', "
                                                             "art:'', art_mode:'original', "
                                                             "crop_x:50,crop_y:50,crop_zoom:100,image_fit:'contain',title_size:24,title_position:'top', "
                                                             '...(book.cover || {}), ...(coverDraft || '
                                                             '{})};'),
                                                            ("        ['classic', 'Classic'], ['storybook', "
                                                             "'Storybook'], ['minimal', 'Minimal'], "
                                                             "['outline', 'Monochrome'],",
                                                             "        ['classic', 'Classic'], ['storybook', "
                                                             "'Storybook'], ['minimal', 'Minimal'], "
                                                             "['outline', 'Monochrome'], ['half','Half "
                                                             "Colored'], ['splash','Color Splash'], "
                                                             "['kids','Kids Adventure'], ['relax','Adult "
                                                             "Relaxation'], ['fantasy','Fantasy "
                                                             "Collection'], ['mosaic','Mosaic'], "
                                                             "['premium','Premium Edition'],"),
                                                            ('    const [artLabel, art] = '
                                                             "dropdown('Illustration style', [['original', "
                                                             "'Original'], ['outline', 'Saved outline']], "
                                                             'settings.art_mode);',
                                                             '    const [artLabel, art] = '
                                                             "dropdown('Illustration style', [['original', "
                                                             "'Original'], ['outline', 'Saved outline'], "
                                                             "['colored', 'Colored work']], "
                                                             'settings.art_mode);'),
                                                            ('                if (imageScene && '
                                                             "settings.art_mode === 'original' && "
                                                             "selectedPage()?.source.kind === 'scene' &&\n"
                                                             '                    selectedPage().source.id '
                                                             '=== settings.art) coverImageDraft = '
                                                             'data.image;',
                                                             '                if (imageScene && '
                                                             "settings.art_mode === 'original') "
                                                             'coverImageDraft = '
                                                             "data.coverSources?.[settings.art] || '';"),
                                                            ('                if (settings.art_mode === '
                                                             "'outline') {",
                                                             '                if (settings.art_mode === '
                                                             "'outline' || settings.art_mode === 'colored') "
                                                             '{'),
                                                            ('                    coverImageDraft = '
                                                             'match?.outline_variants.find(item => item.id '
                                                             "=== match.active_outline)?.image || '';",
                                                             '                    coverImageDraft = '
                                                             'match?.outline_variants.find(item => item.id '
                                                             "=== match.active_outline)?.image || '';\n"
                                                             '                    if (settings.art_mode === '
                                                             "'colored' && "
                                                             'match?.color_layers?.[match.active_outline]?.image) '
                                                             '{\n'
                                                             '                        coloredArtwork(match, '
                                                             'true).then(result => { coverImageDraft=result; '
                                                             'renderCover(); });\n'
                                                             '                    }'),
                                                            ('    panel.append(templateLabel, imageLabel, '
                                                             'artLabel);',
                                                             "    const templateGrid = node('div', '', "
                                                             "'rr-cover-presets');\n"
                                                             '    for (const option of template.options) {\n'
                                                             "        const button = node('button', "
                                                             "option.textContent); button.type = 'button';\n"
                                                             "        button.setAttribute('aria-pressed', "
                                                             'String(settings.template === option.value));\n'
                                                             "        button.addEventListener('click', () => "
                                                             '{\n'
                                                             '            settings.template=option.value;\n'
                                                             '            const '
                                                             "palettes={kids:['#ffe6ad','#3b2b50','#ed6784'],relax:['#f5f0e2','#263a36','#8d9f88'],fantasy:['#302241','#f8eaca','#d7ad75'],premium:['#18232b','#f4e8d0','#bb975b'],splash:['#14243a','#f7f3e8','#e88950'],mosaic:['#1b2433','#fff7e2','#d5aa62'],half:['#f4f1e7','#242829','#df9a52']};\n"
                                                             '            if (palettes[option.value]) '
                                                             '[settings.ground,settings.ink,settings.accent]=palettes[option.value];\n'
                                                             '            coverDraft={...settings}; '
                                                             'renderCover(); renderPanel();\n'
                                                             '        });\n'
                                                             '        templateGrid.append(button);\n'
                                                             '    }\n'
                                                             '    panel.append(templateGrid, imageLabel, '
                                                             'artLabel);\n'
                                                             "    panel.append(actionButton('Import Book "
                                                             "Preview cover', 'cover-import-book', () => {\n"
                                                             '        try {\n'
                                                             '            const '
                                                             "saved=JSON.parse(host.localStorage.getItem('fable.book.cover.' "
                                                             "+ data.scope) || 'null');\n"
                                                             "            if (!saved) { message='No saved "
                                                             'Book Preview cover was found in this '
                                                             "browser.'; renderPanel(); return; }\n"
                                                             '            const '
                                                             "mapping={classic:'classic',storybook:'storybook',minimalist:'minimal',enchanted:'fantasy',noir:'premium',cinematic:'splash'};\n"
                                                             '            '
                                                             'settings.template=mapping[saved.template] || '
                                                             "'classic';\n"
                                                             '            settings.title=typeof saved.title '
                                                             "=== 'string' ? saved.title.slice(0,120) : '';\n"
                                                             '            settings.author=typeof '
                                                             "saved.author === 'string' ? "
                                                             "saved.author.slice(0,100) : '';\n"
                                                             '            settings.back=typeof saved.blurb '
                                                             "=== 'string' ? saved.blurb.slice(0,2000) : "
                                                             "'';\n"
                                                             '            const '
                                                             "bookPalettes={classic:['#18272b','#fae9c7','#bb975b'],storybook:['#f7e0b7','#4a2d24','#b96450'],minimalist:['#efede2','#242927','#777e70'],enchanted:['#302241','#f8eaca','#d7ad75'],cinematic:['#121b2a','#f3f6ff','#b9d1ef'],noir:['#201a24','#fff5e0','#cb4d44']};\n"
                                                             '            const '
                                                             'base=bookPalettes[saved.template];\n'
                                                             '            if (base) '
                                                             '[settings.ground,settings.ink,settings.accent]=base;\n'
                                                             '            const palette=saved.colors?.front '
                                                             '|| {};\n'
                                                             '            for (const key of '
                                                             "['ground','ink','accent']) if "
                                                             "(/^#[0-9a-f]{6}$/i.test(palette[key] || '')) "
                                                             'settings[key]=palette[key];\n'
                                                             '            const '
                                                             'imageSettings=saved.images?.front || {};\n'
                                                             '            for (const [source,dest,min,max] '
                                                             'of '
                                                             "[['focusX','crop_x',0,100],['focusY','crop_y',0,100],['zoom','crop_zoom',100,200]]) "
                                                             '{\n'
                                                             '                const '
                                                             'value=imageSettings[source]; if '
                                                             '(Number.isFinite(value)) '
                                                             'settings[dest]=Math.round(Math.max(min,Math.min(max,value)));\n'
                                                             '            }\n'
                                                             "            if (imageSettings.fit === 'fill') "
                                                             "settings.image_fit='cover';\n"
                                                             "            if (imageSettings.fit === 'fit') "
                                                             "settings.image_fit='contain';\n"
                                                             '            if '
                                                             "(['top','middle','bottom'].includes(saved.placement)) "
                                                             'settings.title_position=saved.placement;\n'
                                                             '            const scene=data.scenes.find(item '
                                                             '=> item.imageKey && item.imageKey === '
                                                             "saved.art) || (saved.art === 'auto' || "
                                                             "saved.art === 'first' ? "
                                                             'data.scenes.find(item=>item.illustrated) : '
                                                             'null);\n'
                                                             '            if (scene) { '
                                                             'settings.art=scene.id; '
                                                             "settings.art_mode='original'; "
                                                             'coverImageDraft=data.coverSources?.[scene.id] '
                                                             "|| ''; }\n"
                                                             '            coverDraft={...settings}; '
                                                             "coverView='front'; message='Book cover "
                                                             'imported. Review and save the coloring '
                                                             "cover.'; renderCover(); renderPanel();\n"
                                                             "        } catch (_) { message='Could not read "
                                                             "the Book Preview cover.'; renderPanel(); }\n"
                                                             '    }));\n'
                                                             '    for (const [key,label,min,max] of '
                                                             "[['crop_x','Horizontal crop (%)',0,100], "
                                                             "['crop_y','Vertical crop (%)',0,100], "
                                                             "['crop_zoom','Image zoom (%)',100,200], "
                                                             "['title_size','Title size (pt)',12,48]]) {\n"
                                                             "        const field=node('label',label); const "
                                                             "input=node('input'); input.type='number'; "
                                                             'input.min=String(min); input.max=String(max); '
                                                             'input.value=String(settings[key]); '
                                                             "input.setAttribute('aria-label',label);\n"
                                                             "        input.addEventListener('input', () => "
                                                             '{ if (!input.validity.valid || '
                                                             "input.value==='') return; "
                                                             'settings[key]=Number(input.value); '
                                                             'coverDraft={...settings}; renderCover(); });\n'
                                                             '        field.append(input); '
                                                             'panel.append(field);\n'
                                                             '    }\n'
                                                             '    for (const [key,label,choices] of '
                                                             "[['image_fit','Image "
                                                             "fit',[['contain','Fit'],['cover','Fill']]], "
                                                             "['title_position','Title "
                                                             "position',[['top','Top'],['middle','Middle'],['bottom','Bottom']]]]) "
                                                             '{\n'
                                                             '        const '
                                                             '[field,select]=dropdown(label,choices,settings[key]); '
                                                             "select.addEventListener('change',()=>{settings[key]=select.value;coverDraft={...settings};renderCover();}); "
                                                             'panel.append(field);\n'
                                                             '    }'),
                                                            ("        actionButton('Back cover', "
                                                             "'cover-back', () => { coverView = 'back'; "
                                                             'renderCover(); }),',
                                                             "        actionButton('Back cover', "
                                                             "'cover-back', () => { coverView = 'back'; "
                                                             'renderCover(); }),\n'
                                                             "        actionButton('Full wrap', "
                                                             "'cover-wrap', () => { coverView = 'wrap'; "
                                                             'renderCover(); }),'),
                                                            ('    paper.dataset.cover = settings.template;',
                                                             '    paper.dataset.cover = settings.template;\n'
                                                             '    '
                                                             'paper.dataset.titlePosition=settings.title_position;\n'
                                                             '    '
                                                             "paper.style.setProperty('--cover-title-size',settings.title_size+'px');"),
                                                            ('    const imageSrc = coverImageDraft !== null '
                                                             '? coverImageDraft : data.coverImage;',
                                                             '    let imageSrc = coverImageDraft !== null ? '
                                                             'coverImageDraft : data.coverImage;\n'
                                                             "    if (settings.art_mode === 'colored' && "
                                                             'coverImageDraft === null) {\n'
                                                             '        const selected = book.pages.find(item '
                                                             "=> item.source.kind === 'scene' && "
                                                             'item.source.id === settings.art && '
                                                             'item.active_outline);\n'
                                                             '        if (selected) {\n'
                                                             "            coverImageDraft = '';\n"
                                                             '            '
                                                             'coloredArtwork(selected,true).then(value => {\n'
                                                             '                if (activeBook()?.id === '
                                                             'book.id && coverView && coverImageDraft === '
                                                             "'') { coverImageDraft=value; renderCover(); }\n"
                                                             '            });\n'
                                                             '        }\n'
                                                             '    }'),
                                                            ("    if (coverView === 'front' && imageSrc) {",
                                                             "    if ((coverView === 'front' || coverView "
                                                             "=== 'wrap') && imageSrc) {"),
                                                            ('        visual.append(image);\n'
                                                             '    }\n'
                                                             "    const copy = node('div', coverView === "
                                                             "'back' ? settings.back : settings.author, "
                                                             "'rr-cover-copy', own);",
                                                             '        const '
                                                             "imageFrame=node('div','','rr-cover-art-stack',own);\n"
                                                             '        '
                                                             'image.style.objectFit=settings.image_fit; '
                                                             "image.style.objectPosition=settings.crop_x+'% "
                                                             "'+settings.crop_y+'%'; "
                                                             "image.style.transform='scale('+(settings.crop_zoom/100)+')'; "
                                                             "image.style.transformOrigin=settings.crop_x+'% "
                                                             "'+settings.crop_y+'%';\n"
                                                             '        imageFrame.append(image);\n'
                                                             '        visual.append(imageFrame);\n'
                                                             "        if (settings.template === 'half') {\n"
                                                             '            const match = book.pages.find(item '
                                                             "=> item.source.kind === 'scene' && "
                                                             'item.source.id === settings.art && '
                                                             'item.active_outline);\n'
                                                             '            const outline = '
                                                             'match?.outline_variants.find(item => item.id '
                                                             '=== match.active_outline)?.image;\n'
                                                             '            if (outline) {\n'
                                                             '                const '
                                                             "overlay=node('img','','rr-cover-half',own); "
                                                             "overlay.src=outline; overlay.alt='Outline "
                                                             "half';\n"
                                                             '                '
                                                             'overlay.style.objectFit=settings.image_fit; '
                                                             "overlay.style.objectPosition=settings.crop_x+'% "
                                                             "'+settings.crop_y+'%';\n"
                                                             '                '
                                                             'overlay.style.transform=image.style.transform; '
                                                             'overlay.style.transformOrigin=image.style.transformOrigin;\n'
                                                             '                imageFrame.append(overlay);\n'
                                                             '            }\n'
                                                             '        }\n'
                                                             "        if (settings.template === 'mosaic') {\n"
                                                             '            imageFrame.replaceChildren(); '
                                                             "imageFrame.classList.add('rr-cover-mosaic');\n"
                                                             '            const '
                                                             'scenes=book.pages.filter(item => '
                                                             "item.source.kind === 'scene' && "
                                                             'item.included);\n'
                                                             '            for (const item of '
                                                             'scenes.slice(0,4)) {\n'
                                                             '                const '
                                                             'source=data.coverSources?.[item.source.id] || '
                                                             'activeOutline(item);\n'
                                                             '                if (source) { const '
                                                             "tile=node('img','','',own); tile.src=source; "
                                                             "tile.alt=''; imageFrame.append(tile); }\n"
                                                             '            }\n'
                                                             '        }\n'
                                                             '    }\n'
                                                             "    const copy = node('div', coverView === "
                                                             "'back' ? settings.back : settings.author, "
                                                             "'rr-cover-copy', own);"),
                                                            ("    own.getElementById('story-excerpt').hidden "
                                                             '= true;\n'
                                                             '    '
                                                             "own.getElementById('page-number').textContent "
                                                             "= '';",
                                                             "    if (coverView === 'wrap') {\n"
                                                             '        companion.hidden=false; '
                                                             "paper.classList.add('has-companion');\n"
                                                             '        '
                                                             'companion.style.background=settings.ground; '
                                                             'companion.style.color=settings.ink; '
                                                             "companion.style.border='2px solid "
                                                             "'+settings.accent;\n"
                                                             '        const '
                                                             "text=own.getElementById('companion-text'); "
                                                             'text.hidden=false; '
                                                             "text.textContent=settings.back || 'Back "
                                                             "cover';\n"
                                                             '        '
                                                             "own.getElementById('companion-visual').hidden=true;\n"
                                                             '        '
                                                             "own.getElementById('companion-number').textContent='';\n"
                                                             '        resizePageMargins();\n'
                                                             "        const spine=own.createElement('div'); "
                                                             "spine.id='cover-spine-preview'; "
                                                             'spine.textContent=settings.title || '
                                                             'book.title;\n'
                                                             '        '
                                                             'spine.style.background=settings.ground; '
                                                             'spine.style.color=settings.ink; '
                                                             'spine.style.borderColor=settings.accent;\n'
                                                             '        const '
                                                             'dimensions=pageDimensions({...data.layoutDefaults,...(book.design '
                                                             '|| {})});\n'
                                                             '        spine.style.width=Math.max(2, '
                                                             'paper.getBoundingClientRect().width * '
                                                             'publicationOptions.spine / '
                                                             "dimensions.width)+'px';\n"
                                                             '        '
                                                             "spine.style.height=paper.getBoundingClientRect().height+'px';\n"
                                                             '        if (publicationOptions.spine < 5) '
                                                             "spine.textContent='';\n"
                                                             '        paper.before(spine);\n'
                                                             '    }\n'
                                                             "    own.getElementById('story-excerpt').hidden "
                                                             '= true;\n'
                                                             '    '
                                                             "own.getElementById('page-number').textContent "
                                                             "= '';"),
                                                            ("    own.getElementById('caption').textContent "
                                                             "= coverView === 'front' ? 'Front cover' : "
                                                             "'Back cover';",
                                                             "    own.getElementById('caption').textContent "
                                                             "= coverView === 'wrap' ? 'Full wrap · spine "
                                                             "set in Publish' : coverView === 'front' ? "
                                                             "'Front cover' : 'Back cover';"),
                                                            ('function renderCover() {\n'
                                                             '    if (!coverView || !activeBook()) return;',
                                                             'function renderCover() {\n'
                                                             '    '
                                                             "own.getElementById('cover-spine-preview')?.remove();\n"
                                                             '    if (!coverView || !activeBook()) return;'),
                                                            ('    '
                                                             "own.getElementById('paper').removeAttribute('data-cover');",
                                                             '    '
                                                             "own.getElementById('cover-spine-preview')?.remove();\n"
                                                             '    '
                                                             "own.getElementById('paper').removeAttribute('data-cover');"),
                                                            ("    if (cover.art_mode === 'outline') {",
                                                             "    if (cover.art_mode === 'outline' || "
                                                             "cover.art_mode === 'colored') {"),
                                                            ('        return page ? activeOutline(page) : '
                                                             "'';",
                                                             "        return cover.art_mode === 'colored' && "
                                                             'publication.coverColored ? '
                                                             'publication.coverColored : page ? '
                                                             "activeOutline(page) : '';"),
                                                            ("    if (mode === 'quality') {",
                                                             '    const cover=activeBook()?.cover || {};\n'
                                                             "    if (cover.art_mode === 'colored') {\n"
                                                             '        const '
                                                             'selected=activeBook().pages.find(item => '
                                                             "item.source.kind === 'scene' && item.source.id "
                                                             '=== cover.art && item.active_outline);\n'
                                                             '        publication.coverColored=selected ? '
                                                             "await coloredArtwork(selected,true) : '';\n"
                                                             '    }\n'
                                                             "    if (mode === 'quality') {"),
                                                            ('        if (image) {\n'
                                                             "            if (cover.template === 'outline') "
                                                             "image.style.filter='grayscale(1)';",
                                                             '        if (image) {\n'
                                                             '            '
                                                             'image.style.objectFit=cover.image_fit || '
                                                             "'contain'; "
                                                             'image.style.objectPosition=(cover.crop_x ?? '
                                                             "50)+'% '+(cover.crop_y ?? 50)+'%'; "
                                                             "image.style.transform='scale('+((cover.crop_zoom "
                                                             "?? 100)/100)+')'; "
                                                             'image.style.transformOrigin=(cover.crop_x ?? '
                                                             "50)+'% '+(cover.crop_y ?? 50)+'%';\n"
                                                             "            if (cover.template === 'outline') "
                                                             "image.style.filter='grayscale(1)';"),
                                                            ('            element.append(image);\n'
                                                             '        } else '
                                                             "element.append(node('div','','color-cover-spacer',own));",
                                                             "            if (cover.template === 'half') {\n"
                                                             '                const '
                                                             "frame=node('div','','color-cover-half-frame',own);\n"
                                                             '                frame.append(image);\n'
                                                             '                const '
                                                             'matched=book.pages.find(item => '
                                                             "item.source.kind === 'scene' && item.source.id "
                                                             '=== cover.art && item.active_outline);\n'
                                                             '                const '
                                                             'overlay=printImage(matched ? '
                                                             "activeOutline(matched) : '', 'Outline "
                                                             "half','color-cover-half-overlay');\n"
                                                             '                if (overlay) {\n'
                                                             '                    '
                                                             'overlay.style.objectFit=cover.image_fit || '
                                                             "'contain';\n"
                                                             '                    '
                                                             'overlay.style.objectPosition=(cover.crop_x ?? '
                                                             "50)+'% '+(cover.crop_y ?? 50)+'%';\n"
                                                             '                    '
                                                             "overlay.style.transform='scale('+((cover.crop_zoom "
                                                             "?? 100)/100)+')';\n"
                                                             '                    '
                                                             'overlay.style.transformOrigin=(cover.crop_x ?? '
                                                             "50)+'% '+(cover.crop_y ?? 50)+'%';\n"
                                                             '                    frame.append(overlay);\n'
                                                             '                }\n'
                                                             '                element.append(frame);\n'
                                                             '            } else if (cover.template === '
                                                             "'mosaic') {\n"
                                                             '                const '
                                                             "frame=node('div','','color-cover-mosaic',own);\n"
                                                             '                for (const item of '
                                                             "book.pages.filter(entry=>entry.source.kind==='scene' "
                                                             '&& entry.included).slice(0,4)) {\n'
                                                             '                    const '
                                                             'tile=printImage(publication.images[item.source.id] '
                                                             '|| activeOutline(item),item.title);\n'
                                                             '                    if (tile) '
                                                             'frame.append(tile);\n'
                                                             '                }\n'
                                                             '                element.append(frame);\n'
                                                             '            } else element.append(image);\n'
                                                             '        } else '
                                                             "element.append(node('div','','color-cover-spacer',own));"),
                                                            ("    const title=node('h1', cover.title || "
                                                             "book.title, '', own);\n"
                                                             '    element.append(title);',
                                                             "    const title=node('h1', cover.title || "
                                                             "book.title, '', own);\n"
                                                             '    title.style.fontSize=(cover.title_size ?? '
                                                             "24)+'pt';\n"
                                                             '    '
                                                             'element.dataset.coverTemplate=cover.template '
                                                             "|| 'classic';\n"
                                                             '    '
                                                             'element.dataset.titlePosition=cover.title_position '
                                                             "|| 'top';\n"
                                                             '    element.append(title);')],
 'src/fable_realm/ui/coloring_book_page.py': [('            "illustrated": scene.illustration_id is not '
                                               'None,',
                                               '            "illustrated": scene.illustration_id is not '
                                               'None, "imageKey": f"scene-art-{scene.illustration_id}" if '
                                               'scene.illustration_id is not None else "",'),
                                              ('    cover_image = ""\n    following = None',
                                               '    cover_image = ""\n'
                                               '    cover_sources = {}\n'
                                               '    following = None'),
                                              ('    difficulty = current_page.get("difficulty")',
                                               '    # Reload session previews when a scene points to a '
                                               'different illustration.\n'
                                               '    cover_cache = '
                                               'st.session_state.setdefault(f"coloring_cover_thumbnails_{scope}", '
                                               '{})\n'
                                               '    for scene_id, scene in scene_objects.items():\n'
                                               '        if getattr(scene, "illustration_id", None) is not '
                                               'None:\n'
                                               '            try:\n'
                                               '                cache_key = (scene_id, '
                                               'str(scene.illustration_id))\n'
                                               '                if cache_key not in cover_cache:\n'
                                               '                    cover_cache[cache_key] = '
                                               '_book_image(load_image(scene), max_size=(700, 700))\n'
                                               '                cover_sources[scene_id] = '
                                               'cover_cache[cache_key]\n'
                                               '            except Exception:\n'
                                               '                logging.getLogger(__name__).exception("Could '
                                               'not load a cover thumbnail")\n'
                                               '\n'
                                               '    difficulty = current_page.get("difficulty")'),
                                              ('            sourceText=source_text, following=following, '
                                               'layoutDefaults=LAYOUT_DEFAULTS,',
                                               '            sourceText=source_text, following=following, '
                                               'layoutDefaults=LAYOUT_DEFAULTS, '
                                               'coverSources=cover_sources,')]}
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
    backup=root / datetime.now().strftime("reading_room_10r_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Coloring Book 10R.1 + 10R.2. Kopia:",backup)

if __name__=="__main__":
    main()

