"""Fable Realm - Editions & Print 09J + 09K."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/assets/interface/book_designer.html': [('            <button type="button" role="tab" '
                                                             'id="rr-design-details" '
                                                             'data-design-tab="details" '
                                                             'aria-selected="false" '
                                                             'aria-controls="rr-design-details-panel" '
                                                             'tabindex="-1">DETAILS</button>',
                                                             '            <button type="button" role="tab" '
                                                             'id="rr-design-details" '
                                                             'data-design-tab="details" '
                                                             'aria-selected="false" '
                                                             'aria-controls="rr-design-details-panel" '
                                                             'tabindex="-1">DETAILS</button>\n'
                                                             '            <button type="button" role="tab" '
                                                             'id="rr-design-editions" '
                                                             'data-design-tab="editions" '
                                                             'aria-selected="false" '
                                                             'aria-controls="rr-design-editions-panel" '
                                                             'tabindex="-1">EDITIONS</button>\n'
                                                             '            <button type="button" role="tab" '
                                                             'id="rr-design-print" data-design-tab="print" '
                                                             'aria-selected="false" '
                                                             'aria-controls="rr-design-print-panel" '
                                                             'tabindex="-1">PRINT</button>'),
                                                            ('        <button type="button" '
                                                             'class="rr-book-reset">Reset design</button>',
                                                             '        <div class="rr-design-fields '
                                                             'rr-edition-production" role="tabpanel" '
                                                             'id="rr-design-editions-panel" '
                                                             'data-design-panel="editions" '
                                                             'aria-labelledby="rr-design-editions" hidden>\n'
                                                             '            <label><span>Saved '
                                                             'edition</span><select data-edition-variant '
                                                             'aria-label="Saved edition"></select></label>\n'
                                                             '            <label><span>Revision '
                                                             'history</span><select data-edition-history '
                                                             'aria-label="Revision '
                                                             'history"></select></label>\n'
                                                             '            <button type="button" '
                                                             'data-edition-action="load">Load '
                                                             'revision</button>\n'
                                                             '            <button type="button" '
                                                             'data-edition-action="refresh">Refresh</button>\n'
                                                             '            <label><span>Save as '
                                                             'edition</span><input data-edition-name '
                                                             'maxlength="80" placeholder="e.g. '
                                                             'Paperback"></label>\n'
                                                             '            <label><span>Revision '
                                                             'note</span><input data-edition-note '
                                                             'maxlength="240" '
                                                             'placeholder="Optional"></label>\n'
                                                             '            <button type="button" '
                                                             'data-edition-action="save">Save '
                                                             'revision</button>\n'
                                                             '            <span data-edition-feedback '
                                                             'role="status">Connecting to project '
                                                             'storage…</span>\n'
                                                             '        </div>\n'
                                                             '        <div class="rr-design-fields '
                                                             'rr-edition-production" role="tabpanel" '
                                                             'id="rr-design-print-panel" '
                                                             'data-design-panel="print" '
                                                             'aria-labelledby="rr-design-print" hidden>\n'
                                                             '            <label><span>Cover bleed '
                                                             '(mm)</span><input data-print-bleed '
                                                             'type="number" min="0" max="10" value="3" '
                                                             'step=".1"></label>\n'
                                                             '            <label><span>Target image '
                                                             'DPI</span><input data-print-dpi type="number" '
                                                             'min="72" max="600" value="300" '
                                                             'step="1"></label>\n'
                                                             '            <label '
                                                             'class="rr-production-check"><input '
                                                             'data-print-marks type="checkbox" checked> '
                                                             'Cover crop marks</label>\n'
                                                             '            <button type="button" '
                                                             'data-production-action="check">Run '
                                                             'preflight</button>\n'
                                                             '            <div class="rr-production-report" '
                                                             'data-print-report aria-live="polite"></div>\n'
                                                             '            <button type="button" '
                                                             'data-production-action="interior">Interior '
                                                             'PDF</button>\n'
                                                             '            <button type="button" '
                                                             'data-production-action="cover">Cover wrap '
                                                             'PDF</button>\n'
                                                             '        </div>\n'
                                                             '        <button type="button" '
                                                             'class="rr-book-reset">Reset design</button>')],
 'src/fable_realm/ui/assets/interface/book_preview.html': [('</style>\n<style id="book-print-size">',
                                                            '.rr-production-proof {\n'
                                                            '    position: absolute;\n'
                                                            '    top: 0;\n'
                                                            '    left: -100000px;\n'
                                                            '    visibility: hidden;\n'
                                                            '    pointer-events: none;\n'
                                                            '    width: var(--sheet-width);\n'
                                                            '}\n'
                                                            '.rr-production-proof .page { display: block; '
                                                            'position: relative; }\n'
                                                            '@media print {\n'
                                                            '    #book-print .rr-print-bleed-strip { '
                                                            'position: absolute; overflow: hidden; }\n'
                                                            '    #book-print .rr-print-bleed-layer { '
                                                            'position: absolute; }\n'
                                                            '    #book-print .rr-print-mark { position: '
                                                            'absolute; display: block; color: black; }\n'
                                                            '    #book-print .rr-print-mark.horizontal { '
                                                            'border-top: .2mm solid; width: 3mm; }\n'
                                                            '    #book-print .rr-print-mark.vertical { '
                                                            'border-left: .2mm solid; height: 3mm; }\n'
                                                            '}\n'
                                                            '</style>\n'
                                                            '<style id="book-print-size">'),
                                                           ('    syncMatter(panel);\n    const statuses',
                                                            '    syncMatter(panel);\n'
                                                            '    syncEditionPanel();\n'
                                                            '    const statuses'),
                                                           ('\n'
                                                            'drawCovers();\n'
                                                            'applyDesign();\n'
                                                            'compose();\n'
                                                            'show(0);',
                                                            '\n'
                                                            "const editionProtocol = 'fable:book-edition:';\n"
                                                            'let editionState;\n'
                                                            "let pendingEdition = '';\n"
                                                            'let editionTimeout = 0;\n'
                                                            "let editionMessage = '';\n"
                                                            '\n'
                                                            'function editionEvent(type, detail) {\n'
                                                            '    shell?.dispatchEvent(new '
                                                            'window.parent.CustomEvent(editionProtocol + '
                                                            'type, {\n'
                                                            '        detail: {scope: book.preferenceKey, '
                                                            '...detail}\n'
                                                            '    }));\n'
                                                            '}\n'
                                                            '\n'
                                                            'function replaceOptions(select, values) {\n'
                                                            '    const currentValue = select.value;\n'
                                                            '    '
                                                            'select.replaceChildren(...values.map(([value, '
                                                            'label]) => {\n'
                                                            "        const option = node('option', label);\n"
                                                            '        option.value = value;\n'
                                                            '        return option;\n'
                                                            '    }));\n'
                                                            '    if (values.some(([value]) => value === '
                                                            'currentValue)) select.value = currentValue;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function syncEditionPanel() {\n'
                                                            '    const panel = '
                                                            'shell?.querySelector(\'[data-design-panel="editions"]\');\n'
                                                            '    if (!panel) return;\n'
                                                            '    if (editionState) {\n'
                                                            '        const variants = [...new '
                                                            'Set(editionState.revisions.map(revision => '
                                                            'revision.name))];\n'
                                                            '        '
                                                            "replaceOptions(panel.querySelector('[data-edition-variant]'), "
                                                            'variants.map(name => [name, name]));\n'
                                                            '        const currentVariant = '
                                                            "panel.querySelector('[data-edition-variant]').value;\n"
                                                            '        const history = '
                                                            'editionState.revisions.filter(revision => '
                                                            'revision.name === currentVariant);\n'
                                                            '        '
                                                            "replaceOptions(panel.querySelector('[data-edition-history]'), "
                                                            'history.map(revision => [\n'
                                                            '            revision.id,\n'
                                                            '            new '
                                                            'Date(revision.at).toLocaleString() + '
                                                            "(revision.note ? ' · ' + revision.note : '')\n"
                                                            '        ]));\n'
                                                            '        '
                                                            'panel.querySelector(\'[data-edition-action="load"]\').disabled '
                                                            '= !history.length || !!pendingEdition;\n'
                                                            '    }\n'
                                                            "    for (const action of ['save', 'refresh']) "
                                                            '{\n'
                                                            '        '
                                                            'panel.querySelector(\'[data-edition-action="\' '
                                                            '+ action + \'"]\').disabled = !editionState || '
                                                            '!!pendingEdition;\n'
                                                            '    }\n'
                                                            '    '
                                                            "panel.querySelector('[data-edition-feedback]').textContent "
                                                            '= editionMessage ||\n'
                                                            "        (editionState ? 'Save a revision to "
                                                            "keep this design in the project.' : 'Connecting "
                                                            "to project storage…');\n"
                                                            '}\n'
                                                            '\n'
                                                            'function restoreBookSnapshot(snapshot) {\n'
                                                            '    if (designFrame) '
                                                            'cancelAnimationFrame(designFrame);\n'
                                                            '    designFrame = 0;\n'
                                                            '    nextDesign = null;\n'
                                                            '    clearTimeout(matterTimer);\n'
                                                            '    matterTimer = 0;\n'
                                                            '    design = normalizeDesign(snapshot.design);\n'
                                                            '    coverDesign = '
                                                            'normalizeCover(snapshot.cover);\n'
                                                            '    matter = {};\n'
                                                            '    for (const {key} of matterSections) {\n'
                                                            '        if (typeof snapshot.matter[key] === '
                                                            "'string') matter[key] = "
                                                            'snapshot.matter[key].slice(0, 4000);\n'
                                                            '    }\n'
                                                            '    sceneArt.clear();\n'
                                                            '    for (const key of artByKey.keys()) {\n'
                                                            '        const entry = snapshot.art[key];\n'
                                                            "        if (entry && typeof entry === 'object') "
                                                            'sceneArt.set(key, normalizeSceneArt(entry));\n'
                                                            '    }\n'
                                                            '    try {\n'
                                                            '        for (const [key, value] of [[designKey, '
                                                            'design], [coverKey, coverDesign],\n'
                                                            '            [matterStorageKey, matter], '
                                                            '[sceneArtKey, Object.fromEntries(sceneArt)]]) '
                                                            '{\n'
                                                            '            if (key) localStorage.setItem(key, '
                                                            'JSON.stringify(value));\n'
                                                            '        }\n'
                                                            '    } catch (_) { /* The restored snapshot is '
                                                            'still active in this view. */ }\n'
                                                            '    stopTurn();\n'
                                                            '    applyDesign();\n'
                                                            '    drawCovers();\n'
                                                            '    compose();\n'
                                                            '    show(0);\n'
                                                            '    syncCoverPanel();\n'
                                                            '}\n'
                                                            '\n'
                                                            'shell?.addEventListener(editionProtocol + '
                                                            "'state', event => {\n"
                                                            '    const state = event.detail;\n'
                                                            '    if (state.scope !== book.preferenceKey) '
                                                            'return;\n'
                                                            '    editionState = state;\n'
                                                            '    editionMessage = state.error || (state.op '
                                                            "=== 'save' ? 'Saved to this project.' : '');\n"
                                                            '    if (state.ack === pendingEdition) {\n'
                                                            "        pendingEdition = '';\n"
                                                            '        clearTimeout(editionTimeout);\n'
                                                            '    }\n'
                                                            "    const restoreKey = 'fable.book.loaded.' + "
                                                            'book.preferenceKey;\n'
                                                            '    // A reply survives Streamlit reruns. Apply '
                                                            'it only once in this browser tab.\n'
                                                            '    if (state.loaded && '
                                                            'sessionStorage.getItem(restoreKey) !== '
                                                            'state.ack) {\n'
                                                            '        sessionStorage.setItem(restoreKey, '
                                                            'state.ack);\n'
                                                            '        '
                                                            'restoreBookSnapshot(state.loaded.snapshot);\n'
                                                            "        editionMessage = 'Loaded ' + "
                                                            "state.loaded.name + '. Save as a new revision "
                                                            "to keep further changes.';\n"
                                                            '    }\n'
                                                            '    syncEditionPanel();\n'
                                                            '    if (state.loaded) {\n'
                                                            '        const field = '
                                                            "shell.querySelector('[data-edition-name]');\n"
                                                            '        if (field && !field.value) field.value '
                                                            '= state.loaded.name;\n'
                                                            '    }\n'
                                                            '}, listenerOptions);\n'
                                                            '\n'
                                                            "shell?.addEventListener('change', event => {\n"
                                                            '    if '
                                                            "(event.target.matches('[data-edition-variant]')) "
                                                            '{\n'
                                                            '        const field = '
                                                            "shell.querySelector('[data-edition-name]');\n"
                                                            '        field.value = event.target.value;\n'
                                                            '        syncEditionPanel();\n'
                                                            '    }\n'
                                                            '}, listenerOptions);\n'
                                                            '\n'
                                                            "shell?.addEventListener('click', event => {\n"
                                                            '    const button = '
                                                            "event.target.closest('[data-edition-action]');\n"
                                                            '    if (!button || pendingEdition || '
                                                            '!editionState) return;\n'
                                                            '    const panel = '
                                                            "button.closest('[data-design-panel]');\n"
                                                            '    const op = button.dataset.editionAction;\n'
                                                            '    const action = {op, id: '
                                                            'editionRequestId()};\n'
                                                            "    if (op === 'save') {\n"
                                                            '        action.name = '
                                                            "panel.querySelector('[data-edition-name]').value.trim();\n"
                                                            '        action.note = '
                                                            "panel.querySelector('[data-edition-note]').value.trim();\n"
                                                            '        if (!action.name) {\n'
                                                            "            editionMessage = 'Enter a name for "
                                                            "this edition.';\n"
                                                            '            syncEditionPanel();\n'
                                                            '            '
                                                            "panel.querySelector('[data-edition-name]').focus();\n"
                                                            '            return;\n'
                                                            '        }\n'
                                                            '        action.snapshot = {schema: 1, design: '
                                                            'nextDesign || design, cover: coverDesign,\n'
                                                            '            matter, art: '
                                                            'Object.fromEntries(sceneArt)};\n'
                                                            "    } else if (op === 'load') {\n"
                                                            '        action.revision = '
                                                            "panel.querySelector('[data-edition-history]').value;\n"
                                                            '    }\n'
                                                            '    pendingEdition = action.id;\n'
                                                            "    editionMessage = 'Contacting project "
                                                            "storage…';\n"
                                                            '    syncEditionPanel();\n'
                                                            "    editionEvent('action', action);\n"
                                                            '    editionTimeout = setTimeout(() => {\n'
                                                            "        pendingEdition = '';\n"
                                                            "        editionMessage = 'No response from "
                                                            'project storage. Refresh to check the revision '
                                                            "history.';\n"
                                                            '        syncEditionPanel();\n'
                                                            '    }, 15000);\n'
                                                            '}, listenerOptions);\n'
                                                            '\n'
                                                            'drawCovers();\n'
                                                            'applyDesign();\n'
                                                            'compose();\n'
                                                            'show(0);\n'
                                                            "editionEvent('request', {});"),
                                                           ('function preparePrintPages() {',
                                                            'function preparePrintPages(interiorOnly = '
                                                            'false) {'),
                                                           ('    for (const [index, page] of '
                                                            'pages.entries()) {\n'
                                                            '        const container',
                                                            '    for (const [index, page] of '
                                                            'pages.entries()) {\n'
                                                            '        if (interiorOnly && (index < 2 || index '
                                                            '=== last)) continue;\n'
                                                            '        const container'),
                                                           ('async function exportPdf(coverOnly = false) {',
                                                            'async function exportPdf(coverOnly = false, '
                                                            'production = null) {'),
                                                           ('        if (designFrame) await new '
                                                            'Promise(resolve => '
                                                            'requestAnimationFrame(resolve));\n'
                                                            '        if (matterTimer) refreshMatter();\n'
                                                            '        if (coverFrame) redrawCover(coverView '
                                                            "|| (current === last ? 'back' : 'front'));\n"
                                                            '        if (coverOnly) await '
                                                            'prepareCoverPdf();\n'
                                                            '        else await preparePrintPages();\n'
                                                            '        if (document.fonts) await '
                                                            'document.fonts.ready;',
                                                            '        await settleBookLayout();\n'
                                                            '        if (coverOnly) {\n'
                                                            '            await prepareCoverPdf();\n'
                                                            '            if (production) {\n'
                                                            '                imposeCover(production);\n'
                                                            '                await '
                                                            "Promise.all(Array.from(printRoot.querySelectorAll('img'), "
                                                            'img => img.decode()));\n'
                                                            '            }\n'
                                                            '        } else {\n'
                                                            '            await '
                                                            'preparePrintPages(Boolean(production));\n'
                                                            '        }'),
                                                           ("        finishPrint('Could not prepare PDF. "
                                                            "Reopen Book Preview and try again.');",
                                                            "        finishPrint('Could not prepare PDF. "
                                                            "Reopen Book Preview and try again.');\n"
                                                            '        const report = '
                                                            "shell?.querySelector('[data-print-report]');\n"
                                                            '        if (production && report) '
                                                            "report.textContent = 'Could not prepare the "
                                                            "print PDF.';"),
                                                           ("window.addEventListener('afterprint', () => "
                                                            'finishPrint());',
                                                            'function editionRequestId() {\n'
                                                            '    const bytes = crypto.getRandomValues(new '
                                                            'Uint8Array(16));\n'
                                                            '    bytes[6] = (bytes[6] & 15) | 64;\n'
                                                            '    bytes[8] = (bytes[8] & 63) | 128;\n'
                                                            '    const hex = Array.from(bytes, byte => '
                                                            "byte.toString(16).padStart(2, '0')).join('');\n"
                                                            '    return [hex.slice(0, 8), hex.slice(8, 12), '
                                                            'hex.slice(12, 16), hex.slice(16, 20), '
                                                            "hex.slice(20)].join('-');\n"
                                                            '}\n'
                                                            '\n'
                                                            'function productionSettings(panel) {\n'
                                                            '    const readNumber = (selector, min, max, '
                                                            'fallback) => {\n'
                                                            '        const value = '
                                                            'panel.querySelector(selector).valueAsNumber;\n'
                                                            '        return Number.isFinite(value) ? '
                                                            'Math.min(max, Math.max(min, value)) : '
                                                            'fallback;\n'
                                                            '    };\n'
                                                            '    return {\n'
                                                            "        bleed: readNumber('[data-print-bleed]', "
                                                            '0, 10, 3),\n'
                                                            "        dpi: readNumber('[data-print-dpi]', 72, "
                                                            '600, 300),\n'
                                                            '        marks: '
                                                            "panel.querySelector('[data-print-marks]').checked,\n"
                                                            '    };\n'
                                                            '}\n'
                                                            '\n'
                                                            'async function settleBookLayout() {\n'
                                                            '    if (designFrame) await new Promise(resolve '
                                                            '=> requestAnimationFrame(resolve));\n'
                                                            '    if (matterTimer) refreshMatter();\n'
                                                            '    if (coverFrame) redrawCover(coverView || '
                                                            "(current === last ? 'back' : 'front'));\n"
                                                            '    if (document.fonts) await '
                                                            'document.fonts.ready;\n'
                                                            '}\n'
                                                            '\n'
                                                            'async function inspectProduction(settings) {\n'
                                                            '    const format = bookFormat(design);\n'
                                                            '    const warnings = [];\n'
                                                            '    for (const {scene} of artScenes) {\n'
                                                            '        if (design.illustrations && '
                                                            'scene.imageMissing && '
                                                            "sceneSettings(scene).layout !== 'text') {\n"
                                                            "            warnings.push('Could not load the "
                                                            "saved illustration for ' + scene.title + '.');\n"
                                                            '        }\n'
                                                            '    }\n'
                                                            '    const imagesBelowTarget = new Map();\n'
                                                            '    const clipped = [];\n'
                                                            '    const unsafe = new Set();\n'
                                                            "    const proof = node('div', '', "
                                                            "'rr-production-proof');\n"
                                                            '    document.body.append(proof);\n'
                                                            '    try {\n'
                                                            '        for (const [index, page] of '
                                                            'pages.entries()) {\n'
                                                            '            const clone = '
                                                            'page.cloneNode(true);\n'
                                                            "            clone.classList.remove('solo', "
                                                            "'left', 'right', 'turn-under-page');\n"
                                                            '            proof.append(clone);\n'
                                                            '            clone.dataset.proofSheet = '
                                                            'String(index + 1);\n'
                                                            '        }\n'
                                                            '        await '
                                                            "Promise.allSettled(Array.from(proof.querySelectorAll('img'), "
                                                            'img => img.decode()));\n'
                                                            '        for (const clone of proof.children) {\n'
                                                            '            const pageBounds = '
                                                            'clone.getBoundingClientRect();\n'
                                                            '            const sheetNumber = '
                                                            'clone.dataset.proofSheet;\n'
                                                            '            const copy = '
                                                            "clone.querySelector('.page-content');\n"
                                                            '            if (copy && '
                                                            "!clone.classList.contains('cover') && "
                                                            'copy.scrollHeight > copy.clientHeight + 3) {\n'
                                                            '                clipped.push(sheetNumber);\n'
                                                            '            }\n'
                                                            '            for (const text of '
                                                            "clone.querySelectorAll('.rr-cover-text-layer')) "
                                                            '{\n'
                                                            '                const bounds = '
                                                            'text.getBoundingClientRect();\n'
                                                            '                const inset = '
                                                            'Math.min((bounds.left - pageBounds.left) * '
                                                            'format.paperWidth / format.width,\n'
                                                            '                    (pageBounds.right - '
                                                            'bounds.right) * format.paperWidth / '
                                                            'format.width,\n'
                                                            '                    (bounds.top - '
                                                            'pageBounds.top) * format.paperHeight / '
                                                            'format.height,\n'
                                                            '                    (pageBounds.bottom - '
                                                            'bounds.bottom) * format.paperHeight / '
                                                            'format.height);\n'
                                                            '                if (inset < 4) '
                                                            "unsafe.add(sheetNumber === '1' ? 'front' : "
                                                            "'back');\n"
                                                            '            }\n'
                                                            '            for (const img of '
                                                            "clone.querySelectorAll('img')) {\n"
                                                            '                const artKey = '
                                                            "img.closest('[data-art-scene]')?.dataset.artScene;\n"
                                                            '                const name = '
                                                            'artByKey.get(artKey)?.title || '
                                                            "clone.getAttribute('aria-label') || "
                                                            "'Illustration';\n"
                                                            '                if (!img.naturalWidth) {\n'
                                                            "                    warnings.push('Unreadable "
                                                            "image: ' + name + '.');\n"
                                                            '                    continue;\n'
                                                            '                }\n'
                                                            '                const style = '
                                                            'getComputedStyle(img);\n'
                                                            '                const frameWidth = '
                                                            'img.clientWidth;\n'
                                                            '                const frameHeight = '
                                                            'img.clientHeight;\n'
                                                            '                if (!frameWidth || '
                                                            '!frameHeight) continue;\n'
                                                            '                const matrix = style.transform '
                                                            "=== 'none' ? new DOMMatrix() : new "
                                                            'DOMMatrix(style.transform);\n'
                                                            '                const zoom = '
                                                            'Math.hypot(matrix.a, matrix.b);\n'
                                                            '                const ratioX = frameWidth / '
                                                            'img.naturalWidth;\n'
                                                            '                const ratioY = frameHeight / '
                                                            'img.naturalHeight;\n'
                                                            '                let scaleX = ratioX;\n'
                                                            '                let scaleY = ratioY;\n'
                                                            '                if (style.objectFit === '
                                                            "'cover') scaleX = scaleY = Math.max(ratioX, "
                                                            'ratioY);\n'
                                                            '                if (style.objectFit === '
                                                            "'contain') scaleX = scaleY = Math.min(ratioX, "
                                                            'ratioY);\n'
                                                            '                const dpi = '
                                                            'Math.floor(Math.min(25.4 * format.width / '
                                                            '(scaleX * zoom * format.paperWidth),\n'
                                                            '                    25.4 * format.height / '
                                                            '(scaleY * zoom * format.paperHeight)));\n'
                                                            '                if (dpi < settings.dpi) '
                                                            'imagesBelowTarget.set(name, Math.min(dpi, '
                                                            'imagesBelowTarget.get(name) || Infinity));\n'
                                                            '            }\n'
                                                            '        }\n'
                                                            '    } finally {\n'
                                                            '        proof.remove();\n'
                                                            '    }\n'
                                                            '    for (const [name, dpi] of '
                                                            "imagesBelowTarget) warnings.push(name + ': "
                                                            "about ' + dpi + ' DPI at print size.');\n"
                                                            "    if (clipped.length) warnings.push('Check "
                                                            "text overflow on proof sheets ' + "
                                                            "clipped.join(', ') + '.');\n"
                                                            "    if (unsafe.size) warnings.push('Check the "
                                                            "text safe area on the ' + [...unsafe].join(' "
                                                            "and ') + ' cover.');\n"
                                                            '    if (spineWidthMm() < 5) '
                                                            "warnings.push('Spine is under 5 mm. Check "
                                                            "lettering against the printer template.');\n"
                                                            "    if (!settings.bleed) warnings.push('Cover "
                                                            "bleed is 0 mm.');\n"
                                                            "    const margin = Math.min(...['Top', "
                                                            "'Bottom', 'Inside', 'Outside'].map(side => "
                                                            'effectiveMargin(design, side)));\n'
                                                            "    if (margin < 8) warnings.push('At least one "
                                                            "interior margin is under 8 mm.');\n"
                                                            '    if (artScenes.some(({scene}) => '
                                                            "sceneLayout(scene) === 'cinematic')) {\n"
                                                            "        warnings.push('The interior PDF is trim "
                                                            'size. Check edge artwork if the printer '
                                                            "requires interior bleed.');\n"
                                                            '    }\n'
                                                            '    const marksSpace = settings.marks ? 5 : 0;\n'
                                                            '    const trimWidth = 2 * format.paperWidth + '
                                                            'spineWidthMm();\n'
                                                            '    const extra = 2 * (settings.bleed + '
                                                            'marksSpace);\n'
                                                            '    const mm = value => '
                                                            'String(Number(value.toFixed(2)));\n'
                                                            '    return {\n'
                                                            '        warnings,\n'
                                                            "        dimensions: 'Interior ' + "
                                                            "mm(format.paperWidth) + ' × ' + "
                                                            'mm(format.paperHeight) +\n'
                                                            "            ' mm · ' + (pages.length - 3) + ' "
                                                            "pages. Cover trim ' + mm(trimWidth) + ' × ' +\n"
                                                            "            mm(format.paperHeight) + ' mm. "
                                                            "Cover file ' + mm(trimWidth + extra) + ' × ' +\n"
                                                            "            mm(format.paperHeight + extra) + ' "
                                                            "mm.'\n"
                                                            '    };\n'
                                                            '}\n'
                                                            '\n'
                                                            'function addCropMarks(container, trimWidth, '
                                                            'trimHeight, inset, bleed) {\n'
                                                            '    for (const [x, y, dx, dy] of [[0, 0, -1, '
                                                            '-1], [trimWidth, 0, 1, -1],\n'
                                                            '        [0, trimHeight, -1, 1], [trimWidth, '
                                                            'trimHeight, 1, 1]]) {\n'
                                                            "        const horizontal = node('i', '', "
                                                            "'rr-print-mark horizontal');\n"
                                                            '        horizontal.style.left = (inset + x + '
                                                            "(dx < 0 ? -bleed - 4 : bleed + 1)) + 'mm';\n"
                                                            '        horizontal.style.top = (inset + y) + '
                                                            "'mm';\n"
                                                            "        const vertical = node('i', '', "
                                                            "'rr-print-mark vertical');\n"
                                                            '        vertical.style.left = (inset + x) + '
                                                            "'mm';\n"
                                                            '        vertical.style.top = (inset + y + (dy < '
                                                            "0 ? -bleed - 4 : bleed + 1)) + 'mm';\n"
                                                            '        container.append(horizontal, '
                                                            'vertical);\n'
                                                            '    }\n'
                                                            '}\n'
                                                            '\n'
                                                            'function extendCoverEdges(container, wrap, '
                                                            'width, height, inset, bleed) {\n'
                                                            '    // Reflect just the edge of the trimmed '
                                                            'cover into each bleed strip.\n'
                                                            '    const sizesX = [bleed, width, bleed];\n'
                                                            '    const sizesY = [bleed, height, bleed];\n'
                                                            '    const originsX = [inset - bleed, inset, '
                                                            'inset + width];\n'
                                                            '    const originsY = [inset - bleed, inset, '
                                                            'inset + height];\n'
                                                            '    for (let y = 0; y < 3; y++) {\n'
                                                            '        for (let x = 0; x < 3; x++) {\n'
                                                            '            if (x === 1 && y === 1) continue;\n'
                                                            "            const strip = node('div', '', "
                                                            "'rr-print-bleed-strip');\n"
                                                            "            const layer = node('div', '', "
                                                            "'rr-print-bleed-layer');\n"
                                                            '            Object.assign(strip.style, {left: '
                                                            "originsX[x] + 'mm', top: originsY[y] + 'mm',\n"
                                                            "                width: sizesX[x] + 'mm', "
                                                            "height: sizesY[y] + 'mm'});\n"
                                                            '            Object.assign(layer.style, {left: '
                                                            "(x === 0 ? bleed - width : 0) + 'mm',\n"
                                                            '                top: (y === 0 ? bleed - height '
                                                            ": 0) + 'mm',\n"
                                                            "                width: width + 'mm', height: "
                                                            "height + 'mm',\n"
                                                            "                transform: 'scale(' + (x === 1 "
                                                            "? 1 : -1) + ',' + (y === 1 ? 1 : -1) + ')'});\n"
                                                            '            '
                                                            'layer.append(wrap.cloneNode(true));\n'
                                                            '            strip.append(layer);\n'
                                                            '            container.prepend(strip);\n'
                                                            '        }\n'
                                                            '    }\n'
                                                            '}\n'
                                                            '\n'
                                                            'function imposeCover(settings) {\n'
                                                            '    const format = bookFormat(design);\n'
                                                            '    const width = format.paperWidth * 2 + '
                                                            'spineWidthMm();\n'
                                                            '    const height = format.paperHeight;\n'
                                                            '    const inset = settings.bleed + '
                                                            '(settings.marks ? 5 : 0);\n'
                                                            '    const mediaWidth = width + 2 * inset;\n'
                                                            '    const mediaHeight = height + 2 * inset;\n'
                                                            "    printSize.textContent = '@page { size: ' + "
                                                            "mediaWidth + 'mm ' + mediaHeight + 'mm; margin: "
                                                            "0; }';\n"
                                                            "    printRoot.style.setProperty('--trim-width', "
                                                            "mediaWidth + 'mm');\n"
                                                            '    '
                                                            "printRoot.style.setProperty('--trim-height', "
                                                            "mediaHeight + 'mm');\n"
                                                            '    '
                                                            "printRoot.style.setProperty('--print-scale-y', "
                                                            'height * (96 / 25.4) / format.height);\n'
                                                            '    const container = '
                                                            'printRoot.firstElementChild;\n'
                                                            '    const wrap = container.firstElementChild;\n'
                                                            '    if (settings.bleed) '
                                                            'extendCoverEdges(container, wrap, width, '
                                                            'height, inset, settings.bleed);\n'
                                                            "    wrap.style.left = inset + 'mm';\n"
                                                            "    wrap.style.top = inset + 'mm';\n"
                                                            '    if (settings.marks) addCropMarks(container, '
                                                            'width, height, inset, settings.bleed);\n'
                                                            '}\n'
                                                            '\n'
                                                            "shell?.addEventListener('click', async event => "
                                                            '{\n'
                                                            '    const button = '
                                                            "event.target.closest('[data-production-action]');\n"
                                                            '    if (!button || button.disabled || printing) '
                                                            'return;\n'
                                                            '    const panel = '
                                                            "button.closest('[data-design-panel]');\n"
                                                            '    const settings = '
                                                            'productionSettings(panel);\n'
                                                            '    const report = '
                                                            "panel.querySelector('[data-print-report]');\n"
                                                            '    if (button.dataset.productionAction === '
                                                            "'check') {\n"
                                                            '        button.disabled = true;\n'
                                                            "        report.textContent = 'Checking book…';\n"
                                                            '        try {\n'
                                                            '            await settleBookLayout();\n'
                                                            '            const result = await '
                                                            'inspectProduction(settings);\n'
                                                            "            report.replaceChildren(node('p', "
                                                            'result.dimensions));\n'
                                                            '            if (result.warnings.length) {\n'
                                                            "                const list = node('ul');\n"
                                                            '                for (const warning of '
                                                            "result.warnings) list.append(node('li', "
                                                            'warning));\n'
                                                            '                report.append(list);\n'
                                                            "            } else report.append(node('p', 'No "
                                                            "issues detected by these checks.'));\n"
                                                            '        } catch (_) {\n'
                                                            "            report.textContent = 'Preflight "
                                                            "could not read the current layout.';\n"
                                                            '        } finally {\n'
                                                            '            button.disabled = false;\n'
                                                            '        }\n'
                                                            '    } else {\n'
                                                            '        const coverOnly = '
                                                            "button.dataset.productionAction === 'cover';\n"
                                                            "        report.textContent = 'In the print "
                                                            'dialog, save as PDF at 100% with headers and '
                                                            "footers off.';\n"
                                                            '        await exportPdf(coverOnly, settings);\n'
                                                            '    }\n'
                                                            '}, listenerOptions);\n'
                                                            '\n'
                                                            "window.addEventListener('afterprint', () => "
                                                            'finishPrint());'),
                                                           ('Math.max(0,pages.length-2)/2',
                                                            'Math.max(0,pages.length-3)/2')],
 'src/fable_realm/ui/assets/interface/book_preview_layout.html': [('</style>',
                                                                   '.rr-book-design '
                                                                   '.rr-edition-production:not([hidden]) {\n'
                                                                   '    display: grid;\n'
                                                                   '    grid-template-columns: repeat(2, '
                                                                   'minmax(0, 1fr));\n'
                                                                   '    align-items: end;\n'
                                                                   '    gap: 8px;\n'
                                                                   '}\n'
                                                                   '.rr-edition-production '
                                                                   '[data-edition-feedback], '
                                                                   '.rr-production-report { grid-column: 1 / '
                                                                   '-1; }\n'
                                                                   '.rr-production-report { max-height: '
                                                                   '145px; overflow: auto; line-height: 1.4; '
                                                                   '}\n'
                                                                   '.rr-production-report p, '
                                                                   '.rr-production-report ul { margin: 4px '
                                                                   '0; }\n'
                                                                   '.rr-book-design .rr-edition-production '
                                                                   '.rr-production-check { display: flex; '
                                                                   'flex-direction: row; align-items: '
                                                                   'center; }\n'
                                                                   '.rr-book-design:has([data-design-panel="editions"]:not([hidden])) '
                                                                   '> .rr-book-reset,\n'
                                                                   '.rr-book-design:has([data-design-panel="print"]:not([hidden])) '
                                                                   '> .rr-book-reset { display: none; }\n'
                                                                   '.st-key-rr_book_edition_bridge { '
                                                                   'display: none !important; }\n'
                                                                   '</style>')],
 'src/fable_realm/ui/book_preview.py': [('preview.thumbnail((1440, 1600))',
                                         'preview.thumbnail((3600, 3600))'),
                                        ('preview.save(buffer, format="JPEG", quality=84)',
                                         'preview.save(buffer, format="JPEG", quality=93)'),
                                        ('            "image": images.get(image_id, ""),',
                                         '            "image": images.get(image_id, ""),\n'
                                         '            "imageMissing": image_id is not None and not '
                                         'images.get(image_id),'),
                                        ('import logging\n', 'import logging\nfrom pathlib import Path\n'),
                                        ('from ._assets import read_ui_asset\n',
                                         'from ._assets import read_ui_asset\n'
                                         '\n'
                                         '\n'
                                         '_edition_bridge = components.declare_component(\n'
                                         '    "fable_book_editions", path=str(Path(__file__).parent / '
                                         '"book_edition_frontend")\n'
                                         ')\n'),
                                        ('def render_book_preview(title, scenes, story, load_image, '
                                         'preference_key, preset_key=None):',
                                         'def render_book_preview(title, scenes, story, load_image, '
                                         'preference_key, preset_key=None,\n'
                                         '                        *, project_id=None, user_id=None):'),
                                        ('    return \'<div class="rr-book-panels">\' + '
                                         "_book_structure(chapters) + _cover_designer(chapters) + '</div>'",
                                         '    _render_book_editions(preference_key, project_id, user_id)\n'
                                         '    return \'<div class="rr-book-panels">\' + '
                                         "_book_structure(chapters) + _cover_designer(chapters) + '</div>'"),
                                        ('\ndef _book_structure(chapters):',
                                         '\n'
                                         'def _render_book_editions(scope, project_id, user_id):\n'
                                         '    """Exchange explicit save and restore requests with the book '
                                         'iframe."""\n'
                                         '    if project_id is None or user_id is None:\n'
                                         '        return\n'
                                         '\n'
                                         '    from ..infrastructure.book_edition_repository import '
                                         'book_editions\n'
                                         '\n'
                                         '    state_key = f"book_edition_state_{scope}"\n'
                                         '    state = st.session_state.get(state_key)\n'
                                         '    if state is None:\n'
                                         '        try:\n'
                                         '            revisions, _ = book_editions(project_id, user_id)\n'
                                         '            state = {"scope": scope, "revisions": revisions}\n'
                                         '        except Exception:\n'
                                         '            logging.getLogger(__name__).exception("Could not read '
                                         'book editions")\n'
                                         '            state = {"scope": scope, "revisions": [], "error": '
                                         '"Could not read project editions. Try Refresh."}\n'
                                         '        st.session_state[state_key] = state\n'
                                         '\n'
                                         '    with st.container(key="rr_book_edition_bridge"):\n'
                                         '        action = _edition_bridge(state=state, '
                                         'key=f"book_edition_bridge_{scope}")\n'
                                         '    if not isinstance(action, dict) or action.get("scope") != '
                                         'scope:\n'
                                         '        return\n'
                                         '    identifier = action.get("id")\n'
                                         '    if not isinstance(identifier, str) or len(identifier) != 36 or '
                                         'identifier == state.get("ack"):\n'
                                         '        return\n'
                                         '\n'
                                         '    updated = {"scope": scope, "revisions": state["revisions"], '
                                         '"ack": identifier}\n'
                                         '    try:\n'
                                         '        operation = action.get("op")\n'
                                         '        if operation == "save":\n'
                                         '            name = action.get("name")\n'
                                         '            note = action.get("note")\n'
                                         '            snapshot = action.get("snapshot")\n'
                                         '            if not isinstance(name, str) or not name.strip() or '
                                         'len(name) > 80:\n'
                                         '                raise ValueError("Enter an edition name of 1–80 '
                                         'characters.")\n'
                                         '            if not isinstance(note, str) or len(note) > 240:\n'
                                         '                raise ValueError("A revision note can contain up '
                                         'to 240 characters.")\n'
                                         '            if not isinstance(snapshot, dict) or '
                                         'snapshot.get("schema") != 1:\n'
                                         '                raise ValueError("Invalid book snapshot.")\n'
                                         '            for key in ("design", "cover", "art", "matter"):\n'
                                         '                if not isinstance(snapshot.get(key), dict):\n'
                                         '                    raise ValueError("Invalid book snapshot.")\n'
                                         '            if len(json.dumps(snapshot, '
                                         'ensure_ascii=False).encode("utf-8")) > 512_000:\n'
                                         '                raise ValueError("This book snapshot exceeds 512 '
                                         'KB.")\n'
                                         '            action = {**action, "name": name.strip(), "note": '
                                         'note.strip()}\n'
                                         '        elif operation not in {"load", "refresh"}:\n'
                                         '            raise ValueError("Invalid edition action.")\n'
                                         '        revisions, loaded = book_editions(project_id, user_id, '
                                         'action)\n'
                                         '        updated.update(revisions=revisions, loaded=loaded, '
                                         'op=operation)\n'
                                         '    except ValueError as error:\n'
                                         '        updated["error"] = str(error)\n'
                                         '    except Exception:\n'
                                         '        logging.getLogger(__name__).exception("Could not update '
                                         'book editions")\n'
                                         '        updated["error"] = "Could not update project editions. Try '
                                         'again."\n'
                                         '    st.session_state[state_key] = updated\n'
                                         '    st.rerun()\n'
                                         '\n'
                                         '\n'
                                         'def _book_structure(chapters):'),
                                        ('# Return to Reading Mode and verify playback can start again.',
                                         '# Save a named edition twice. Load the older revision and check '
                                         'cover, crop, layout and matter.\n'
                                         '# Open the same project in another browser and load a revision '
                                         'from its history.\n'
                                         '# Run preflight on low-resolution art and export the interior and '
                                         'a cover wrap with crop marks.\n'
                                         '# Return to Reading Mode and verify playback can start again.')],
 'src/fable_realm/ui/final_story_page.py': [('            title, scenes, story, lambda item: '
                                             '_scene_image(studio, story, item), preference_key, '
                                             'preset_key,\n'
                                             '        )',
                                             '            title, scenes, story, lambda item: '
                                             '_scene_image(studio, story, item), preference_key, '
                                             'preset_key,\n'
                                             '            project_id=project.id, user_id=user_id,\n'
                                             '        )')]}

