"""Fable Realm - Book Scene Artwork 09G.1 and 09G.2."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/assets/interface/book_designer.html': [('            <label><span>Illustration '
                                                             'layout</span><select data-book-design="layout">',
                                                             '            <label><span>Book '
                                                             'layout</span><select data-book-design="layout">'),
                                                            ('                <span>Show scene '
                                                             'illustrations</span></label>\n'
                                                             '        </div>',
                                                             '                <span>Show scene '
                                                             'illustrations</span></label>\n'
                                                             '            <div class="rr-scene-art-editor">\n'
                                                             '                <label><span>Scene '
                                                             'illustration</span><select '
                                                             'data-art-scene></select></label>\n'
                                                             '                    <label><span>Scene '
                                                             'layout</span><select data-crop-field="layout">\n'
                                                             '                        <option '
                                                             'value="inherit">Use book layout</option>\n'
                                                             '                        <option '
                                                             'value="balanced">Balanced</option>\n'
                                                             '                        <option '
                                                             'value="illustrated">Illustrated</option>\n'
                                                             '                        <option '
                                                             'value="cinematic">Cinematic</option>\n'
                                                             '                        <option '
                                                             'value="text">Text only</option>\n'
                                                             '                    </select></label>\n'
                                                             '                <span data-art-empty hidden>No '
                                                             'scene illustrations in this book.</span>\n'
                                                             '                <div data-crop-controls>\n'
                                                             '                    <span data-art-hidden '
                                                             'hidden>Illustration hidden in the book.</span>\n'
                                                             '                    <div class="rr-art-preview" '
                                                             'data-crop-preview aria-hidden="true">\n'
                                                             '                        <div '
                                                             'class="rr-crop-canvas"><img alt="" '
                                                             'draggable="false"></div>\n'
                                                             '                    </div>\n'
                                                             '                    <div '
                                                             'class="rr-art-crop-fields">\n'
                                                             '                        <label><span>Image '
                                                             'fit</span><select data-crop-field="fit">\n'
                                                             '                            <option '
                                                             'value="auto">Layout default</option>\n'
                                                             '                            <option '
                                                             'value="fit">Fit</option>\n'
                                                             '                            <option '
                                                             'value="fill">Fill</option>\n'
                                                             '                        </select></label>\n'
                                                             '                        <label><span>Zoom '
                                                             '<output '
                                                             'data-crop-value="zoom">100%</output></span>\n'
                                                             '                            <input type="range" '
                                                             'min="100" max="300" step="1" value="100" '
                                                             'data-crop-field="zoom"></label>\n'
                                                             '                        <label><span>Horizontal '
                                                             '<output data-crop-value="x">50%</output></span>\n'
                                                             '                            <input type="range" '
                                                             'min="0" max="100" step="0.5" value="50" '
                                                             'data-crop-field="x"></label>\n'
                                                             '                        <label><span>Vertical '
                                                             '<output data-crop-value="y">50%</output></span>\n'
                                                             '                            <input type="range" '
                                                             'min="0" max="100" step="0.5" value="50" '
                                                             'data-crop-field="y"></label>\n'
                                                             '                    </div>\n'
                                                             '                    <div '
                                                             'class="rr-art-crop-actions">\n'
                                                             '                        <button type="button" '
                                                             'data-crop-action="center">Center</button>\n'
                                                             '                        <button type="button" '
                                                             'data-crop-action="reset">Reset crop</button>\n'
                                                             '                    </div>\n'
                                                             '                </div>\n'
                                                             '            </div>\n'
                                                             '        </div>')],
 'src/fable_realm/ui/assets/interface/book_preview.html': [('.panorama img {\n'
                                                            '    display: block; position: absolute; top: 0; '
                                                            'width: calc(2 * var(--sheet-width)); height: '
                                                            '100%;\n'
                                                            '    max-width: none; object-fit: cover; '
                                                            'object-position: center;\n'
                                                            '}\n'
                                                            '.panorama-left img { left: 0; }\n'
                                                            '.panorama-right img { right: 0; }\n'
                                                            '.page.solo .panorama img { width: 100%; '
                                                            'object-fit: contain; }\n',
                                                            '.rr-crop-frame { position: relative; overflow: '
                                                            'hidden; }\n'
                                                            '#spread .rr-crop-frame[role="button"] { cursor: '
                                                            'pointer; }\n'
                                                            '#spread .rr-crop-frame:focus-visible { outline: '
                                                            '2px solid #bd8f42; outline-offset: -3px; }\n'
                                                            '.rr-crop-canvas { position: absolute; inset: 0; '
                                                            '}\n'
                                                            '.rr-crop-canvas img {\n'
                                                            '    display: block; width: 100%; height: 100%; '
                                                            'max-width: none;\n'
                                                            '    object-fit: var(--crop-fit, contain); '
                                                            'object-position: var(--crop-x, 50%) var(--crop-y, '
                                                            '50%);\n'
                                                            '    transform: scale(var(--crop-scale, 1)); '
                                                            'transform-origin: var(--crop-x, 50%) '
                                                            'var(--crop-y, 50%);\n'
                                                            '}\n'
                                                            '.panorama .rr-crop-canvas { width: calc(2 * '
                                                            'var(--sheet-width)); }\n'
                                                            '.panorama-right .rr-crop-canvas { left: auto; '
                                                            'right: 0; }\n'),
                                                           ('        if (rightPanorama) '
                                                            "rightPanorama.setAttribute('aria-hidden', "
                                                            'String(pair));',
                                                            '        if (rightPanorama) '
                                                            "rightPanorama.removeAttribute('aria-hidden');"),
                                                           ("    if (design.layout === 'balanced' && "
                                                            'design.illustrations && scene.image) '
                                                            'heading.append(artwork(scene.image, '
                                                            "'illustration', scene.title));",
                                                            "    if (sceneLayout(scene) === 'balanced') "
                                                            'heading.append(sceneArtwork(scene, '
                                                            "'illustration', 'balanced'));"),
                                                           ("    const banner = node('div', '', 'panorama "
                                                            "panorama-' + side);\n"
                                                            "    banner.append(artwork(scene.image, '', "
                                                            'scene.title));\n'
                                                            '    content.append(banner);',
                                                            "    content.append(sceneArtwork(scene, 'panorama "
                                                            "panorama-' + side, 'cinematic'));"),
                                                           ('    body.length = 0;\n'
                                                            '    chapterStarts.length = 0;',
                                                            '    body.length = 0;\n'
                                                            '    artworkFrames.clear();\n'
                                                            '    artworkPages.clear();\n'
                                                            '    chapterStarts.length = 0;'),
                                                           ("        if (design.layout === 'illustrated' && "
                                                            'design.illustrations && firstScene.image) {',
                                                            '        if (sceneLayout(firstScene) === '
                                                            "'illustrated') {"),
                                                           ('            let heading = sceneHeading(chapter, '
                                                            'scene, opensChapter, !opensChapter);\n'
                                                            "            if (design.layout === 'illustrated' "
                                                            '&& design.illustrations && scene.image) {',
                                                            '            const layout = sceneLayout(scene);\n'
                                                            '            let heading = sceneHeading(chapter, '
                                                            'scene, opensChapter, !opensChapter);\n'
                                                            "            if (layout === 'illustrated') {"),
                                                           ('            } else if (design.layout === '
                                                            "'cinematic' && design.illustrations && "
                                                            'scene.image) {',
                                                            "            } else if (layout === 'cinematic') {"),
                                                           ("    content.append(artwork(scene.image, 'plate', "
                                                            'scene.title));',
                                                            "    content.append(sceneArtwork(scene, 'plate', "
                                                            "'illustrated'));"),
                                                           ('    const startsWithPlate = design.layout === '
                                                            "'illustrated' && design.illustrations && "
                                                            'book.chapters[0]?.scenes[0]?.image;',
                                                            '    const startsWithPlate = '
                                                            'sceneLayout(book.chapters[0]?.scenes[0]) === '
                                                            "'illustrated';"),
                                                           ('    syncType(panel);\n    const statuses = {',
                                                            '    syncType(panel);\n'
                                                            '    syncArt(panel);\n'
                                                            '    const statuses = {'),
                                                           ('        art: String(design.illustrations ? '
                                                            'illustratedScenes : 0),',
                                                            '        art: String(artScenes.filter(({scene}) => '
                                                            "sceneLayout(scene) !== 'text').length),"),
                                                           ('const illustratedScenes = '
                                                            'book.chapters.reduce((count, chapter) =>\n'
                                                            '    count + chapter.scenes.filter(scene => '
                                                            'scene.image).length, 0);\n'
                                                            'let content;',
                                                            'let content; // Content element of the page '
                                                            'currently being measured.'),
                                                           ('    for (const panel of '
                                                            "designPanel.querySelectorAll('[data-design-panel]')) "
                                                            '{\n'
                                                            '        panel.hidden = panel.dataset.designPanel '
                                                            '!== tab.dataset.designTab;\n'
                                                            '    }\n'
                                                            '}',
                                                            '    for (const panel of '
                                                            "designPanel.querySelectorAll('[data-design-panel]')) "
                                                            '{\n'
                                                            '        panel.hidden = panel.dataset.designPanel '
                                                            '!== tab.dataset.designTab;\n'
                                                            '    }\n'
                                                            "    if (tab.dataset.designTab === 'art') "
                                                            'revealSceneArt(artByKey.get(selectedArt));\n'
                                                            '}'),
                                                           ('drawCovers();\n'
                                                            'applyDesign();\n'
                                                            'compose();\n'
                                                            'show(0);',
                                                            'const artScenes = [];\n'
                                                            'for (const chapter of book.chapters) {\n'
                                                            '    for (const scene of chapter.scenes) {\n'
                                                            '        artScenes.push({scene, label: '
                                                            "chapter.label + ' · ' + scene.title});\n"
                                                            '    }\n'
                                                            '}\n'
                                                            'const artByKey = new Map(artScenes.map(({scene}) '
                                                            '=> [scene.sceneKey, scene]));\n'
                                                            'const sceneArtKey = book.preferenceKey ? '
                                                            "'fable.book.scene-art.' + book.preferenceKey : "
                                                            "'';\n"
                                                            'const sceneArt = new Map();\n'
                                                            'const artworkFrames = new Map();\n'
                                                            'const artworkPages = new Map();\n'
                                                            "const sceneLayouts = ['inherit', 'balanced', "
                                                            "'illustrated', 'cinematic', 'text'];\n"
                                                            'let selectedArt = artScenes.find(({scene}) => '
                                                            'scene.image)?.scene.sceneKey;\n'
                                                            'let artDirty = false;\n'
                                                            'let dragCrop = null;\n'
                                                            '\n'
                                                            'function limitCrop(value, min, max, fallback) {\n'
                                                            '    if (!Number.isFinite(value)) return '
                                                            'fallback;\n'
                                                            '    return Math.max(min, Math.min(max, value));\n'
                                                            '}\n'
                                                            '\n'
                                                            'function normalizeSceneArt(candidate = {}) {\n'
                                                            "    const fit = ['fit', "
                                                            "'fill'].includes(candidate.fit) ? candidate.fit : "
                                                            "'auto';\n"
                                                            '    return {\n'
                                                            '        layout: '
                                                            'sceneLayouts.includes(candidate.layout) ? '
                                                            "candidate.layout : 'inherit',\n"
                                                            '        fit,\n'
                                                            '        x: limitCrop(candidate.x, 0, 100, 50),\n'
                                                            '        y: limitCrop(candidate.y, 0, 100, 50),\n'
                                                            '        zoom: limitCrop(candidate.zoom, 100, 300, '
                                                            '100)\n'
                                                            '    };\n'
                                                            '}\n'
                                                            'const defaultArt = normalizeSceneArt();\n'
                                                            'try {\n'
                                                            '    const savedArt = sceneArtKey && '
                                                            'JSON.parse(localStorage.getItem(sceneArtKey));\n'
                                                            "    if (savedArt && typeof savedArt === 'object') "
                                                            '{\n'
                                                            '        for (const key of artByKey.keys()) {\n'
                                                            '            if (Object.hasOwn(savedArt, key) && '
                                                            'savedArt[key] && typeof savedArt[key] === '
                                                            "'object') {\n"
                                                            '                sceneArt.set(key, '
                                                            'normalizeSceneArt(savedArt[key]));\n'
                                                            '            }\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '} catch (_) { /* A missing or unreadable '
                                                            'preference starts with the default crop. */ }\n'
                                                            '\n'
                                                            'function persistSceneArt() {\n'
                                                            '    if (!artDirty || !sceneArtKey) return;\n'
                                                            '    try {\n'
                                                            '        localStorage.setItem(sceneArtKey, '
                                                            'JSON.stringify(Object.fromEntries(sceneArt)));\n'
                                                            '        artDirty = false;\n'
                                                            '    } catch (_) { /* Crop controls remain '
                                                            'available during this visit. */ }\n'
                                                            '}\n'
                                                            "window.addEventListener('pagehide', "
                                                            'persistSceneArt, {once: true});\n'
                                                            '\n'
                                                            'function sceneSettings(scene) {\n'
                                                            '    return sceneArt.get(scene?.sceneKey) || '
                                                            'defaultArt;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function sceneLayout(scene) {\n'
                                                            '    if (!scene?.image || !design.illustrations) '
                                                            "return 'text';\n"
                                                            '    const layout = sceneSettings(scene).layout;\n'
                                                            "    return layout === 'inherit' ? design.layout : "
                                                            'layout;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function paintCrop(canvas, settings, layout) {\n'
                                                            "    const fill = settings.fit === 'fill' || "
                                                            "(settings.fit === 'auto' && layout === "
                                                            "'cinematic');\n"
                                                            "    canvas.style.setProperty('--crop-fit', fill ? "
                                                            "'cover' : 'contain');\n"
                                                            "    canvas.style.setProperty('--crop-x', "
                                                            "settings.x + '%');\n"
                                                            "    canvas.style.setProperty('--crop-y', "
                                                            "settings.y + '%');\n"
                                                            "    canvas.style.setProperty('--crop-scale', "
                                                            'settings.zoom / 100);\n'
                                                            '}\n'
                                                            '\n'
                                                            'function sceneArtwork(scene, className, layout) '
                                                            '{\n'
                                                            "    const frame = node('div', '', className + ' "
                                                            "rr-crop-frame');\n"
                                                            '    frame.dataset.artScene = scene.sceneKey;\n'
                                                            "    frame.setAttribute('role', 'button');\n"
                                                            "    frame.setAttribute('aria-label', 'Edit "
                                                            "illustration: ' + scene.title);\n"
                                                            '    frame.tabIndex = 0;\n'
                                                            "    const canvas = node('div', '', "
                                                            "'rr-crop-canvas');\n"
                                                            "    canvas.append(artwork(scene.image, '', "
                                                            'scene.title));\n'
                                                            '    frame.append(canvas);\n'
                                                            '    paintCrop(canvas, sceneSettings(scene), '
                                                            'layout);\n'
                                                            '\n'
                                                            '    if (!artworkFrames.has(scene.sceneKey)) '
                                                            'artworkFrames.set(scene.sceneKey, []);\n'
                                                            '    '
                                                            'artworkFrames.get(scene.sceneKey).push({frame, '
                                                            'canvas, layout});\n'
                                                            "    if (className !== 'illustration' && "
                                                            '!artworkPages.has(scene.sceneKey)) {\n'
                                                            '        artworkPages.set(scene.sceneKey, '
                                                            'body.length - 1);\n'
                                                            '    }\n'
                                                            '    return frame;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function sceneArtDestination(scene) {\n'
                                                            '    if (!scene) return null;\n'
                                                            '    const artPage = '
                                                            'artworkPages.get(scene.sceneKey);\n'
                                                            '    if (artPage !== undefined) return bodyStart + '
                                                            'artPage;\n'
                                                            '    const index = artScenes.findIndex(entry => '
                                                            'entry.scene === scene);\n'
                                                            '    const start = sceneStarts[index];\n'
                                                            '    return start === undefined ? null : bodyStart '
                                                            '+ start;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function revealSceneArt(scene) {\n'
                                                            '    const target = sceneArtDestination(scene);\n'
                                                            '    if (target !== null) show(target);\n'
                                                            '}\n'
                                                            '\n'
                                                            'function cropAspect(scene) {\n'
                                                            '    const frame = '
                                                            'artworkFrames.get(scene.sceneKey)?.find(entry => '
                                                            'spread.contains(entry.frame))?.frame;\n'
                                                            '    if (frame && frame.clientHeight) {\n'
                                                            '        const width = frame.clientWidth * '
                                                            "(frame.classList.contains('panorama') ? 2 : 1);\n"
                                                            '        return width / frame.clientHeight;\n'
                                                            '    }\n'
                                                            '    const format = bookFormat(design);\n'
                                                            '    const layout = sceneLayout(scene);\n'
                                                            '    const width = format.width - '
                                                            "(effectiveMargin(design, 'Inner') + "
                                                            "effectiveMargin(design, 'Outer')) / "
                                                            'millimetersPerPixel(format, false);\n'
                                                            "    if (layout === 'cinematic') return "
                                                            'format.width * 2 / Math.min(208, format.height * '
                                                            '.35);\n'
                                                            "    if (layout === 'illustrated') {\n"
                                                            '        const height = format.height - '
                                                            "(effectiveMargin(design, 'Top') + "
                                                            "effectiveMargin(design, 'Bottom')) / "
                                                            'millimetersPerPixel(format, true);\n'
                                                            '        return width / height;\n'
                                                            '    }\n'
                                                            '    return width / Math.min(232, format.height * '
                                                            '.39);\n'
                                                            '}\n'
                                                            '\n'
                                                            'function syncArt(panel) {\n'
                                                            '    const picker = '
                                                            "panel.querySelector('[data-art-scene]');\n"
                                                            '    if (!picker) return;\n'
                                                            '    const options = artScenes.filter(({scene}) => '
                                                            'scene.image);\n'
                                                            '    if (!picker.options.length) {\n'
                                                            '        const doc = picker.ownerDocument;\n'
                                                            '        for (const {scene, label} of options) {\n'
                                                            '            const option = '
                                                            "doc.createElement('option');\n"
                                                            '            option.value = scene.sceneKey;\n'
                                                            '            option.textContent = label;\n'
                                                            '            picker.add(option);\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '    const scene = artByKey.get(selectedArt);\n'
                                                            '    picker.disabled = !scene;\n'
                                                            '    if (scene) picker.value = selectedArt;\n'
                                                            '    const controls = '
                                                            "panel.querySelector('[data-crop-controls]');\n"
                                                            '    controls.hidden = !scene;\n'
                                                            '    '
                                                            "panel.querySelector('[data-art-empty]').hidden = "
                                                            'Boolean(scene);\n'
                                                            '    const editor = '
                                                            "picker.closest('.rr-scene-art-editor');\n"
                                                            '    '
                                                            'editor.querySelector(\'[data-crop-field="layout"]\').closest(\'label\').hidden '
                                                            '= !scene;\n'
                                                            '    if (!scene) return;\n'
                                                            '\n'
                                                            '    const settings = sceneSettings(scene);\n'
                                                            '    const layout = sceneLayout(scene);\n'
                                                            "    const enabled = layout !== 'text';\n"
                                                            '    const preview = '
                                                            "panel.querySelector('[data-crop-preview]');\n"
                                                            '    preview.hidden = !enabled;\n'
                                                            "    preview.toggleAttribute('data-spread-crop', "
                                                            "layout === 'cinematic');\n"
                                                            '    '
                                                            "controls.querySelector('[data-art-hidden]').hidden "
                                                            '= enabled;\n'
                                                            "    preview.style.setProperty('--crop-ratio', "
                                                            'cropAspect(scene));\n'
                                                            '    const canvas = '
                                                            "preview.querySelector('.rr-crop-canvas');\n"
                                                            "    const image = canvas.querySelector('img');\n"
                                                            "    if (image.getAttribute('src') !== "
                                                            'scene.image) image.src = scene.image;\n'
                                                            '    paintCrop(canvas, settings, layout);\n'
                                                            '    for (const field of '
                                                            "editor.querySelectorAll('[data-crop-field]')) {\n"
                                                            '        const key = field.dataset.cropField;\n'
                                                            '        if (field.value !== '
                                                            'String(settings[key])) field.value = '
                                                            'settings[key];\n'
                                                            "        field.disabled = key !== 'layout' && "
                                                            '!enabled;\n'
                                                            '    }\n'
                                                            '    for (const value of '
                                                            "controls.querySelectorAll('[data-crop-value]')) "
                                                            '{\n'
                                                            '        const key = value.dataset.cropValue;\n'
                                                            '        const text = Math.round(settings[key]) + '
                                                            "'%';\n"
                                                            '        if (value.textContent !== text) '
                                                            'value.textContent = text;\n'
                                                            '    }\n'
                                                            '}\n'
                                                            '\n'
                                                            'function updateSceneArt(scene, changes, commit = '
                                                            'false) {\n'
                                                            '    if (!scene?.image) return;\n'
                                                            '    const before = sceneSettings(scene);\n'
                                                            '    const settings = '
                                                            'normalizeSceneArt({...before, ...changes});\n'
                                                            '    if (JSON.stringify(settings) !== '
                                                            'JSON.stringify(before)) {\n'
                                                            '        if (JSON.stringify(settings) === '
                                                            'JSON.stringify(defaultArt)) '
                                                            'sceneArt.delete(scene.sceneKey);\n'
                                                            '        else sceneArt.set(scene.sceneKey, '
                                                            'settings);\n'
                                                            '        artDirty = true;\n'
                                                            '        if (before.layout !== settings.layout) {\n'
                                                            '            stopTurn();\n'
                                                            '            compose();\n'
                                                            '            revealSceneArt(scene);\n'
                                                            '        } else {\n'
                                                            '            for (const entry of '
                                                            'artworkFrames.get(scene.sceneKey) || []) {\n'
                                                            '                paintCrop(entry.canvas, settings, '
                                                            'entry.layout);\n'
                                                            '            }\n'
                                                            '            const panel = '
                                                            "shell?.querySelector('.rr-book-structure');\n"
                                                            '            if (panel) syncArt(panel);\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '    if (commit) persistSceneArt();\n'
                                                            '}\n'
                                                            '\n'
                                                            'function cropControlChanged(event) {\n'
                                                            '    const field = '
                                                            "event.target.closest('.rr-book-design "
                                                            '[data-crop-field], .rr-book-design '
                                                            "[data-art-scene]');\n"
                                                            '    if (!field || !bookHost?.isConnected) '
                                                            'return;\n'
                                                            "    if (field.hasAttribute('data-art-scene')) {\n"
                                                            "        if (event.type !== 'change' || "
                                                            '!artByKey.get(field.value)?.image) return;\n'
                                                            '        selectedArt = field.value;\n'
                                                            '        '
                                                            'revealSceneArt(artByKey.get(selectedArt));\n'
                                                            '        return;\n'
                                                            '    }\n'
                                                            "    if (field.type !== 'range' && event.type !== "
                                                            "'change') return;\n"
                                                            "    const value = field.type === 'range' ? "
                                                            'field.valueAsNumber : field.value;\n'
                                                            '    updateSceneArt(artByKey.get(selectedArt), '
                                                            '{[field.dataset.cropField]: value}, event.type '
                                                            "=== 'change');\n"
                                                            '}\n'
                                                            '\n'
                                                            'function openCropEditor(frame) {\n'
                                                            '    const scene = '
                                                            'artByKey.get(frame.dataset.artScene);\n'
                                                            '    const tab = '
                                                            "shell?.querySelector('.rr-book-design "
                                                            '[data-design-tab="art"]\');\n'
                                                            '    if (!scene?.image || !tab) return;\n'
                                                            '    selectedArt = scene.sceneKey;\n'
                                                            '    '
                                                            'shell.querySelector(\'[data-rr-tab="navigator"]\')?.click();\n'
                                                            '    selectDesignTab(tab);\n'
                                                            '    tab.focus({preventScroll: true});\n'
                                                            '}\n'
                                                            '\n'
                                                            "spread.addEventListener('click', event => {\n"
                                                            '    const frame = '
                                                            "event.target.closest('[data-art-scene]');\n"
                                                            '    if (frame) openCropEditor(frame);\n'
                                                            '});\n'
                                                            "spread.addEventListener('keydown', event => {\n"
                                                            '    const frame = '
                                                            "event.target.closest('[data-art-scene]');\n"
                                                            "    if (!frame || ![' ', "
                                                            "'Enter'].includes(event.key)) return;\n"
                                                            '    event.preventDefault();\n'
                                                            '    openCropEditor(frame);\n'
                                                            '});\n'
                                                            '\n'
                                                            "shell?.addEventListener('input', "
                                                            'cropControlChanged, listenerOptions);\n'
                                                            "shell?.addEventListener('change', "
                                                            'cropControlChanged, listenerOptions);\n'
                                                            "shell?.addEventListener('click', event => {\n"
                                                            '    if (!bookHost?.isConnected) return;\n'
                                                            '    const button = '
                                                            "event.target.closest('.rr-book-design "
                                                            "[data-crop-action]');\n"
                                                            '    if (!button) return;\n'
                                                            '    const scene = artByKey.get(selectedArt);\n'
                                                            "    if (button.dataset.cropAction === 'center') "
                                                            'updateSceneArt(scene, {x: 50, y: 50}, true);\n'
                                                            '    else updateSceneArt(scene, {x: 50, y: 50, '
                                                            "zoom: 100, fit: 'auto'}, true);\n"
                                                            '}, listenerOptions);\n'
                                                            '\n'
                                                            "shell?.addEventListener('pointerdown', event => "
                                                            '{\n'
                                                            '    const preview = '
                                                            "event.target.closest('.rr-book-design "
                                                            "[data-crop-preview]');\n"
                                                            '    if (!preview || !bookHost?.isConnected || '
                                                            'event.button !== 0 || dragCrop) return;\n'
                                                            '    const scene = artByKey.get(selectedArt);\n'
                                                            "    const image = preview.querySelector('img');\n"
                                                            '    if (!scene || !image.naturalWidth) return;\n'
                                                            '    const settings = sceneSettings(scene);\n'
                                                            '    const box = preview.getBoundingClientRect();\n'
                                                            '    const scaleX = box.width / '
                                                            'image.naturalWidth;\n'
                                                            '    const scaleY = box.height / '
                                                            'image.naturalHeight;\n'
                                                            "    const fill = settings.fit === 'fill' || "
                                                            "(settings.fit === 'auto' && sceneLayout(scene) "
                                                            "=== 'cinematic');\n"
                                                            '    const scale = fill ? Math.max(scaleX, scaleY) '
                                                            ': Math.min(scaleX, scaleY);\n'
                                                            '    const renderedScale = scale * settings.zoom / '
                                                            '100;\n'
                                                            '    dragCrop = {\n'
                                                            '        scene, settings, pointer: '
                                                            'event.pointerId, startX: event.clientX, startY: '
                                                            'event.clientY,\n'
                                                            '        travelX: image.naturalWidth * '
                                                            'renderedScale - box.width,\n'
                                                            '        travelY: image.naturalHeight * '
                                                            'renderedScale - box.height\n'
                                                            '    };\n'
                                                            '    preview.setPointerCapture(event.pointerId);\n'
                                                            '    event.preventDefault();\n'
                                                            '}, listenerOptions);\n'
                                                            '\n'
                                                            "shell?.addEventListener('pointermove', event => "
                                                            '{\n'
                                                            '    if (!dragCrop || event.pointerId !== '
                                                            'dragCrop.pointer) return;\n'
                                                            '    const drag = dragCrop;\n'
                                                            '    const changes = {};\n'
                                                            '    if (drag.travelX > 1) changes.x = '
                                                            'drag.settings.x - (event.clientX - drag.startX) / '
                                                            'drag.travelX * 100;\n'
                                                            '    if (drag.travelY > 1) changes.y = '
                                                            'drag.settings.y - (event.clientY - drag.startY) / '
                                                            'drag.travelY * 100;\n'
                                                            '    updateSceneArt(drag.scene, changes);\n'
                                                            '}, listenerOptions);\n'
                                                            '\n'
                                                            "for (const type of ['pointerup', 'pointercancel', "
                                                            "'lostpointercapture']) {\n"
                                                            '    shell?.addEventListener(type, event => {\n'
                                                            '        if (!dragCrop || event.pointerId !== '
                                                            'dragCrop.pointer) return;\n'
                                                            '        dragCrop = null;\n'
                                                            '        persistSceneArt();\n'
                                                            '    }, listenerOptions);\n'
                                                            '}\n'
                                                            '\n'
                                                            'drawCovers();\n'
                                                            'applyDesign();\n'
                                                            'compose();\n'
                                                            'show(0);'),
                                                           ('        '
                                                            "clone.querySelector('.panorama-right')?.removeAttribute('aria-hidden');",
                                                            '        for (const illustration of '
                                                            "clone.querySelectorAll('[data-art-scene]')) {\n"
                                                            '            '
                                                            "illustration.removeAttribute('role');\n"
                                                            '            '
                                                            "illustration.removeAttribute('tabindex');\n"
                                                            '            '
                                                            "illustration.removeAttribute('aria-label');\n"
                                                            '        }')],
 'src/fable_realm/ui/assets/interface/book_preview_layout.html': [('</style>',
                                                                   '.rr-scene-art-editor {\n'
                                                                   '    grid-column: 1 / -1;\n'
                                                                   '    display: grid;\n'
                                                                   '    grid-template-columns: minmax(0, '
                                                                   '1.4fr) minmax(0, 1fr);\n'
                                                                   '    gap: 8px;\n'
                                                                   '    min-width: 0;\n'
                                                                   '    border-top: 1px solid #444955;\n'
                                                                   '    padding-top: 8px;\n'
                                                                   '}\n'
                                                                   '.rr-scene-art-editor [data-crop-controls], '
                                                                   '.rr-scene-art-editor [data-art-empty] { '
                                                                   'grid-column: 1 / -1; }\n'
                                                                   '.rr-scene-art-editor [data-crop-controls] '
                                                                   '{ display: grid; gap: 8px; }\n'
                                                                   '.rr-art-preview {\n'
                                                                   '    position: relative; overflow: hidden; '
                                                                   'justify-self: center;\n'
                                                                   '    width: min(100%, calc(118px * '
                                                                   'var(--crop-ratio, 1.5)));\n'
                                                                   '    aspect-ratio: var(--crop-ratio, 1.5);\n'
                                                                   '    background: #101520;\n'
                                                                   '    outline: 1px solid #575c68;\n'
                                                                   '    cursor: grab; touch-action: none; '
                                                                   'user-select: none;\n'
                                                                   '}\n'
                                                                   '.rr-art-preview:active { cursor: grabbing; '
                                                                   '}\n'
                                                                   '.rr-art-preview[data-spread-crop]::after '
                                                                   '{\n'
                                                                   "    content: ''; position: absolute; "
                                                                   'inset: 0 auto 0 50%;\n'
                                                                   '    border-left: 1px dashed #fff8; '
                                                                   'pointer-events: none;\n'
                                                                   '}\n'
                                                                   '.rr-art-preview .rr-crop-canvas {\n'
                                                                   '    position: absolute; inset: 0; '
                                                                   'overflow: hidden;\n'
                                                                   '}\n'
                                                                   '.rr-art-preview img {\n'
                                                                   '    display: block; width: 100%; height: '
                                                                   '100%;\n'
                                                                   '    object-fit: var(--crop-fit, contain); '
                                                                   'object-position: var(--crop-x, 50%) '
                                                                   'var(--crop-y, 50%);\n'
                                                                   '    transform: scale(var(--crop-scale, '
                                                                   '1)); transform-origin: var(--crop-x, 50%) '
                                                                   'var(--crop-y, 50%);\n'
                                                                   '    pointer-events: none;\n'
                                                                   '}\n'
                                                                   '.rr-art-crop-fields {\n'
                                                                   '    display: grid; grid-template-columns: '
                                                                   'repeat(auto-fit, minmax(min(126px, 100%), '
                                                                   '1fr));\n'
                                                                   '    gap: 7px 10px;\n'
                                                                   '}\n'
                                                                   '.rr-art-crop-actions { display: flex; gap: '
                                                                   '6px; flex-wrap: wrap; }\n'
                                                                   '.rr-art-crop-actions button { padding: 4px '
                                                                   '8px; border-color: #575c68; }\n'
                                                                   '</style>')],
 'src/fable_realm/ui/book_preview.py': [('            "title": scene.title or "Untitled scene",',
                                         '            "title": scene.title or "Untitled scene",\n'
                                         '            "sceneKey": f"scene-{scene.id}",'),
                                        ('# Check long passages, scenes without artwork, and a narrow window.',
                                         '# Give two scenes different layouts, then change the book-wide '
                                         'illustration layout.\n'
                                         '# Drag and zoom a Cinematic crop. Reload and verify both halves in '
                                         'the exported PDF.\n'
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
    backup=root / datetime.now().strftime("reading_room_09g_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Reading Room 09G.1 and 09G.2. Kopia:",backup)

if __name__=="__main__":
    main()

