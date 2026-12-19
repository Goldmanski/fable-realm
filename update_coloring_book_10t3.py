"""Fable Realm - Coloring Book 10T.3."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/application/coloring_book_state.py': [('    if operation == "library_open":',
                                                         '    if operation == "library_metadata":\n'
                                                         '        book = next((entry for entry in books if '
                                                         'entry["id"] == action.get("book")), None)\n'
                                                         '        page = next((entry for entry in '
                                                         'book.get("pages", []) if entry["id"] == '
                                                         'action.get("page")), None) if book else None\n'
                                                         '        variant = action.get("variant")\n'
                                                         '        if not page or not any(item.get("id") == '
                                                         'variant for item in page.get("outline_variants", '
                                                         '[])) or not (page.get("color_layers") or '
                                                         '{}).get(variant, {}).get("image"):\n'
                                                         '            raise ValueError("This saved work is '
                                                         'unavailable.")\n'
                                                         '        name, favorite = action.get("name"), '
                                                         'action.get("favorite")\n'
                                                         '        if not isinstance(name, str) or len(name) '
                                                         '> 80 or not isinstance(favorite, bool):\n'
                                                         '            raise ValueError("Invalid work name or '
                                                         'favorite setting.")\n'
                                                         '        page.setdefault("work_metadata", '
                                                         '{})[variant] = {"name": name.strip(), "favorite": '
                                                         'favorite}\n'
                                                         '        return updated\n'
                                                         '\n'
                                                         '    if operation == "library_open":')],
 'src/fable_realm/application/coloring_work_library.py': [("            if source.get('kind') != 'scene':\n"
                                                           '                continue',
                                                           "            if source.get('kind') not in "
                                                           "('scene', 'character', 'location', 'artifact', "
                                                           "'import'):\n"
                                                           '                continue'),
                                                          ('                '
                                                           "result.setdefault(str(source.get('id')), "
                                                           '[]).append({',
                                                           "                group = str(source.get('id')) if "
                                                           "source.get('kind') == 'scene' else "
                                                           "str(source.get('kind')) + ':' + "
                                                           "str(source.get('id'))\n"
                                                           '                metadata = '
                                                           "(page.get('work_metadata') or "
                                                           '{}).get(variant_id) or {}\n'
                                                           '                result.setdefault(group, '
                                                           '[]).append({'),
                                                          ("                    'id': key, 'label': "
                                                           "str(book.get('title') or 'Coloring book')[:100] "
                                                           "+ ' · ' + str(page.get('title') or "
                                                           "'Page')[:100],",
                                                           "                    'id': key, 'label': "
                                                           "str(metadata.get('name') or page.get('title') or "
                                                           "'Page')[:80] + ' · ' + str(book.get('title') or "
                                                           "'Coloring book')[:100],"),
                                                          ('len(value) > 11_200_000',
                                                           'len(value) > 14_000_000')],
 'src/fable_realm/ui/assets/interface/book_preview.html': [('// Templates share the editable elements, and '
                                                            'give each side its own composition.',
                                                            '// Reuse project coloring works in both scene '
                                                            'art and the cover editor.\n'
                                                            'for (const work of book.coloredLibrary || []) '
                                                            '{\n'
                                                            '    if (work?.id && work?.image) '
                                                            "artChoices.set('colored:' + work.id, "
                                                            'work.image);\n'
                                                            '}\n'
                                                            '// Templates share the editable elements, and '
                                                            'give each side its own composition.'),
                                                           ('let selectedArt = artScenes.find(({scene}) => '
                                                            'scene.image || '
                                                            'scene.coloredWorks?.length)?.scene.sceneKey;',
                                                            'let selectedArt = artScenes.find(({scene}) => '
                                                            'scene.image || scene.coloredWorks?.length || '
                                                            'book.coloredLibrary?.length)?.scene.sceneKey;'),
                                                           ('        const work = (scene.coloredWorks || '
                                                            '[]).find(item => item.id === key);',
                                                            '        const work = (book.coloredLibrary || '
                                                            'scene.coloredWorks || []).find(item => item.id '
                                                            '=== key);'),
                                                           ('    const options = artScenes.filter(({scene}) '
                                                            '=> scene.originalImage || '
                                                            'scene.coloredWorks?.length);',
                                                            '    const options = artScenes.filter(({scene}) '
                                                            '=> scene.originalImage || '
                                                            'scene.coloredWorks?.length || '
                                                            'book.coloredLibrary?.length);'),
                                                           ('        for (const work of scene.coloredWorks '
                                                            '|| []) {',
                                                            '        for (const work of book.coloredLibrary '
                                                            '|| scene.coloredWorks || []) {'),
                                                           ('if (draftKey) checkpointEdit();\n'
                                                            "editionEvent('request', {});",
                                                            '// Apply an explicit gallery selection only '
                                                            'when the work and target still belong to this '
                                                            'project.\n'
                                                            'try {\n'
                                                            '    const '
                                                            "transferKey='fable.coloring.to-book.'+book.storageScope;\n"
                                                            '    const '
                                                            'transfer=JSON.parse(localStorage.getItem(transferKey) '
                                                            "|| 'null');\n"
                                                            '    const work=(book.coloredLibrary || '
                                                            '[]).find(item=>item.id===transfer?.work);\n'
                                                            '    if (!book.frozen && work) {\n'
                                                            "        if (transfer.action==='scene') {\n"
                                                            '            const '
                                                            "scene=artByKey.get('scene-'+transfer.scene);\n"
                                                            '            if (scene) { '
                                                            'selectedArt=scene.sceneKey; '
                                                            'updateSceneArt(scene,{source:work.id},true); '
                                                            'localStorage.removeItem(transferKey); }\n'
                                                            "        } else if (transfer.action==='cover') "
                                                            '{\n'
                                                            "            const source='colored:'+work.id;\n"
                                                            '            '
                                                            "updateCover({art:source,images:{...coverDesign.images,front:{...coverDesign.images.front,source}}},'front',true);\n"
                                                            '            '
                                                            'localStorage.removeItem(transferKey);\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '} catch (_) { /* The saved project remains '
                                                            'usable if browser storage is unavailable. */ }\n'
                                                            'if (draftKey) checkpointEdit();\n'
                                                            "editionEvent('request', {});")],
 'src/fable_realm/ui/assets/interface/coloring_book_layout.html': [('</style>',
                                                                    '.rr-gallery-tabs '
                                                                    '{display:flex;gap:4px;padding:6px;}\n'
                                                                    '.rr-gallery-tabs '
                                                                    'button[aria-pressed="true"] '
                                                                    '{background:#263779;color:#fff;}\n'
                                                                    '.rr-colored-library '
                                                                    '{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:8px;}\n'
                                                                    '.rr-colored-card {min-width:0;}\n'
                                                                    '</style>')],
 'src/fable_realm/ui/book_preview.py': [('    chapters = []\n    images = {}',
                                         '    all_colored_works = []\n'
                                         '    for items in colored_works.values():\n'
                                         '        all_colored_works.extend(items)\n'
                                         '\n'
                                         '    chapters = []\n'
                                         '    images = {}'),
                                        ('            "coloredWorks": colored_works.get(str(scene.id), []),',
                                         '            "coloredWorks": [],'),
                                        ('    live_book = {"title": title, "author": name, "cover": cover, '
                                         '"chapters": chapters, "coloredWorksOmitted": omitted}',
                                         '    live_book = {"title": title, "author": name, "cover": cover, '
                                         '"chapters": chapters, "coloredWorksOmitted": omitted, '
                                         '"coloredLibrary": all_colored_works}'),
                                        ('            + _cover_designer(active_chapters) + '
                                         'read_ui_asset("book_publishing.html")',
                                         '            + _cover_designer(active_chapters, '
                                         'book_data.get("coloredLibrary", [])) + '
                                         'read_ui_asset("book_publishing.html")'),
                                        ('def _cover_designer(chapters):',
                                         'def _cover_designer(chapters, colored_library=None):'),
                                        ('    template = read_ui_asset("cover_designer.html")',
                                         '    for work in colored_library or []:\n'
                                         "        key = 'colored:' + work['id']\n"
                                         "        choices.append(f'<option "
                                         'value="{escape(key)}">{escape("Colored · " + '
                                         'work["label"])}</option>\')\n'
                                         '    template = read_ui_asset("cover_designer.html")')],
 'src/fable_realm/ui/coloring_book_frontend/workspace.js': [('function coloredLibrary() {\n'
                                                             "    const sectionNode = section('Colored works "
                                                             "library');\n"
                                                             '    const entries = [];\n'
                                                             '    for (const book of data.state.books || []) '
                                                             'for (const page of book.pages || []) {\n'
                                                             '        const variants = new '
                                                             'Map((page.outline_variants || []).map(item => '
                                                             '[item.id, item]));\n'
                                                             '        for (const [id, layer] of '
                                                             'Object.entries(page.color_layers || {})) {\n'
                                                             '            const outline = variants.get(id);\n'
                                                             '            if (outline?.image && '
                                                             'layer?.image) entries.push({book, page, '
                                                             'outline, layer, id});\n'
                                                             '        }\n'
                                                             '    }\n'
                                                             '    if (!entries.length) {\n'
                                                             "        sectionNode.append(node('p', 'Saved "
                                                             'coloring works from this story will appear '
                                                             "here.'));\n"
                                                             '        return sectionNode;\n'
                                                             '    }\n'
                                                             '    entries.sort((a, b) => '
                                                             'String(b.layer.updated_at || '
                                                             "'').localeCompare(String(a.layer.updated_at || "
                                                             "'')));\n"
                                                             "    sectionNode.append(node('p', "
                                                             "entries.length + ' saved work(s) in this "
                                                             "story.'));\n"
                                                             "    const list = node('div', '', "
                                                             "'rr-colored-library');\n"
                                                             '    for (const item of entries.slice(0, 100)) '
                                                             '{\n'
                                                             "        const card = node('article', '', "
                                                             "'rr-colored-card');\n"
                                                             "        const image = node('div', '', "
                                                             "'rr-colored-thumb');\n"
                                                             "        const base = node('img'); base.src = "
                                                             "item.layer.image; base.alt = '';\n"
                                                             "        const line = node('img'); line.src = "
                                                             "item.outline.image; line.alt = '';\n"
                                                             '        image.append(base, line);\n'
                                                             "        card.append(image, node('strong', "
                                                             "item.page.title || 'Untitled page'), "
                                                             "node('small', item.book.title || 'Coloring "
                                                             "book'));\n"
                                                             "        card.append(actionButton('Open work', "
                                                             "'library-open', () => request('library_open', "
                                                             '{\n'
                                                             '            book: item.book.id, page: '
                                                             'item.page.id, variant: item.id,\n'
                                                             '        })));\n'
                                                             '        list.append(card);\n'
                                                             '    }\n'
                                                             '    sectionNode.append(list);\n'
                                                             '    if (entries.length > 100) '
                                                             "sectionNode.append(node('p', 'Showing the 100 "
                                                             "most recently saved works.'));\n"
                                                             '    return sectionNode;\n'
                                                             '}\n',
                                                             "let galleryQuery = '';\n"
                                                             "let galleryFilter = 'all';\n"
                                                             "let galleryTarget = '';\n"
                                                             'let galleryPage = 0;\n'
                                                             'const gallerySelected = new Set();\n'
                                                             "let colorWorkspaceTab = 'studio';\n"
                                                             'let galleryOpening = null;\n'
                                                             '\n'
                                                             'function galleryItems() {\n'
                                                             '    const result = [];\n'
                                                             '    for (const book of data.state.books || []) '
                                                             'for (const page of book.pages || []) {\n'
                                                             '        const variants = new '
                                                             'Map((page.outline_variants || []).map(item => '
                                                             '[item.id, item]));\n'
                                                             '        for (const [id, layer] of '
                                                             'Object.entries(page.color_layers || {})) {\n'
                                                             '            const outline = variants.get(id);\n'
                                                             '            if (!outline?.image || '
                                                             '!layer?.image) continue;\n'
                                                             '            const meta = '
                                                             'page.work_metadata?.[id] || {};\n'
                                                             '            '
                                                             "result.push({book,page,outline,layer,id,meta,key:book.id+':'+page.id+':'+id});\n"
                                                             '        }\n'
                                                             '    }\n'
                                                             '    return '
                                                             'result.sort((a,b)=>String(b.layer.updated_at '
                                                             "|| '').localeCompare(String(a.layer.updated_at "
                                                             "|| '')));\n"
                                                             '}\n'
                                                             'function galleryArtwork(item, layer = '
                                                             'item.layer) {\n'
                                                             '    const '
                                                             'proxy={...item.page,active_outline:item.id,color_layers:{...item.page.color_layers,[item.id]:layer}};\n'
                                                             '    return coloredArtwork(proxy,true);\n'
                                                             '}\n'
                                                             'function galleryTransfer(item, action) {\n'
                                                             '    if (pending || colorSaving) { '
                                                             "setColorStatus('Wait until the current save "
                                                             "finishes.'); return; }\n"
                                                             '    if (colorSession?.dirty && '
                                                             "!host.confirm('This coloring has unsaved "
                                                             "changes. Continue without saving?')) return;\n"
                                                             "    if (action === 'scene' && !galleryTarget) "
                                                             "{ setColorStatus('Choose a target scene "
                                                             "first.'); return; }\n"
                                                             '    try {\n'
                                                             '        '
                                                             "host.localStorage.setItem('fable.coloring.to-book.'+data.scope,JSON.stringify({action, "
                                                             'work:item.key, scene:galleryTarget}));\n'
                                                             "    } catch (_) { setColorStatus('Could not "
                                                             "transfer this work in this browser.'); return; "
                                                             '}\n'
                                                             '    const '
                                                             "popover=shell.querySelector('.st-key-rr_header "
                                                             '[data-testid="stPopoverButton"]\');\n'
                                                             "    if (!popover) { setColorStatus('Work "
                                                             "selected. Switch to Book Preview to finish.'); "
                                                             'return; }\n'
                                                             '    popover.click();\n'
                                                             '    let attempts=0;\n'
                                                             '    const open=()=>{\n'
                                                             '        const '
                                                             "button=shell.querySelector('.st-key-rr_mode_book "
                                                             "button');\n"
                                                             '        if (button && !button.disabled) { '
                                                             'button.click(); return; }\n'
                                                             '        if (++attempts < 20) '
                                                             'setTimeout(open,100);\n'
                                                             "        else setColorStatus('Work selected. "
                                                             "Switch to Book Preview to finish.');\n"
                                                             '    };\n'
                                                             '    setTimeout(open,100);\n'
                                                             '}\n'
                                                             'async function downloadGalleryWork(item, '
                                                             "layer=item.layer, name='') {\n"
                                                             '    try {\n'
                                                             '        const image=await '
                                                             'galleryArtwork(item,layer);\n'
                                                             '        downloadBlob(new '
                                                             "Blob([dataUrlBytes(image)],{type:'image/png'}),safeFilename(name "
                                                             '|| item.meta.name || '
                                                             "item.page.title)+'.png');\n"
                                                             "    } catch (_) { setColorStatus('Could not "
                                                             "create the PNG.'); }\n"
                                                             '}\n'
                                                             'async function printGalleryAlbum(items) {\n'
                                                             '    try {\n'
                                                             '        if (!items.length) { '
                                                             "setColorStatus('Select works for the album.'); "
                                                             'return; }\n'
                                                             '        if (items.length > 50) { '
                                                             "setColorStatus('Select at most 50 works per "
                                                             "album.'); return; }\n"
                                                             '        const '
                                                             "root=own.getElementById('color-print-root'); "
                                                             'const '
                                                             "style=own.getElementById('color-print-size');\n"
                                                             '        root.replaceChildren(); const '
                                                             'rules=[];\n'
                                                             '        for (const [index,item] of '
                                                             'items.entries()) {\n'
                                                             '            const '
                                                             "sheet=physicalSheet({...data.layoutDefaults,format:'a4',orientation:'portrait',title:true},index+1);\n"
                                                             '            '
                                                             "sheet.inner.append(node('h1',item.meta.name || "
                                                             "item.page.title,'',own));\n"
                                                             '            const '
                                                             "art=node('div','','color-print-art',own);\n"
                                                             '            const image=printImage(await '
                                                             'galleryArtwork(item),item.meta.name || '
                                                             'item.page.title);\n'
                                                             '            if (image) art.append(image);\n'
                                                             '            sheet.inner.append(art);\n'
                                                             "            const name='gallery_sheet_'+index; "
                                                             "sheet.element.style.width=sheet.width+'mm'; "
                                                             "sheet.element.style.height=sheet.height+'mm'; "
                                                             'sheet.element.style.page=name;\n'
                                                             "            rules.push('@page '+name+' { "
                                                             "size:'+sheet.width+'mm '+sheet.height+'mm; "
                                                             "margin:0; }'); root.append(sheet.element);\n"
                                                             '        }\n'
                                                             "        style.textContent=rules.join('\\n');\n"
                                                             '        await '
                                                             "Promise.all(Array.from(root.querySelectorAll('img'),image=>image.decode()));\n"
                                                             '        if (own.fonts) await own.fonts.ready;\n'
                                                             "        own.title='Colored works album'; "
                                                             'window.print();\n'
                                                             "        setColorStatus('Choose Save as PDF in "
                                                             "the print dialog.');\n"
                                                             "    } catch (_) { setColorStatus('Could not "
                                                             "prepare the album.'); }\n"
                                                             '}\n'
                                                             'function coloredLibrary() {\n'
                                                             "    const sectionNode=section('My Gallery'); "
                                                             'const items=galleryItems();\n'
                                                             '    const '
                                                             "status=node('p',colorStatus,'rr-coloring-status'); "
                                                             "status.setAttribute('role','status'); "
                                                             'sectionNode.append(status);\n'
                                                             '    if (!items.length) { '
                                                             "sectionNode.append(node('p','Save a coloring "
                                                             "to add it to the gallery.')); return "
                                                             'sectionNode; }\n'
                                                             "    const search=node('input'); "
                                                             "search.type='search'; "
                                                             "search.placeholder='Search works'; "
                                                             'search.value=galleryQuery; '
                                                             "search.setAttribute('aria-label','Search "
                                                             "gallery');\n"
                                                             '    '
                                                             "search.addEventListener('change',()=>{galleryQuery=search.value;galleryPage=0;renderColorPanel();});\n"
                                                             '    '
                                                             "search.addEventListener('keydown',event=>{if(event.key==='Enter'){galleryQuery=search.value;galleryPage=0;renderColorPanel();}});\n"
                                                             '    const '
                                                             "[filterLabel,filter]=dropdown('Filter',[['all','All "
                                                             "works'],['favorite','Favorites'],['scene','Scenes'],['character','Characters'],['location','Locations'],['artifact','Artifacts'],['import','Imported']],galleryFilter);\n"
                                                             '    '
                                                             "filter.addEventListener('change',()=>{galleryFilter=filter.value;galleryPage=0;renderColorPanel();});\n"
                                                             '    const '
                                                             "scenes=data.scenes.map(scene=>[scene.id,scene.chapter+' "
                                                             "· '+scene.title]);\n"
                                                             '    if '
                                                             '(!scenes.some(([id])=>id===galleryTarget)) '
                                                             "galleryTarget=scenes[0]?.[0] || '';\n"
                                                             '    const '
                                                             "[sceneLabel,sceneSelect]=dropdown('Target "
                                                             'scene in Book '
                                                             "Designer',scenes,galleryTarget);\n"
                                                             '    '
                                                             "sceneSelect.disabled=!scenes.length;sceneSelect.addEventListener('change',()=>{galleryTarget=sceneSelect.value;});\n"
                                                             '    '
                                                             'sectionNode.append(search,filterLabel,sceneLabel);\n'
                                                             '    const filtered=items.filter(item=>{\n'
                                                             '        const text=(item.meta.name || '
                                                             "item.page.title)+' '+item.book.title+' "
                                                             "'+item.page.source.kind;\n"
                                                             '        return '
                                                             'text.toLocaleLowerCase().includes(galleryQuery.toLocaleLowerCase()) '
                                                             "&& (galleryFilter==='all' || "
                                                             "(galleryFilter==='favorite' ? "
                                                             'item.meta.favorite : '
                                                             'item.page.source.kind===galleryFilter));\n'
                                                             '    });\n'
                                                             '    const '
                                                             'maxPage=Math.max(0,Math.ceil(filtered.length/24)-1);galleryPage=Math.min(galleryPage,maxPage);\n'
                                                             '    '
                                                             "sectionNode.append(node('p',filtered.length+' "
                                                             "works · '+gallerySelected.size+' selected'));\n"
                                                             '    const '
                                                             "actions=node('div','','rr-coloring-actions');\n"
                                                             "    actions.append(actionButton('Select "
                                                             "visible','gallery-select-visible',()=>{for(const "
                                                             'item of '
                                                             'filtered.slice(galleryPage*24,galleryPage*24+24)) '
                                                             'gallerySelected.add(item.key);renderColorPanel();}));\n'
                                                             "    actions.append(actionButton('Clear "
                                                             "selection','gallery-clear',()=>{gallerySelected.clear();renderColorPanel();}));\n"
                                                             "    actions.append(actionButton('Album "
                                                             "PDF','gallery-album',()=>printGalleryAlbum(items.filter(item=>gallerySelected.has(item.key)))));\n"
                                                             '    sectionNode.append(actions);\n'
                                                             '    const '
                                                             "list=node('div','','rr-colored-library');\n"
                                                             '    for(const item of '
                                                             'filtered.slice(galleryPage*24,galleryPage*24+24)) '
                                                             '{\n'
                                                             '        const '
                                                             "card=node('article','','rr-colored-card');\n"
                                                             '        const '
                                                             "image=node('div','','rr-colored-thumb');const "
                                                             "base=node('img');base.src=item.layer.image;base.alt='';base.loading='lazy';const "
                                                             "line=node('img');line.src=item.outline.image;line.alt='';line.loading='lazy';image.append(base,line);\n"
                                                             '        const '
                                                             "select=node('input');select.type='checkbox';select.checked=gallerySelected.has(item.key);select.setAttribute('aria-label','Select "
                                                             "'+(item.meta.name || item.page.title));\n"
                                                             '        '
                                                             "select.addEventListener('change',()=>{if(select.checked)gallerySelected.add(item.key);else "
                                                             'gallerySelected.delete(item.key);});\n'
                                                             "        const label=node('label','Select for "
                                                             "album');label.prepend(select);\n"
                                                             '        '
                                                             "card.append(image,node('strong',item.meta.name "
                                                             '|| '
                                                             "item.page.title),node('small',item.book.title+' "
                                                             "· '+item.page.source.kind),label);\n"
                                                             '        const '
                                                             'invoke=(op,fields={})=>request(op,{book:item.book.id,page:item.page.id,variant:item.id,...fields});\n'
                                                             '        '
                                                             'card.append(actionButton(item.meta.favorite ? '
                                                             "'★ Favorite' : '☆ "
                                                             "Favorite','gallery-favorite',()=>invoke('library_metadata',{name:item.meta.name "
                                                             "|| '',favorite:!item.meta.favorite})));\n"
                                                             '        '
                                                             "card.append(actionButton('Rename','gallery-rename',()=>{const "
                                                             "name=host.prompt('Work name',item.meta.name || "
                                                             'item.page.title);if(name!==null) '
                                                             "invoke('library_metadata',{name:name.trim().slice(0,80),favorite:Boolean(item.meta.favorite)});}));\n"
                                                             "        card.append(actionButton('Continue "
                                                             "coloring','library-open',()=>{\n"
                                                             '            if (pending || colorSaving) { '
                                                             "setColorStatus('Wait until the current save "
                                                             "finishes.'); return; }\n"
                                                             "            invoke('library_open');\n"
                                                             '            if (pending) '
                                                             'galleryOpening={request:pending,page:item.page.id,variant:item.id};\n'
                                                             '        }));\n'
                                                             "        card.append(actionButton('Download "
                                                             "PNG','gallery-download',()=>downloadGalleryWork(item)));\n"
                                                             "        card.append(actionButton('Use in Book "
                                                             "Designer','gallery-book',()=>galleryTransfer(item,'scene'),!scenes.length));\n"
                                                             "        card.append(actionButton('Use as "
                                                             "cover','gallery-cover',()=>galleryTransfer(item,'cover')));\n"
                                                             '        const '
                                                             'versions=item.page.color_versions?.[item.id] '
                                                             '|| [];\n'
                                                             '        if(versions.length) {\n'
                                                             '            const '
                                                             "details=node('details');details.append(node('summary','Versions "
                                                             "('+versions.length+')'));\n"
                                                             '            for(const version of versions) {\n'
                                                             '                const '
                                                             "row=node('div');row.append(node('span',version.name));\n"
                                                             '                '
                                                             "row.append(actionButton('Download "
                                                             "version','gallery-version-download',()=>downloadGalleryWork(item,version,version.name)));\n"
                                                             '                details.append(row);\n'
                                                             '            }\n'
                                                             '            '
                                                             "details.append(node('small','Continue coloring "
                                                             "to restore a version.')); "
                                                             'card.append(details);\n'
                                                             '        }\n'
                                                             '        list.append(card);\n'
                                                             '    }\n'
                                                             '    sectionNode.append(list);\n'
                                                             '    if(maxPage){const '
                                                             "nav=node('div','','rr-coloring-actions');nav.append(actionButton('Previous','gallery-previous',()=>{galleryPage--;renderColorPanel();},galleryPage===0),node('span',(galleryPage+1)+' "
                                                             '/ '
                                                             "'+(maxPage+1)),actionButton('Next','gallery-next',()=>{galleryPage++;renderColorPanel();},galleryPage===maxPage));sectionNode.append(nav);}\n"
                                                             '    return sectionNode;\n'
                                                             '}'),
                                                            ("        panel.append(node('p', 'Select a page "
                                                             "with a saved outline to start coloring.'), "
                                                             'coloredLibrary());',
                                                             "        panel.append(node('p', 'Select a page "
                                                             "with a saved outline to start coloring.'));"),
                                                            ('    panel.append(status, coloredLibrary());\n'
                                                             '    return panel;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function renderColorPanel()',
                                                             '    panel.append(status);\n'
                                                             '    return panel;\n'
                                                             '}\n'
                                                             '\n'
                                                             'function renderColorPanel()'),
                                                            ('    target.replaceChildren(coloringPanel());',
                                                             '    const '
                                                             "nav=node('nav','','rr-gallery-tabs');\n"
                                                             '    for (const [value,label] of '
                                                             "[['studio','STUDIO'],['gallery','MY "
                                                             "GALLERY']]) {\n"
                                                             "        const button=node('button',label); "
                                                             "button.type='button';button.setAttribute('aria-pressed',String(colorWorkspaceTab===value));\n"
                                                             '        '
                                                             "button.addEventListener('click',()=>{colorWorkspaceTab=value;renderColorPanel();});nav.append(button);\n"
                                                             '    }\n'
                                                             '    target.replaceChildren(nav, '
                                                             "colorWorkspaceTab==='gallery' ? "
                                                             'coloredLibrary() : coloringPanel());'),
                                                            ('    if (pending && data.ack === pending) {\n'
                                                             "        if (lastControl === 'color-save') {",
                                                             '    let openGalleryWork = false;\n'
                                                             '    if (pending && data.ack === pending && '
                                                             'galleryOpening?.request === pending) {\n'
                                                             '        openGalleryWork = !data.message && '
                                                             'selectedPage()?.id === galleryOpening.page && '
                                                             'selectedPage()?.active_outline === '
                                                             'galleryOpening.variant;\n'
                                                             '        galleryOpening = null;\n'
                                                             '        if (openGalleryWork) colorWorkspaceTab '
                                                             "= 'studio';\n"
                                                             '    }\n'
                                                             '    if (pending && data.ack === pending) {\n'
                                                             "        if (lastControl === 'color-save') {"),
                                                            ('    renderColorPanel();\n'
                                                             '    renderPublishingPanel();\n'
                                                             '    const exportRequest = '
                                                             'host.__colorPublication;',
                                                             '    renderColorPanel();\n'
                                                             '    renderPublishingPanel();\n'
                                                             '    if (openGalleryWork) {\n'
                                                             '        colorMode=true;\n'
                                                             '        '
                                                             'openColorCanvas().catch(error=>setColorStatus(error.message));\n'
                                                             '    }\n'
                                                             '    const exportRequest = '
                                                             'host.__colorPublication;')]}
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
    backup=root / datetime.now().strftime("reading_room_10t3_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Coloring Book 10T.3. Kopia:",backup)

if __name__=="__main__":
    main()