new_files = {'src/fable_realm/infrastructure/book_edition_repository.py': '"""Store immutable book design revisions '
                                                              'under their owning project."""\n'
                                                              'from uuid import UUID\n'
                                                              '\n'
                                                              'from psycopg2.extras import Json\n'
                                                              '\n'
                                                              'from .database_connection import '
                                                              'get_connection\n'
                                                              '\n'
                                                              '\n'
                                                              'def book_editions(project_id, user_id, '
                                                              'action=None):\n'
                                                              '    """List revisions and optionally save or '
                                                              'read one in the same transaction."""\n'
                                                              '    connection = get_connection()\n'
                                                              '    try:\n'
                                                              '        with connection, connection.cursor() '
                                                              'as cursor:\n'
                                                              '            cursor.execute(\n'
                                                              '                "SELECT id FROM '
                                                              'story_projects WHERE id = %s AND user_id = %s '
                                                              'FOR UPDATE",\n'
                                                              '                (str(project_id), user_id),\n'
                                                              '            )\n'
                                                              '            if cursor.fetchone() is None:\n'
                                                              '                raise ValueError("This '
                                                              'project is unavailable.")\n'
                                                              '\n'
                                                              '            cursor.execute("SELECT '
                                                              'to_regclass(\'book_edition_revisions\')")\n'
                                                              '            if cursor.fetchone()[0] is None:\n'
                                                              '                if not action or action["op"] '
                                                              '!= "save":\n'
                                                              '                    return [], None\n'
                                                              '                # Serialize the first '
                                                              'migration across projects.\n'
                                                              '                cursor.execute("SELECT '
                                                              'pg_advisory_xact_lock(615283929)")\n'
                                                              '                cursor.execute("""\n'
                                                              '                    CREATE TABLE IF NOT '
                                                              'EXISTS book_edition_revisions (\n'
                                                              '                        project_id TEXT NOT '
                                                              'NULL REFERENCES story_projects(id) ON DELETE '
                                                              'CASCADE,\n'
                                                              '                        event_id UUID NOT '
                                                              'NULL,\n'
                                                              '                        edition TEXT NOT '
                                                              'NULL,\n'
                                                              '                        note TEXT NOT NULL,\n'
                                                              '                        snapshot JSONB NOT '
                                                              'NULL,\n'
                                                              '                        created_at '
                                                              'TIMESTAMPTZ NOT NULL DEFAULT '
                                                              'clock_timestamp(),\n'
                                                              '                        PRIMARY KEY '
                                                              '(project_id, event_id)\n'
                                                              '                    )\n'
                                                              '                """)\n'
                                                              '                cursor.execute("""\n'
                                                              '                    CREATE INDEX IF NOT '
                                                              'EXISTS book_edition_revisions_recent\n'
                                                              '                    ON book_edition_revisions '
                                                              '(project_id, created_at DESC)\n'
                                                              '                """)\n'
                                                              '\n'
                                                              '            result = None\n'
                                                              '            if action and action["op"] == '
                                                              '"save":\n'
                                                              '                cursor.execute("""\n'
                                                              '                    INSERT INTO '
                                                              'book_edition_revisions '
                                                              '(project_id,event_id,edition,note,snapshot)\n'
                                                              '                    VALUES (%s,%s,%s,%s,%s) '
                                                              'ON CONFLICT (project_id,event_id) DO NOTHING\n'
                                                              '                """, (str(project_id), '
                                                              'str(UUID(action["id"])), action["name"],\n'
                                                              '                      action["note"], '
                                                              'Json(action["snapshot"])))\n'
                                                              '            elif action and action["op"] == '
                                                              '"load":\n'
                                                              '                cursor.execute("""\n'
                                                              '                    SELECT edition,snapshot '
                                                              'FROM book_edition_revisions\n'
                                                              '                    WHERE project_id = %s AND '
                                                              'event_id = %s\n'
                                                              '                """, (str(project_id), '
                                                              'str(UUID(action["revision"]))))\n'
                                                              '                row = cursor.fetchone()\n'
                                                              '                if row is None:\n'
                                                              '                    raise ValueError("This '
                                                              'revision is unavailable.")\n'
                                                              '                result = {"name": row[0], '
                                                              '"snapshot": row[1]}\n'
                                                              '\n'
                                                              '            cursor.execute("""\n'
                                                              '                SELECT event_id::text, '
                                                              'edition, note, created_at\n'
                                                              '                FROM book_edition_revisions '
                                                              'WHERE project_id = %s\n'
                                                              '                ORDER BY created_at DESC, '
                                                              'event_id DESC\n'
                                                              '            """, (str(project_id),))\n'
                                                              '            revisions = []\n'
                                                              '            for identifier, name, note, '
                                                              'timestamp in cursor.fetchall():\n'
                                                              '                revisions.append({\n'
                                                              '                    "id": identifier, "name": '
                                                              'name, "note": note, "at": '
                                                              'timestamp.isoformat(),\n'
                                                              '                })\n'
                                                              '            return revisions, result\n'
                                                              '    finally:\n'
                                                              '        connection.close()\n'
                                                              '\n'
                                                              '\n'
                                                              '# MANUAL TESTS\n'
                                                              '# Save two revisions and load the first one. '
                                                              'Open the project in another browser.\n'
                                                              '# Confirm the same project ID with a '
                                                              'different user cannot list, save or load '
                                                              'editions.\n',
 'src/fable_realm/ui/book_edition_frontend/index.html': '<!doctype html>\n'
                                                        '<html lang="en"><meta charset="utf-8"><title>Book '
                                                        'edition storage</title>\n'
                                                        '<script>\n'
                                                        'const host = window.parent;\n'
                                                        "const protocol = 'fable:book-edition:';\n"
                                                        'let state;\n'
                                                        'const listeners = new AbortController();\n'
                                                        'const options = {signal: listeners.signal};\n'
                                                        'window.addEventListener("pagehide", () => '
                                                        'listeners.abort(), {once: true});\n'
                                                        'function send(type, extra = {}) {\n'
                                                        '    host.postMessage({isStreamlitMessage: true, '
                                                        "type: 'streamlit:' + type, ...extra}, "
                                                        'location.origin);\n'
                                                        '}\n'
                                                        'function report() {\n'
                                                        '    if (state) host.document.dispatchEvent(new '
                                                        "host.CustomEvent(protocol + 'state', {detail: "
                                                        'state}));\n'
                                                        '}\n'
                                                        'host.document.addEventListener(protocol + '
                                                        "'request', event => {\n"
                                                        '    if (event.detail.scope === state?.scope) '
                                                        'report();\n'
                                                        '}, options);\n'
                                                        "host.document.addEventListener(protocol + 'action', "
                                                        'event => {\n'
                                                        '    if (event.detail.scope !== state?.scope) '
                                                        'return;\n'
                                                        "    send('setComponentValue', {value: event.detail, "
                                                        "dataType: 'json'});\n"
                                                        '}, options);\n'
                                                        "window.addEventListener('message', event => {\n"
                                                        '    if (event.source !== host || event.origin !== '
                                                        'location.origin ||\n'
                                                        "        event.data?.type !== 'streamlit:render') "
                                                        'return;\n'
                                                        '    state = event.data.args.state;\n'
                                                        '    report();\n'
                                                        '});\n'
                                                        "send('componentReady', {apiVersion: 1});\n"
                                                        "send('setFrameHeight', {height: 0});\n"
                                                        '</script></html>\n'}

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
    backup=root / datetime.now().strftime("reading_room_09jk_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Reading Room 09J + 09K. Kopia:",backup)

if __name__=="__main__":
    main()

