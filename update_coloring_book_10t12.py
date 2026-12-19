"""Fable Realm - Coloring Book 10T.1 + 10T.2."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/application/coloring_book_state.py': [('        elif operation == "activate_outline":',
                                                         '        elif operation == '
                                                         '"save_coloring_version":\n'
                                                         '            variant_id = action.get("variant")\n'
                                                         '            if variant_id != '
                                                         'page.get("active_outline") or not '
                                                         'any(item.get("id") == variant_id for item in '
                                                         'page.get("outline_variants", [])):\n'
                                                         '                raise ValueError("The active '
                                                         'outline changed. Reopen this page.")\n'
                                                         '            name = action.get("name")\n'
                                                         '            if not isinstance(name, str) or not '
                                                         'name.strip() or len(name) > 80:\n'
                                                         '                raise ValueError("Enter a version '
                                                         'name of 1–80 characters.")\n'
                                                         '            versions = '
                                                         'page.setdefault("color_versions", '
                                                         '{}).setdefault(variant_id, [])\n'
                                                         '            if len(versions) >= 5:\n'
                                                         '                raise ValueError("This outline '
                                                         'already has five saved versions. Delete one '
                                                         'first.")\n'
                                                         '            versions.append({"id": uuid4().hex, '
                                                         '"name": name.strip(),\n'
                                                         '                "image": '
                                                         'validate_color_layer(action.get("image")),\n'
                                                         '                "created_at": '
                                                         'datetime.now(timezone.utc).isoformat()})\n'
                                                         '        elif operation == '
                                                         '"delete_coloring_version":\n'
                                                         '            variant_id = action.get("variant")\n'
                                                         '            versions = page.get("color_versions", '
                                                         '{}).get(variant_id, [])\n'
                                                         '            version = next((entry for entry in '
                                                         'versions if entry.get("id") == '
                                                         'action.get("version")), None)\n'
                                                         '            if version is None:\n'
                                                         '                raise ValueError("This coloring '
                                                         'version is unavailable.")\n'
                                                         '            versions.remove(version)\n'
                                                         '        elif operation == "activate_outline":')],
 'src/fable_realm/application/coloring_layer_validation.py': [('len(value) > 7_000_000',
                                                               'len(value) > 14_000_000'),
                                                              ('len(raw) > 5_000_000',
                                                               'len(raw) > 10_000_000'),
                                                              ('exceeds 5 MB', 'exceeds 10 MB'),
                                                              ('max(image.size) > 1200',
                                                               'max(image.size) > 1800')],
 'src/fable_realm/application/coloring_work_library.py': [('if color.width > 1200 or color.height > 1200:',
                                                           'if color.width > 1800 or color.height > 1800:')],
 'src/fable_realm/ui/assets/interface/coloring_book_layout.html': [('</style>',
                                                                    '.rr-color-tool-buttons '
                                                                    '{display:flex;flex-wrap:wrap;gap:4px;margin:6px '
                                                                    '0;}\n'
                                                                    '.rr-color-tool-buttons button '
                                                                    '{width:38px;height:36px;padding:7px;}\n'
                                                                    '.rr-color-tool-buttons '
                                                                    'button[aria-pressed="true"] '
                                                                    '{background:#263779;color:#fff;}\n'
                                                                    '.rr-color-tool-buttons svg '
                                                                    '{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round;}\n'
                                                                    '.rr-color-tool-select '
                                                                    '{position:absolute!important;width:1px!important;height:1px!important;overflow:hidden!important;clip-path:inset(50%);white-space:nowrap;}\n'
                                                                    '</style>')],
 'src/fable_realm/ui/coloring_book_frontend/index.html': [('.rr-color-canvas { max-width:',
                                                           '#visual.rr-color-viewport '
                                                           '{display:block;overflow:auto;overscroll-behavior:contain;}\n'
                                                           '.rr-color-canvas { max-width:')],
 'src/fable_realm/ui/coloring_book_frontend/workspace.js': [('let colorSize = 12;',
                                                             'let colorSize = 12;\n'
                                                             'let colorOpacity = 1;\n'
                                                             'let fillTolerance = 0;\n'
                                                             'let colorZoom = 1;\n'
                                                             'let colorAutosaveTimer = 0;\n'
                                                             "let palettePreset = 'default';\n"
                                                             'let spaceHeld = false;\n'
                                                             'let colorPan = null;\n'
                                                             'let colorShowBefore = false;\n'
                                                             'let showColorReference = false;'),
                                                            ('function request(op, fields = {}, control = '
                                                             'null) {\n'
                                                             '    const changesPage',
                                                             'function request(op, fields = {}, control = '
                                                             'null) {\n'
                                                             '    if (!data || pending || (data.unavailable '
                                                             "&& op !== 'refresh')) return;\n"
                                                             '    const changesPage'),
                                                            ('        paletteColors = [...counts].sort((a,b) '
                                                             '=> b[1] - a[1]).slice(0, 8).map(([color]) => '
                                                             'color);',
                                                             '        paletteColors = [...counts].sort((a,b) '
                                                             '=> b[1] - a[1]).slice(0, 8).map(([color]) => '
                                                             'color);\n'
                                                             "        palettePreset = 'custom';"),
                                                            ('    const image = await '
                                                             'loadImage(data.outlineImage);\n'
                                                             '    const scale = Math.min(1, 1200 / '
                                                             'Math.max(image.naturalWidth, '
                                                             'image.naturalHeight));',
                                                             '    const image = await '
                                                             'loadImage(data.outlineImage);\n'
                                                             '    const scale = Math.min(1, 1800 / '
                                                             'Math.max(image.naturalWidth, '
                                                             'image.naturalHeight));'),
                                                            ('    const token = ++colorLoadingToken;\n'
                                                             '    const image = await '
                                                             'loadImage(data.outlineImage);',
                                                             '    const token = ++colorLoadingToken;\n'
                                                             '    colorShowBefore = false;\n'
                                                             '    const image = await '
                                                             'loadImage(data.outlineImage);'),
                                                            ('        if (layer.naturalWidth !== width || '
                                                             'layer.naturalHeight !== height) {\n'
                                                             "            throw new Error('Saved coloring "
                                                             "dimensions do not match this outline.');\n"
                                                             '        }\n'
                                                             '        '
                                                             "paint.getContext('2d').drawImage(layer, 0, 0);",
                                                             '        // Older projects used a 1200-pixel '
                                                             'canvas; preserve their painting when opening '
                                                             'at higher resolution.\n'
                                                             '        const oldRatio = layer.naturalWidth / '
                                                             'layer.naturalHeight;\n'
                                                             '        if (Math.abs(oldRatio - width / '
                                                             "height) > .01) throw new Error('Saved coloring "
                                                             "dimensions do not match this outline.');\n"
                                                             '        '
                                                             "paint.getContext('2d').drawImage(layer, 0, 0, "
                                                             'width, height);'),
                                                            ('    if (changed) colorSession.dirty = true;',
                                                             '    if (changed) { colorSession.dirty = true; '
                                                             "colorStatus = 'Unsaved changes · autosave "
                                                             "pending.'; scheduleColorAutosave(); }"),
                                                            ('    if (colorSession.history.length > 8) '
                                                             'colorSession.history.shift();',
                                                             '    const maxHistory = width * height > '
                                                             '2000000 ? 4 : 8;\n'
                                                             '    if (colorSession.history.length > '
                                                             'maxHistory) colorSession.history.shift();'),
                                                            ('    ctx.drawImage(paint, 0, 0);\n'
                                                             "    ctx.globalCompositeOperation = 'multiply';",
                                                             '    if (!colorShowBefore) ctx.drawImage(paint, '
                                                             '0, 0);\n'
                                                             '    ctx.globalCompositeOperation = '
                                                             "'multiply';"),
                                                            ('    colorSession.dirty = true;\n'
                                                             '    drawColorDisplay();\n'
                                                             '    renderColorPanel();',
                                                             '    colorSession.dirty = true;\n'
                                                             "    colorStatus = 'Unsaved changes · autosave "
                                                             "pending.';\n"
                                                             '    scheduleColorAutosave();\n'
                                                             '    drawColorDisplay();\n'
                                                             '    renderColorPanel();'),
                                                            ('    ctx.fillStyle = selectedColor;\n'
                                                             '    ctx.fillRect(0, 0, width, height);',
                                                             '    ctx.fillStyle = selectedColor;\n'
                                                             '    ctx.globalAlpha = colorOpacity;\n'
                                                             '    ctx.fillRect(0, 0, width, height);\n'
                                                             '    ctx.globalAlpha = 1;'),
                                                            ("    if (colorTool === 'pencil') "
                                                             'ctx.globalAlpha = .5;\n'
                                                             "    if (colorTool === 'brush') ctx.globalAlpha "
                                                             '= .32;',
                                                             '    ctx.globalAlpha = colorOpacity;\n'
                                                             "    if (colorTool === 'pencil') "
                                                             'ctx.globalAlpha *= .5;\n'
                                                             "    if (colorTool === 'brush') ctx.globalAlpha "
                                                             '*= .32;'),
                                                            ('    if (barriers[start]) return null;\n'
                                                             '    const seen',
                                                             '    if (barriers[start]) return null;\n'
                                                             '    const painted = '
                                                             "colorSession.paint.getContext('2d', "
                                                             '{willReadFrequently:true}).getImageData(0,0,width,height).data;\n'
                                                             '    const offset = start * 4;\n'
                                                             '    const startColor = '
                                                             '[painted[offset],painted[offset+1],painted[offset+2],painted[offset+3]];\n'
                                                             '    function matches(point) {\n'
                                                             '        if (fillTolerance >= 100) return '
                                                             'true;\n'
                                                             '        const i=point*4, '
                                                             'limit=fillTolerance*2.55;\n'
                                                             '        return '
                                                             'Math.abs(painted[i]-startColor[0])<=limit && '
                                                             'Math.abs(painted[i+1]-startColor[1])<=limit '
                                                             '&&\n'
                                                             '            '
                                                             'Math.abs(painted[i+2]-startColor[2])<=limit && '
                                                             'Math.abs(painted[i+3]-startColor[3])<=limit;\n'
                                                             '    }\n'
                                                             '    const seen'),
                                                            ('            if (!seen[next] && '
                                                             '!barriers[next]) {',
                                                             '            if (!seen[next] && !barriers[next] '
                                                             '&& matches(next)) {'),
                                                            ('        const neighbors = [];\n'
                                                             '        if (px) neighbors.push(point - 1);\n'
                                                             '        if (px + 1 < width) '
                                                             'neighbors.push(point + 1);\n'
                                                             '        if (py) neighbors.push(point - '
                                                             'width);\n'
                                                             '        if (py + 1 < height) '
                                                             'neighbors.push(point + width);\n'
                                                             '        for (const next of neighbors) {\n'
                                                             '            if (!seen[next] && !barriers[next] '
                                                             '&& matches(next)) {\n'
                                                             '                seen[next] = 1;\n'
                                                             '                queue[write++] = next;\n'
                                                             '            }\n'
                                                             '        }',
                                                             '        for (let '
                                                             'direction=0;direction<4;direction++) {\n'
                                                             '            if ((direction===0 && !px) || '
                                                             '(direction===1 && px+1>=width) ||\n'
                                                             '                (direction===2 && !py) || '
                                                             '(direction===3 && py+1>=height)) continue;\n'
                                                             '            const next=direction===0 ? point-1 '
                                                             ': direction===1 ? point+1 : direction===2 ? '
                                                             'point-width : point+width;\n'
                                                             '            if (!seen[next] && !barriers[next] '
                                                             '&& matches(next)) {\n'
                                                             '                seen[next] = 1;\n'
                                                             '                queue[write++] = next;\n'
                                                             '            }\n'
                                                             '        }'),
                                                            ('function saveColor(control) {',
                                                             'function scheduleColorAutosave() {\n'
                                                             '    clearTimeout(colorAutosaveTimer);\n'
                                                             '    const key = colorSession?.key;\n'
                                                             '    colorAutosaveTimer = setTimeout(() => {\n'
                                                             '        if (!colorSession || colorSession.key '
                                                             '!== key || !colorSession.dirty) return;\n'
                                                             '        if (pending || colorSaving || '
                                                             'colorSession.drawing) { '
                                                             'scheduleColorAutosave(); return; }\n'
                                                             '        '
                                                             "saveColor({dataset:{colorAction:'color-save'}});\n"
                                                             '    }, 1800);\n'
                                                             '}\n'
                                                             "own.addEventListener('keydown', event => {\n"
                                                             '    if (!colorMode || !colorSession || '
                                                             '/^(INPUT|TEXTAREA|SELECT)$/.test(event.target?.tagName '
                                                             "|| '')) return;\n"
                                                             "    if (event.code === 'Space') { "
                                                             'spaceHeld=true; event.preventDefault(); }\n'
                                                             '    if ((event.ctrlKey || event.metaKey) && '
                                                             "event.key.toLowerCase() === 'z') { "
                                                             'event.preventDefault(); '
                                                             'colorUndo(event.shiftKey ? 1 : -1); }\n'
                                                             '    if ((event.ctrlKey || event.metaKey) && '
                                                             "event.key.toLowerCase() === 'y') { "
                                                             'event.preventDefault(); colorUndo(1); }\n'
                                                             '});\n'
                                                             "own.addEventListener('keyup', event => { if "
                                                             "(event.code === 'Space') spaceHeld=false; });\n"
                                                             "own.getElementById('visual').addEventListener('wheel', "
                                                             'event => {\n'
                                                             '    if (!colorMode || !colorSession || '
                                                             '!event.ctrlKey) return;\n'
                                                             '    event.preventDefault(); '
                                                             'colorZoom=Math.max(1,Math.min(3,colorZoom+(event.deltaY<0?.1:-.1))); '
                                                             'applyColorZoom(); renderColorPanel();\n'
                                                             '}, {passive:false});\n'
                                                             'function saveColor(control) {'),
                                                            ('        panel.append(toolLabel, colorLabel, '
                                                             'sizeLabel, clip, palette);',
                                                             '        const '
                                                             "opacityLabel=node('label','Opacity'); const "
                                                             "opacity=node('input');\n"
                                                             "        opacity.type='range'; "
                                                             "opacity.min='0.1'; opacity.max='1'; "
                                                             "opacity.step='.05'; "
                                                             'opacity.value=String(colorOpacity); '
                                                             "opacity.setAttribute('aria-label','Opacity');\n"
                                                             '        '
                                                             "opacity.addEventListener('input',()=>{colorOpacity=Number(opacity.value);}); "
                                                             'opacityLabel.append(opacity);\n'
                                                             '        const '
                                                             "toleranceLabel=node('label','Fill tolerance'); "
                                                             "const tolerance=node('input');\n"
                                                             "        tolerance.type='range'; "
                                                             "tolerance.min='0'; tolerance.max='100'; "
                                                             'tolerance.value=String(fillTolerance); '
                                                             "tolerance.setAttribute('aria-label','Fill "
                                                             "tolerance');\n"
                                                             '        '
                                                             "tolerance.addEventListener('input',()=>{fillTolerance=Number(tolerance.value);}); "
                                                             'toleranceLabel.append(tolerance);\n'
                                                             "        const zoomLabel=node('label','Canvas "
                                                             "zoom'); const zoom=node('input');\n"
                                                             "        zoom.type='range'; zoom.min='1'; "
                                                             "zoom.max='3'; zoom.step='.1'; "
                                                             'zoom.value=String(colorZoom); '
                                                             "zoom.setAttribute('aria-label','Canvas "
                                                             "zoom');\n"
                                                             '        '
                                                             "zoom.addEventListener('input',()=>{colorZoom=Number(zoom.value);applyColorZoom();}); "
                                                             'zoomLabel.append(zoom);\n'
                                                             '        const [paletteLabel, preset] = '
                                                             "dropdown('Palette', "
                                                             "[['default','Classic'],['warm','Warm'],['cool','Cool'],['nature','Nature'],['custom','Custom']], "
                                                             'palettePreset);\n'
                                                             '        '
                                                             "preset.addEventListener('change',()=>{\n"
                                                             '            const '
                                                             "palettes={default:['#e6a845','#d9635b','#a775bf','#5978ba','#4b9e8a','#a5b35d','#a87455','#383b4a'],warm:['#f5cb5c','#e66b4c','#ca3e47','#a43d63','#f29e73','#a5653d','#edd7ac','#593e3a'],cool:['#b8e3f2','#65b8d5','#437eac','#5260a2','#796ab2','#87bac4','#cbdad7','#334b64'],nature:['#edf0b7','#c7d17c','#85ab65','#4f8057','#8d6948','#c5a77c','#96c0ad','#405342']};\n"
                                                             '            palettePreset = preset.value;\n'
                                                             "            if (preset.value === 'custom') { "
                                                             'try { '
                                                             "paletteColors=JSON.parse(host.localStorage.getItem('fable.coloring.palette.'+data.scope)) "
                                                             '|| paletteColors; } catch (_) {} }\n'
                                                             '            else '
                                                             'paletteColors=palettes[preset.value];\n'
                                                             '            renderColorPanel();\n'
                                                             '        });\n'
                                                             "        const savePalette=actionButton('Save "
                                                             "current palette','save-color-palette',()=>{\n"
                                                             '            try { '
                                                             "host.localStorage.setItem('fable.coloring.palette.'+data.scope,JSON.stringify(paletteColors)); "
                                                             "setColorStatus('Palette saved in this "
                                                             "browser.'); }\n"
                                                             "            catch (_) { setColorStatus('Could "
                                                             "not save the palette.'); }\n"
                                                             '        });\n'
                                                             "        const addColor=actionButton('Add "
                                                             'current color to '
                                                             "palette','add-palette-color',()=>{\n"
                                                             '            if '
                                                             '(!paletteColors.includes(selectedColor)) '
                                                             'paletteColors=[...paletteColors,selectedColor].slice(-24);\n'
                                                             "            palettePreset='custom';\n"
                                                             '            renderColorPanel();\n'
                                                             '        });\n'
                                                             "        const removeColor=actionButton('Remove "
                                                             "current color','remove-palette-color',()=>{\n"
                                                             '            '
                                                             'paletteColors=paletteColors.filter(value=>value!==selectedColor); '
                                                             "palettePreset='custom'; renderColorPanel();\n"
                                                             '        });\n'
                                                             '        const '
                                                             "before=actionButton(colorShowBefore ? 'Show "
                                                             "coloring' : 'Show outline "
                                                             "only','color-before',()=>{\n"
                                                             '            colorShowBefore=!colorShowBefore; '
                                                             'drawColorDisplay(); renderColorPanel();\n'
                                                             '        });\n'
                                                             '        const '
                                                             "toolButtons=node('div','','rr-color-tool-buttons');\n"
                                                             "        const icons={fill:'M3 11 10 4l8 8-7 "
                                                             '7-8-8Zm10 5 5-5m1 4c0 2-2 2-2 4a2 2 0 0 0 4 '
                                                             "0c0-2-2-3-2-4Z',pencil:'M4 20l4-1L19 8l-3-3L5 "
                                                             "16l-1 4ZM14 7l3 3',marker:'M4 19l2-5L16 4l4 "
                                                             "4-10 10-6 1Zm1-3 3 3',brush:'M14 4c3-2 6-2 "
                                                             '6-2s0 3-2 6l-7 7-4-4 7-7ZM7 13c-4 0-5 3-5 7 '
                                                             "3-2 6 0 8-4',eraser:'M3 14 12 5a2 2 0 0 1 3 "
                                                             '0l5 5a2 2 0 0 1 0 3l-6 6H8l-5-5Zm4-4 7 7m0 '
                                                             "2h7',eyedropper:'M14 5l2-2a3 3 0 0 1 4 4l-2 "
                                                             "2m-3-3 3 3-9 9-5 1 1-5 9-9Z',hand:'M7 12V5a1.5 "
                                                             '1.5 0 0 1 3 0v5-7a1.5 1.5 0 0 1 3 0v7-6a1.5 '
                                                             '1.5 0 0 1 3 0v7-4a1.5 1.5 0 0 1 3 0v7c0 5-3 '
                                                             "7-7 7s-6-2-8-6l-1-2a2 2 0 0 1 3-2l1 1Z'};\n"
                                                             '        for (const [value,title] of '
                                                             "[['fill','Fill'],['pencil','Pencil'],['brush','Brush'],['marker','Marker'],['eraser','Eraser'],['eyedropper','Eyedropper'],['hand','Hand']]) "
                                                             '{\n'
                                                             "            const button=node('button'); "
                                                             "button.type='button'; button.title=title; "
                                                             "button.setAttribute('aria-label',title); "
                                                             "button.setAttribute('aria-pressed',String(colorTool===value));\n"
                                                             '            const '
                                                             "svg=shell.createElementNS('http://www.w3.org/2000/svg','svg'); "
                                                             "svg.setAttribute('viewBox','0 0 24 24'); "
                                                             "svg.setAttribute('aria-hidden','true');\n"
                                                             '            const '
                                                             "path=shell.createElementNS('http://www.w3.org/2000/svg','path'); "
                                                             "path.setAttribute('d',icons[value]); "
                                                             'svg.append(path); button.append(svg);\n'
                                                             '            '
                                                             "button.addEventListener('click',()=>{colorTool=value;renderColorPanel();}); "
                                                             'toolButtons.append(button);\n'
                                                             '        }\n'
                                                             '        '
                                                             "toolLabel.classList.add('rr-color-tool-select');\n"
                                                             '        panel.append(toolButtons, toolLabel, '
                                                             'colorLabel, sizeLabel, opacityLabel, '
                                                             'toleranceLabel, zoomLabel, clip, paletteLabel, '
                                                             'palette, addColor, removeColor, savePalette, '
                                                             'before);\n'
                                                             '        if (data.image) {\n'
                                                             '            '
                                                             'panel.append(actionButton(showColorReference ? '
                                                             "'Hide reference' : 'Show "
                                                             "reference','color-reference',()=>{showColorReference=!showColorReference;renderColorPanel();}));\n"
                                                             '            if (showColorReference) {const '
                                                             "reference=node('img');reference.src=data.image;reference.alt='Original "
                                                             'illustration '
                                                             "reference';reference.style.cssText='max-width:100%;max-height:180px;object-fit:contain;';panel.append(reference);}\n"
                                                             '        }'),
                                                            ('        panel.append(operations);\n'
                                                             '        if (data.image)',
                                                             '        panel.append(operations);\n'
                                                             "        panel.append(actionButton('Save as "
                                                             "version','save-color-version',control=>{\n"
                                                             '            if (pending || colorSaving) '
                                                             'return;\n'
                                                             "            const name=host.prompt('Version "
                                                             "name');\n"
                                                             '            if (!name || !name.trim()) '
                                                             'return;\n'
                                                             '            '
                                                             "request('save_coloring_version',{page:page.id,variant:page.active_outline,name:name.trim().slice(0,80),image:colorSession.paint.toDataURL('image/png')},control);\n"
                                                             '        }));\n'
                                                             '        const '
                                                             'versions=page.color_versions?.[page.active_outline] '
                                                             '|| [];\n'
                                                             '        if (versions.length) {\n'
                                                             '            const '
                                                             "versionSection=node('details'); "
                                                             "versionSection.append(node('summary','Saved "
                                                             "versions ('+versions.length+'/5)'));\n"
                                                             '            for (const version of versions) {\n'
                                                             "                const row=node('div','', "
                                                             "'rr-coloring-actions'); "
                                                             "row.append(node('span',version.name));\n"
                                                             '                '
                                                             "row.append(actionButton('Restore','restore-color-version',async()=>{\n"
                                                             '                    if (colorSaving || '
                                                             'pending) return;\n'
                                                             "                    if (!host.confirm('Restore "
                                                             "this saved version to the current canvas?')) "
                                                             'return;\n'
                                                             '                    const '
                                                             'target=colorSession;\n'
                                                             '                    try {\n'
                                                             '                        const image=await '
                                                             'loadImage(version.image);\n'
                                                             '                        if (colorSession !== '
                                                             'target) return;\n'
                                                             '                        const '
                                                             "ctx=target.paint.getContext('2d'); "
                                                             'ctx.clearRect(0,0,target.width,target.height); '
                                                             'ctx.drawImage(image,0,0,target.width,target.height);\n'
                                                             '                        addColorHistory(true); '
                                                             'drawColorDisplay(); renderColorPanel();\n'
                                                             '                    } catch (_) { '
                                                             "setColorStatus('Could not open this "
                                                             "version.'); }\n"
                                                             '                }));\n'
                                                             '                '
                                                             "row.append(actionButton('Delete','delete-color-version',()=>{\n"
                                                             "                    if (host.confirm('Delete "
                                                             "the saved version “'+version.name+'”?')) "
                                                             "request('delete_coloring_version',{page:page.id,variant:page.active_outline,version:version.id});\n"
                                                             '                })); '
                                                             'versionSection.append(row);\n'
                                                             '            }\n'
                                                             '            panel.append(versionSection);\n'
                                                             '        }\n'
                                                             '        if (data.image)'),
                                                            ('function attachCanvasEvents(canvas) {',
                                                             'function applyColorZoom() {\n'
                                                             '    if (!colorSession || !colorMode) return;\n'
                                                             '    const '
                                                             "visual=own.getElementById('visual');\n"
                                                             '    '
                                                             "visual.classList.add('rr-color-viewport');\n"
                                                             '    const canvas=colorSession.display;\n'
                                                             "    canvas.style.width=(100*colorZoom)+'%';\n"
                                                             "    canvas.style.height='auto';\n"
                                                             "    canvas.style.maxWidth='none'; "
                                                             "canvas.style.maxHeight='none';\n"
                                                             '}\n'
                                                             'function attachCanvasEvents(canvas) {'),
                                                            ("            ['brush', 'Brush'], ['eraser', "
                                                             "'Eraser'], ['eyedropper', 'Eyedropper'],",
                                                             "            ['brush', 'Brush'], ['eraser', "
                                                             "'Eraser'], ['eyedropper', 'Eyedropper'], "
                                                             "['hand', 'Hand'],"),
                                                            ("        tools.addEventListener('change', () => "
                                                             '{ colorTool = tools.value; });',
                                                             "        tools.addEventListener('change', () => "
                                                             '{ colorTool = tools.value; renderColorPanel(); '
                                                             '});'),
                                                            ('        event.preventDefault();\n'
                                                             '        const point = canvasPoint(event, '
                                                             'canvas);',
                                                             '        event.preventDefault();\n'
                                                             '        if (colorShowBefore && colorTool !== '
                                                             "'hand' && !spaceHeld) { setColorStatus('Choose "
                                                             "Show coloring to continue painting.'); return; "
                                                             '}\n'
                                                             "        if (colorTool === 'hand' || spaceHeld) "
                                                             '{\n'
                                                             '            const '
                                                             "viewport=own.getElementById('visual');\n"
                                                             '            '
                                                             'colorPan={x:event.clientX,y:event.clientY,left:viewport.scrollLeft,top:viewport.scrollTop};\n'
                                                             '            '
                                                             'canvas.setPointerCapture(event.pointerId);\n'
                                                             '            return;\n'
                                                             '        }\n'
                                                             '        const point = canvasPoint(event, '
                                                             'canvas);'),
                                                            ("    canvas.addEventListener('pointermove', "
                                                             'event => {\n'
                                                             '        if (!colorSession?.drawing || '
                                                             '!canvas.hasPointerCapture(event.pointerId)) '
                                                             'return;',
                                                             "    canvas.addEventListener('pointermove', "
                                                             'event => {\n'
                                                             '        if (colorPan && '
                                                             'canvas.hasPointerCapture(event.pointerId)) {\n'
                                                             '            const '
                                                             "viewport=own.getElementById('visual'); "
                                                             'viewport.scrollLeft=colorPan.left-(event.clientX-colorPan.x); '
                                                             'viewport.scrollTop=colorPan.top-(event.clientY-colorPan.y); '
                                                             'return;\n'
                                                             '        }\n'
                                                             '        if (!colorSession?.drawing || '
                                                             '!canvas.hasPointerCapture(event.pointerId)) '
                                                             'return;'),
                                                            ('    const finish = event => {\n'
                                                             '        if (!colorSession?.drawing) return;',
                                                             '    const finish = event => {\n'
                                                             '        if (colorPan) { colorPan=null; if '
                                                             '(canvas.hasPointerCapture(event.pointerId)) '
                                                             'canvas.releasePointerCapture(event.pointerId); '
                                                             'return; }\n'
                                                             '        if (!colorSession?.drawing) return;'),
                                                            ('    colorSession.display.toBlob(blob => {\n'
                                                             "        if (!blob) { setColorStatus('Could not "
                                                             "create PNG.'); return; }\n"
                                                             '        downloadBlob(blob, '
                                                             'safeFilename(selectedPage()?.title || '
                                                             "'coloring') + '.png');\n"
                                                             "    }, 'image/png');",
                                                             '    const session=colorSession;\n'
                                                             '    const '
                                                             'output=createCanvas(session.width,session.height);\n'
                                                             "    const ctx=output.getContext('2d'); "
                                                             "ctx.fillStyle='#fff'; "
                                                             'ctx.fillRect(0,0,session.width,session.height);\n'
                                                             '    ctx.drawImage(session.paint,0,0); '
                                                             "ctx.globalCompositeOperation='multiply'; "
                                                             'ctx.drawImage(session.base,0,0);\n'
                                                             '    output.toBlob(blob => {\n'
                                                             "        if (!blob) { setColorStatus('Could not "
                                                             "create PNG.'); return; }\n"
                                                             '        downloadBlob(blob, '
                                                             'safeFilename(selectedPage()?.title || '
                                                             "'coloring') + '.png');\n"
                                                             "    }, 'image/png');"),
                                                            ('        '
                                                             'visual.replaceChildren(colorSession.display);\n'
                                                             '        paper.classList.remove',
                                                             '        '
                                                             'visual.replaceChildren(colorSession.display);\n'
                                                             '        applyColorZoom();\n'
                                                             '        paper.classList.remove'),
                                                            ('    visual.replaceChildren();\n'
                                                             '    const candidate = data.outlineCandidate',
                                                             '    '
                                                             "visual.classList.remove('rr-color-viewport');\n"
                                                             '    visual.replaceChildren();\n'
                                                             '    const candidate = data.outlineCandidate'),
                                                            ("        message = 'No response. Retry storage "
                                                             "to check the latest draft.';",
                                                             '        colorSaving = false;\n'
                                                             '        if (colorSession?.dirty) colorStatus = '
                                                             "'Save timed out. Retry storage before "
                                                             "continuing.';\n"
                                                             "        message = 'No response. Retry storage "
                                                             "to check the latest draft.';"),
                                                            ('            if (data.message) colorStatus = '
                                                             'data.message;',
                                                             '            if (data.message) { colorStatus = '
                                                             'data.message; if (colorSession) '
                                                             'colorSession.dirty = true; }')]}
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
    backup=root / datetime.now().strftime("reading_room_10t_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Coloring Book 10T.1 + 10T.2. Kopia:",backup)

if __name__=="__main__":
    main()

