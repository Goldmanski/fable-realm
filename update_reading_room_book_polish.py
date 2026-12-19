"""Fable Realm - Book Workspace Polish 09M."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/assets/interface/book_designer.html': [('        <div class="rr-design-tabs"',
                                                             '        <small class="rr-draft-status" '
                                                             'data-draft-status role="status"></small>\n'
                                                             '        <div class="rr-design-tabs"'),
                                                            ('            <span data-edition-feedback '
                                                             'role="status">Connecting to project '
                                                             'storage…</span>',
                                                             '            <span data-edition-feedback '
                                                             'role="status">Connecting to project '
                                                             'storage…</span>\n'
                                                             '<div class="rr-compare" data-edition-compare>\n'
                                                             '    <details>\n'
                                                             '        <summary>Compare two '
                                                             'revisions</summary>\n'
                                                             '        <div class="rr-compare-fields">\n'
                                                             '            <label>First revision <select '
                                                             'aria-label="First revision"></select></label>\n'
                                                             '            <label>Second revision <select '
                                                             'aria-label="Second '
                                                             'revision"></select></label>\n'
                                                             '            <button type="button" '
                                                             'data-compare-run>Compare</button>\n'
                                                             '            <p data-compare-feedback '
                                                             'role="status"></p>\n'
                                                             '        </div>\n'
                                                             '        <div data-compare-result '
                                                             'class="rr-compare-result"></div>\n'
                                                             '    </details>\n'
                                                             '</div>'),
                                                            ('<label><span>Drop caps</span><select '
                                                             'data-book-design="dropCaps">',
                                                             '<label><span>Drop caps</span><select '
                                                             'data-book-design="dropCaps" '
                                                             'aria-describedby="rr-drop-cap-help">'),
                                                            ('                <label><span>Page '
                                                             'numbers</span>',
                                                             '                <small class="rr-context-help" '
                                                             'id="rr-drop-cap-help">A large initial letter '
                                                             'at the start of a passage.</small>\n'
                                                             '                <label><span>Page '
                                                             'numbers</span>'),
                                                            ('            <label '
                                                             'class="rr-production-check">',
                                                             '            <details class="rr-context-help">\n'
                                                             '                <summary>Bleed, crop marks and '
                                                             'DPI</summary>\n'
                                                             '                <p>Bleed extends the artwork '
                                                             'beyond the trim line. Crop marks show where to '
                                                             'cut. Target DPI sets the image quality warning '
                                                             'threshold.</p>\n'
                                                             '            </details>\n'
                                                             '            <label '
                                                             'class="rr-production-check">')],
 'src/fable_realm/ui/assets/interface/book_preview.html': [('</style>\n<style id="book-print-size">',
                                                            '#rr-thumbnail-tray {\n'
                                                            '    position: fixed;\n'
                                                            '    inset: auto 8px 55px;\n'
                                                            '    z-index: 20;\n'
                                                            '    background: #171b28;\n'
                                                            '    color: #e6edff;\n'
                                                            '    border: 1px solid #57617a;\n'
                                                            '    border-radius: 6px;\n'
                                                            '    padding: 6px;\n'
                                                            '}\n'
                                                            '#rr-thumbnail-tray[hidden] { display: none; }\n'
                                                            '.rr-thumbnail-heading { display: flex; '
                                                            'justify-content: space-between; align-items: '
                                                            'center; padding: 0 5px 5px; }\n'
                                                            '#rr-thumbnail-list { position: relative; '
                                                            'display: flex; gap: 7px; overflow-x: auto; '
                                                            'padding: 3px; }\n'
                                                            '#rr-thumbnail-tray button {\n'
                                                            '    background: #232a3b; color: #edf2ff; '
                                                            'border: 1px solid #505c75;\n'
                                                            '    border-radius: 4px; cursor: pointer; font: '
                                                            'inherit;\n'
                                                            '}\n'
                                                            '#rr-thumbnail-list button {\n'
                                                            '    flex: none; display: grid; justify-items: '
                                                            'center; gap: 4px; padding: 4px;\n'
                                                            '    min-width: calc(var(--mini-width) + 10px);\n'
                                                            '}\n'
                                                            '#rr-thumbnail-list button[aria-current="page"] '
                                                            '{ outline: 2px solid #e8bc69; outline-offset: '
                                                            '-2px; }\n'
                                                            '.rr-mini-viewport { display: block; position: '
                                                            'relative; overflow: hidden; width: '
                                                            'var(--mini-width); height: var(--mini-height); '
                                                            'background: #303b50; }\n'
                                                            '.rr-mini-viewport .page { position: absolute; '
                                                            'inset: 0; transform: scale(var(--mini-scale)); '
                                                            'transform-origin: top left; margin: 0; }\n'
                                                            '.rr-mini-number { font-size: 11px; }\n'
                                                            '</style>\n'
                                                            '<style id="book-print-size">'),
                                                           ('<article id="book-print" aria-label="Book for '
                                                            'printing"></article>',
                                                            '<aside id="rr-thumbnail-tray" aria-label="Page '
                                                            'thumbnails" hidden>\n'
                                                            '    <div '
                                                            'class="rr-thumbnail-heading"><span>Pages</span><button '
                                                            'type="button" id="rr-thumbnail-close" '
                                                            'aria-label="Close page '
                                                            'thumbnails">×</button></div>\n'
                                                            '    <div id="rr-thumbnail-list"></div>\n'
                                                            '</aside>\n'
                                                            '<article id="book-print" aria-label="Book for '
                                                            'printing"></article>'),
                                                           ('        <button id="view" '
                                                            'type="button">Spread</button>',
                                                            '        <button id="view" '
                                                            'type="button">Spread</button>\n'
                                                            '        <button id="rr-thumbnails-toggle" '
                                                            'type="button" aria-expanded="false" '
                                                            'aria-controls="rr-thumbnail-tray">Pages</button>\n'
                                                            '        <button id="rr-book-undo" type="button" '
                                                            'aria-label="Undo book edit" title="Undo book '
                                                            'edit (Ctrl+Z)" disabled>↶</button>\n'
                                                            '        <button id="rr-book-redo" type="button" '
                                                            'aria-label="Redo book edit" title="Redo book '
                                                            'edit (Ctrl+Y)" disabled>↷</button>'),
                                                           ('function compose() {\n',
                                                            'function compose() {\n'
                                                            '    invalidateThumbnails();\n'),
                                                           ('    current = target;\n',
                                                            '    current = target;\n'
                                                            '    highlightThumbnail(true);\n'),
                                                           ('    syncPublish();\n    const panel',
                                                            '    syncPublish();\n'
                                                            '    updateHistoryButtons();\n'
                                                            '    const panel'),
                                                           ('    if (designFrame) return;\n'
                                                            '    designFrame = requestAnimationFrame',
                                                            '    scheduleDraft();\n'
                                                            '    if (designFrame) return;\n'
                                                            '    designFrame = requestAnimationFrame'),
                                                           ('    coverDirty=true;\n    if (commit)',
                                                            '    coverDirty=true;\n'
                                                            '    scheduleDraft();\n'
                                                            '    if (commit)'),
                                                           ('        artDirty = true;\n'
                                                            '        if (before.layout',
                                                            '        artDirty = true;\n'
                                                            '        scheduleDraft();\n'
                                                            '        if (before.layout'),
                                                           ('        matterDirty=true;\n'
                                                            '    }\n'
                                                            '    const key=selectedMatter;',
                                                            '        matterDirty=true;\n'
                                                            '        scheduleDraft();\n'
                                                            '    }\n'
                                                            '    const key=selectedMatter;'),
                                                           ('function restoreBookSnapshot(snapshot) {',
                                                            'function restoreBookSnapshot(snapshot, target = '
                                                            '0) {\n'
                                                            '    if (coverFrame) '
                                                            'cancelAnimationFrame(coverFrame);\n'
                                                            '    coverFrame = 0;'),
                                                           ('    show(0);\n    syncCoverPanel();',
                                                            '    show(target);\n    syncCoverPanel();'),
                                                           ('        '
                                                            'restoreBookSnapshot(state.loaded.snapshot);',
                                                            '        if (draftTimer) checkpointEdit();\n'
                                                            '        '
                                                            'restoreBookSnapshot(state.loaded.snapshot);\n'
                                                            '        checkpointEdit();'),
                                                           ('    editionState = state;\n    editionMessage',
                                                            '    editionState = state;\n'
                                                            "    if (state.op === 'compare' || state.ack === "
                                                            'comparing && comparing) {\n'
                                                            "        comparing = '';\n"
                                                            '        comparison = state.comparison || null;\n'
                                                            "        comparisonMessage = state.error || '';\n"
                                                            '        if (!comparison) '
                                                            "shell?.querySelector('[data-compare-result]')?.replaceChildren();\n"
                                                            '    }\n'
                                                            '    editionMessage'),
                                                           ("        (editionState ? 'Save a revision to "
                                                            "keep this design in the project.' : 'Connecting "
                                                            "to project storage…');\n"
                                                            '}',
                                                            "        (editionState ? 'Save a revision to "
                                                            "keep this design in the project.' : 'Connecting "
                                                            "to project storage…');\n"
                                                            '    syncComparisonPanel();\n'
                                                            '}'),
                                                           ('if (book.frozen) '
                                                            'restoreBookSnapshot(book.frozen.snapshot);\n'
                                                            'else {\n'
                                                            '    drawCovers();\n'
                                                            '    applyDesign();\n'
                                                            '    compose();\n'
                                                            '    show(0);\n'
                                                            '}\n'
                                                            "editionEvent('request', {});",
                                                            'const draftKey = book.preferenceKey ? '
                                                            "'fable.book.draft.' + book.preferenceKey : '';\n"
                                                            'let draftTimer = 0;\n'
                                                            'let editHistory = [];\n'
                                                            'let editIndex = -1;\n'
                                                            "let draftStatus = '';\n"
                                                            'let comparison;\n'
                                                            "let comparing = '';\n"
                                                            "let comparisonMessage = '';\n"
                                                            'let previewVersion = 0;\n'
                                                            'let renderedVersion = -1;\n'
                                                            'let thumbnailObserver;\n'
                                                            'let thumbnailFrame = 0;\n'
                                                            '\n'
                                                            'const thumbnailToggle = '
                                                            "document.getElementById('rr-thumbnails-toggle');\n"
                                                            'const thumbnailTray = '
                                                            "document.getElementById('rr-thumbnail-tray');\n"
                                                            'const thumbnailList = '
                                                            "document.getElementById('rr-thumbnail-list');\n"
                                                            '\n'
                                                            'function currentSnapshot() {\n'
                                                            '    return {schema: 1, design: nextDesign || '
                                                            'design, cover: coverDesign,\n'
                                                            '        art: Object.fromEntries(sceneArt), '
                                                            'matter};\n'
                                                            '}\n'
                                                            '\n'
                                                            'function readDraft() {\n'
                                                            '    if (!draftKey) return null;\n'
                                                            '    try {\n'
                                                            '        const saved = '
                                                            'JSON.parse(localStorage.getItem(draftKey));\n'
                                                            "        if (saved?.schema === 1 && ['design', "
                                                            "'cover', 'art', 'matter'].every(key =>\n"
                                                            '            saved[key] && typeof saved[key] === '
                                                            "'object' && !Array.isArray(saved[key]))) return "
                                                            'saved;\n'
                                                            '    } catch (_) { /* Read the earlier per-panel '
                                                            'settings if the draft is unavailable. */ }\n'
                                                            '    return null;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function updateHistoryButtons() {\n'
                                                            '    const button = id => '
                                                            'document.getElementById(id);\n'
                                                            "    button('rr-book-undo').disabled = editIndex "
                                                            '< 1;\n'
                                                            "    button('rr-book-redo').disabled = editIndex "
                                                            '< 0 || editIndex >= editHistory.length - 1;\n'
                                                            '    const status = '
                                                            "shell?.querySelector('[data-draft-status]');\n"
                                                            '    if (status && status.textContent !== '
                                                            'draftStatus) status.textContent = draftStatus;\n'
                                                            '}\n'
                                                            '\n'
                                                            'function saveDraft() {\n'
                                                            '    if (!draftKey) return;\n'
                                                            '    try {\n'
                                                            '        localStorage.setItem(draftKey, '
                                                            'JSON.stringify(currentSnapshot()));\n'
                                                            "        draftStatus = 'Draft saved in this "
                                                            "browser';\n"
                                                            '    } catch (_) {\n'
                                                            "        draftStatus = 'Draft storage "
                                                            "unavailable';\n"
                                                            '    }\n'
                                                            '    updateHistoryButtons();\n'
                                                            '}\n'
                                                            '\n'
                                                            'function checkpointEdit() {\n'
                                                            '    clearTimeout(draftTimer);\n'
                                                            '    draftTimer = 0;\n'
                                                            '    if (!draftKey) return;\n'
                                                            '    const entry = '
                                                            'JSON.stringify(currentSnapshot());\n'
                                                            '    if (entry !== editHistory[editIndex]) {\n'
                                                            '        editHistory = editHistory.slice(0, '
                                                            'editIndex + 1);\n'
                                                            '        editHistory.push(entry);\n'
                                                            '        if (editHistory.length > 50) '
                                                            'editHistory.shift();\n'
                                                            '        editIndex = editHistory.length - 1;\n'
                                                            '    }\n'
                                                            '    saveDraft();\n'
                                                            '}\n'
                                                            '\n'
                                                            'function scheduleDraft() {\n'
                                                            '    if (!draftKey || editIndex < 0) return;\n'
                                                            "    draftStatus = 'Saving draft…';\n"
                                                            '    updateHistoryButtons();\n'
                                                            '    clearTimeout(draftTimer);\n'
                                                            '    draftTimer = setTimeout(checkpointEdit, '
                                                            '450);\n'
                                                            '    invalidateThumbnails();\n'
                                                            '}\n'
                                                            '\n'
                                                            'function historyStep(delta) {\n'
                                                            '    if (draftTimer) checkpointEdit();\n'
                                                            '    const nextIndex = editIndex + delta;\n'
                                                            '    if (nextIndex < 0 || nextIndex >= '
                                                            'editHistory.length) return;\n'
                                                            '    editIndex = nextIndex;\n'
                                                            '    '
                                                            'restoreBookSnapshot(JSON.parse(editHistory[editIndex]), '
                                                            'current);\n'
                                                            '    saveDraft();\n'
                                                            '}\n'
                                                            '\n'
                                                            "document.getElementById('rr-book-undo').addEventListener('click', "
                                                            '() => historyStep(-1));\n'
                                                            "document.getElementById('rr-book-redo').addEventListener('click', "
                                                            '() => historyStep(1));\n'
                                                            '\n'
                                                            'function historyShortcut(event) {\n'
                                                            '    const root = '
                                                            "shell?.querySelector('.st-key-rr_frame');\n"
                                                            '    if (!draftKey || !bookHost?.isConnected || '
                                                            'event.defaultPrevented || event.isComposing || '
                                                            'event.altKey) return;\n'
                                                            '    if (event.currentTarget === shell && '
                                                            '!root?.contains(event.target)) return;\n'
                                                            '    if '
                                                            '(event.target.closest(\'input[type="text"], '
                                                            'input:not([type]), input[type="search"], '
                                                            'input[type="number"], textarea, '
                                                            '[contenteditable]:not([contenteditable="false"])\')) '
                                                            'return;\n'
                                                            '    if (!(event.ctrlKey || event.metaKey)) '
                                                            'return;\n'
                                                            '    const key = event.key.toLowerCase();\n'
                                                            "    if (key !== 'z' && key !== 'y') return;\n"
                                                            '    event.preventDefault();\n'
                                                            "    historyStep(key === 'y' || event.shiftKey ? "
                                                            '1 : -1);\n'
                                                            '}\n'
                                                            '\n'
                                                            "document.addEventListener('keydown', "
                                                            'historyShortcut);\n'
                                                            "shell?.addEventListener('keydown', "
                                                            'historyShortcut, listenerOptions);\n'
                                                            "window.addEventListener('pagehide', () => {\n"
                                                            '    if (draftTimer) checkpointEdit();\n'
                                                            '}, {once: true});\n'
                                                            '\n'
                                                            'function highlightThumbnail(reveal = false) {\n'
                                                            '    if (thumbnailTray.hidden) return;\n'
                                                            '    const previous = '
                                                            "thumbnailList.querySelector('[aria-current]');\n"
                                                            '    const button = '
                                                            'thumbnailList.children[current];\n'
                                                            '    if (previous !== button) '
                                                            "previous?.removeAttribute('aria-current');\n"
                                                            '    if (button) {\n'
                                                            "        button.setAttribute('aria-current', "
                                                            "'page');\n"
                                                            '        if (reveal) thumbnailList.scrollLeft = '
                                                            'button.offsetLeft - thumbnailList.clientWidth / '
                                                            '2 + button.offsetWidth / 2;\n'
                                                            '    }\n'
                                                            '}\n'
                                                            '\n'
                                                            'function renderThumbnail(button) {\n'
                                                            '    const page = '
                                                            'pages[Number(button.dataset.page)];\n'
                                                            '    if (!page || '
                                                            'button.firstChild.childElementCount) return;\n'
                                                            '    const copy = page.cloneNode(true);\n'
                                                            "    copy.classList.remove('solo', 'left', "
                                                            "'right', 'turn-under-page');\n"
                                                            '    for (const element of '
                                                            "copy.querySelectorAll('[id]')) "
                                                            "element.removeAttribute('id');\n"
                                                            '    copy.inert = true;\n'
                                                            '    button.firstChild.append(copy);\n'
                                                            '}\n'
                                                            '\n'
                                                            'function syncThumbnails() {\n'
                                                            '    thumbnailFrame = 0;\n'
                                                            '    if (thumbnailTray.hidden) return;\n'
                                                            '    if (renderedVersion === previewVersion) {\n'
                                                            '        highlightThumbnail(true);\n'
                                                            '        return;\n'
                                                            '    }\n'
                                                            '    const format = bookFormat(design);\n'
                                                            '    const scale = 66 / Math.max(format.width, '
                                                            'format.height);\n'
                                                            '    '
                                                            "thumbnailList.style.setProperty('--mini-scale', "
                                                            'scale);\n'
                                                            '    '
                                                            "thumbnailList.style.setProperty('--mini-width', "
                                                            "format.width * scale + 'px');\n"
                                                            '    '
                                                            "thumbnailList.style.setProperty('--mini-height', "
                                                            "format.height * scale + 'px');\n"
                                                            '    thumbnailObserver?.disconnect();\n'
                                                            '    thumbnailObserver = new '
                                                            'IntersectionObserver((entries, observer) => {\n'
                                                            '        for (const entry of entries) {\n'
                                                            '            if (entry.isIntersecting && '
                                                            'entry.target.isConnected) {\n'
                                                            '                renderThumbnail(entry.target);\n'
                                                            '                '
                                                            'observer.unobserve(entry.target);\n'
                                                            '            }\n'
                                                            '        }\n'
                                                            "    }, {root: thumbnailList, rootMargin: '0px "
                                                            "120px'});\n"
                                                            '    const items = '
                                                            'document.createDocumentFragment();\n'
                                                            '    for (const [index, page] of '
                                                            'pages.entries()) {\n'
                                                            '        const label = '
                                                            "page.getAttribute('aria-label') || 'Sheet ' + "
                                                            '(index + 1);\n'
                                                            "        const button = node('button');\n"
                                                            "        button.type = 'button';\n"
                                                            '        button.dataset.page = index;\n'
                                                            '        button.title = label;\n'
                                                            "        button.setAttribute('aria-label', label "
                                                            "+ ' · sheet ' + (index + 1));\n"
                                                            "        const viewport = node('span', '', "
                                                            "'rr-mini-viewport');\n"
                                                            "        viewport.setAttribute('aria-hidden', "
                                                            "'true');\n"
                                                            "        button.append(viewport, node('span', "
                                                            "String(index + 1), 'rr-mini-number'));\n"
                                                            '        items.append(button);\n'
                                                            '        thumbnailObserver.observe(button);\n'
                                                            '    }\n'
                                                            '    thumbnailList.replaceChildren(items);\n'
                                                            '    renderedVersion = previewVersion;\n'
                                                            '    highlightThumbnail(true);\n'
                                                            '}\n'
                                                            '\n'
                                                            'function invalidateThumbnails() {\n'
                                                            '    previewVersion++;\n'
                                                            '    if (!thumbnailTray.hidden && '
                                                            '!thumbnailFrame) thumbnailFrame = '
                                                            'requestAnimationFrame(syncThumbnails);\n'
                                                            '}\n'
                                                            '\n'
                                                            'function toggleThumbnails(open) {\n'
                                                            '    thumbnailTray.hidden = !open;\n'
                                                            '    '
                                                            "thumbnailToggle.setAttribute('aria-expanded', "
                                                            'String(open));\n'
                                                            '    if (open) syncThumbnails();\n'
                                                            '    else thumbnailToggle.focus();\n'
                                                            '}\n'
                                                            '\n'
                                                            "thumbnailToggle.addEventListener('click', () => "
                                                            'toggleThumbnails(thumbnailTray.hidden));\n'
                                                            "document.getElementById('rr-thumbnail-close').addEventListener('click', "
                                                            '() => toggleThumbnails(false));\n'
                                                            "thumbnailList.addEventListener('click', event "
                                                            '=> {\n'
                                                            '    const button = '
                                                            "event.target.closest('[data-page]');\n"
                                                            '    if (button) '
                                                            'show(Number(button.dataset.page), true);\n'
                                                            '});\n'
                                                            "thumbnailTray.addEventListener('keydown', event "
                                                            '=> {\n'
                                                            "    if (event.key === 'Escape') "
                                                            'toggleThumbnails(false);\n'
                                                            '});\n'
                                                            '\n'
                                                            'function syncComparisonPanel() {\n'
                                                            '    const panel = '
                                                            "shell?.querySelector('[data-edition-compare]');\n"
                                                            '    if (!panel) return;\n'
                                                            '    const options = (editionState?.revisions || '
                                                            '[]).map(item =>\n'
                                                            "        [item.id, item.name + (item.frozen ? ' "
                                                            "· Frozen' : '') + ' · ' + (item.note ? "
                                                            "item.note + ' · ' : '') +\n"
                                                            '            new '
                                                            'Date(item.at).toLocaleString()]);\n'
                                                            '    const selectors = '
                                                            "Array.from(panel.querySelectorAll('select'));\n"
                                                            '    if (panel.rrOptions !== '
                                                            'JSON.stringify(options)) {\n'
                                                            '        selectors.forEach(select => '
                                                            'replaceOptions(select, options));\n'
                                                            '        if (options.length > 1 && '
                                                            'selectors[0].value === selectors[1].value) '
                                                            'selectors[1].selectedIndex = 1;\n'
                                                            '        panel.rrOptions = '
                                                            'JSON.stringify(options);\n'
                                                            '    }\n'
                                                            '    '
                                                            "panel.querySelector('[data-compare-run]').disabled "
                                                            '= options.length < 2 || !!comparing;\n'
                                                            '    '
                                                            "panel.querySelector('[data-compare-feedback]').textContent "
                                                            '= comparisonMessage ||\n'
                                                            "        (options.length < 2 ? 'Save two "
                                                            "revisions to compare them.' : '');\n"
                                                            '    if (comparison && panel.rrComparison !== '
                                                            'comparison) {\n'
                                                            '        panel.rrComparison = comparison;\n'
                                                            '        const result = '
                                                            "panel.querySelector('[data-compare-result]');\n"
                                                            '        result.replaceChildren();\n'
                                                            "        const table = node('table');\n"
                                                            '        const head = '
                                                            'table.createTHead().insertRow();\n'
                                                            "        for (const label of ['Setting', "
                                                            'comparison.names[0], comparison.names[1]]) {\n'
                                                            "            const cell = node('th', label);\n"
                                                            "            cell.scope = 'col';\n"
                                                            '            head.append(cell);\n'
                                                            '        }\n'
                                                            '        const body = table.createTBody();\n'
                                                            '        for (const [setting, left, right] of '
                                                            'comparison.rows) {\n'
                                                            '            const row = body.insertRow();\n'
                                                            "            const label = node('th', setting);\n"
                                                            "            label.scope = 'row';\n"
                                                            "            row.append(label, node('td', left), "
                                                            "node('td', right));\n"
                                                            '        }\n'
                                                            '        if (comparison.rows.length) '
                                                            'result.append(table);\n'
                                                            "        else result.append(node('p', 'These "
                                                            'revisions have the same recorded settings and '
                                                            "content summary.'));\n"
                                                            '    }\n'
                                                            '}\n'
                                                            '\n'
                                                            "shell?.addEventListener('click', event => {\n"
                                                            '    const button = '
                                                            "event.target.closest('[data-compare-run]');\n"
                                                            '    if (!button || !bookHost?.isConnected || '
                                                            'comparing) return;\n'
                                                            '    const panel = '
                                                            "button.closest('[data-edition-compare]');\n"
                                                            '    const [left, right] = '
                                                            "Array.from(panel.querySelectorAll('select'), "
                                                            'select => select.value);\n'
                                                            '    if (!left || !right || left === right) {\n'
                                                            "        comparisonMessage = 'Select two "
                                                            "different revisions.';\n"
                                                            '        syncComparisonPanel();\n'
                                                            '        return;\n'
                                                            '    }\n'
                                                            '    const id = editionRequestId();\n'
                                                            '    comparing = id;\n'
                                                            "    comparisonMessage = 'Comparing "
                                                            "revisions…';\n"
                                                            '    syncComparisonPanel();\n'
                                                            "    editionEvent('action', {op: 'compare', id, "
                                                            'left, right});\n'
                                                            '    setTimeout(() => {\n'
                                                            '        if (comparing !== id) return;\n'
                                                            "        comparing = '';\n"
                                                            "        comparisonMessage = 'No response from "
                                                            "project storage.';\n"
                                                            '        syncComparisonPanel();\n'
                                                            '    }, 15000);\n'
                                                            '}, listenerOptions);\n'
                                                            '\n'
                                                            'const existingDraft = readDraft();\n'
                                                            'if (book.frozen) '
                                                            'restoreBookSnapshot(book.frozen.snapshot);\n'
                                                            'else if (existingDraft) '
                                                            'restoreBookSnapshot(existingDraft);\n'
                                                            'else {\n'
                                                            '    drawCovers();\n'
                                                            '    applyDesign();\n'
                                                            '    compose();\n'
                                                            '    show(0);\n'
                                                            '}\n'
                                                            'if (draftKey) checkpointEdit();\n'
                                                            "editionEvent('request', {});")],
 'src/fable_realm/ui/assets/interface/book_preview_layout.html': [('</style>',
                                                                   '.rr-book-panels {\n'
                                                                   '    --rr-panel-control: #161a26;\n'
                                                                   '    --rr-panel-text: #e6edff;\n'
                                                                   '    --rr-panel-border: #515a73;\n'
                                                                   '    --rr-panel-accent: #e8bc69;\n'
                                                                   '}\n'
                                                                   '.rr-book-panels '
                                                                   ':is(input:not([type="checkbox"]), '
                                                                   'select, textarea) {\n'
                                                                   '    background: '
                                                                   'var(--rr-panel-control);\n'
                                                                   '    color: var(--rr-panel-text);\n'
                                                                   '    border-color: '
                                                                   'var(--rr-panel-border);\n'
                                                                   '    accent-color: '
                                                                   'var(--rr-panel-accent);\n'
                                                                   '}\n'
                                                                   '.rr-book-panels '
                                                                   ':is(button,input,select,textarea,summary):focus-visible '
                                                                   '{\n'
                                                                   '    outline: 2px solid '
                                                                   'var(--rr-panel-accent);\n'
                                                                   '    outline-offset: 1px;\n'
                                                                   '}\n'
                                                                   '.rr-book-panels .rr-context-help { '
                                                                   'margin: 3px 0; color: #aeb9ce; }\n'
                                                                   '.rr-context-help summary { cursor: '
                                                                   'pointer; }\n'
                                                                   '.rr-context-help p { margin: 6px 0 0; '
                                                                   'line-height: 1.4; }\n'
                                                                   '.rr-draft-status { display: block; '
                                                                   'min-height: 1.3em; color: #b6c4df; '
                                                                   'font-size: .85em; }\n'
                                                                   '.rr-compare { grid-column: 1 / -1; '
                                                                   'border-top: 1px solid '
                                                                   'var(--rr-panel-border); padding-top: '
                                                                   '8px; }\n'
                                                                   '.rr-compare summary { cursor: pointer; '
                                                                   '}\n'
                                                                   '.rr-compare-fields { display: grid; '
                                                                   'grid-template-columns: repeat(auto-fit, '
                                                                   'minmax(110px,1fr)); gap: 6px; '
                                                                   'margin-top: 8px; }\n'
                                                                   '.rr-compare-fields p { margin: 0; }\n'
                                                                   '.rr-compare-result { max-height: 240px; '
                                                                   'overflow: auto; }\n'
                                                                   '.rr-compare-result table { width: 100%; '
                                                                   'border-collapse: collapse; table-layout: '
                                                                   'fixed; font-size: .85em; }\n'
                                                                   '.rr-compare-result :is(th,td) { '
                                                                   'text-align: left; vertical-align: top; '
                                                                   'overflow-wrap: anywhere; padding: 5px; '
                                                                   'border-bottom: 1px solid '
                                                                   'var(--rr-panel-border); }\n'
                                                                   '.rr-compare-result thead { position: '
                                                                   'sticky; top: 0; background: '
                                                                   'var(--rr-panel-control); }\n'
                                                                   '</style>')],
 'src/fable_realm/ui/assets/interface/book_publishing.html': [('            <label>Book language ',
                                                               '            <details '
                                                               'class="rr-context-help">\n'
                                                               '                <summary>Bleed, crop marks '
                                                               'and DPI</summary>\n'
                                                               '                <p>Bleed extends the artwork '
                                                               'beyond the trim line. Crop marks show where '
                                                               'to cut. Target DPI sets the image quality '
                                                               'warning threshold.</p>\n'
                                                               '            </details>\n'
                                                               '            <label>Book language ')],
 'src/fable_realm/ui/assets/interface/cover_designer.html': [('                <label>Width <select '
                                                              'data-cover-spine="mode">',
                                                              '                <details '
                                                              'class="rr-context-help">\n'
                                                              '                    <summary>How spine width '
                                                              'works</summary>\n'
                                                              '                    <p>The spine connects the '
                                                              'covers. Auto width uses the sheet count and '
                                                              "thickness. Use your printer's template to set "
                                                              'a manual width.</p>\n'
                                                              '                </details>\n'
                                                              '                <label>Width <select '
                                                              'data-cover-spine="mode">')],
 'src/fable_realm/ui/book_preview.py': [('        operation = action.get("op")\n'
                                         '        if operation in {"save", "freeze"}:',
                                         '        operation = action.get("op")\n'
                                         '        if operation == "compare":\n'
                                         '            updated["op"] = operation\n'
                                         '            revisions, comparison = '
                                         '_compare_book_revisions(book_editions, project_id, user_id, '
                                         'action)\n'
                                         '            updated.update(revisions=revisions, '
                                         'comparison=comparison)\n'
                                         '            st.session_state[state_key] = updated\n'
                                         '            st.rerun()\n'
                                         '        if operation in {"save", "freeze"}:'),
                                        ('\ndef _book_structure(chapters):',
                                         '\n'
                                         'def _compare_book_revisions(repository, project_id, user_id, '
                                         'action):\n'
                                         '    """Compare saved values without sending archived images or '
                                         'changing the open book."""\n'
                                         '    from hashlib import sha256\n'
                                         '    from uuid import UUID\n'
                                         '\n'
                                         '    identifiers = [str(UUID(action.get(key, ""))) for key in '
                                         '("left", "right")]\n'
                                         '    if identifiers[0] == identifiers[1]:\n'
                                         '        raise ValueError("Select two different revisions.")\n'
                                         '    records = []\n'
                                         '    for identifier in identifiers:\n'
                                         '        revisions, record = repository(project_id, user_id, {"op": '
                                         '"load", "revision": identifier})\n'
                                         '        records.append(record)\n'
                                         '\n'
                                         '    def comparison_fields(snapshot):\n'
                                         '        fields = {}\n'
                                         '        for label, key in (("Page design", "design"), ("Cover", '
                                         '"cover"),\n'
                                         '                           ("Illustrations", "art"), ("Extra '
                                         'pages", "matter"),\n'
                                         '                           ("Export", "production")):\n'
                                         '            fields[label] = snapshot.get(key, {})\n'
                                         '        archived = snapshot.get("frozenBook")\n'
                                         '        if archived:\n'
                                         '            scenes = {}\n'
                                         '            for chapter in archived["chapters"]:\n'
                                         '                for scene in chapter["scenes"]:\n'
                                         '                    digest_source = json.dumps(scene, '
                                         'ensure_ascii=False, sort_keys=True).encode("utf-8")\n'
                                         '                    scenes[scene["sceneKey"]] = {\n'
                                         '                        "Name": chapter["title"] + " · " + '
                                         'scene["title"],\n'
                                         '                        "Content fingerprint": '
                                         'sha256(digest_source).hexdigest(),\n'
                                         '                    }\n'
                                         '            fields["Archived story"] = {"Title": '
                                         'archived["title"], "Author": archived["author"], "Scenes": '
                                         'scenes}\n'
                                         '        return fields\n'
                                         '\n'
                                         '    def display(value):\n'
                                         '        if value is None:\n'
                                         '            return "—"\n'
                                         '        if isinstance(value, bool):\n'
                                         '            return "On" if value else "Off"\n'
                                         '        text = str(value).strip()\n'
                                         '        if len(text) > 160:\n'
                                         '            return text[:157] + "…"\n'
                                         '        return text or "—"\n'
                                         '\n'
                                         '    rows = []\n'
                                         '    total = 0\n'
                                         '\n'
                                         '    def walk(prefix, left, right):\n'
                                         '        nonlocal total\n'
                                         '        if isinstance(left, dict) or isinstance(right, dict):\n'
                                         '            left = left if isinstance(left, dict) else {}\n'
                                         '            right = right if isinstance(right, dict) else {}\n'
                                         '            for key in dict.fromkeys([*left, *right]):\n'
                                         '                walk(prefix + [key], left.get(key), '
                                         'right.get(key))\n'
                                         '        elif left != right:\n'
                                         '            total += 1\n'
                                         '            if len(rows) < 160:\n'
                                         '                rows.append([" · ".join(prefix), display(left), '
                                         'display(right)])\n'
                                         '\n'
                                         '    walk([], *(comparison_fields(record["snapshot"]) for record in '
                                         'records))\n'
                                         '    if total > len(rows):\n'
                                         '        rows.append(["Additional differences", str(total - '
                                         'len(rows)), ""])\n'
                                         '    names = []\n'
                                         '    for identifier, record in zip(identifiers, records):\n'
                                         '        item = next(entry for entry in revisions if entry["id"] == '
                                         'identifier)\n'
                                         '        label = record["name"] + " · " + '
                                         'item["at"][:19].replace("T", " ") + " UTC"\n'
                                         '        if item["note"]:\n'
                                         '            label += " · " + item["note"]\n'
                                         '        names.append(label)\n'
                                         '    return revisions, {"names": names, "rows": rows}\n'
                                         '\n'
                                         '\n'
                                         'def _book_structure(chapters):'),
                                        ('# Return to Reading Mode and verify playback can start again.',
                                         '# Edit the paper, cover and dedication. Undo and redo, then reopen '
                                         'the browser draft.\n'
                                         '# Navigate to a page using thumbnails and compare two revisions '
                                         'without opening either.\n'
                                         '# Return to Reading Mode and verify playback can start again.')]}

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
    backup=root / datetime.now().strftime("reading_room_09m_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Reading Room 09M. Kopia:",backup)

if __name__=="__main__":
    main()

