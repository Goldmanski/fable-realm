const host = window.parent;
const shell = host.document;
const own = document;
const listeners = new AbortController();
const options = {signal: listeners.signal};
let data;
let pending = '';
let timeout = 0;
let message = '';
let mounted;
let dragging = '';
let lastControl;
let openAddScenes = false;
let artEditorKey = '';
let artScope = 'page';
let artMethod = 'local';
let settingsDraft = null;
let designPageKey = '';
let designScope = 'page';
let designDraft = null;
let pageTextDraft = null;
let openArchives = false;
let publicationOptions = {colored:false, dpi:300, spine:3, bleed:3, range:'all', sides:'project'};
let publicationTab = 'check';
const publicationFormat = {print:'printable', digital:'png'};
const publicationSelection = new Set();
let publicationReportRevision = -1;
let publicationReportBook = '';
let publicationReportDpi = 0;
let publicationReportColored = false;
let publicationStatus = '';
let publicationReport = [];
const queueController = {};
let queueMethod = 'local';
let queueSelection = 'remaining';
let queueSelections = new Set();
let queueEstimate = '';
let queueBudget = '';
let queueInFlight = false;
let queueTimer = 0;
let coverBook = '';
let coverView = '';
let coverDraft = null;
let coverImageDraft = null;
let openExtras = false;

function node(tag, value = '', className = '', doc = shell) {
    const element = doc.createElement(tag);
    if (value) element.textContent = value;
    if (className) element.className = className;
    return element;
}

function send(type, extra = {}) {
    host.postMessage({isStreamlitMessage: true, type: 'streamlit:' + type, ...extra}, location.origin);
}

function activeBook() {
    return data.state.books.find(book => book.id === data.state.active);
}

function selectedPage() {
    const book = activeBook();
    return book?.pages.find(page => page.id === book.selected);
}

function request(op, fields = {}, control = null) {
    if (!data || pending || (data.unavailable && op !== 'refresh')) return;
    const changesPage = ['select', 'open', 'create', 'add', 'add_archive', 'add_extra', 'blank', 'duplicate', 'activate_outline', 'outline_save', 'remove', 'library_open', 'import_image'].includes(op);
    if (changesPage && repairSession?.dirty && !host.confirm('Discard unsaved outline repairs?')) return;
    if (changesPage && repairSession) repairSession = null;
    if (changesPage && colorSession?.dirty && !host.confirm('This coloring has unsaved changes. Continue without saving?')) return;
    if (changesPage && colorSession?.dirty) {
        colorSession = null;
        colorMode = false;
    }
    if (['select', 'open', 'create', 'add', 'add_archive', 'add_extra', 'blank', 'duplicate', 'library_open'].includes(op)) {
        coverView = '';
        coverDraft = null;
        coverImageDraft = null;
    }
    if (!data || pending || (data.unavailable && op !== 'refresh')) return;
    const bytes = host.crypto.getRandomValues(new Uint8Array(16));
    bytes[6] = (bytes[6] & 15) | 64;
    bytes[8] = (bytes[8] & 63) | 128;
    const hex = Array.from(bytes, byte => byte.toString(16).padStart(2, '0')).join('');
    pending = [hex.slice(0, 8), hex.slice(8, 12), hex.slice(12, 16), hex.slice(16, 20), hex.slice(20)].join('-');
    lastControl = control?.dataset.colorAction || '';
    if (mounted) {
        openAddScenes = mounted.querySelector('[data-color-add]')?.open || false;
        mounted.setAttribute('aria-busy', 'true');
        mounted.querySelector('[role=status]').textContent = 'Saving…';
    }
    send('setComponentValue', {
        dataType: 'json', value: {scope: data.scope, revision: data.revision, op, id: pending, ...fields},
    });
    timeout = setTimeout(() => {
        pending = '';
        colorSaving = false;
        if (colorSession?.dirty) colorStatus = 'Save timed out. Retry storage before continuing.';
        message = 'No response. Retry storage to check the latest draft.';
        renderPanel();
    }, (op === 'outline_preview' || op === 'queue_step') ? 600000 : 14000);
}

function actionButton(label, op, invoke, disabled = false) {
    const button = node('button', label);
    button.type = 'button';
    button.dataset.colorAction = op;
    button.disabled = disabled || data.unavailable;
    button.addEventListener('click', () => invoke(button));
    return button;
}

function dropdown(label, choices, current = '') {
    const field = node('label', label);
    const select = node('select');
    for (const [value, caption] of choices) {
        const option = node('option', caption);
        option.value = value;
        select.append(option);
    }
    select.value = current;
    field.append(select);
    return [field, select];
}

function section(label) {
    const element = node('section');
    element.append(node('h3', label));
    return element;
}

function projectPanel(book) {
    const panel = section('Coloring books');
    if (data.state.books.length) {
        const choices = data.state.books.map(item => [item.id, item.title]);
        const [label, select] = dropdown('Open project', choices, book?.id);
        select.disabled = data.unavailable;
        select.addEventListener('change', () => request('open', {book: select.value}));
        panel.append(label);
    }
    const form = node('details');
    form.open = !book && !data.unavailable;
    const title = node('input');
    title.type = 'text';
    title.maxLength = 100;
    title.value = (data.title + ' Coloring Book').slice(0, 100);
    const titleLabel = node('label', 'Title');
    titleLabel.append(title);
    const [modeLabel, mode] = dropdown('Project type', [
        ['story', 'Story Coloring Book · all scenes in story order'],
        ['collection', 'Collection · add your chosen scenes'],
        ['custom', 'Custom · start with a blank page'],
    ], 'story');
    const [difficultyLabel, difficulty] = dropdown('Difficulty', data.difficulties.map(item => [item, item]), 'Standard');
    form.append(node('summary', 'New coloring book'), titleLabel, modeLabel, difficultyLabel,
        actionButton('Create coloring book', 'create', control => {
            if (!title.value.trim()) {
                title.setCustomValidity('Enter a coloring book title.');
                title.reportValidity();
                return;
            }
            request('create', {title: title.value, kind: mode.value, difficulty: difficulty.value}, control);
        }));
    title.addEventListener('input', () => title.setCustomValidity(''));
    panel.append(form);
    return panel;
}

let selectedCollectionPages = new Set();
let collectionFilter = 'all';
let collectionView = 'artwork';
let collectionSearch = '';
function pageCollection(book) {
    const panel = section('Page collection');
    const controls = node('div', '', 'rr-page-controls');
    const search = node('input');
    search.type = 'search';
    search.placeholder = 'Search pages';
    search.setAttribute('aria-label', 'Search pages');
    search.value = collectionSearch;
    const filter = node('select');
    filter.setAttribute('aria-label', 'Filter pages');
    for (const [value, label] of [['all','All pages'], ['ready','Outline saved'], ['pending','Awaiting outline'], ['excluded','Excluded']]) {
        const option = node('option', label);
        option.value = value;
        filter.append(option);
    }
    filter.value = collectionFilter;
    const view = node('select');
    view.setAttribute('aria-label', 'Page view');
    for (const [value, label] of [['artwork','Artwork view'], ['print','Print order']]) {
        const option = node('option', label);
        option.value = value;
        view.append(option);
    }
    view.value = collectionView;
    controls.append(search, filter, view);
    panel.append(controls);
    const list = node('ol', '', 'rr-coloring-order');
    function updateVisible() {
        for (const item of list.children) {
            const matchesText = item.dataset.title.toLocaleLowerCase().includes(collectionSearch.toLocaleLowerCase());
            const matchesFilter = collectionFilter === 'all' || item.dataset.filter === collectionFilter;
            item.hidden = !matchesText || !matchesFilter || (collectionView === 'artwork' && item.dataset.reverse === 'true');
        }
    }
    search.addEventListener('input', () => { collectionSearch = search.value; updateVisible(); });
    filter.addEventListener('change', () => { collectionFilter = filter.value; updateVisible(); });
    view.addEventListener('change', () => { collectionView = view.value; updateVisible(); });
    for (const [index, page] of book.pages.entries()) {
        const scene = page.source.kind === 'scene' ? data.scenes.find(item => item.id === page.source.id) : null;
        const archive = data.archives.find(item => item.kind === page.source.kind && item.id === page.source.id);
        const item = node('li');
        item.dataset.title = page.title || '';
        item.dataset.reverse = String(Boolean(page.reverse_of));
        item.dataset.filter = !page.included ? 'excluded' : page.active_outline ? 'ready' : 'pending';
        const selection = node('input');
        selection.type = 'checkbox';
        selection.setAttribute('aria-label', 'Select ' + page.title);
        selection.checked = selectedCollectionPages.has(page.id);
        selection.disabled = Boolean(page.reverse_of);
        selection.addEventListener('change', () => {
            if (selection.checked) selectedCollectionPages.add(page.id);
            else selectedCollectionPages.delete(page.id);
        });
        item.append(selection);
        const pick = actionButton((index + 1) + '. ' + page.title, 'select', button =>
            request('select', {page: page.id}, button));
        if (page.id === book.selected) pick.setAttribute('aria-current', 'page');
        const variant = (page.outline_variants || []).find(entry => entry.id === page.active_outline);
        if (variant?.image) {
            const thumbnail = node('img');
            thumbnail.src = variant.image;
            thumbnail.alt = '';
            thumbnail.loading = 'lazy';
            thumbnail.className = 'rr-page-thumbnail';
            pick.prepend(thumbnail);
        }
        let status = page.active_outline ? 'Outline saved' : 'Awaiting outline';
        if (page.source.kind === 'extra') status = page.reverse_of ? 'Automatic blank reverse' : 'Extra page';
        else if (page.source.kind === 'blank') status = 'Blank page';
        else if (page.source.kind === 'scene' && !scene) status = 'Scene unavailable';
        else if (page.source.kind === 'scene' && !scene.illustrated && !page.active_outline) status = 'Scene has no illustration';
        else if (page.source.kind === 'import') status = 'Imported image';
        else if (page.source.kind !== 'scene' && !archive) status = 'Archive element unavailable';
        if (!page.included) status += ' · Excluded';
        pick.append(node('small', (scene ? scene.chapter + ' · ' : archive ? archive.kind.toUpperCase() + ' · ' : '') + status));
        item.draggable = !data.unavailable && !page.reverse_of;
        item.addEventListener('dragstart', event => {
            dragging = page.id;
            event.dataTransfer.setData('text/plain', 'coloring-page');
            event.dataTransfer.effectAllowed = 'move';
        });
        item.addEventListener('dragend', () => { dragging = ''; });
        item.addEventListener('dragover', event => {
            if (dragging && dragging !== page.id) {
                event.preventDefault();
                item.classList.add('rr-drop-target');
            }
        });
        item.addEventListener('dragleave', () => item.classList.remove('rr-drop-target'));
        item.addEventListener('drop', event => {
            item.classList.remove('rr-drop-target');
            if (!dragging || dragging === page.id || page.reverse_of) return;
            event.preventDefault();
            request('move', {page: dragging, target: page.id});
            dragging = '';
        });
        item.append(pick);
        list.append(item);
    }
    panel.append(list);
    const bulk = node('div', '', 'rr-coloring-actions');
    bulk.append(actionButton('Select visible', 'select-visible', () => {
        for (const item of list.children) if (!item.hidden) {
            const checkbox = item.querySelector('input[type="checkbox"]');
            if (checkbox && !checkbox.disabled) { checkbox.checked = true; checkbox.dispatchEvent(new host.Event('change')); }
        }
    }));
    for (const [label, value] of [['Include selected', true], ['Exclude selected', false]]) {
        bulk.append(actionButton(label, 'bulk-include', () => {
            const valid = book.pages.filter(entry => selectedCollectionPages.has(entry.id) && !entry.reverse_of).map(entry => entry.id);
            if (valid.length) request('bulk_include', {pages: valid, included: value});
        }));
    }
    panel.append(bulk);
    updateVisible();
    if (!book.pages.length) panel.append(node('p', 'Add scenes or a blank page to start.'));

    const picker = node('details');
    picker.dataset.colorAdd = '';
    picker.open = openAddScenes || !book.pages.length;
    picker.append(node('summary', 'Add scenes from this story'));
    const selections = [];
    let lastChapter;
    for (const scene of data.scenes) {
        if (scene.chapter !== lastChapter) {
            picker.append(node('h4', scene.chapter));
            lastChapter = scene.chapter;
        }
        const label = node('label', '', 'rr-coloring-choice');
        const check = node('input');
        check.type = 'checkbox';
        check.value = scene.id;
        const duplicate = book.pages.some(page => page.source.kind === 'scene' && page.source.id === scene.id);
        check.dataset.duplicate = String(duplicate);
        check.dataset.chapter = scene.chapter;
        label.append(check, node('span', scene.title + (duplicate ? ' · Already added' : '') + (scene.illustrated ? '' : ' · No illustration')));
        selections.push(check);
        picker.append(label);
    }
    const add = actionButton('Add selected scenes', 'add', control => {
        const scenes = selections.filter(check => check.checked).map(check => check.value);
        if (!scenes.length) return;
        if (selections.some(check => check.checked && check.dataset.duplicate === 'true') && !host.confirm('Some scenes are already in this coloring book. Add another copy?')) return;
        request('add', {scenes}, control);
    }, true);
    picker.addEventListener('change', () => { add.disabled = !selections.some(check => check.checked) || data.unavailable; });
    const selectMissing = actionButton('Select missing scenes', 'select-missing', () => {
        for (const check of selections) check.checked = check.dataset.duplicate === 'false';
        add.disabled = !selections.some(check => check.checked);
    });
    const selectAll = actionButton('Select all scenes', 'select-all-scenes', () => {
        for (const check of selections) check.checked = true;
        add.disabled = !selections.length;
    });
    const chapterPicker = node('select');
    chapterPicker.setAttribute('aria-label', 'Select chapter');
    const placeholder = node('option', 'Select chapter'); placeholder.value = ''; chapterPicker.append(placeholder);
    for (const chapter of new Set(data.scenes.map(scene => scene.chapter))) {
        const option = node('option', chapter); option.value = chapter; chapterPicker.append(option);
    }
    chapterPicker.addEventListener('change', () => {
        for (const check of selections) if (check.dataset.chapter === chapterPicker.value) check.checked = true;
        add.disabled = !selections.some(check => check.checked);
    });
    picker.append(selectAll, selectMissing, chapterPicker, add);
    const importPanel = node('details');
    importPanel.append(node('summary', 'Import PNG or JPEG'));
    const upload = node('input');
    upload.type = 'file'; upload.accept = 'image/png,image/jpeg';
    upload.setAttribute('aria-label', 'Import image');
    const importStatus = node('p');
    upload.addEventListener('change', () => {
        const file = upload.files[0];
        if (!file) return;
        if (file.size > 8 * 1024 * 1024 || !['image/png','image/jpeg'].includes(file.type)) {
            importStatus.textContent = 'Choose a PNG or JPEG up to 8 MB.'; return;
        }
        const reader = new FileReader();
        reader.onload = () => request('import_image', {image: reader.result, title: file.name.replace(/\.[^.]+$/, '').slice(0, 100) || 'Imported page'});
        reader.onerror = () => { importStatus.textContent = 'Could not read the image.'; };
        reader.readAsDataURL(file);
    });
    importPanel.append(upload, importStatus);
    const addPages = node('details');
    addPages.append(node('summary', 'Add pages'), picker, archivePicker(), extraPages(), importPanel, actionButton('Add blank page', 'blank', control => request('blank', {}, control)));
    panel.append(addPages);
    return panel;
}

function management(book, page) {
    const panel = section('Page management');
    if (page && !page.reverse_of) {
        const label = node('label', 'Page title');
        const title = node('input'); title.value = page.title; title.maxLength = 100;
        label.append(title);
        panel.append(label, actionButton('Rename page', 'rename-page', () => request('rename_page', {page: page.id, title: title.value})));
    }
    const choices = data.difficulties.map(item => [item, item]);
    const [levelLabel, level] = dropdown('Project difficulty', choices, book.difficulty);
    level.addEventListener('change', () => request('book_difficulty', {value: level.value}));
    level.disabled = data.unavailable;
    panel.append(levelLabel);
    if (!page) return panel;
    const [overrideLabel, override] = dropdown('Page difficulty', [['', 'Use project difficulty'], ...choices], page.difficulty);
    override.addEventListener('change', () => request('page_difficulty', {page: page.id, value: override.value}));
    override.disabled = data.unavailable;
    panel.append(overrideLabel);
    const reverse = node('label', '', 'rr-coloring-choice');
    const blankBack = node('input');
    blankBack.type = 'checkbox';
    blankBack.checked = Boolean(book.blank_reverse);
    blankBack.disabled = data.unavailable;
    blankBack.addEventListener('change', () => request('blank_reverse', {value: blankBack.checked}));
    reverse.append(blankBack, node('span', 'Blank reverse after each illustration'));
    panel.append(reverse);
    const index = book.pages.indexOf(page);
    const actions = node('div', '', 'rr-coloring-actions');
    const pageAction = (op, other = {}) => control => request(op, {page: page.id, ...other}, control);
    actions.append(
        actionButton('Move up', 'up', pageAction('move', {where: 'up'}), index === 0 || Boolean(page.reverse_of)),
        actionButton('Move down', 'down', pageAction('move', {where: 'down'}), index === book.pages.length - 1 || Boolean(page.reverse_of)),
        actionButton('Duplicate', 'duplicate', pageAction('duplicate'), Boolean(page.reverse_of)),
        actionButton(page.included ? 'Exclude' : 'Include', 'exclude', pageAction('exclude'), Boolean(page.reverse_of)),
        actionButton('Remove…', 'remove-confirm', control => {
            control.replaceWith(actionButton('Confirm removal', 'remove', pageAction('remove')),
                actionButton('Cancel', 'cancel', () => renderPanel()));
            actions.querySelector('[data-color-action="remove"]').focus();
        }, Boolean(page.reverse_of)),
    );
    panel.append(actions);
    return panel;
}

function artPanel(book, page) {
    const panel = section('Outline Studio');
    const scene = page.source.kind === 'scene' ? data.scenes.find(item => item.id === page.source.id) : null;
    const archive = data.archives.find(item => item.kind === page.source.kind && item.id === page.source.id);
    const pageKey = book.id + ':' + page.id;
    if (artEditorKey !== pageKey) {
        artEditorKey = pageKey;
        artScope = 'page';
        artMethod = 'local';
        settingsDraft = null;
    }
    const defaults = data.artDefaults;
    const project = {...data.projectArtDefaults, ...(book.art_settings || {})};
    const override = page.art_settings || {};
    const effective = {...defaults, ...(book.art_settings || {}), ...override};
    const [scopeLabel, scope] = dropdown('Settings scope', [
        ['page', 'This page'], ['project', 'Whole coloring book'],
    ], artScope);
    scope.addEventListener('change', () => {
        artScope = scope.value;
        settingsDraft = null;
        renderPanel();
    });
    const [methodLabel, method] = dropdown('Method', [
        ['local', 'Local conversion'],
        ['redraw', 'AI Redraw · paid API'],
        ['generate', 'AI Generate · paid API'],
    ], artMethod);
    method.addEventListener('change', () => {
        artMethod = method.value;
        updateMethod();
    });
    const source = settingsDraft || (artScope === 'project' ? project : effective);
    const settings = {...source};
    const [styleLabel, style] = dropdown('Style · AI', data.artStyles.map(item => [item.key, item.label]), settings.style);
    style.addEventListener('change', () => { settings.style = style.value; settingsDraft = {...settings}; });
    const controls = node('div', '', 'rr-art-controls');
    const ranges = [
        ['line', 'Line thickness', 'Local and AI'],
        ['detail', 'Detail level', 'Local and AI'],
        ['background', 'Background detail', 'AI'],
    ];
    for (const [key, caption, methods] of ranges) {
        const label = node('label', caption + ' · ' + methods);
        const input = node('input');
        input.type = 'range';
        input.min = '0';
        input.max = '100';
        input.value = settings[key];
        input.setAttribute('aria-label', caption);
        const value = node('output', String(settings[key]));
        input.addEventListener('input', () => {
            settings[key] = Number(input.value);
            settingsDraft = {...settings};
            value.textContent = input.value;
        });
        label.append(input, value);
        controls.append(label);
    }
    const toggles = [
        ['closed', 'Closed coloring areas'],
        ['no_shading', 'Remove shading'],
        ['white', 'Pure white background'],
        ['preserve', 'Preserve character appearance'],
        ['border', 'Decorative border'],
        ['remove_background', 'Remove background'],
    ];
    const aiOptions = node('fieldset');
    aiOptions.append(node('legend', 'AI instructions'));
    for (const [key, caption] of toggles) {
        const label = node('label', '', 'rr-coloring-choice');
        const input = node('input');
        input.type = 'checkbox';
        input.checked = settings[key];
        input.addEventListener('change', () => {
            settings[key] = input.checked;
            settingsDraft = {...settings};
        });
        label.append(input, node('span', caption));
        aiOptions.append(label);
    }
    const save = actionButton('Save settings', 'art-settings', control => {
        request(artScope === 'project' ? 'book_art_settings' : 'page_art_settings',
            {page: page.id, settings}, control);
    });
    const reset = actionButton('Use project settings', 'art-reset', control => {
        request('page_art_settings', {page: page.id, settings: {}}, control);
    });
    reset.hidden = artScope !== 'page';
    const detail = node('p', 'AI requests use the configured OpenAI account and may incur charges.');
    const preview = actionButton('Generate preview', 'outline-preview', control => {
        request('outline_preview', {page: page.id, method: method.value, settings}, control);
    });
    function updateMethod() {
        const local = method.value === 'local';
        styleLabel.hidden = local;
        aiOptions.hidden = local;
        detail.hidden = local;
        controls.lastElementChild.hidden = local;
        const needsImage = method.value !== 'generate';
        preview.disabled = data.unavailable || !(scene || archive) || (needsImage && !scene?.illustrated);
    }
    updateMethod();
    const methodButtons = node('div', '', 'rr-outline-methods');
    for (const [value, label] of [['local','LOCAL'], ['redraw','AI REDRAW'], ['generate','AI GENERATE']]) {
        const button = node('button', label);
        button.type = 'button'; button.setAttribute('aria-pressed', String(method.value === value));
        button.addEventListener('click', () => { artMethod = value; renderPanel(); });
        methodButtons.append(button);
    }
    const styleCards = node('div', '', 'rr-outline-styles');
    styleCards.hidden = method.value === 'local';
    for (const item of data.artStyles) {
        const card = node('button', item.label);
        card.type = 'button'; card.setAttribute('aria-pressed', String(settings.style === item.key));
        card.addEventListener('click', () => { settingsDraft = {...settings, style:item.key}; renderPanel(); });
        styleCards.append(card);
    }
    panel.append(scopeLabel, methodButtons, styleCards, controls, aiOptions, detail, save, reset, preview);
    if (data.outlineImage) panel.append(outlineRepairPanel(book, page));
    if (archive) panel.append(node('p', 'AI Generate uses this archive element’s name and description.'));
    if (data.outlineCandidate && data.outlineCandidate.page === page.id && data.outlineCandidate.book === book.id) {
        panel.append(node('p', 'Preview ready. Save it to use this outline on the page.'));
        panel.append(actionButton('Save outline', 'outline-save', control =>
            request('outline_save', {page: page.id}, control)));
        panel.append(actionButton('Discard preview', 'outline-discard', control =>
            request('outline_discard', {page: page.id}, control)));
    } else if (data.outlineImage) {
        panel.append(node('p', 'Saved outline is shown on the page.'));
    }
    return panel;
}

let repairSession = null;
let repairTool = 'black';
let repairSize = 5;
function outlineRepairPanel(book, page) {
    const panel = section('Repair outline');
    const key = book.id + ':' + page.id + ':' + page.active_outline;
    const active = repairSession?.key === key;
    panel.append(actionButton(active ? 'Close editor' : 'Edit saved outline', 'repair-open', () => {
        if (active) {
            if (repairSession.dirty && !host.confirm('Discard unsaved outline repairs?')) return;
            repairSession = null; renderPreview(); renderPanel(); return;
        }
        openRepairEditor(key).catch(error => { message = error.message; renderPanel(); });
    }));
    if (!active) return panel;
    const [toolLabel, tool] = dropdown('Tool', [['black','Black brush'], ['white','White eraser']], repairTool);
    tool.addEventListener('change', () => { repairTool = tool.value; });
    const size = node('input'); size.type = 'range'; size.min = '1'; size.max = '70'; size.value = String(repairSize);
    size.setAttribute('aria-label', 'Repair brush size');
    size.addEventListener('input', () => { repairSize = Number(size.value); });
    const sizeLabel = node('label', 'Brush size'); sizeLabel.append(size);
    panel.append(toolLabel, sizeLabel);
    const actions = node('div', '', 'rr-coloring-actions');
    actions.append(actionButton('Undo repair', 'repair-undo', () => repairHistory(-1), repairSession.position <= 0));
    actions.append(actionButton('Redo repair', 'repair-redo', () => repairHistory(1), repairSession.position >= repairSession.history.length - 1));
    for (const [label, mode] of [['Clean noise','clean'], ['Close gaps','close'], ['Thicken lines','thicken'], ['Smooth lines','smooth'], ['White background','white']]) {
        actions.append(actionButton(label, 'repair-' + mode, () => filterRepair(mode)));
    }
    actions.append(actionButton('Preview repairs', 'repair-preview', () => {
        if (pending) return;
        request('outline_repair', {page: page.id, image: repairSession.canvas.toDataURL('image/png')});
        repairSession.dirty = false;
        repairSession = null;
    }));
    panel.append(actions, node('p', 'Preview repairs, then save the outline as a new variant.'));
    return panel;
}
async function openRepairEditor(key) {
    const image = new Image(); image.src = data.outlineImage; await image.decode();
    const scale = Math.min(1, 1800 / Math.max(image.naturalWidth, image.naturalHeight));
    const canvas = own.createElement('canvas');
    canvas.width = Math.max(1, Math.round(image.naturalWidth * scale));
    canvas.height = Math.max(1, Math.round(image.naturalHeight * scale));
    canvas.className = 'rr-repair-canvas';
    const ctx = canvas.getContext('2d', {willReadFrequently:true});
    ctx.fillStyle = 'white'; ctx.fillRect(0,0,canvas.width,canvas.height); ctx.drawImage(image,0,0,canvas.width,canvas.height);
    repairSession = {key, canvas, ctx, dirty:false, history:[ctx.getImageData(0,0,canvas.width,canvas.height)], position:0};
    let drawing = false;
    function point(event) {
        const rect = canvas.getBoundingClientRect();
        return [(event.clientX - rect.left) * canvas.width / rect.width, (event.clientY - rect.top) * canvas.height / rect.height];
    }
    canvas.addEventListener('pointerdown', event => {
        drawing = true; canvas.setPointerCapture(event.pointerId);
        const [x,y] = point(event); ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(x + .01,y + .01);
        ctx.strokeStyle = repairTool === 'black' ? '#000' : '#fff'; ctx.lineWidth = repairSize; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke();
    });
    canvas.addEventListener('pointermove', event => { if (!drawing) return; const [x,y] = point(event); ctx.lineTo(x,y); ctx.stroke(); });
    canvas.addEventListener('pointerup', () => { if (!drawing) return; drawing = false; rememberRepair(); renderPanel(); });
    canvas.addEventListener('pointercancel', () => { if (drawing) { drawing = false; rememberRepair(); renderPanel(); } });
    renderPreview(); renderPanel();
}
function rememberRepair() {
    const session = repairSession; if (!session) return;
    session.history = session.history.slice(0, session.position + 1);
    session.history.push(session.ctx.getImageData(0,0,session.canvas.width,session.canvas.height));
    if (session.history.length > 8) session.history.shift();
    session.position = session.history.length - 1; session.dirty = true;
}
function repairHistory(direction) {
    const session = repairSession; if (!session) return;
    session.position = Math.max(0, Math.min(session.history.length - 1, session.position + direction));
    session.ctx.putImageData(session.history[session.position],0,0); session.dirty = true; renderPanel();
}
function filterRepair(mode) {
    const s = repairSession; if (!s) return;
    const width=s.canvas.width, height=s.canvas.height;
    const input=s.ctx.getImageData(0,0,width,height), output=s.ctx.createImageData(width,height);
    const pixels=input.data, result=output.data;
    const gray = (x,y) => { const i=(Math.max(0,Math.min(height-1,y))*width+Math.max(0,Math.min(width-1,x)))*4; return .299*pixels[i]+.587*pixels[i+1]+.114*pixels[i+2]; };
    for (let y=0;y<height;y++) for (let x=0;x<width;x++) {
        const value=gray(x,y); let dark=0;
        for(let dy=-1;dy<=1;dy++) for(let dx=-1;dx<=1;dx++) if(gray(x+dx,y+dy)<160) dark++;
        let out=value;
        if(mode==='white') out=value>180?255:value;
        else if(mode==='thicken') out=dark>0?0:255;
        else if(mode==='clean') out=value<160 && dark>=3?0:255;
        else if(mode==='close') out=(value<160 || dark>=5)?0:255;
        else if(mode==='smooth') out=dark>=5?0:255;
        const i=(y*width+x)*4; result[i]=result[i+1]=result[i+2]=out; result[i+3]=255;
    }
    s.ctx.putImageData(output,0,0); rememberRepair(); renderPanel();
}

let comparison = null;
let historyOrder = 'newest';
function comparisonChoices(page) {
    const choices = (page.outline_variants || []).map((variant, index) => ({
        id: variant.id, image: variant.image, label: 'Variant ' + (index + 1),
    }));
    if (data.image) choices.unshift({id:'original', image:data.image, label:'Original'});
    const candidate = data.outlineCandidate;
    if (candidate && candidate.page === page.id && candidate.book === activeBook()?.id) {
        choices.push({id:'candidate', image:candidate.image, label:'Unsaved preview'});
    }
    return choices;
}
function selectedComparison(book, page) {
    if (!comparison || comparison.key !== book?.id + ':' + page?.id) return null;
    const choices = comparisonChoices(page);
    const left = choices.find(item => item.id === comparison.left);
    const right = choices.find(item => item.id === comparison.right);
    if (!left || !right) return null;
    return {left, right};
}
function variantPanel(book, page) {
    const panel = section('Outline history');
    const variants = page.outline_variants || [];
    if (!variants.length) {
        panel.append(node('p', 'No saved outlines yet.'));
        return panel;
    }
    panel.append(node('p', variants.length + ' saved variant(s) · active variant is highlighted.'));
    const orderLabel = node('label', 'Order');
    const order = node('select');
    order.setAttribute('aria-label', 'Variant order');
    for (const [value, label] of [['newest','Newest first'], ['oldest','Oldest first']]) {
        const option = node('option', label); option.value = value; order.append(option);
    }
    order.value = historyOrder;
    order.addEventListener('change', () => { historyOrder = order.value; renderPanel(); });
    orderLabel.append(order); panel.append(orderLabel);
    const choices = comparisonChoices(page);
    if (choices.length >= 2) {
        const controls = node('fieldset', '', 'rr-variant-compare-controls');
        controls.append(node('legend', 'Compare results'));
        const active = selectedComparison(book, page);
        const leftLabel = node('label', 'Left');
        const rightLabel = node('label', 'Right');
        const left = node('select'); const right = node('select');
        left.setAttribute('aria-label', 'Compare left'); right.setAttribute('aria-label', 'Compare right');
        for (const item of choices) {
            for (const select of [left,right]) { const option=node('option',item.label); option.value=item.id; select.append(option); }
        }
        left.value = active ? comparison.left : choices[0].id;
        right.value = active ? comparison.right : choices[choices.length - 1].id;
        leftLabel.append(left); rightLabel.append(right); controls.append(leftLabel,rightLabel);
        const [viewLabel, view] = dropdown('Comparison view', [['side','Side by side'],['split','Sliding split']], active ? comparison.view : 'side');
        controls.append(viewLabel);
        const sliderLabel = node('label', 'Split position');
        const slider = node('input'); slider.type='range'; slider.min='0'; slider.max='100';
        slider.value=String(active ? comparison.split : 50); slider.setAttribute('aria-label','Variant split position');
        sliderLabel.append(slider); sliderLabel.hidden = view.value !== 'split'; controls.append(sliderLabel);
        function updateComparison() {
            comparison = {key:book.id + ':' + page.id, left:left.value, right:right.value, view:view.value, split:Number(slider.value)};
            sliderLabel.hidden = view.value !== 'split';
            if (comparison.left === comparison.right) { status.textContent='Choose two different results.'; return; }
            status.textContent=''; coverView=''; colorMode=false; workspaceView='page'; renderPreview();
        }
        const status = node('p', '', 'rr-coloring-status'); status.setAttribute('role','status');
        const start = actionButton('Compare selected', 'compare-variants', () => {
            if (repairSession?.dirty && !host.confirm('Discard unsaved outline repairs?')) return;
            if (colorMode && colorSession?.dirty && !host.confirm('Leave coloring without saving?')) return;
            repairSession = null;
            updateComparison();
            if (left.value !== right.value) renderPanel();
        });
        controls.append(start, status);
        if (active) {
            for (const input of [left,right,view]) input.addEventListener('change', updateComparison);
            slider.addEventListener('input', updateComparison);
            controls.append(actionButton('Close comparison','close-comparison',() => {comparison=null; renderPreview(); renderPanel();}));
        }
        panel.append(controls);
    }
    const list = node('ol', '', 'rr-variant-list');
    const ordered = variants.map((variant,index) => ({variant,index}));
    if (historyOrder === 'newest') ordered.reverse();
    for (const {index, variant} of ordered) {
        const item = node('li');
        const button = actionButton('Variant ' + (index + 1), 'variant', control => {
            request('activate_outline', {page: page.id, variant: variant.id}, control);
        });
        const image = node('img');
        image.src = variant.image;
        image.alt = '';
        image.loading = 'lazy';
        button.prepend(image);
        const metadata = variant.settings || {};
        const style = data.artStyles.find(item => item.key === metadata.style)?.label || 'Earlier settings';
        const date = variant.created_at ? new Date(variant.created_at).toLocaleString() : 'Earlier version';
        button.append(node('small', (variant.method || 'outline') + ' · ' + style + ' · ' + date));
        if (variant.id === page.active_outline) { button.setAttribute('aria-current', 'page'); button.append(node('small', 'ACTIVE')); }
        item.append(button);
        list.append(item);
    }
    panel.append(list);
    return panel;
}
function archivePicker() {
    const picker = node('details');
    picker.dataset.archivePicker = '';
    picker.open = openArchives;
    picker.addEventListener('toggle', () => { openArchives = picker.open; });
    picker.append(node('summary', 'Add from The Archives'));
    const checks = [];
    for (const [kind, heading] of [['character', 'Characters'], ['location', 'Locations'], ['artifact', 'Artifacts']]) {
        const entries = data.archives.filter(item => item.kind === kind);
        if (!entries.length) continue;
        picker.append(node('h4', heading));
        for (const item of entries) {
            const label = node('label', '', 'rr-coloring-choice');
            const check = node('input');
            check.type = 'checkbox';
            check.value = item.key;
            checks.push(check);
            label.append(check, node('span', item.name));
            picker.append(label);
        }
    }
    if (!checks.length) picker.append(node('p', 'This story has no archive elements yet.'));
    const add = actionButton('Add selected elements', 'add-archives', control => {
        request('add_archive', {items: checks.filter(item => item.checked).map(item => item.value)}, control);
    }, true);
    picker.addEventListener('change', () => { add.disabled = !checks.some(item => item.checked) || data.unavailable; });
    picker.append(add);
    return picker;
}

function pageDesigner(book, page) {
    const panel = section('Page designer');
    const pageKey = book.id + ':' + page.id;
    if (designPageKey !== pageKey) {
        designPageKey = pageKey;
        designScope = 'page';
        designDraft = null;
    }
    const project = {...data.layoutDefaults, ...(book.design || {})};
    const effective = {...project, ...(page.design || {})};
    const [scopeLabel, scope] = dropdown('Design scope', [['page', 'This page'], ['project', 'Whole coloring book']], designScope);
    scope.addEventListener('change', () => {
        designScope = scope.value;
        designDraft = null;
        renderPanel();
        renderPreview();
    });
    const settings = {...(designDraft || (designScope === 'project' ? project : effective))};
    const selections = [
        ['format', 'Format', [['a4', 'A4 · 210 × 297 mm'], ['a5', 'A5 · 148 × 210 mm'], ['letter', 'Letter · 8.5 × 11 in'], ['square', 'Square · 210 × 210 mm']]],
        ['orientation', 'Orientation', [['portrait', 'Portrait'], ['landscape', 'Landscape']]],
        ['layout', 'Layout', [
            ['full', 'Full Page'], ['framed', 'Framed'], ['story', 'Story & Color'],
            ['read', 'Read & Color'], ['reference', 'Reference & Color'],
            ['mini_reference', 'Mini Reference'], ['two', 'Two per Page'],
        ]],
        ['typeface', 'Typeface', [['georgia', 'Georgia'], ['cambria', 'Cambria'], ['arial', 'Arial'], ['times', 'Times New Roman'], ['palatino', 'Palatino'], ['verdana', 'Verdana']]],
    ];
    panel.append(scopeLabel);
    const presets = node('div', '', 'rr-layout-presets');
    for (const [layout, label] of [['full','Full page'], ['framed','Framed'], ['story','Story & color'], ['read','Read & color'], ['reference','Reference & color'], ['mini_reference','Mini reference'], ['two','Two per page']]) {
        const button = node('button', label);
        button.type = 'button'; button.setAttribute('aria-pressed', String(settings.layout === layout));
        button.addEventListener('click', () => { settings.layout = layout; designDraft = {...settings}; renderPreview(); renderPanel(); });
        presets.append(button);
    }
    panel.append(presets);
    const presetKey = 'fable.coloring.layout.presets.' + data.scope;
    function readPresets() {
        try { const saved=JSON.parse(host.localStorage.getItem(presetKey) || '{}'); return saved && typeof saved === 'object' && !Array.isArray(saved) ? saved : {}; }
        catch (_) { return {}; }
    }
    const savedPresets = readPresets();
    const [savedLabel, savedSelect] = dropdown('Saved presets', [['','Choose preset'], ...Object.keys(savedPresets).map(name=>[name,name])], '');
    const applyPreset = actionButton('Apply preset', 'apply-layout-preset', () => {
        if (!savedSelect.value) return;
        designDraft = {...settings, ...savedPresets[savedSelect.value]};
        renderPreview(); renderPanel();
    });
    const savePreset = actionButton('Save preset', 'save-layout-preset', () => {
        const name = host.prompt('Preset name');
        if (!name || !name.trim()) return;
        const all = readPresets(); all[name.trim().slice(0,60)] = {...settings};
        try { host.localStorage.setItem(presetKey, JSON.stringify(all)); renderPanel(); }
        catch (_) { message = 'Could not save this preset in browser storage.'; renderPanel(); }
    });
    const deletePreset = actionButton('Delete preset', 'delete-layout-preset', () => {
        if (!savedSelect.value) return;
        const all = readPresets(); delete all[savedSelect.value];
        try { host.localStorage.setItem(presetKey, JSON.stringify(all)); renderPanel(); }
        catch (_) { message = 'Could not update browser presets.'; renderPanel(); }
    });
    panel.append(savedLabel, applyPreset, savePreset, deletePreset);
    for (const [key, caption, choices] of selections) {
        const [label, select] = dropdown(caption, choices, String(settings[key]));
        select.disabled = data.unavailable;
        select.addEventListener('change', () => {
            settings[key] = select.value;
            designDraft = {...settings};
            renderPreview();
        });
        panel.append(label);
    }
    for (const [key, labelText, min, max, suffix] of [
        ['margin', 'Margins', 5, 35, 'mm'], ['text_size', 'Text size', 8, 24, 'pt'],
    ]) {
        const label = node('label', labelText + ' (' + suffix + ')');
        const input = node('input');
        input.type = 'number';
        input.min = String(min);
        input.max = String(max);
        input.step = '1';
        input.value = String(settings[key]);
        input.setAttribute('aria-label', labelText + ' (' + suffix + ')');
        input.addEventListener('input', () => {
            if (!input.validity.valid || input.value === '') return;
            settings[key] = Number(input.value);
            designDraft = {...settings};
            renderPreview();
        });
        label.append(input);
        panel.append(label);
    }
    const advanced = node('details');
    advanced.append(node('summary', 'Individual margins, typography and crop'));
    for (const [key, caption, min, max, fallback] of [
        ['margin_top','Top margin (mm)',5,40,settings.margin],
        ['margin_bottom','Bottom margin (mm)',5,40,settings.margin],
        ['margin_inner','Inner margin (mm)',5,40,settings.margin],
        ['margin_outer','Outer margin (mm)',5,40,settings.margin],
        ['title_size','Title size (pt)',10,36,20],
        ['crop_x','Crop horizontal (%)',0,100,50],
        ['crop_y','Crop vertical (%)',0,100,50],
        ['crop_zoom','Crop zoom (%)',100,200,100],
    ]) {
        const label = node('label', caption); const input = node('input');
        input.type = 'number'; input.min = String(min); input.max = String(max); input.step = '1';
        input.value = String(settings[key] ?? fallback); input.setAttribute('aria-label',caption);
        input.addEventListener('input', () => {
            if (!input.validity.valid || input.value === '') return;
            settings[key] = Number(input.value); designDraft = {...settings}; renderPreview();
        });
        label.append(input); advanced.append(label);
    }
    const [fitLabel, fit] = dropdown('Image fit', [['contain','Fit entire image'], ['cover','Fill and crop']], settings.crop_fit || 'contain');
    fit.addEventListener('change', () => { settings.crop_fit = fit.value; designDraft = {...settings}; renderPreview(); });
    advanced.append(fitLabel); panel.append(advanced);
    for (const [key, caption] of [['border', 'Decorative border'], ['title', 'Show title'], ['page_number', 'Show page number']]) {
        const label = node('label', '', 'rr-coloring-choice');
        const input = node('input');
        input.type = 'checkbox';
        input.checked = settings[key];
        input.addEventListener('change', () => {
            settings[key] = input.checked;
            designDraft = {...settings};
            renderPreview();
        });
        label.append(input, node('span', caption));
        panel.append(label);
    }
    const textLabel = node('label', 'Text for this page');
    const text = node('textarea');
    text.maxLength = 2000;
    text.rows = 3;
    text.value = page.page_text ?? data.sourceText ?? '';
    text.placeholder = 'Optional story excerpt';
    text.addEventListener('input', () => {
        pageTextDraft = text.value;
        renderPreview();
    });
    textLabel.append(text);
    panel.append(textLabel);
    const actions = node('div', '', 'rr-coloring-actions');
    actions.append(actionButton('Save design', 'design-save', control => {
        const textInput = text.value;
        request(designScope === 'project' ? 'book_design' : 'page_design',
            {page: page.id, design: settings, text: textInput}, control);
    }));
    if (designScope === 'page') {
        actions.append(actionButton('Use book design', 'design-reset', control => {
            request('page_design', {page: page.id, design: {}, text: text.value}, control);
        }));
    }
    panel.append(actions);
    panel.append(node('p', 'Preview shows the current page. Two-page layouts use two sheets.'));
    return panel;
}

function coverDesigner(book) {
    const panel = section('Coloring book cover');
    const defaults = {template:'classic', title:'', author:'', back:'', ground:'#17343b',
        ink:'#f8e9c9', accent:'#d2ae6c', art:'', art_mode:'original', crop_x:50,crop_y:50,crop_zoom:100,image_fit:'contain',title_size:24,title_position:'top'};
    if (coverBook !== book.id) {
        coverBook = book.id;
        coverDraft = null;
        coverView = '';
    }
    const settings = {...defaults, ...(book.cover || {}), ...(coverDraft || {})};
    const [templateLabel, template] = dropdown('Cover template', [
        ['classic', 'Classic'], ['storybook', 'Storybook'], ['minimal', 'Minimal'], ['outline', 'Monochrome'], ['half','Half Colored'], ['splash','Color Splash'], ['kids','Kids Adventure'], ['relax','Adult Relaxation'], ['fantasy','Fantasy Collection'], ['mosaic','Mosaic'], ['premium','Premium Edition'],
    ], settings.template);
    const [imageLabel, image] = dropdown('Illustration', [
        ['', 'None'], ...data.scenes.filter(scene => scene.illustrated).map(scene => [scene.id, scene.title]),
    ], settings.art);
    const [artLabel, art] = dropdown('Illustration style', [['original', 'Original'], ['outline', 'Saved outline'], ['colored', 'Colored work']], settings.art_mode);
    for (const [select, key] of [[template, 'template'], [image, 'art'], [art, 'art_mode']]) {
        select.addEventListener('change', () => {
            settings[key] = select.value;
            coverDraft = {...settings};
            if (key === 'art' || key === 'art_mode') {
                coverImageDraft = '';
                const imageScene = data.scenes.find(item => item.id === settings.art);
                if (imageScene && settings.art_mode === 'original') coverImageDraft = data.coverSources?.[settings.art] || '';
                if (settings.art_mode === 'outline' || settings.art_mode === 'colored') {
                    const match = book.pages.find(item => item.source.kind === 'scene' &&
                        item.source.id === settings.art && item.active_outline);
                    coverImageDraft = match?.outline_variants.find(item => item.id === match.active_outline)?.image || '';
                    if (settings.art_mode === 'colored' && match?.color_layers?.[match.active_outline]?.image) {
                        coloredArtwork(match, true).then(result => { coverImageDraft=result; renderCover(); });
                    }
                }
            }
            renderCover();
        });
    }
    const templateGrid = node('div', '', 'rr-cover-presets');
    for (const option of template.options) {
        const button = node('button', option.textContent); button.type = 'button';
        button.setAttribute('aria-pressed', String(settings.template === option.value));
        button.addEventListener('click', () => {
            settings.template=option.value;
            const palettes={kids:['#ffe6ad','#3b2b50','#ed6784'],relax:['#f5f0e2','#263a36','#8d9f88'],fantasy:['#302241','#f8eaca','#d7ad75'],premium:['#18232b','#f4e8d0','#bb975b'],splash:['#14243a','#f7f3e8','#e88950'],mosaic:['#1b2433','#fff7e2','#d5aa62'],half:['#f4f1e7','#242829','#df9a52']};
            if (palettes[option.value]) [settings.ground,settings.ink,settings.accent]=palettes[option.value];
            coverDraft={...settings}; renderCover(); renderPanel();
        });
        templateGrid.append(button);
    }
    panel.append(templateGrid, imageLabel, artLabel);
    panel.append(actionButton('Import Book Preview cover', 'cover-import-book', () => {
        try {
            const saved=JSON.parse(host.localStorage.getItem('fable.book.cover.' + data.scope) || 'null');
            if (!saved) { message='No saved Book Preview cover was found in this browser.'; renderPanel(); return; }
            const mapping={classic:'classic',storybook:'storybook',minimalist:'minimal',enchanted:'fantasy',noir:'premium',cinematic:'splash'};
            settings.template=mapping[saved.template] || 'classic';
            settings.title=typeof saved.title === 'string' ? saved.title.slice(0,120) : '';
            settings.author=typeof saved.author === 'string' ? saved.author.slice(0,100) : '';
            settings.back=typeof saved.blurb === 'string' ? saved.blurb.slice(0,2000) : '';
            const bookPalettes={classic:['#18272b','#fae9c7','#bb975b'],storybook:['#f7e0b7','#4a2d24','#b96450'],minimalist:['#efede2','#242927','#777e70'],enchanted:['#302241','#f8eaca','#d7ad75'],cinematic:['#121b2a','#f3f6ff','#b9d1ef'],noir:['#201a24','#fff5e0','#cb4d44']};
            const base=bookPalettes[saved.template];
            if (base) [settings.ground,settings.ink,settings.accent]=base;
            const palette=saved.colors?.front || {};
            for (const key of ['ground','ink','accent']) if (/^#[0-9a-f]{6}$/i.test(palette[key] || '')) settings[key]=palette[key];
            const imageSettings=saved.images?.front || {};
            for (const [source,dest,min,max] of [['focusX','crop_x',0,100],['focusY','crop_y',0,100],['zoom','crop_zoom',100,200]]) {
                const value=imageSettings[source]; if (Number.isFinite(value)) settings[dest]=Math.round(Math.max(min,Math.min(max,value)));
            }
            if (imageSettings.fit === 'fill') settings.image_fit='cover';
            if (imageSettings.fit === 'fit') settings.image_fit='contain';
            if (['top','middle','bottom'].includes(saved.placement)) settings.title_position=saved.placement;
            const scene=data.scenes.find(item => item.imageKey && item.imageKey === saved.art) || (saved.art === 'auto' || saved.art === 'first' ? data.scenes.find(item=>item.illustrated) : null);
            if (scene) { settings.art=scene.id; settings.art_mode='original'; coverImageDraft=data.coverSources?.[scene.id] || ''; }
            coverDraft={...settings}; coverView='front'; message='Book cover imported. Review and save the coloring cover.'; renderCover(); renderPanel();
        } catch (_) { message='Could not read the Book Preview cover.'; renderPanel(); }
    }));
    for (const [key,label,min,max] of [['crop_x','Horizontal crop (%)',0,100], ['crop_y','Vertical crop (%)',0,100], ['crop_zoom','Image zoom (%)',100,200], ['title_size','Title size (pt)',12,48]]) {
        const field=node('label',label); const input=node('input'); input.type='number'; input.min=String(min); input.max=String(max); input.value=String(settings[key]); input.setAttribute('aria-label',label);
        input.addEventListener('input', () => { if (!input.validity.valid || input.value==='') return; settings[key]=Number(input.value); coverDraft={...settings}; renderCover(); });
        field.append(input); panel.append(field);
    }
    for (const [key,label,choices] of [['image_fit','Image fit',[['contain','Fit'],['cover','Fill']]], ['title_position','Title position',[['top','Top'],['middle','Middle'],['bottom','Bottom']]]]) {
        const [field,select]=dropdown(label,choices,settings[key]); select.addEventListener('change',()=>{settings[key]=select.value;coverDraft={...settings};renderCover();}); panel.append(field);
    }
    for (const [key, labelText, max] of [['title', 'Cover title', 120], ['author', 'Author', 100], ['back', 'Back description', 2000]]) {
        const label = node('label', labelText);
        const input = node(key === 'back' ? 'textarea' : 'input');
        input.maxLength = max;
        input.value = settings[key];
        if (key === 'back') input.rows = 3;
        input.addEventListener('input', () => {
            settings[key] = input.value;
            coverDraft = {...settings};
            renderCover();
        });
        label.append(input);
        panel.append(label);
    }
    for (const [key, text] of [['ground','Background'], ['ink','Text color'], ['accent','Accent']]) {
        const label = node('label', text);
        const input = node('input');
        input.type = 'color';
        input.value = settings[key];
        input.addEventListener('input', () => {
            settings[key] = input.value;
            coverDraft = {...settings};
            renderCover();
        });
        label.append(input);
        panel.append(label);
    }
    const actions = node('div', '', 'rr-coloring-actions');
    actions.append(
        actionButton('Front cover', 'cover-front', () => { coverView = 'front'; renderCover(); }),
        actionButton('Back cover', 'cover-back', () => { coverView = 'back'; renderCover(); }),
        actionButton('Full wrap', 'cover-wrap', () => { coverView = 'wrap'; renderCover(); }),
        actionButton('Return to page', 'cover-return', () => { coverView = ''; renderPreview(); }),
        actionButton('Save cover', 'cover-save', control => request('book_cover', {cover: settings}, control)),
    );
    panel.append(actions);
    panel.append(node('p', 'Original scene images update in preview after saving the cover.'));
    return panel;
}

function extraPages() {
    const picker = node('details');
    picker.dataset.extraPicker = '';
    picker.open = openExtras;
    picker.addEventListener('toggle', () => { openExtras = picker.open; });
    picker.append(node('summary', 'Add extra page'));
    const [label, selected] = dropdown('Page template', [
        ['belongs', 'This book belongs to'], ['dedication', 'Dedication'], ['test_colors', 'Color testing'],
        ['palette', 'Character colors'], ['characters', 'Meet the characters'],
        ['draw_character', 'Draw your own character'], ['finish', 'Finish the drawing'],
        ['drawing', 'Drawing page'], ['certificate', 'Certificate'], ['blank', 'Blank reverse'],
    ], 'belongs');
    picker.append(label, actionButton('Add extra page', 'extra-add', control =>
        request('add_extra', {template: selected.value}, control)));
    return picker;
}

function renderCover() {
    own.getElementById('cover-spine-preview')?.remove();
    if (!coverView || !activeBook()) return;
    const book = activeBook();
    const settings = {template:'classic', title:'', author:'', back:'', ground:'#17343b',
        ink:'#f8e9c9', accent:'#d2ae6c', art:'', art_mode:'original', crop_x:50,crop_y:50,crop_zoom:100,image_fit:'contain',title_size:24,title_position:'top', ...(book.cover || {}), ...(coverDraft || {})};
    const paper = own.getElementById('paper');
    const companion = own.getElementById('companion-paper');
    companion.hidden = true;
    paper.classList.remove('has-companion', 'empty');
    paper.dataset.cover = settings.template;
    paper.dataset.titlePosition=settings.title_position;
    paper.style.setProperty('--cover-title-size',settings.title_size+'px');
    paper.style.setProperty('--cover-ground', settings.ground);
    paper.style.setProperty('--cover-ink', settings.ink);
    paper.style.setProperty('--cover-accent', settings.accent);
    own.getElementById('page-title').hidden = false;
    own.getElementById('page-title').textContent = settings.title || book.title;
    const visual = own.getElementById('visual');
    visual.classList.remove('two-images');
    visual.replaceChildren();
    let imageSrc = coverImageDraft !== null ? coverImageDraft : data.coverImage;
    if (settings.art_mode === 'colored' && coverImageDraft === null) {
        const selected = book.pages.find(item => item.source.kind === 'scene' && item.source.id === settings.art && item.active_outline);
        if (selected) {
            coverImageDraft = '';
            coloredArtwork(selected,true).then(value => {
                if (activeBook()?.id === book.id && coverView && coverImageDraft === '') { coverImageDraft=value; renderCover(); }
            });
        }
    }
    if ((coverView === 'front' || coverView === 'wrap') && imageSrc) {
        const image = node('img', '', 'rr-cover-image', own);
        image.src = imageSrc;
        image.alt = 'Cover illustration';
        const imageFrame=node('div','','rr-cover-art-stack',own);
        image.style.objectFit=settings.image_fit; image.style.objectPosition=settings.crop_x+'% '+settings.crop_y+'%'; image.style.transform='scale('+(settings.crop_zoom/100)+')'; image.style.transformOrigin=settings.crop_x+'% '+settings.crop_y+'%';
        imageFrame.append(image);
        visual.append(imageFrame);
        if (settings.template === 'half') {
            const match = book.pages.find(item => item.source.kind === 'scene' && item.source.id === settings.art && item.active_outline);
            const outline = match?.outline_variants.find(item => item.id === match.active_outline)?.image;
            if (outline) {
                const overlay=node('img','','rr-cover-half',own); overlay.src=outline; overlay.alt='Outline half';
                overlay.style.objectFit=settings.image_fit; overlay.style.objectPosition=settings.crop_x+'% '+settings.crop_y+'%';
                overlay.style.transform=image.style.transform; overlay.style.transformOrigin=image.style.transformOrigin;
                imageFrame.append(overlay);
            }
        }
        if (settings.template === 'mosaic') {
            imageFrame.replaceChildren(); imageFrame.classList.add('rr-cover-mosaic');
            const scenes=book.pages.filter(item => item.source.kind === 'scene' && item.included);
            for (const item of scenes.slice(0,4)) {
                const source=data.coverSources?.[item.source.id] || activeOutline(item);
                if (source) { const tile=node('img','','',own); tile.src=source; tile.alt=''; imageFrame.append(tile); }
            }
        }
    }
    const copy = node('div', coverView === 'back' ? settings.back : settings.author, 'rr-cover-copy', own);
    visual.append(copy);
    if (coverView === 'wrap') {
        companion.hidden=false; paper.classList.add('has-companion');
        companion.style.background=settings.ground; companion.style.color=settings.ink; companion.style.border='2px solid '+settings.accent;
        const text=own.getElementById('companion-text'); text.hidden=false; text.textContent=settings.back || 'Back cover';
        own.getElementById('companion-visual').hidden=true;
        own.getElementById('companion-number').textContent='';
        resizePageMargins();
        const spine=own.createElement('div'); spine.id='cover-spine-preview'; spine.textContent=settings.title || book.title;
        spine.style.background=settings.ground; spine.style.color=settings.ink; spine.style.borderColor=settings.accent;
        const dimensions=pageDimensions({...data.layoutDefaults,...(book.design || {})});
        spine.style.width=Math.max(2, paper.getBoundingClientRect().width * publicationOptions.spine / dimensions.width)+'px';
        spine.style.height=paper.getBoundingClientRect().height+'px';
        if (publicationOptions.spine < 5) spine.textContent='';
        paper.before(spine);
    }
    own.getElementById('story-excerpt').hidden = true;
    own.getElementById('page-number').textContent = '';
    own.getElementById('caption').textContent = coverView === 'wrap' ? 'Full wrap · spine set in Publish' : coverView === 'front' ? 'Front cover' : 'Back cover';
    previewModes.hidden = true;
    own.getElementById('position').textContent = coverView === 'front' ? 'Front cover' : 'Back cover';
    own.getElementById('previous').disabled = true;
    own.getElementById('next').disabled = true;
}

function queuePanel(book) {
    const panel = section('Generation queue');
    const queue = book.generation_queue;
    const eligible = book.pages.filter(page => {
        if (!page.included || ['blank', 'extra'].includes(page.source.kind)) return false;
        return page.source.kind === 'scene'
            ? data.scenes.some(scene => scene.id === page.source.id)
            : data.archives.some(item => item.kind === page.source.kind && item.id === page.source.id);
    });
    if (!queue || ['completed', 'cancelled'].includes(queue.status)) {
        if (queue) {
            const completed = queue.jobs.filter(job => job.status === 'done').length;
            panel.append(node('p', queue.status.toUpperCase() + ' · ' + completed + ' / ' + queue.jobs.length + ' saved'));
            const details = node('details');
            details.append(node('summary', 'Previous queue'));
            const list = node('ol');
            for (const job of queue.jobs) {
                list.append(node('li', job.title + ' · ' + job.status.toUpperCase() + (job.error ? ' · ' + job.error : '')));
            }
            details.append(list);
            panel.append(details);
        }
        const [methodLabel, method] = dropdown('Queue method', [
            ['local', 'Local conversion'], ['redraw', 'AI Redraw · paid API'], ['generate', 'AI Generate · paid API'],
        ], queueMethod);
        method.addEventListener('change', () => { queueMethod = method.value; renderPanel(); });
        const [selectionLabel, selection] = dropdown('Pages', [
            ['one', 'Current page'], ['remaining', 'Included pages without an outline'], ['selected', 'Select pages'],
        ], queueSelection);
        selection.addEventListener('change', () => { queueSelection = selection.value; renderPanel(); });
        panel.append(methodLabel, selectionLabel);
        const checks = [];
        if (queueSelection === 'selected') {
            for (const page of eligible) {
                const label = node('label', '', 'rr-coloring-choice');
                const input = node('input');
                input.type = 'checkbox';
                input.value = page.id;
                input.checked = queueSelections.has(page.id);
                input.addEventListener('change', () => input.checked ? queueSelections.add(page.id) : queueSelections.delete(page.id));
                checks.push(input);
                label.append(input, node('span', page.title));
                panel.append(label);
            }
        }
        const estimate = node('input');
        estimate.type = 'number';
        estimate.min = '0';
        estimate.max = '10000';
        estimate.step = '0.0001';
        estimate.value = queueEstimate;
        estimate.setAttribute('aria-label', 'Estimated cost per request USD');
        estimate.addEventListener('input', () => { queueEstimate = estimate.value; });
        const budget = node('input');
        budget.type = 'number';
        budget.min = '0';
        budget.max = '10000';
        budget.step = '0.0001';
        budget.value = queueBudget;
        budget.setAttribute('aria-label', 'Estimated budget USD');
        budget.addEventListener('input', () => { queueBudget = budget.value; });
        if (queueMethod !== 'local') {
            const estimateLabel = node('label', 'Estimated cost per request · USD');
            estimateLabel.append(estimate);
            const budgetLabel = node('label', 'Estimated budget · USD');
            budgetLabel.append(budget);
            panel.append(estimateLabel, budgetLabel);
            panel.append(node('p', 'Enter your estimate. API billing may differ, and failed requests may still be charged.'));
        } else {
            panel.append(node('p', 'Local conversion does not call an AI provider.'));
        }
        const total = node('p', '', 'rr-coloring-status');
        const updateTotal = () => {
            const pages = queueSelection === 'one' ? eligible.filter(item => item.id === book.selected) :
                queueSelection === 'remaining' ? eligible.filter(item => !item.active_outline) :
                eligible.filter(item => queueSelections.has(item.id));
            const totalCost = queueMethod === 'local' ? 0 : Number(estimate.value || 0) * pages.length;
            total.textContent = queueMethod === 'local' ? pages.length + ' pages · Local processing' : pages.length + ' pages · estimated $' + totalCost.toFixed(4);
            return pages;
        };
        panel.addEventListener('change', updateTotal);
        estimate.addEventListener('input', updateTotal);
        updateTotal();
        panel.append(total, actionButton('Prepare queue', 'queue-create', control => {
            const selected = updateTotal().map(item => item.id);
            request('queue_create', {
                book: book.id, pages: selected, method: queueMethod,
                estimate: queueMethod === 'local' ? '0' : estimate.value,
                budget: queueMethod === 'local' ? '0' : budget.value,
            }, control);
        }));
        return panel;
    }

    const done = queue.jobs.filter(job => job.status === 'done').length;
    const waiting = queue.jobs.filter(job => job.status === 'queued').length;
    const failed = queue.jobs.filter(job => ['failed','uncertain'].includes(job.status)).length;
    panel.append(node('p', queue.status.toUpperCase() + ' · ' + done + ' / ' + queue.jobs.length + ' saved · ' + waiting + ' waiting'));
    const progress = node('progress'); progress.max = queue.jobs.length || 1; progress.value = done;
    progress.setAttribute('aria-label', 'Queue progress'); panel.append(progress);
    const stats = node('div', '', 'rr-queue-stats');
    for (const [label,value] of [['COMPLETED',done],['WAITING',waiting],['NEEDS ATTENTION',failed]]) {
        const item=node('div'); item.append(node('strong',String(value)),node('small',label)); stats.append(item);
    }
    panel.append(stats);
    const methods={local:'Local conversion',redraw:'AI Redraw',generate:'AI Generate'};
    panel.append(node('p', 'METHOD · ' + (methods[queue.method] || queue.method)));
    if (queue.method === 'local') {
        panel.append(node('p', 'COST · Local processing'));
    } else {
        const committed=Number(queue.estimate)*queue.attempts;
        const remaining=Number(queue.estimate)*waiting;
        panel.append(node('p', 'Estimated attempted $' + committed.toFixed(4) + ' · remaining $' + remaining.toFixed(4) + ' · budget $' + Number(queue.budget).toFixed(4)));
        panel.append(node('p', 'Estimates are user supplied. Actual provider charges may differ.'));
        if (queue.status === 'paused') {
            const label=node('label','Estimated budget · USD'); const input=node('input');
            input.type='number'; input.min='0.0001'; input.max='10000'; input.step='0.0001'; input.value=queue.budget;
            input.setAttribute('aria-label','Update estimated budget USD'); label.append(input);
            panel.append(label,actionButton('Update budget','queue-budget',control=>request('queue_set_budget',{book:book.id,queue:queue.id,budget:input.value},control)));
        }
    }
    const list = node('ol');
    for (const job of queue.jobs) {
        const row = node('li', job.title + ' · ' + job.status.toUpperCase() + (job.error ? ' · ' + job.error : ''));
        if (['uncertain', 'running', 'failed'].includes(job.status) && !queueInFlight) {
            row.append(' ', actionButton('Mark resolved…', 'queue-resolve-confirm', control => {
                control.replaceWith(actionButton('Confirm checked · skip', 'queue-resolve', confirmation =>
                    request('queue_resolve', {book: book.id, queue: queue.id, job: job.id, acknowledge: true}, confirmation)));
            }));
        }
        list.append(row);
    }
    panel.append(list);
    const actions = node('div', '', 'rr-coloring-actions');
    const problem = queue.jobs.some(job => ['running', 'uncertain'].includes(job.status));
    if (queue.status === 'paused' || (queue.status === 'running' && !queueOwner())) {
        actions.append(actionButton('Resume queue', 'queue-resume', control => {
            if (queue.method !== 'local') {
                const estimated = (Number(queue.estimate) * waiting).toFixed(4);
                if (!host.confirm('Resume ' + waiting + ' paid AI request(s)? Estimated remaining cost: $' + estimated + '. Provider charges may differ.')) return;
            }
            setQueueOwner(queue.id);
            request('queue_resume', {book: book.id, queue: queue.id}, control);
        }, problem || !waiting));
    }
    if (queue.status === 'running' && queueOwner()) {
        const pause = node('button', 'Pause after current');
        pause.type = 'button';
        pause.addEventListener('click', () => stopQueue('queue_pause'));
        const cancel = node('button', 'Cancel after current');
        cancel.type = 'button';
        cancel.addEventListener('click', () => stopQueue('queue_cancel'));
        actions.append(pause, cancel);
    } else {
        actions.append(actionButton('Cancel queue', 'queue-cancel', control =>
            request('queue_cancel', {book: book.id, queue: queue.id}, control)));
    }
    if (queue.status === 'paused' && queue.jobs.some(job => job.status === 'failed') && !problem) {
        actions.append(actionButton('Retry failed', 'queue-retry-failed', control =>
            request('queue_retry_failed', {book:book.id, queue:queue.id}, control)));
    }
    panel.append(actions);
    if (problem && !queueInFlight) {
        panel.append(node('p', 'A request was interrupted or failed. Check provider billing, then mark it resolved. Running requests can be resolved after 15 minutes and are never automatically repeated.'));
    }
    return panel;
}

function queueOwner() {
    return host.__fableColorQueue?.scope === data.scope &&
        host.__fableColorQueue?.id === activeBook()?.generation_queue?.id;
}

function setQueueOwner(id) {
    host.__fableColorQueue = {scope: data.scope, id, controller: queueController};
}

function stopQueue(operation) {
    if (!queueOwner()) return;
    host.__fableColorQueue.stop = operation;
    const queue = activeBook().generation_queue;
    if (!pending) {
        request(operation, {book: activeBook().id, queue: queue.id});
        host.__fableColorQueue = null;
    } else {
        const status = mounted?.querySelector('[role=status]');
        if (status) status.textContent = 'Will stop after the current request.';
    }
}

function advanceQueue() {
    if (!data || pending || !queueOwner() || data.unavailable) return;
    const book = activeBook();
    const queue = book?.generation_queue;
    if (!queue || queue.status !== 'running') {
        host.__fableColorQueue = null;
        return;
    }
    if (host.__fableColorQueue.stop) {
        const action = host.__fableColorQueue.stop;
        host.__fableColorQueue = null;
        request(action, {book: book.id, queue: queue.id});
        return;
    }
    if (queue.jobs.some(job => ['running', 'uncertain', 'failed'].includes(job.status))) {
        host.__fableColorQueue = null;
        renderPanel();
        return;
    }
    const job = queue.jobs.find(item => item.status === 'queued');
    if (job && colorSession?.dirty && colorSession.page === job.page) {
        host.__fableColorQueue = null;
        request('queue_pause', {book: book.id, queue: queue.id});
        colorStatus = 'Queue paused. Save the coloring before generating a new outline for this page.';
        renderColorPanel();
        return;
    }
    if (!job) {
        host.__fableColorQueue = null;
        return;
    }
    queueInFlight = true;
    request('queue_step', {book: book.id, queue: queue.id, job: job.id});
}

let designerTab = 'pages';
function renderPanel() {
    if (!data || !mounted?.isConnected) return;
    const book = activeBook();
    const page = selectedPage();
    const status = node('p', message || data.message, 'rr-coloring-status');
    status.setAttribute('role', 'status');
    const project = node('div', '', 'rr-designer-project');
    project.append(node('div', 'PROJECT                         BIOS // CH_01', 'rr-designer-label'), projectPanel(book));
    const tools = node('div', '', 'rr-designer-tools');
    tools.append(node('div', 'DESIGN TOOLS                    BIOS // CH_02', 'rr-designer-label'));
    const navigation = node('nav', '', 'rr-designer-tabs');
    for (const [key, label] of [['pages','PAGES'], ['outline','OUTLINE'], ['layout','LAYOUT'], ['cover','COVER'], ['queue','QUEUE']]) {
        const button = node('button', label);
        button.type = 'button';
        button.setAttribute('aria-pressed', String(designerTab === key));
        button.addEventListener('click', () => { designerTab = key; renderPanel(); });
        navigation.append(button);
    }
    tools.append(navigation);
    const content = node('div', '', 'rr-designer-content');
    if (book) {
        if (designerTab === 'pages') content.append(pageCollection(book), management(book, page));
        if (designerTab === 'cover') content.append(coverDesigner(book));
        if (designerTab === 'queue') content.append(queuePanel(book));
        if (designerTab === 'layout' && page) content.append(pageDesigner(book, page));
        if (designerTab === 'outline' && page && !['extra', 'blank'].includes(page.source.kind)) content.append(artPanel(book, page), variantPanel(book, page));
        if (!page && ['layout','outline'].includes(designerTab)) content.append(node('p', 'Select a page in PAGES.'));
    }
    tools.append(content);
    const footer = node('div', '', 'rr-designer-footer');
    footer.append(node('div', 'STATUS                          BIOS // CH_03', 'rr-designer-label'), status);
    if (book) {
        const pages = book.pages.filter(item => item.included && !item.reverse_of);
        footer.append(node('p', pages.filter(item => item.active_outline).length + ' / ' + pages.length + ' outlines ready'));
        const queue=book.generation_queue;
        if (queue && ['paused','running'].includes(queue.status)) {
            const done=queue.jobs.filter(job=>job.status==='done').length;
            const button=node('button','QUEUE ' + queue.status.toUpperCase() + ' · ' + done + '/' + queue.jobs.length);
            button.type='button'; button.addEventListener('click',()=>{designerTab='queue';renderPanel();}); footer.append(button);
        }
    }
    const retry = node('button', 'Retry storage');
    retry.type = 'button';
    retry.addEventListener('click', () => request('refresh'));
    if (data.unavailable || message || data.message) footer.append(retry);
    mounted.replaceChildren(project, tools, footer);
    renderColorPanel();
    renderPublishingPanel();
    mounted.setAttribute('aria-busy', String(Boolean(pending)));
    if (lastControl) {
        const button = mounted.querySelector('[data-color-action="' + lastControl + '"]:enabled');
        if (button && shell.activeElement === shell.body) button.focus({preventScroll:true});
        lastControl = '';
    }
}

function bindPanel() {
    if (!data) return;
    const panel = shell.querySelector('.rr-coloring-panel[data-color-view="pages"][data-coloring-scope="' + data.scope + '"]');
    if (!panel || panel === mounted) return;
    mounted = panel;
    renderPanel();
}

let workspaceView = 'page';
function renderWorkspaceView() {
    const grid = own.getElementById('workspace-grid');
    const stage = own.getElementById('stage');
    const book = activeBook();
    grid.hidden = workspaceView !== 'grid';
    stage.hidden = workspaceView === 'grid';
    for (const button of own.querySelectorAll('[data-workspace-view]')) button.setAttribute('aria-pressed', String(button.dataset.workspaceView === workspaceView));
    if (workspaceView !== 'grid') return;
    grid.replaceChildren();
    if (!book) return;
    for (const page of book.pages) {
        if (page.reverse_of) continue;
        const card = own.createElement('button');
        card.type = 'button'; card.className = 'workspace-card';
        card.draggable = !data.unavailable;
        card.setAttribute('aria-label', 'Open ' + page.title);
        if (page.id === book.selected) card.setAttribute('aria-current', 'page');
        const variant = (page.outline_variants || []).find(item => item.id === page.active_outline);
        if (variant?.image) {
            const image = own.createElement('img'); image.src = variant.image; image.alt = ''; image.loading = 'lazy'; card.append(image);
        } else {
            const blank = own.createElement('span'); blank.className = 'workspace-placeholder'; blank.textContent = 'No outline'; card.append(blank);
        }
        const title = own.createElement('span'); title.textContent = page.title; card.append(title);
        card.addEventListener('click', () => request('select', {page: page.id}));
        card.addEventListener('dragstart', event => { dragging = page.id; event.dataTransfer.setData('text/plain', page.id); });
        card.addEventListener('dragover', event => { if (dragging && dragging !== page.id) event.preventDefault(); });
        card.addEventListener('drop', event => { event.preventDefault(); if (dragging && dragging !== page.id) request('move', {page: dragging, target: page.id}); dragging = ''; });
        card.addEventListener('dragend', () => { dragging = ''; });
        grid.append(card);
    }
}
own.addEventListener('click', event => {
    const button = event.target.closest('[data-workspace-view]');
    if (!button) return;
    workspaceView = button.dataset.workspaceView;
    renderPreview();
});

function renderPreview() {
    renderWorkspaceView();
    const book = activeBook();
    const page = selectedPage();
    if (comparison && comparison.key !== book?.id + ':' + page?.id) comparison = null;
    if (book && coverBook !== book.id) {
        coverBook = book.id;
        coverDraft = null;
        coverView = '';
        coverImageDraft = null;
    }
    if (coverView && book) { colorMode = false; renderCover(); return; }
    own.getElementById('cover-spine-preview')?.remove();
    own.getElementById('paper').removeAttribute('data-cover');
    const scene = page?.source.kind === 'scene' ? data.scenes.find(item => item.id === page.source.id) : null;
    const paper = own.getElementById('paper');
    const visual = own.getElementById('visual');
    own.getElementById('page-title').textContent = page?.title || book?.title || 'Coloring Book';
    const newDesignKey = book && page ? book.id + ':' + page.id : '';
    if (designPageKey !== newDesignKey) {
        designPageKey = newDesignKey;
        designScope = 'page';
        designDraft = null;
        pageTextDraft = null;
    }
    const design = applyPageDesign(book, page);
    if (repairSession && page && repairSession.key === book.id + ':' + page.id + ':' + page.active_outline) {
        visual.replaceChildren(repairSession.canvas);
        paper.classList.remove('empty');
        own.getElementById('companion-paper').hidden = true;
        own.getElementById('caption').textContent = 'Outline repair';
        return;
    }
    if (colorMode && colorSession && page && colorSession.key === page.id + ':' + page.active_outline) {
        updatePreviewModes(false, false);
        visual.replaceChildren(colorSession.display);
        applyColorZoom();
        paper.classList.remove('empty');
        own.getElementById('companion-paper').hidden = true;
        paper.classList.remove('has-companion');
        own.getElementById('story-excerpt').hidden = true;
        drawColorDisplay();
        own.getElementById('caption').textContent = colorSession.dirty ? 'Unsaved coloring' : 'Coloring studio';
        const index = book.pages.indexOf(page);
        own.getElementById('position').textContent = (index + 1) + ' / ' + book.pages.length;
        own.getElementById('previous').disabled = index <= 0;
        own.getElementById('next').disabled = index >= book.pages.length - 1;
        return;
    }
    if (colorMode && colorSession && page && colorSession.key !== page.id + ':' + page.active_outline) {
        colorMode = false;
        if (colorSession.dirty) colorStatus = 'Unsaved work remains on its original outline. Reopen that variant to save it.';
    }
    visual.classList.remove('rr-color-viewport');
    visual.replaceChildren();
    const candidate = data.outlineCandidate && data.outlineCandidate.page === page?.id && data.outlineCandidate.book === book?.id
        ? data.outlineCandidate.image : '';
    const outline = candidate || data.outlineImage;
    updatePreviewModes(Boolean(data.image), Boolean(outline));
    visual.replaceChildren();
    paper.classList.toggle('empty', !data.image && !outline);
    const pair = selectedComparison(book, page);
    if (pair) {
        const view = node('div', '', comparison.view === 'split' ? 'rr-comparison' : 'rr-variants-side', own);
        const left = node('img', '', '', own); left.src=pair.left.image; left.alt=pair.left.label;
        const right = node('img', '', comparison.view === 'split' ? 'rr-comparison-outline' : '', own);
        right.src=pair.right.image; right.alt=pair.right.label;
        view.append(left,right);
        if (comparison.view === 'split') visual.style.setProperty('--compare-split', comparison.split + '%');
        visual.append(view);
    } else if (previewMode === 'compare' && data.image && outline) {
        const comparison = node('div', '', 'rr-comparison', own);
        const original = node('img', '', '', own);
        original.src = data.image;
        original.alt = 'Original illustration';
        const overlay = node('img', '', 'rr-comparison-outline', own);
        overlay.src = outline;
        overlay.alt = 'Outline';
        comparison.append(original, overlay);
        visual.style.setProperty('--compare-split', splitControl.value + '%');
        visual.append(comparison);
    } else {
        const source = previewMode === 'original' ? data.image : outline;
        if (source && page) {
            const image = node('img', '', '', own);
            image.src = source;
            image.alt = (previewMode === 'original' ? 'Original illustration for ' : 'Outline for ') + page.title;
            applyImageCrop(image, design);
            visual.append(image);
        } else {
            let description = 'Create a coloring book from the Pages tab in TARS.';
            if (book && !page) description = 'Add a scene or blank page in TARS.';
            if (page?.source.kind === 'scene') description = scene ? 'No illustration is available for this scene.' : 'The source scene is unavailable.';
            if (page?.source.kind === 'blank') description = '';
            if (description) visual.append(node('p', description, '', own));
        }
    }
    const caption = pair ? pair.left.label + ' · ' + pair.right.label : previewMode === 'compare' ? 'Original · Outline' :
        previewMode === 'original' && data.image ? 'Original illustration' :
        candidate ? 'Outline preview · not yet saved' : data.outlineImage ? 'Saved outline' : '';
    own.getElementById('caption').textContent = page ? caption +
        (!page.included ? (caption ? ' · ' : '') + 'Excluded' : '') : '';
    if (page?.source.kind === 'extra') {
        visual.replaceChildren();
        const extra = node('div', '', '', own);
        extra.id = 'extra-content';
        const text = node('p', pageTextDraft ?? page.page_text ?? '', '', own);
        extra.append(text);
        if (['test_colors', 'palette'].includes(page.source.id)) {
            const grid = node('div', '', 'rr-swatch-grid', own);
            for (let count = 0; count < 12; count++) grid.append(node('span', '', '', own));
            extra.append(grid);
        }
        visual.append(extra);
        own.getElementById('story-excerpt').hidden = true;
        previewModes.hidden = true;
    } else applyPageArtwork(design);
    if (workspaceView === 'spread' && page && !colorMode) {
        const companion = own.getElementById('companion-paper');
        const visual = own.getElementById('companion-visual');
        const text = own.getElementById('companion-text');
        companion.hidden = false;
        paper.classList.add('has-companion');
        text.hidden = true;
        visual.hidden = false;
        visual.replaceChildren();
        const nextImage = data.following?.outline || data.following?.image;
        if (nextImage) {
            const image = node('img', '', '', own); image.src = nextImage; image.alt = data.following.title; visual.append(image);
        } else visual.append(node('p', data.following ? data.following.title : 'End of book', '', own));
        resizePageMargins();
    }
    const index = book && page ? book.pages.indexOf(page) : -1;
    own.getElementById('position').textContent = index < 0 ? 'No pages' : (index + 1) + ' / ' + book.pages.length;
    own.getElementById('previous').disabled = index <= 0;
    own.getElementById('next').disabled = index < 0 || index >= book.pages.length - 1;
}

function turn(direction) {
    if (!data) return;
    const book = activeBook();
    const index = book?.pages.indexOf(selectedPage());
    const next = index === undefined ? null : book.pages[index + direction];
    if (next) request('select', {page: next.id});
}

let currentPageMargins = {top:12,bottom:12,inner:12,outer:12,left:12,right:12,width:210};
function designMargins(design) {
    return {top:design.margin_top ?? design.margin, bottom:design.margin_bottom ?? design.margin,
        inner:design.margin_inner ?? design.margin, outer:design.margin_outer ?? design.margin};
}
function applyImageCrop(image, design) {
    if (!image) return;
    image.style.objectFit = design.crop_fit || 'contain';
    image.style.objectPosition = (design.crop_x ?? 50) + '% ' + (design.crop_y ?? 50) + '%';
    image.style.transform = 'scale(' + ((design.crop_zoom ?? 100) / 100) + ')';
    image.style.transformOrigin = (design.crop_x ?? 50) + '% ' + (design.crop_y ?? 50) + '%';
}
function resizePageMargins() {
    for (const id of ['paper', 'companion-paper']) {
        const element = own.getElementById(id);
        const size = element.getBoundingClientRect().width;
        if (size) {
            const m=currentPageMargins, factor=size/m.width;
            element.style.padding = [m.top,m.right,m.bottom,m.left].map(value => value*factor+'px').join(' ');
        }
    }
}
const pageResizeObserver = new ResizeObserver(resizePageMargins);
pageResizeObserver.observe(own.getElementById('paper'));
window.addEventListener('pagehide', () => pageResizeObserver.disconnect(), {once: true});

function applyPageDesign(book, page) {
    const paper = own.getElementById('paper');
    const companion = own.getElementById('companion-paper');
    const bookDesign = {...data.layoutDefaults, ...(book?.design || {})};
    let design = {...bookDesign, ...(page?.design || {})};
    if (designDraft && designPageKey === book?.id + ':' + page?.id) {
        design = designScope === 'project'
            ? {...designDraft, ...(page?.design || {})}
            : {...bookDesign, ...designDraft};
    }
    const formats = {a4: [210, 297], a5: [148, 210], letter: [215.9, 279.4], square: [210, 210]};
    let [width, height] = formats[design.format] || formats.a4;
    if (design.orientation === 'landscape') [width, height] = [height, width];
    const pageRatio = width / height;
    own.documentElement.style.setProperty('--page-ratio', String(pageRatio));
    const margins = designMargins(design);
    const pageNumber = book && page ? book.pages.indexOf(page) + 1 : 1;
    currentPageMargins = {...margins, width, left:pageNumber % 2 ? margins.inner : margins.outer,
        right:pageNumber % 2 ? margins.outer : margins.inner};
    resizePageMargins();
    const families = {georgia:'Georgia, serif', cambria:'Cambria, Georgia, serif', arial:'Arial, sans-serif', times:'Times New Roman, serif', palatino:'Palatino Linotype, serif', verdana:'Verdana, sans-serif'};
    own.documentElement.style.setProperty('--page-type', families[design.typeface] || families.georgia);
    own.documentElement.style.setProperty('--page-font', design.text_size + 'px');
    own.getElementById('page-title').style.fontSize = (design.title_size ?? 20) + 'px';
    paper.dataset.layout = design.layout;
    paper.dataset.border = String(design.border);
    own.getElementById('page-title').hidden = !design.title;
    const excerpt = own.getElementById('story-excerpt');
    const storyText = pageTextDraft ?? page?.page_text ?? data.sourceText ?? '';
    excerpt.textContent = storyText;
    excerpt.hidden = design.layout !== 'story';
    companion.hidden = !['read', 'reference'].includes(design.layout);
    paper.classList.toggle('has-companion', !companion.hidden);
    companion.classList.toggle('zoom', paper.classList.contains('zoom'));
    const companionText = own.getElementById('companion-text');
    const companionVisual = own.getElementById('companion-visual');
    companionText.hidden = design.layout !== 'read';
    companionText.textContent = storyText || 'No text for this page.';
    companionVisual.hidden = design.layout !== 'reference';
    companionVisual.replaceChildren();
    if (design.layout === 'reference') {
        if (data.image) {
            const image = node('img', '', '', own);
            image.src = data.image;
            image.alt = 'Original illustration';
            companionVisual.append(image);
        } else companionVisual.append(node('p', 'No original illustration available.', '', own));
    }
    const number = book && page ? book.pages.indexOf(page) + 1 : 0;
    own.getElementById('page-number').textContent = design.page_number && number ? String(number) : '';
    own.getElementById('companion-number').textContent = '';
    resizePageMargins();
    return design;
}

function applyPageArtwork(design) {
    const visual = own.getElementById('visual');
    visual.classList.toggle('two-images', design.layout === 'two');
    if (design.layout === 'mini_reference' && data.image) {
        const image = node('img', '', 'rr-mini-reference', own);
        image.src = data.image;
        image.alt = 'Original illustration reference';
        visual.append(image);
    }
    if (design.layout === 'two') {
        const source = data.following?.outline || data.following?.image;
        if (source) {
            const image = node('img', '', 'rr-second-panel', own);
            image.src = source;
            image.alt = data.following.title + (data.following.outline ? ' outline' : ' original');
            visual.append(image);
        } else {
            const placeholder = node('p', data.following ? 'Next page has no illustration.' : 'No next included page.', 'rr-empty-image', own);
            visual.append(placeholder);
        }
    }
}

const previewModes = document.getElementById('compare-controls');
const splitControl = document.getElementById('compare-split');
let previewMode = 'outline';

function updatePreviewModes(hasOriginal, hasOutline) {
    previewModes.hidden = !hasOriginal && !hasOutline;
    for (const button of previewModes.querySelectorAll('button[data-preview-mode]')) {
        const mode = button.dataset.previewMode;
        button.disabled = mode === 'original' ? !hasOriginal : mode === 'outline' ? !hasOutline : !(hasOriginal && hasOutline);
    }
    const selected = previewModes.querySelector('[data-preview-mode="' + previewMode + '"]');
    if (!selected || selected.disabled) previewMode = hasOutline ? 'outline' : 'original';
    for (const button of previewModes.querySelectorAll('button[data-preview-mode]')) {
        button.setAttribute('aria-pressed', String(button.dataset.previewMode === previewMode));
    }
    splitControl.hidden = previewMode !== 'compare';
}

previewModes.addEventListener('click', event => {
    const button = event.target.closest('button[data-preview-mode]');
    if (!button || button.disabled) return;
    comparison = null;
    previewMode = button.dataset.previewMode;
    renderPreview();
    renderPanel();
});
splitControl.addEventListener('input', () => {
    document.getElementById('visual').style.setProperty('--compare-split', splitControl.value + '%');
});

own.getElementById('previous').onclick = () => turn(-1);
own.getElementById('next').onclick = () => turn(1);
own.getElementById('fit').onclick = event => {
    const zoom = own.getElementById('paper').classList.toggle('zoom');
    event.currentTarget.textContent = zoom ? 'Fit' : 'Zoom';
    event.currentTarget.setAttribute('aria-pressed', String(!zoom));
    own.getElementById('companion-paper').classList.toggle('zoom', zoom);
    resizePageMargins();
};
own.getElementById('fit').textContent = 'Zoom';
own.getElementById('fullscreen').onclick = async () => {
    try {
        if (shell.fullscreenElement) await shell.exitFullscreen();
        else await window.frameElement.closest('.st-key-rr_book').requestFullscreen();
    } catch (_) { /* The browser may restrict fullscreen. */ }
};
own.addEventListener('keydown', event => {
    if (!data || event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.key === 'ArrowLeft') turn(-1);
    if (event.key === 'ArrowRight') turn(1);
}, options);

let colorMode = false;
let colorSession = null;
let colorTool = 'fill';
let selectedColor = '#e6a845';
let colorSize = 12;
let colorOpacity = 1;
let fillTolerance = 0;
let colorZoom = 1;
let colorAutosaveTimer = 0;
let palettePreset = 'default';
let spaceHeld = false;
let colorPan = null;
let colorShowBefore = false;
let showColorReference = false;
let clipBrush = true;
let paletteColors = ['#e6a845', '#d9635b', '#a775bf', '#5978ba', '#4b9e8a', '#a5b35d', '#a87455', '#383b4a'];
let colorStatus = '';
let colorSaving = false;
let colorLoadingToken = 0;

function setColorStatus(value) {
    colorStatus = value;
    renderColorPanel();
}

function loadImage(source) {
    return new Promise((resolve, reject) => {
        const image = new Image();
        image.onload = () => resolve(image);
        image.onerror = () => reject(new Error('Could not load the illustration.'));
        image.src = source;
    });
}

function createCanvas(width, height) {
    const canvas = own.createElement('canvas');
    canvas.width = width;
    canvas.height = height;
    return canvas;
}

async function openColorCanvas() {
    const page = selectedPage();
    if (!page?.active_outline || !data.outlineImage) throw new Error('Save an outline first.');
    const key = page.id + ':' + page.active_outline;
    if (colorSession?.dirty && colorSession.key !== key &&
        !host.confirm('This coloring has unsaved changes. Discard them and open another outline?')) {
        colorMode = false;
        renderColorPanel();
        return;
    }
    if (colorSession?.key === key) {
        renderPreview();
        renderColorPanel();
        return;
    }
    const token = ++colorLoadingToken;
    colorShowBefore = false;
    const image = await loadImage(data.outlineImage);
    const scale = Math.min(1, 1800 / Math.max(image.naturalWidth, image.naturalHeight));
    const width = Math.max(1, Math.round(image.naturalWidth * scale));
    const height = Math.max(1, Math.round(image.naturalHeight * scale));
    const base = createCanvas(width, height);
    const paint = createCanvas(width, height);
    const display = createCanvas(width, height);
    base.getContext('2d').drawImage(image, 0, 0, width, height);
    const pixels = base.getContext('2d', {willReadFrequently:true}).getImageData(0, 0, width, height).data;
    const barriers = new Uint8Array(width * height);
    for (let index = 0; index < barriers.length; index++) {
        const offset = index * 4;
        const alpha = pixels[offset + 3] / 255;
        const luminance = (pixels[offset] * .299 + pixels[offset + 1] * .587 + pixels[offset + 2] * .114) * alpha + 255 * (1 - alpha);
        barriers[index] = luminance < 155 ? 1 : 0;
    }
    const saved = page.color_layers?.[page.active_outline];
    if (saved?.image) {
        const layer = await loadImage(saved.image);
        // Older projects used a 1200-pixel canvas; preserve their painting when opening at higher resolution.
        const oldRatio = layer.naturalWidth / layer.naturalHeight;
        if (Math.abs(oldRatio - width / height) > .01) throw new Error('Saved coloring dimensions do not match this outline.');
        paint.getContext('2d').drawImage(layer, 0, 0, width, height);
    }
    if (token !== colorLoadingToken || selectedPage()?.id !== page.id || selectedPage()?.active_outline !== page.active_outline) return;
    display.className = 'rr-color-canvas';
    display.setAttribute('aria-label', 'Coloring canvas. Choose a tool and color in TARS.');
    display.tabIndex = 0;
    colorSession = {
        key, page: page.id, variant: page.active_outline, width, height, base, paint, display, barriers,
        history: [], historyIndex: -1, dirty: false, drawing: null,
    };
    addColorHistory(false);
    attachCanvasEvents(display);
    colorStatus = saved?.image ? 'Saved coloring loaded.' : 'Ready to color.';
    renderPreview();
    renderColorPanel();
}

function drawColorDisplay() {
    if (!colorSession) return;
    const {display, base, paint, width, height} = colorSession;
    const ctx = display.getContext('2d');
    ctx.clearRect(0, 0, width, height);
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, width, height);
    if (!colorShowBefore) ctx.drawImage(paint, 0, 0);
    ctx.globalCompositeOperation = 'multiply';
    ctx.drawImage(base, 0, 0);
    ctx.globalCompositeOperation = 'source-over';
}

function connectedArea(x, y) {
    const {width, height, barriers} = colorSession;
    x = Math.floor(x);
    y = Math.floor(y);
    if (x < 0 || y < 0 || x >= width || y >= height) return null;
    const start = y * width + x;
    if (barriers[start]) return null;
    const painted = colorSession.paint.getContext('2d', {willReadFrequently:true}).getImageData(0,0,width,height).data;
    const offset = start * 4;
    const startColor = [painted[offset],painted[offset+1],painted[offset+2],painted[offset+3]];
    function matches(point) {
        if (fillTolerance >= 100) return true;
        const i=point*4, limit=fillTolerance*2.55;
        return Math.abs(painted[i]-startColor[0])<=limit && Math.abs(painted[i+1]-startColor[1])<=limit &&
            Math.abs(painted[i+2]-startColor[2])<=limit && Math.abs(painted[i+3]-startColor[3])<=limit;
    }
    const seen = new Uint8Array(width * height);
    const queue = new Int32Array(width * height);
    let read = 0, write = 0;
    seen[start] = 1;
    queue[write++] = start;
    while (read < write) {
        const point = queue[read++];
        const px = point % width;
        const py = Math.floor(point / width);
        for (let direction=0;direction<4;direction++) {
            if ((direction===0 && !px) || (direction===1 && px+1>=width) ||
                (direction===2 && !py) || (direction===3 && py+1>=height)) continue;
            const next=direction===0 ? point-1 : direction===1 ? point+1 : direction===2 ? point-width : point+width;
            if (!seen[next] && !barriers[next] && matches(next)) {
                seen[next] = 1;
                queue[write++] = next;
            }
        }
    }
    return seen;
}

function maskCanvas(area) {
    const {width, height} = colorSession;
    const mask = createCanvas(width, height);
    const ctx = mask.getContext('2d');
    const pixels = ctx.createImageData(width, height);
    for (let index = 0; index < area.length; index++) {
        if (area[index]) pixels.data[index * 4 + 3] = 255;
    }
    ctx.putImageData(pixels, 0, 0);
    return mask;
}

function fillArea(x, y) {
    const region = connectedArea(x, y);
    if (!region) return;
    const {width, height, paint} = colorSession;
    const canvas = createCanvas(width, height);
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = selectedColor;
    ctx.globalAlpha = colorOpacity;
    ctx.fillRect(0, 0, width, height);
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'destination-in';
    ctx.drawImage(maskCanvas(region), 0, 0);
    paint.getContext('2d').drawImage(canvas, 0, 0);
    addColorHistory(true);
    drawColorDisplay();
    renderColorPanel();
}

function addColorHistory(changed) {
    const {paint, width, height} = colorSession;
    const image = paint.getContext('2d', {willReadFrequently:true}).getImageData(0, 0, width, height);
    colorSession.history = colorSession.history.slice(0, colorSession.historyIndex + 1);
    colorSession.history.push(image);
    const maxHistory = width * height > 2000000 ? 4 : 8;
    if (colorSession.history.length > maxHistory) colorSession.history.shift();
    colorSession.historyIndex = colorSession.history.length - 1;
    if (changed) { colorSession.dirty = true; colorStatus = 'Unsaved changes · autosave pending.'; scheduleColorAutosave(); }
}

function colorUndo(direction) {
    if (!colorSession || colorSaving) return;
    const index = colorSession.historyIndex + direction;
    if (index < 0 || index >= colorSession.history.length) return;
    colorSession.historyIndex = index;
    colorSession.paint.getContext('2d').putImageData(colorSession.history[index], 0, 0);
    colorSession.dirty = true;
    colorStatus = 'Unsaved changes · autosave pending.';
    scheduleColorAutosave();
    drawColorDisplay();
    renderColorPanel();
}

function clearColor() {
    if (!colorSession || colorSaving) return;
    colorSession.paint.getContext('2d').clearRect(0, 0, colorSession.width, colorSession.height);
    addColorHistory(true);
    drawColorDisplay();
    renderColorPanel();
}

function canvasPoint(event, canvas) {
    const rect = canvas.getBoundingClientRect();
    return {x:(event.clientX - rect.left) * canvas.width / rect.width,
            y:(event.clientY - rect.top) * canvas.height / rect.height};
}

function drawSegment(x, y) {
    const {drawing, paint, width, height} = colorSession;
    const temporary = createCanvas(width, height);
    const ctx = temporary.getContext('2d');
    ctx.strokeStyle = selectedColor;
    ctx.fillStyle = selectedColor;
    ctx.lineWidth = colorSize * width / 1000;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.globalAlpha = colorOpacity;
    if (colorTool === 'pencil') ctx.globalAlpha *= .5;
    if (colorTool === 'brush') ctx.globalAlpha *= .32;
    ctx.beginPath();
    ctx.moveTo(drawing.x, drawing.y);
    ctx.lineTo(x, y);
    if (drawing.x === x && drawing.y === y) ctx.lineTo(x + .01, y + .01);
    ctx.stroke();
    if (drawing.mask) {
        ctx.globalCompositeOperation = 'destination-in';
        ctx.globalAlpha = 1;
        ctx.drawImage(drawing.mask, 0, 0);
    }
    const target = paint.getContext('2d');
    target.globalCompositeOperation = colorTool === 'eraser' ? 'destination-out' : 'source-over';
    target.drawImage(temporary, 0, 0);
    target.globalCompositeOperation = 'source-over';
    drawing.x = x;
    drawing.y = y;
    drawColorDisplay();
}

function applyColorZoom() {
    if (!colorSession || !colorMode) return;
    const visual=own.getElementById('visual');
    visual.classList.add('rr-color-viewport');
    const canvas=colorSession.display;
    canvas.style.width=(100*colorZoom)+'%';
    canvas.style.height='auto';
    canvas.style.maxWidth='none'; canvas.style.maxHeight='none';
}
function attachCanvasEvents(canvas) {
    canvas.addEventListener('pointerdown', event => {
        if (!colorSession || colorSaving || event.button !== 0) return;
        event.preventDefault();
        if (colorShowBefore && colorTool !== 'hand' && !spaceHeld) { setColorStatus('Choose Show coloring to continue painting.'); return; }
        if (colorTool === 'hand' || spaceHeld) {
            const viewport=own.getElementById('visual');
            colorPan={x:event.clientX,y:event.clientY,left:viewport.scrollLeft,top:viewport.scrollTop};
            canvas.setPointerCapture(event.pointerId);
            return;
        }
        const point = canvasPoint(event, canvas);
        if (colorTool === 'eyedropper') {
            const x = Math.max(0, Math.min(canvas.width - 1, Math.floor(point.x)));
            const y = Math.max(0, Math.min(canvas.height - 1, Math.floor(point.y)));
            const pixel = canvas.getContext('2d').getImageData(x, y, 1, 1).data;
            selectedColor = '#' + Array.from(pixel.slice(0,3), value => value.toString(16).padStart(2, '0')).join('');
            renderColorPanel();
            return;
        }
        if (colorTool === 'fill') { fillArea(point.x, point.y); return; }
        let mask = null;
        if (clipBrush) {
            const area = connectedArea(point.x, point.y);
            if (!area) return;
            mask = maskCanvas(area);
        }
        colorSession.drawing = {x:point.x, y:point.y, mask};
        canvas.setPointerCapture(event.pointerId);
        drawSegment(point.x, point.y);
    });
    canvas.addEventListener('pointermove', event => {
        if (colorPan && canvas.hasPointerCapture(event.pointerId)) {
            const viewport=own.getElementById('visual'); viewport.scrollLeft=colorPan.left-(event.clientX-colorPan.x); viewport.scrollTop=colorPan.top-(event.clientY-colorPan.y); return;
        }
        if (!colorSession?.drawing || !canvas.hasPointerCapture(event.pointerId)) return;
        const point = canvasPoint(event, canvas);
        drawSegment(point.x, point.y);
    });
    const finish = event => {
        if (colorPan) { colorPan=null; if (canvas.hasPointerCapture(event.pointerId)) canvas.releasePointerCapture(event.pointerId); return; }
        if (!colorSession?.drawing) return;
        colorSession.drawing = null;
        if (canvas.hasPointerCapture(event.pointerId)) canvas.releasePointerCapture(event.pointerId);
        addColorHistory(true);
        renderColorPanel();
    };
    canvas.addEventListener('pointerup', finish);
    canvas.addEventListener('pointercancel', finish);
}

function scheduleColorAutosave() {
    clearTimeout(colorAutosaveTimer);
    const key = colorSession?.key;
    colorAutosaveTimer = setTimeout(() => {
        if (!colorSession || colorSession.key !== key || !colorSession.dirty) return;
        if (pending || colorSaving || colorSession.drawing) { scheduleColorAutosave(); return; }
        saveColor({dataset:{colorAction:'color-save'}});
    }, 1800);
}
own.addEventListener('keydown', event => {
    if (!colorMode || !colorSession || /^(INPUT|TEXTAREA|SELECT)$/.test(event.target?.tagName || '')) return;
    if (event.code === 'Space') { spaceHeld=true; event.preventDefault(); }
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'z') { event.preventDefault(); colorUndo(event.shiftKey ? 1 : -1); }
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'y') { event.preventDefault(); colorUndo(1); }
});
own.addEventListener('keyup', event => { if (event.code === 'Space') spaceHeld=false; });
own.getElementById('visual').addEventListener('wheel', event => {
    if (!colorMode || !colorSession || !event.ctrlKey) return;
    event.preventDefault(); colorZoom=Math.max(1,Math.min(3,colorZoom+(event.deltaY<0?.1:-.1))); applyColorZoom(); renderColorPanel();
}, {passive:false});
function saveColor(control) {
    if (!colorSession || colorSaving) return;
    const page = selectedPage();
    if (!page || page.id !== colorSession.page || page.active_outline !== colorSession.variant) return;
    const image = colorSession.paint.toDataURL('image/png');
    if (pending) { setColorStatus('Wait for the current action to finish.'); return; }
    colorSaving = true;
    request('save_coloring', {page: page.id, variant: page.active_outline, image}, control);
    setColorStatus('Saving coloring…');
}

function downloadColored() {
    if (!colorSession) return;
    const session=colorSession;
    const output=createCanvas(session.width,session.height);
    const ctx=output.getContext('2d'); ctx.fillStyle='#fff'; ctx.fillRect(0,0,session.width,session.height);
    ctx.drawImage(session.paint,0,0); ctx.globalCompositeOperation='multiply'; ctx.drawImage(session.base,0,0);
    output.toBlob(blob => {
        if (!blob) { setColorStatus('Could not create PNG.'); return; }
        downloadBlob(blob, safeFilename(selectedPage()?.title || 'coloring') + '.png');
    }, 'image/png');
}

async function extractPalette() {
    try {
        const image = await loadImage(data.image);
        const sample = createCanvas(64, 64);
        const ctx = sample.getContext('2d', {willReadFrequently:true});
        ctx.drawImage(image, 0, 0, 64, 64);
        const pixels = ctx.getImageData(0, 0, 64, 64).data;
        const counts = new Map();
        for (let index = 0; index < pixels.length; index += 4) {
            const color = '#' + [pixels[index], pixels[index + 1], pixels[index + 2]]
                .map(value => Math.min(255, Math.floor(value / 32) * 32 + 16).toString(16).padStart(2, '0')).join('');
            counts.set(color, (counts.get(color) || 0) + 1);
        }
        paletteColors = [...counts].sort((a,b) => b[1] - a[1]).slice(0, 8).map(([color]) => color);
        palettePreset = 'custom';
        setColorStatus('Palette sampled from the original.');
    } catch (_) { setColorStatus('Could not sample colors from the original.'); }
}

let galleryQuery = '';
let galleryFilter = 'all';
let galleryTarget = '';
let galleryPage = 0;
const gallerySelected = new Set();
let colorWorkspaceTab = 'studio';
let galleryOpening = null;

function galleryItems() {
    const result = [];
    for (const book of data.state.books || []) for (const page of book.pages || []) {
        const variants = new Map((page.outline_variants || []).map(item => [item.id, item]));
        for (const [id, layer] of Object.entries(page.color_layers || {})) {
            const outline = variants.get(id);
            if (!outline?.image || !layer?.image) continue;
            const meta = page.work_metadata?.[id] || {};
            result.push({book,page,outline,layer,id,meta,key:book.id+':'+page.id+':'+id});
        }
    }
    return result.sort((a,b)=>String(b.layer.updated_at || '').localeCompare(String(a.layer.updated_at || '')));
}
function galleryArtwork(item, layer = item.layer) {
    const proxy={...item.page,active_outline:item.id,color_layers:{...item.page.color_layers,[item.id]:layer}};
    return coloredArtwork(proxy,true);
}
function galleryTransfer(item, action) {
    if (pending || colorSaving) { setColorStatus('Wait until the current save finishes.'); return; }
    if (colorSession?.dirty && !host.confirm('This coloring has unsaved changes. Continue without saving?')) return;
    if (action === 'scene' && !galleryTarget) { setColorStatus('Choose a target scene first.'); return; }
    try {
        host.localStorage.setItem('fable.coloring.to-book.'+data.scope,JSON.stringify({action, work:item.key, scene:galleryTarget}));
    } catch (_) { setColorStatus('Could not transfer this work in this browser.'); return; }
    const popover=shell.querySelector('.st-key-rr_header [data-testid="stPopoverButton"]');
    if (!popover) { setColorStatus('Work selected. Switch to Book Preview to finish.'); return; }
    popover.click();
    let attempts=0;
    const open=()=>{
        const button=shell.querySelector('.st-key-rr_mode_book button');
        if (button && !button.disabled) { button.click(); return; }
        if (++attempts < 20) setTimeout(open,100);
        else setColorStatus('Work selected. Switch to Book Preview to finish.');
    };
    setTimeout(open,100);
}
async function downloadGalleryWork(item, layer=item.layer, name='') {
    try {
        const image=await galleryArtwork(item,layer);
        downloadBlob(new Blob([dataUrlBytes(image)],{type:'image/png'}),safeFilename(name || item.meta.name || item.page.title)+'.png');
    } catch (_) { setColorStatus('Could not create the PNG.'); }
}
async function printGalleryAlbum(items) {
    try {
        if (!items.length) { setColorStatus('Select works for the album.'); return; }
        if (items.length > 50) { setColorStatus('Select at most 50 works per album.'); return; }
        const root=own.getElementById('color-print-root'); const style=own.getElementById('color-print-size');
        root.replaceChildren(); const rules=[];
        for (const [index,item] of items.entries()) {
            const sheet=physicalSheet({...data.layoutDefaults,format:'a4',orientation:'portrait',title:true},index+1);
            sheet.inner.append(node('h1',item.meta.name || item.page.title,'',own));
            const art=node('div','','color-print-art',own);
            const image=printImage(await galleryArtwork(item),item.meta.name || item.page.title);
            if (image) art.append(image);
            sheet.inner.append(art);
            const name='gallery_sheet_'+index; sheet.element.style.width=sheet.width+'mm'; sheet.element.style.height=sheet.height+'mm'; sheet.element.style.page=name;
            rules.push('@page '+name+' { size:'+sheet.width+'mm '+sheet.height+'mm; margin:0; }'); root.append(sheet.element);
        }
        style.textContent=rules.join('\n');
        await Promise.all(Array.from(root.querySelectorAll('img'),image=>image.decode()));
        if (own.fonts) await own.fonts.ready;
        own.title='Colored works album'; window.print();
        setColorStatus('Choose Save as PDF in the print dialog.');
    } catch (_) { setColorStatus('Could not prepare the album.'); }
}
function coloredLibrary() {
    const sectionNode=section('My Gallery'); const items=galleryItems();
    const status=node('p',colorStatus,'rr-coloring-status'); status.setAttribute('role','status'); sectionNode.append(status);
    if (!items.length) { sectionNode.append(node('p','Save a coloring to add it to the gallery.')); return sectionNode; }
    const search=node('input'); search.type='search'; search.placeholder='Search works'; search.value=galleryQuery; search.setAttribute('aria-label','Search gallery');
    search.addEventListener('change',()=>{galleryQuery=search.value;galleryPage=0;renderColorPanel();});
    search.addEventListener('keydown',event=>{if(event.key==='Enter'){galleryQuery=search.value;galleryPage=0;renderColorPanel();}});
    const [filterLabel,filter]=dropdown('Filter',[['all','All works'],['favorite','Favorites'],['scene','Scenes'],['character','Characters'],['location','Locations'],['artifact','Artifacts'],['import','Imported']],galleryFilter);
    filter.addEventListener('change',()=>{galleryFilter=filter.value;galleryPage=0;renderColorPanel();});
    const scenes=data.scenes.map(scene=>[scene.id,scene.chapter+' · '+scene.title]);
    if (!scenes.some(([id])=>id===galleryTarget)) galleryTarget=scenes[0]?.[0] || '';
    const [sceneLabel,sceneSelect]=dropdown('Target scene in Book Designer',scenes,galleryTarget);
    sceneSelect.disabled=!scenes.length;sceneSelect.addEventListener('change',()=>{galleryTarget=sceneSelect.value;});
    sectionNode.append(search,filterLabel,sceneLabel);
    const filtered=items.filter(item=>{
        const text=(item.meta.name || item.page.title)+' '+item.book.title+' '+item.page.source.kind;
        return text.toLocaleLowerCase().includes(galleryQuery.toLocaleLowerCase()) && (galleryFilter==='all' || (galleryFilter==='favorite' ? item.meta.favorite : item.page.source.kind===galleryFilter));
    });
    const maxPage=Math.max(0,Math.ceil(filtered.length/24)-1);galleryPage=Math.min(galleryPage,maxPage);
    sectionNode.append(node('p',filtered.length+' works · '+gallerySelected.size+' selected'));
    const actions=node('div','','rr-coloring-actions');
    actions.append(actionButton('Select visible','gallery-select-visible',()=>{for(const item of filtered.slice(galleryPage*24,galleryPage*24+24)) gallerySelected.add(item.key);renderColorPanel();}));
    actions.append(actionButton('Clear selection','gallery-clear',()=>{gallerySelected.clear();renderColorPanel();}));
    actions.append(actionButton('Album PDF','gallery-album',()=>printGalleryAlbum(items.filter(item=>gallerySelected.has(item.key)))));
    sectionNode.append(actions);
    const list=node('div','','rr-colored-library');
    for(const item of filtered.slice(galleryPage*24,galleryPage*24+24)) {
        const card=node('article','','rr-colored-card');
        const image=node('div','','rr-colored-thumb');const base=node('img');base.src=item.layer.image;base.alt='';base.loading='lazy';const line=node('img');line.src=item.outline.image;line.alt='';line.loading='lazy';image.append(base,line);
        const select=node('input');select.type='checkbox';select.checked=gallerySelected.has(item.key);select.setAttribute('aria-label','Select '+(item.meta.name || item.page.title));
        select.addEventListener('change',()=>{if(select.checked)gallerySelected.add(item.key);else gallerySelected.delete(item.key);});
        const label=node('label','Select for album');label.prepend(select);
        card.append(image,node('strong',item.meta.name || item.page.title),node('small',item.book.title+' · '+item.page.source.kind),label);
        const invoke=(op,fields={})=>request(op,{book:item.book.id,page:item.page.id,variant:item.id,...fields});
        card.append(actionButton(item.meta.favorite ? '★ Favorite' : '☆ Favorite','gallery-favorite',()=>invoke('library_metadata',{name:item.meta.name || '',favorite:!item.meta.favorite})));
        card.append(actionButton('Rename','gallery-rename',()=>{const name=host.prompt('Work name',item.meta.name || item.page.title);if(name!==null) invoke('library_metadata',{name:name.trim().slice(0,80),favorite:Boolean(item.meta.favorite)});}));
        card.append(actionButton('Continue coloring','library-open',()=>{
            if (pending || colorSaving) { setColorStatus('Wait until the current save finishes.'); return; }
            invoke('library_open');
            if (pending) galleryOpening={request:pending,page:item.page.id,variant:item.id};
        }));
        card.append(actionButton('Download PNG','gallery-download',()=>downloadGalleryWork(item)));
        card.append(actionButton('Use in Book Designer','gallery-book',()=>galleryTransfer(item,'scene'),!scenes.length));
        card.append(actionButton('Use as cover','gallery-cover',()=>galleryTransfer(item,'cover')));
        const versions=item.page.color_versions?.[item.id] || [];
        if(versions.length) {
            const details=node('details');details.append(node('summary','Versions ('+versions.length+')'));
            for(const version of versions) {
                const row=node('div');row.append(node('span',version.name));
                row.append(actionButton('Download version','gallery-version-download',()=>downloadGalleryWork(item,version,version.name)));
                details.append(row);
            }
            details.append(node('small','Continue coloring to restore a version.')); card.append(details);
        }
        list.append(card);
    }
    sectionNode.append(list);
    if(maxPage){const nav=node('div','','rr-coloring-actions');nav.append(actionButton('Previous','gallery-previous',()=>{galleryPage--;renderColorPanel();},galleryPage===0),node('span',(galleryPage+1)+' / '+(maxPage+1)),actionButton('Next','gallery-next',()=>{galleryPage++;renderColorPanel();},galleryPage===maxPage));sectionNode.append(nav);}
    return sectionNode;
}
function coloringPanel() {
    const panel = section('Coloring studio');
    const page = selectedPage();
    if (!page?.active_outline || !data.outlineImage) {
        panel.append(node('p', 'Select a page with a saved outline to start coloring.'));
        return panel;
    }
    const current = page.id + ':' + page.active_outline;
    const active = colorSession?.key === current && colorMode;
    const actions = node('div', '', 'rr-coloring-actions');
    actions.append(actionButton(active ? 'Return to page design' : 'Start coloring', 'color-start', () => {
        if (active) {
            colorMode = false;
            renderPreview();
            renderColorPanel();
        } else {
            coverView = '';
            colorMode = true;
            openColorCanvas().catch(error => setColorStatus(error.message));
        }
    }));
    if (active) {
        const [toolLabel, tools] = dropdown('Tool', [
            ['fill', 'Fill'], ['pencil', 'Pencil'], ['marker', 'Marker'],
            ['brush', 'Brush'], ['eraser', 'Eraser'], ['eyedropper', 'Eyedropper'], ['hand', 'Hand'],
        ], colorTool);
        tools.addEventListener('change', () => { colorTool = tools.value; renderColorPanel(); });
        const colorLabel = node('label', 'Color');
        const color = node('input');
        color.type = 'color';
        color.value = selectedColor;
        color.addEventListener('input', () => { selectedColor = color.value; });
        colorLabel.append(color);
        const sizeLabel = node('label', 'Brush size');
        const size = node('input');
        size.type = 'range';
        size.min = '1';
        size.max = '70';
        size.value = colorSize;
        size.setAttribute('aria-label', 'Brush size');
        size.addEventListener('input', () => { colorSize = Number(size.value); });
        sizeLabel.append(size);
        const clip = node('label', '', 'rr-coloring-choice');
        const checkbox = node('input');
        checkbox.type = 'checkbox';
        checkbox.checked = clipBrush;
        checkbox.addEventListener('change', () => { clipBrush = checkbox.checked; });
        clip.append(checkbox, node('span', 'Keep strokes in the starting area'));
        const palette = node('div', '', 'rr-color-palette');
        for (const swatch of paletteColors) {
            const button = node('button');
            button.type = 'button';
            button.style.backgroundColor = swatch;
            button.setAttribute('aria-label', 'Select color ' + swatch);
            button.addEventListener('click', () => { selectedColor = swatch; color.value = swatch; });
            palette.append(button);
        }
        const opacityLabel=node('label','Opacity'); const opacity=node('input');
        opacity.type='range'; opacity.min='0.1'; opacity.max='1'; opacity.step='.05'; opacity.value=String(colorOpacity); opacity.setAttribute('aria-label','Opacity');
        opacity.addEventListener('input',()=>{colorOpacity=Number(opacity.value);}); opacityLabel.append(opacity);
        const toleranceLabel=node('label','Fill tolerance'); const tolerance=node('input');
        tolerance.type='range'; tolerance.min='0'; tolerance.max='100'; tolerance.value=String(fillTolerance); tolerance.setAttribute('aria-label','Fill tolerance');
        tolerance.addEventListener('input',()=>{fillTolerance=Number(tolerance.value);}); toleranceLabel.append(tolerance);
        const zoomLabel=node('label','Canvas zoom'); const zoom=node('input');
        zoom.type='range'; zoom.min='1'; zoom.max='3'; zoom.step='.1'; zoom.value=String(colorZoom); zoom.setAttribute('aria-label','Canvas zoom');
        zoom.addEventListener('input',()=>{colorZoom=Number(zoom.value);applyColorZoom();}); zoomLabel.append(zoom);
        const [paletteLabel, preset] = dropdown('Palette', [['default','Classic'],['warm','Warm'],['cool','Cool'],['nature','Nature'],['custom','Custom']], palettePreset);
        preset.addEventListener('change',()=>{
            const palettes={default:['#e6a845','#d9635b','#a775bf','#5978ba','#4b9e8a','#a5b35d','#a87455','#383b4a'],warm:['#f5cb5c','#e66b4c','#ca3e47','#a43d63','#f29e73','#a5653d','#edd7ac','#593e3a'],cool:['#b8e3f2','#65b8d5','#437eac','#5260a2','#796ab2','#87bac4','#cbdad7','#334b64'],nature:['#edf0b7','#c7d17c','#85ab65','#4f8057','#8d6948','#c5a77c','#96c0ad','#405342']};
            palettePreset = preset.value;
            if (preset.value === 'custom') { try { paletteColors=JSON.parse(host.localStorage.getItem('fable.coloring.palette.'+data.scope)) || paletteColors; } catch (_) {} }
            else paletteColors=palettes[preset.value];
            renderColorPanel();
        });
        const savePalette=actionButton('Save current palette','save-color-palette',()=>{
            try { host.localStorage.setItem('fable.coloring.palette.'+data.scope,JSON.stringify(paletteColors)); setColorStatus('Palette saved in this browser.'); }
            catch (_) { setColorStatus('Could not save the palette.'); }
        });
        const addColor=actionButton('Add current color to palette','add-palette-color',()=>{
            if (!paletteColors.includes(selectedColor)) paletteColors=[...paletteColors,selectedColor].slice(-24);
            palettePreset='custom';
            renderColorPanel();
        });
        const removeColor=actionButton('Remove current color','remove-palette-color',()=>{
            paletteColors=paletteColors.filter(value=>value!==selectedColor); palettePreset='custom'; renderColorPanel();
        });
        const before=actionButton(colorShowBefore ? 'Show coloring' : 'Show outline only','color-before',()=>{
            colorShowBefore=!colorShowBefore; drawColorDisplay(); renderColorPanel();
        });
        const toolButtons=node('div','','rr-color-tool-buttons');
        const icons={fill:'M3 11 10 4l8 8-7 7-8-8Zm10 5 5-5m1 4c0 2-2 2-2 4a2 2 0 0 0 4 0c0-2-2-3-2-4Z',pencil:'M4 20l4-1L19 8l-3-3L5 16l-1 4ZM14 7l3 3',marker:'M4 19l2-5L16 4l4 4-10 10-6 1Zm1-3 3 3',brush:'M14 4c3-2 6-2 6-2s0 3-2 6l-7 7-4-4 7-7ZM7 13c-4 0-5 3-5 7 3-2 6 0 8-4',eraser:'M3 14 12 5a2 2 0 0 1 3 0l5 5a2 2 0 0 1 0 3l-6 6H8l-5-5Zm4-4 7 7m0 2h7',eyedropper:'M14 5l2-2a3 3 0 0 1 4 4l-2 2m-3-3 3 3-9 9-5 1 1-5 9-9Z',hand:'M7 12V5a1.5 1.5 0 0 1 3 0v5-7a1.5 1.5 0 0 1 3 0v7-6a1.5 1.5 0 0 1 3 0v7-4a1.5 1.5 0 0 1 3 0v7c0 5-3 7-7 7s-6-2-8-6l-1-2a2 2 0 0 1 3-2l1 1Z'};
        for (const [value,title] of [['fill','Fill'],['pencil','Pencil'],['brush','Brush'],['marker','Marker'],['eraser','Eraser'],['eyedropper','Eyedropper'],['hand','Hand']]) {
            const button=node('button'); button.type='button'; button.title=title; button.setAttribute('aria-label',title); button.setAttribute('aria-pressed',String(colorTool===value));
            const svg=shell.createElementNS('http://www.w3.org/2000/svg','svg'); svg.setAttribute('viewBox','0 0 24 24'); svg.setAttribute('aria-hidden','true');
            const path=shell.createElementNS('http://www.w3.org/2000/svg','path'); path.setAttribute('d',icons[value]); svg.append(path); button.append(svg);
            button.addEventListener('click',()=>{colorTool=value;renderColorPanel();}); toolButtons.append(button);
        }
        toolLabel.classList.add('rr-color-tool-select');
        panel.append(toolButtons, toolLabel, colorLabel, sizeLabel, opacityLabel, toleranceLabel, zoomLabel, clip, paletteLabel, palette, addColor, removeColor, savePalette, before);
        if (data.image) {
            panel.append(actionButton(showColorReference ? 'Hide reference' : 'Show reference','color-reference',()=>{showColorReference=!showColorReference;renderColorPanel();}));
            if (showColorReference) {const reference=node('img');reference.src=data.image;reference.alt='Original illustration reference';reference.style.cssText='max-width:100%;max-height:180px;object-fit:contain;';panel.append(reference);}
        }
        const operations = node('div', '', 'rr-coloring-actions');
        operations.append(
            actionButton('Undo', 'color-undo', () => colorUndo(-1), colorSession.historyIndex <= 0),
            actionButton('Redo', 'color-redo', () => colorUndo(1), colorSession.historyIndex >= colorSession.history.length - 1),
            actionButton('Clear colors', 'color-clear', () => clearColor()),
            actionButton('Save coloring', 'color-save', control => saveColor(control), !colorSession.dirty),
            actionButton('Download colored PNG', 'color-download', () => downloadColored()),
        );
        panel.append(operations);
        panel.append(actionButton('Save as version','save-color-version',control=>{
            if (pending || colorSaving) return;
            const name=host.prompt('Version name');
            if (!name || !name.trim()) return;
            request('save_coloring_version',{page:page.id,variant:page.active_outline,name:name.trim().slice(0,80),image:colorSession.paint.toDataURL('image/png')},control);
        }));
        const versions=page.color_versions?.[page.active_outline] || [];
        if (versions.length) {
            const versionSection=node('details'); versionSection.append(node('summary','Saved versions ('+versions.length+'/5)'));
            for (const version of versions) {
                const row=node('div','', 'rr-coloring-actions'); row.append(node('span',version.name));
                row.append(actionButton('Restore','restore-color-version',async()=>{
                    if (colorSaving || pending) return;
                    if (!host.confirm('Restore this saved version to the current canvas?')) return;
                    const target=colorSession;
                    try {
                        const image=await loadImage(version.image);
                        if (colorSession !== target) return;
                        const ctx=target.paint.getContext('2d'); ctx.clearRect(0,0,target.width,target.height); ctx.drawImage(image,0,0,target.width,target.height);
                        addColorHistory(true); drawColorDisplay(); renderColorPanel();
                    } catch (_) { setColorStatus('Could not open this version.'); }
                }));
                row.append(actionButton('Delete','delete-color-version',()=>{
                    if (host.confirm('Delete the saved version “'+version.name+'”?')) request('delete_coloring_version',{page:page.id,variant:page.active_outline,version:version.id});
                })); versionSection.append(row);
            }
            panel.append(versionSection);
        }
        if (data.image) panel.append(actionButton('Palette from original', 'color-palette', () => extractPalette()));
    }
    panel.append(actions);
    const status = node('p', colorStatus, 'rr-coloring-status');
    status.setAttribute('role', 'status');
    panel.append(status);
    return panel;
}

function renderColorPanel() {
    if (!data) return;
    const target = shell.querySelector('.rr-coloring-tools[data-coloring-scope="' + data.scope + '"]');
    if (!target) return;
    const nav=node('nav','','rr-gallery-tabs');
    for (const [value,label] of [['studio','STUDIO'],['gallery','MY GALLERY']]) {
        const button=node('button',label); button.type='button';button.setAttribute('aria-pressed',String(colorWorkspaceTab===value));
        button.addEventListener('click',()=>{colorWorkspaceTab=value;renderColorPanel();});nav.append(button);
    }
    target.replaceChildren(nav, colorWorkspaceTab==='gallery' ? coloredLibrary() : coloringPanel());
}

const publishEncoder = new TextEncoder();
const crcTable = Uint32Array.from({length: 256}, (_, index) => {
    let value = index;
    for (let bit = 0; bit < 8; bit++) {
        value = (value >>> 1) ^ ((value & 1) ? 0xedb88320 : 0);
    }
    return value;
});

function publicationZip(entries, type) {
    const body = [];
    const directory = [];
    let offset = 0;
    let directoryLength = 0;
    if (entries.length >= 65535) throw new Error('Too many files in this archive.');
    for (const [path, content] of entries) {
        const name = publishEncoder.encode(path);
        const data = typeof content === 'string' ? publishEncoder.encode(content) : content;
        let crc = 0xffffffff;
        for (const byte of data) crc = (crc >>> 8) ^ crcTable[(crc ^ byte) & 255];
        crc = (crc ^ 0xffffffff) >>> 0;
        const local = new DataView(new ArrayBuffer(30));
        const central = new DataView(new ArrayBuffer(46));
        local.setUint32(0, 0x04034b50, true);
        central.setUint32(0, 0x02014b50, true);
        central.setUint16(4, 20, true);
        for (const [header, start] of [[local, 4], [central, 6]]) {
            header.setUint16(start, 10, true);
            header.setUint16(start + 2, 0x800, true);
            header.setUint16(start + 8, 33, true);
            header.setUint32(start + 10, crc, true);
            header.setUint32(start + 14, data.length, true);
            header.setUint32(start + 18, data.length, true);
            header.setUint16(start + 22, name.length, true);
        }
        central.setUint32(42, offset, true);
        body.push(local.buffer, name, data);
        directory.push(central.buffer, name);
        offset += 30 + name.length + data.length;
        directoryLength += 46 + name.length;
        if (offset + directoryLength >= 0xffffffff) throw new Error('This archive is too large.');
    }
    const end = new DataView(new ArrayBuffer(22));
    end.setUint32(0, 0x06054b50, true);
    end.setUint16(8, entries.length, true);
    end.setUint16(10, entries.length, true);
    end.setUint32(12, directoryLength, true);
    end.setUint32(16, offset, true);
    return new Blob([...body, ...directory, end.buffer], {type});
}


function publicationPages(options) {
    const book = activeBook();
    const pages = book.pages.filter(page => page.included);
    if (!options.range || options.range === 'all') return pages;
    const ids = new Set(options.pages || []);
    return pages.filter(page => ids.has(page.id) || (page.reverse_of && ids.has(page.reverse_of)));
}

function publishingPanel() {
    const book = activeBook();
    const panel = node('div', '', 'rr-publish-shell');
    if (!book) { panel.append(section('Create or open a coloring book first.')); return panel; }
    const included = book.pages.filter(page => page.included);
    const art = included.filter(page => !page.reverse_of && !['blank','extra'].includes(page.source.kind));
    const ready = art.filter(page => activeOutline(page)).length;
    const header = node('div', '', 'rr-publish-header');
    header.append(node('div', 'PUBLICATION STATUS                         BIOS // CH_01', 'rr-designer-label'));
    header.append(node('strong', book.title));
    header.append(node('p', `${ready}/${art.length} outlines ready · ${included.length} included items · ${(book.design?.format || data.layoutDefaults.format).toUpperCase()}`));
    const progress = node('progress'); progress.max = Math.max(art.length, 1); progress.value = ready;
    progress.setAttribute('aria-label', 'Outlines ready'); header.append(progress);
    const tools = node('div', '', 'rr-publish-tools');
    tools.append(node('div', 'PUBLISHING TOOLS                          BIOS // CH_02', 'rr-designer-label'));
    const nav = node('nav', '', 'rr-designer-tabs'); nav.setAttribute('aria-label', 'Publishing tools');
    for (const [key,label] of [['check','CHECK'],['print','PRINT'],['digital','DIGITAL']]) {
        const tab = actionButton(label, 'publish-tab-' + key, () => { publicationTab=key; renderPublishingPanel(); });
        tab.setAttribute('aria-pressed', String(publicationTab===key)); nav.append(tab);
    }
    tools.append(nav);
    const body = node('div', '', 'rr-publish-content');
    if (publicationTab === 'check') {
        const check = section('Quality report');
        check.append(node('p', 'Checks are estimates based on a reduced image sample. Review your proof before printing.'));
        const [dpiLabel,dpi] = publicationNumber('Target DPI', 'dpi', 72, 600, 1); check.append(dpiLabel);
        check.append(actionButton('Run quality check', 'publication-quality', () => preparePublication('quality'), !included.length));
        if (publicationReport.length) {
            const stale = publicationReportRevision !== data.revision || publicationReportBook !== book.id || publicationReportDpi !== publicationOptions.dpi || publicationReportColored !== publicationOptions.colored;
            if (stale) check.append(node('p', 'The project or check settings changed. Run the check again.', 'rr-publish-warning'));
            const errors=publicationReport.filter(issue=>issue.severity==='error').length;
            const warnings=publicationReport.filter(issue=>issue.severity==='warning').length;
            check.append(node('p', `${errors} errors · ${warnings} warnings`));
            const list=node('ul','','rr-quality-list');
            for (const issue of publicationReport) {
                const row=node('li', '', 'rr-quality-' + issue.severity);
                row.append(node('strong', issue.severity.toUpperCase() + ' · '), node('span', issue.text));
                if (issue.page) row.append(actionButton('View page', 'quality-page', () => {
                    shell.querySelector('[data-rr-tab="pages"]')?.click(); request('select', {page:issue.page});
                }));
                list.append(row);
            }
            check.append(list);
        }
        body.append(check);
    } else {
        const controls = section(publicationTab === 'print' ? 'Print edition' : 'Digital edition');
        const [artLabel,artSelect]=dropdown('Artwork', [['outline','Outlines'],['colored','Colored when available']],publicationOptions.colored?'colored':'outline');
        artSelect.setAttribute('aria-label','Artwork');
        artSelect.addEventListener('change',()=>{publicationOptions.colored=artSelect.value==='colored';}); controls.append(artLabel);
        const [rangeLabel,range]=dropdown('Pages', [['all','All included pages'],['current','Current page'],['selected','Selected pages']],publicationOptions.range);
        range.setAttribute('aria-label','Pages');
        range.addEventListener('change',()=>{publicationOptions.range=range.value;renderPublishingPanel();}); controls.append(rangeLabel);
        if (publicationOptions.range==='selected') {
            const choice=node('fieldset'); choice.append(node('legend','Choose pages'));
            for (const page of included.filter(item=>!item.reverse_of)) {
                const label=node('label','','rr-coloring-choice'); const box=node('input'); box.type='checkbox';
                box.checked=publicationSelection.has(page.id); box.addEventListener('change',()=>{if(box.checked)publicationSelection.add(page.id);else publicationSelection.delete(page.id);});
                label.append(box,node('span',page.title)); choice.append(label);
            }
            controls.append(choice);
        }
        if (publicationTab==='print') {
            const [sidesLabel,sides]=dropdown('Page backs', [['project','Use project settings'],['single','Blank back after each artwork sheet'],['double','No automatic blank backs']],publicationOptions.sides);
            sides.setAttribute('aria-label','Page backs');
            sides.addEventListener('change',()=>{publicationOptions.sides=sides.value;}); controls.append(sidesLabel);
            for (const [label,key,min,max,step] of [['Cover spine (mm)','spine',.5,100,.1],['Cover bleed (mm)','bleed',0,10,.1]]) controls.append(publicationNumber(label,key,min,max,step)[0]);
            controls.append(node('p','Use your printer’s duplex settings separately. PDF opens the print dialog; choose Save as PDF at 100%, disable headers and footers, and enable background graphics for covers.'));
        } else controls.append(node('p','PNG and ZIP contain image files. Reference and colored PDFs use the browser print dialog.'));
        body.append(controls);
    }
    tools.append(body);
    const footer=node('div','','rr-publish-footer'); footer.append(node('div','EXPORT                                      BIOS // CH_03','rr-designer-label'));
    const status=node('p',publicationStatus,'rr-coloring-status');status.setAttribute('role','status');footer.append(status);
    if (publicationTab!=='check') {
        const choices=publicationTab==='print' ? [['printable','Complete coloring book PDF'],['interior','Interior PDF'],['cover','Full wrap cover PDF']] : [['png','Current page PNG'],['zip','Artwork PNG ZIP'],['reference','Reference PDF'],['colored','Colored publication PDF'],['package','Project materials ZIP']];
        const [label,select]=dropdown('Export format',choices,publicationFormat[publicationTab]);
        select.setAttribute('aria-label','Export format');
        select.addEventListener('change',()=>{publicationFormat[publicationTab]=select.value;});footer.append(label);
        footer.append(actionButton('Export', 'publication-export',()=>preparePublication(select.value),!included.length));
    }
    panel.append(header,tools,footer); return panel;
}

function publicationNumber(title, key, min, max, step) {
    const label=node('label',title); const input=node('input'); input.type='number';
    input.min=String(min);input.max=String(max);input.step=String(step);input.value=String(publicationOptions[key]);
    input.setAttribute('aria-label',title);
    input.addEventListener('change',()=>{if(input.validity.valid && input.value!=='') publicationOptions[key]=Number(input.value); else input.value=String(publicationOptions[key]); if(key==='dpi') renderPublishingPanel();});
    label.append(input);return [label,input];
}


function renderPublishingPanel() {
    if (!data) return;
    const target = shell.querySelector('.rr-coloring-publish[data-coloring-scope="' + data.scope + '"]');
    if (!target) return;
    target.replaceChildren(publishingPanel());
}

function preparePublication(mode) {
    if (pending) return;
    if (colorSession?.dirty && !host.confirm('This coloring has unsaved changes. Export the last saved version?')) return;
    publicationStatus = 'Preparing publication…';
    const pages = publicationOptions.range === 'current' ? [selectedPage()?.id].filter(Boolean) : Array.from(publicationSelection);
    const selectedOptions = {...publicationOptions, pages};
    if (!['quality','cover','png'].includes(mode) && !publicationPages(selectedOptions).length) {
        publicationStatus = 'Choose at least one included page.'; renderPublishingPanel(); return;
    }
    if (mode === 'quality') publicationReport = [];
    renderPublishingPanel();
    request('publication_prepare', {book: activeBook().id});
    if (pending) host.__colorPublication = {scope: data.scope, request: pending, mode, options: selectedOptions};
}

function safeFilename(value) {
    return (value || 'coloring-book').replace(/[<>:"/\\|?*\u0000-\u001f]/g, '_').slice(0, 100).trim() || 'coloring-book';
}

function downloadBlob(blob, filename) {
    const url = URL.createObjectURL(blob);
    const link = own.createElement('a');
    link.href = url;
    link.download = filename;
    own.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
}

function activeOutline(page) {
    return page.outline_variants?.find(item => item.id === page.active_outline)?.image || '';
}

function publicationSource(page, publication) {
    return page.source.kind === 'scene' ? publication.images[page.source.id] || '' : '';
}

function publicationText(page, publication) {
    const source = page.source;
    const key = source.kind === 'scene' ? source.id : source.kind + ':' + source.id;
    return page.page_text ?? publication.texts[key] ?? '';
}

function pageDimensions(design) {
    const formats = {a4:[210,297], a5:[148,210], letter:[215.9,279.4], square:[210,210]};
    let [width,height] = formats[design.format] || formats.a4;
    if (design.orientation === 'landscape') [width,height] = [height,width];
    return {width,height};
}

async function coloredArtwork(page, useColors) {
    const outline = activeOutline(page);
    if (!outline) return '';
    const layer = page.color_layers?.[page.active_outline]?.image;
    if (!useColors || !layer) return outline;
    const [lineImage, colorImage] = await Promise.all([loadImage(outline), loadImage(layer)]);
    const canvas = createCanvas(colorImage.naturalWidth, colorImage.naturalHeight);
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#fff';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(colorImage, 0, 0);
    ctx.globalCompositeOperation = 'multiply';
    ctx.drawImage(lineImage, 0, 0, canvas.width, canvas.height);
    return canvas.toDataURL('image/png');
}

function dataUrlBytes(source) {
    const encoded = source.slice(source.indexOf(',') + 1);
    const binary = atob(encoded);
    return Uint8Array.from(binary, char => char.charCodeAt(0));
}

async function inspectOutline(page, settings, targetDpi, optionsForDpi = false, difficulty = "Standard") {
    const image = await loadImage(activeOutline(page));
    const {width,height} = pageDimensions(settings);
    const margins = designMargins(settings);
    const availableWidth = Math.max(1, width - margins.inner - margins.outer);
    const availableHeight = Math.max(1, height - margins.top - margins.bottom - (settings.title ? 13 : 0));
    const factor = settings.layout === 'two' ? .5 : settings.layout === 'story' ? .72 : 1;
    // Cropping and enlargement increase the physical size of the source pixels.
    const imageScale = source => {
        const widthScale = availableWidth / source.naturalWidth;
        const heightScale = availableHeight * factor / source.naturalHeight;
        const fitScale = settings.crop_fit === 'cover' ? Math.max(widthScale, heightScale) : Math.min(widthScale, heightScale);
        return fitScale * (settings.crop_zoom ?? 100) / 100;
    };
    let dpi = Math.floor(25.4 / imageScale(image));
    const layer = optionsForDpi && page.color_layers?.[page.active_outline]?.image;
    if (layer) {
        const colorImage = await loadImage(layer);
        dpi = Math.min(dpi, Math.floor(25.4 / imageScale(colorImage)));
    }
    const canvas = createCanvas(360, Math.max(1, Math.round(360 * image.naturalHeight / image.naturalWidth)));
    if (canvas.height > 540) {
        canvas.width = Math.max(1, Math.round(canvas.width * 540 / canvas.height));
        canvas.height = 540;
    }
    const ctx = canvas.getContext('2d', {willReadFrequently:true});
    ctx.fillStyle = 'white';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(image, 0, 0, canvas.width, canvas.height);
    const rgba = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
    let gray = 0, colored = 0, blackAtEdge = 0, dark = 0, thin = 0;
    const widthPx = canvas.width, heightPx = canvas.height;
    const lines = new Uint8Array(widthPx * heightPx);
    for (let i=0; i<lines.length; i++) {
        const offset=i*4;
        const r=rgba[offset], g=rgba[offset+1], b=rgba[offset+2];
        const light=(r+g+b)/3;
        if (light > 45 && light < 220) gray++;
        if (Math.max(r,g,b)-Math.min(r,g,b)>25 && light < 245) colored++;
        if (light < 155) {
            lines[i]=1; dark++;
            const x=i%widthPx, y=Math.floor(i/widthPx);
            if (x===0 || y===0 || x===widthPx-1 || y===heightPx-1) blackAtEdge++;
        }
    }
    // A single-pixel cross-section in the reduced sample is a rough thin-line indicator.
    for (let y=1;y<heightPx-1;y++) for (let x=1;x<widthPx-1;x++) {
        const i=y*widthPx+x;
        if (lines[i] && ((!lines[i-1] && !lines[i+1]) || (!lines[i-widthPx] && !lines[i+widthPx]))) thin++;
    }
    const seen = new Uint8Array(lines.length);
    const fifo = new Int32Array(lines.length);
    let tiny = 0, closed = 0;
    for (let i=0; i<lines.length; i++) {
        if (lines[i] || seen[i]) continue;
        let head=0, tail=0, onEdge=false;
        seen[i]=1; fifo[tail++]=i;
        while (head<tail) {
            const point=fifo[head++], x=point%widthPx, y=Math.floor(point/widthPx);
            if (!x || !y || x===widthPx-1 || y===heightPx-1) onEdge=true;
            const add = next => { if (!seen[next] && !lines[next]) { seen[next]=1; fifo[tail++]=next; } };
            if (x) add(point-1);
            if (x+1<widthPx) add(point+1);
            if (y) add(point-widthPx);
            if (y+1<heightPx) add(point+widthPx);
        }
        if (!onEdge) {
            closed++;
            if (tail < 20) tiny++;
        }
    }
    const warnings = [];
    const warn = (text, severity='warning') => warnings.push({severity,text});
    if (dpi < targetDpi) warn('Estimated ' + dpi + ' DPI at page size, below ' + targetDpi + '.');
    if (gray > lines.length * .08 || colored > lines.length * .01) warn('The outline contains significant gray or color areas.');
    if (dark < lines.length * .002) warn('The illustration appears almost blank.');
    if (dark > lines.length * .45) warn('The illustration contains a large dark area.');
    if (dark > 100 && thin / dark > .35) warn('Many lines appear thin in the sample; inspect a printed proof.');
    const tinyLimit = ['Little Artists','Kids','Junior'].includes(page.difficulty || difficulty) ? 15 : 50;
    if (tiny > tinyLimit) warn('Many very small areas may be difficult to color at this difficulty.');
    if (!closed) warn('No closed areas were detected in the sample. Check for open contours.');
    if (blackAtEdge > 3) warn('Lines touch the image edge. Check the trim and contour boundaries.');
    return warnings;
}

async function qualityCheck(publication, options) {
    const book=activeBook();
    const pages=book.pages.filter(page=>page.included);
    const issues=[];
    const seen=new Map();
    const firstSize=pageDimensions({...data.layoutDefaults,...(book.design || {})});
    const issue=(severity,page,text)=>issues.push({severity,page:page?.id || '',text:(page ? page.title + ' · ' : '') + text});
    for (const [index,page] of pages.entries()) {
        const settings={...data.layoutDefaults,...(book.design || {}),...(page.design || {})};
        const dimensions=pageDimensions(settings);
        const margins=designMargins(settings);
        if (dimensions.width!==firstSize.width || dimensions.height!==firstSize.height) issue('warning',page,'Page format or orientation differs from the book format.');
        if (margins.inner+margins.outer>=dimensions.width || margins.top+margins.bottom>=dimensions.height) issue('error',page,'Margins leave no printable area.');
        else if (Math.min(margins.inner,margins.outer,margins.top,margins.bottom)<5) issue('warning',page,'A margin is below 5 mm. Check your printer requirements.');
        if (page.reverse_of) {
            const previous=pages[index-1];
            if (!previous || previous.id!==page.reverse_of) issue('warning',page,'Automatic blank back is not directly after its artwork.');
            continue;
        }
        if (['blank','extra'].includes(page.source.kind)) continue;
        const outline=activeOutline(page);
        if (!outline) { issue('error',page,'No saved outline.'); continue; }
        if (seen.has(outline)) issue('warning',page,'Identical outline also used on ' + seen.get(outline) + '.');
        else seen.set(outline,page.title);
        if (book.blank_reverse && pages[index+1]?.reverse_of!==page.id) issue('warning',page,'Automatic blank back is missing or excluded.');
        const text=publicationText(page,publication);
        if ((settings.layout==='story' && text.length>700) || (settings.layout==='read' && text.length>1800)) issue('warning',page,'Long text may overflow. Check the PDF proof.');
        if ((settings.crop_zoom || 100)>100 || settings.crop_fit==='cover') issue('warning',page,'The artwork is cropped or enlarged. Inspect its position in the proof.');
        try {
            for (const warning of await inspectOutline(page,settings,options.dpi,options.colored,book.difficulty)) issue(warning.severity,page,warning.text);
            if (['reference','mini_reference'].includes(settings.layout) && !publicationSource(page,publication)) issue('warning',page,'Original reference is unavailable.');
        } catch (_) { issue('error',page,'The saved outline could not be decoded.'); }
        if (index%6===0) await new Promise(resolve=>setTimeout(resolve,0));
    }
    if (!issues.length) issues.push({severity:'ok',text:'No issues detected by the available checks.'});
    return issues;
}


function coverArtwork(book, publication) {
    const cover=book.cover || {};
    if (!cover.art) return '';
    if (cover.art_mode === 'outline' || cover.art_mode === 'colored') {
        const page=book.pages.find(item => item.source.kind === 'scene' && item.source.id === cover.art && item.active_outline);
        return cover.art_mode === 'colored' && publication.coverColored ? publication.coverColored : page ? activeOutline(page) : '';
    }
    return publication.images[cover.art] || '';
}

function printImage(source, alt, className = '') {
    if (!source) return null;
    const image=node('img', '', className, own);
    image.src=source;
    image.alt=alt;
    return image;
}

function printCoverSide(book, publication, side, width, height, left, top) {
    const cover=book.cover || {};
    const element=node('div', '', 'color-cover-side', own);
    element.style.cssText='left:' + left + 'mm;top:' + top + 'mm;width:' + width + 'mm;height:' + height +
        'mm;color:' + (cover.ink || '#f8e9c9') + ';background:' + (cover.ground || '#17343b') +
        ';border:0.4mm solid ' + (cover.accent || '#d2ae6c') + ';';
    if (cover.template === 'storybook') element.style.borderStyle='double';
    if (cover.template === 'minimal') element.style.textAlign='left';
    const title=node('h1', cover.title || book.title, '', own);
    title.style.fontSize=(cover.title_size ?? 24)+'pt';
    element.dataset.coverTemplate=cover.template || 'classic';
    element.dataset.titlePosition=cover.title_position || 'top';
    element.append(title);
    if (side === 'front') {
        const image=printImage(coverArtwork(book,publication),'Cover illustration');
        if (image) {
            image.style.objectFit=cover.image_fit || 'contain'; image.style.objectPosition=(cover.crop_x ?? 50)+'% '+(cover.crop_y ?? 50)+'%'; image.style.transform='scale('+((cover.crop_zoom ?? 100)/100)+')'; image.style.transformOrigin=(cover.crop_x ?? 50)+'% '+(cover.crop_y ?? 50)+'%';
            if (cover.template === 'outline') image.style.filter='grayscale(1)';
            if (cover.template === 'half') {
                const frame=node('div','','color-cover-half-frame',own);
                frame.append(image);
                const matched=book.pages.find(item => item.source.kind === 'scene' && item.source.id === cover.art && item.active_outline);
                const overlay=printImage(matched ? activeOutline(matched) : '', 'Outline half','color-cover-half-overlay');
                if (overlay) {
                    overlay.style.objectFit=cover.image_fit || 'contain';
                    overlay.style.objectPosition=(cover.crop_x ?? 50)+'% '+(cover.crop_y ?? 50)+'%';
                    overlay.style.transform='scale('+((cover.crop_zoom ?? 100)/100)+')';
                    overlay.style.transformOrigin=(cover.crop_x ?? 50)+'% '+(cover.crop_y ?? 50)+'%';
                    frame.append(overlay);
                }
                element.append(frame);
            } else if (cover.template === 'mosaic') {
                const frame=node('div','','color-cover-mosaic',own);
                for (const item of book.pages.filter(entry=>entry.source.kind==='scene' && entry.included).slice(0,4)) {
                    const tile=printImage(publication.images[item.source.id] || activeOutline(item),item.title);
                    if (tile) frame.append(tile);
                }
                element.append(frame);
            } else element.append(image);
        } else element.append(node('div','','color-cover-spacer',own));
        element.append(node('div', cover.author || '', 'color-cover-copy', own));
    } else {
        const body=node('div',cover.back || '', 'color-cover-copy',own);
        body.style.flex='1';
        element.append(body);
    }
    return element;
}

function printCover(book, publication, options, mode) {
    const design={...data.layoutDefaults, ...(book.design || {})};
    const {width,height}=pageDimensions(design);
    const cover=book.cover || {};
    const wrap=mode === 'wrap';
    const bleed=wrap ? options.bleed : 0;
    const sheetWidth=wrap ? 2*width+options.spine+2*bleed : width;
    const sheetHeight=height+2*bleed;
    const sheet=node('section','','color-print-page',own);
    sheet.style.background=cover.ground || '#17343b';
    if (wrap) {
        sheet.append(printCoverSide(book,publication,'back',width,height,bleed,bleed));
        const spine=node('div',cover.title || book.title,'color-cover-spine',own);
        spine.style.cssText='position:absolute;left:' + (bleed+width) + 'mm;top:' + bleed +
            'mm;width:' + options.spine + 'mm;height:' + height + 'mm;color:' + (cover.ink || '#f8e9c9') +
            ';writing-mode:vertical-rl;display:flex;align-items:center;justify-content:center;overflow:hidden;font:9pt Georgia,serif;';
        if (options.spine >= 5) sheet.append(spine);
        sheet.append(printCoverSide(book,publication,'front',width,height,bleed+width+options.spine,bleed));
    } else sheet.append(printCoverSide(book,publication,mode,width,height,0,0));
    return {element:sheet,width:sheetWidth,height:sheetHeight};
}

function physicalSheet(design, number) {
    const {width,height}=pageDimensions(design);
    const sheet=node('section','','color-print-page',own);
    const inner=node('div','','color-print-inner',own);
    const margins=designMargins(design);
    const left=number % 2 ? margins.inner : margins.outer;
    const right=number % 2 ? margins.outer : margins.inner;
    inner.style.padding=[margins.top,right,margins.bottom,left].map(value=>value+'mm').join(' ');
    const fonts={georgia:'Georgia,serif',cambria:'Cambria,Georgia,serif',arial:'Arial,sans-serif',times:'Times New Roman,serif',palatino:'Palatino Linotype,serif',verdana:'Verdana,sans-serif'};
    inner.style.fontFamily=fonts[design.typeface] || fonts.georgia;
    inner.style.fontSize=design.text_size+'pt';
    sheet.append(inner);
    if (design.page_number && number) sheet.append(node('div',String(number),'color-print-number',own));
    return {element:sheet,inner,width,height};
}

async function makePrintPages(mode, publication, options) {
    const book=activeBook();
    let pages=publicationPages(options);
    if (options.sides === 'double' || options.sides === 'single') pages=pages.filter(page=>!page.reverse_of);
    const sheets=[];
    let number=0;
    if (mode === 'cover') return [printCover(book,publication,options,'wrap')];
    if (mode === 'printable') sheets.push(printCover(book,publication,options,'front'));
    for (let index=0; index<pages.length; index++) {
        const page=pages[index];
        const design={...data.layoutDefaults, ...(book.design || {}), ...(page.design || {})};
        const outline=await coloredArtwork(page, options.colored);
        const original=publicationSource(page,publication);
        const text=publicationText(page,publication);
        if (['read','reference'].includes(design.layout) && page.source.kind !== 'blank' && page.source.kind !== 'extra' && mode !== 'reference') {
            const companion=physicalSheet(design,++number);
            if (design.layout === 'read') {
                const copy=node('div',text,'color-print-text full',own);
                companion.inner.append(copy);
            } else {
                const art=node('div','','color-print-art',own);
                const image=printImage(original,page.title + ' reference');
                if (image) art.append(image);
                companion.inner.append(art);
            }
            sheets.push(companion);
        }
        const sheet=physicalSheet(design,++number);
        if (page.source.id === 'blank' || page.source.kind === 'blank') {
            const folio=sheet.element.querySelector('.color-print-number');
            if (folio) folio.remove();
            sheets.push(sheet);
            continue;
        }
        if (design.title) { const heading=node('h1',page.title,'',own); heading.style.fontSize=(design.title_size ?? 20)+'pt'; sheet.inner.append(heading); }
        if (page.source.kind === 'extra') {
            const extra=node('div',page.page_text || '', 'color-print-extra',own);
            if (['test_colors','palette'].includes(page.source.id)) {
                const grid=node('div','','color-print-swatches',own);
                for (let n=0;n<12;n++) grid.append(node('span','','',own));
                extra.append(grid);
            }
            sheet.inner.append(extra);
            sheets.push(sheet);
            continue;
        }
        const art=node('div','', 'color-print-art' + (design.border || design.layout==='framed' ? ' framed' : ''), own);
        const source = mode === 'reference' ? original : outline;
        const image=printImage(source, page.title);
        if (image) { applyImageCrop(image, design); art.append(image); }
        if (mode !== 'reference' && design.layout === 'mini_reference') {
            const reference=printImage(original,page.title+' reference','reference-mini');
            if (reference) art.append(reference);
        }
        if (mode !== 'reference' && design.layout === 'two') {
            const next=pages[index+1];
            if (next && !['blank','extra'].includes(next.source.kind)) {
                const nextDesign={...data.layoutDefaults, ...(book.design || {}), ...(next.design || {})};
                const nextSize=pageDimensions(nextDesign);
                const size=pageDimensions(design);
                if (nextSize.width===size.width && nextSize.height===size.height) {
                    const nextSource=await coloredArtwork(next,options.colored);
                    const nextImage=printImage(nextSource,next.title);
                    if (nextImage) art.append(nextImage);
                    index++;
                }
            }
        }
        sheet.inner.append(art);
        if (mode !== 'reference' && design.layout === 'story') {
            sheet.inner.append(node('div',text,'color-print-text',own));
        }
        sheets.push(sheet);
        if (options.sides === 'single' && mode !== 'reference') {
            const blank=physicalSheet(design,++number);
            blank.element.querySelector('.color-print-number')?.remove();
            sheets.push(blank);
        }
    }
    if (mode === 'printable') sheets.push(printCover(book,publication,options,'back'));
    return sheets;
}

async function printPublication(mode, publication, options) {
    const sheets=await makePrintPages(mode,publication,options);
    if (!sheets.length) throw new Error('There are no included pages to print.');
    const root=own.getElementById('color-print-root');
    const pageStyle=own.getElementById('color-print-size');
    const rules=[];
    root.replaceChildren();
    for (const [index,sheet] of sheets.entries()) {
        const name='color_sheet_' + index;
        sheet.element.style.width=sheet.width + 'mm';
        sheet.element.style.height=sheet.height + 'mm';
        sheet.element.style.page=name;
        rules.push('@page ' + name + ' { size:' + sheet.width + 'mm ' + sheet.height + 'mm; margin:0; }');
        root.append(sheet.element);
    }
    pageStyle.textContent=rules.join('\n');
    const images=Array.from(root.querySelectorAll('img'));
    await Promise.all(images.map(image=>image.decode()));
    if (own.fonts) await own.fonts.ready;
    own.title=(activeBook()?.title || 'Coloring Book') + ' - ' + mode;
    window.print();
}

window.addEventListener('afterprint', () => {
    own.getElementById('color-print-root').replaceChildren();
    own.getElementById('color-print-size').textContent='';
});

async function performPublication(mode, publication, options) {
    if (!publication || publication.revision !== data.revision || publication.book !== activeBook()?.id) {
        throw new Error('The project changed. Prepare the publication again.');
    }
    const cover=activeBook()?.cover || {};
    if (cover.art_mode === 'colored') {
        const selected=activeBook().pages.find(item => item.source.kind === 'scene' && item.source.id === cover.art && item.active_outline);
        publication.coverColored=selected ? await coloredArtwork(selected,true) : '';
    }
    if (mode === 'quality') {
        publicationStatus='Checking pages…';
        renderPublishingPanel();
        const report=await qualityCheck(publication, options);
        if (data.revision!==publication.revision || activeBook()?.id!==publication.book) throw new Error('The project changed during the check. Run it again.');
        publicationReport=report;
        publicationReportRevision=publication.revision;
        publicationReportBook=publication.book;
        publicationReportDpi=options.dpi;
        publicationReportColored=options.colored;
        publicationStatus='Quality check completed. Review the report.';
    } else if (['printable','interior','cover','reference','colored'].includes(mode)) {
        if (mode === 'colored') options={...options,colored:true};
        const missing=publicationPages(options).filter(page=>!['blank','extra'].includes(page.source.kind) && !activeOutline(page));
        if (mode !== 'cover' && mode !== 'reference' && missing.length && !host.confirm(missing.length + ' included artwork(s) have no saved outline and will be blank. Continue?')) {
            publicationStatus='Export cancelled.'; renderPublishingPanel(); return;
        }
        if (mode === 'reference') {
            const withoutReference=publicationPages(options).filter(page=>!['blank','extra'].includes(page.source.kind) && !publicationSource(page,publication));
            if (withoutReference.length && !host.confirm(withoutReference.length + ' included artwork(s) have no reference image and will be blank. Continue?')) {
                publicationStatus='Export cancelled.'; renderPublishingPanel(); return;
            }
        }
        publicationStatus='Choose Save as PDF at 100%. Enable background graphics for covers.';
        renderPublishingPanel();
        await printPublication(mode,publication,options);
    } else if (mode === 'png') {
        const page=selectedPage();
        const source=page && await coloredArtwork(page,options.colored);
        if (!source) throw new Error('The selected page has no saved outline.');
        downloadBlob(new Blob([dataUrlBytes(source)],{type:'image/png'}),safeFilename(page.title)+'.png');
        publicationStatus='PNG prepared.';
    } else if (mode === 'zip') {
        const pages=publicationPages(options).filter(page=>page.active_outline);
        if (!pages.length) throw new Error('There are no included saved outlines.');
        const entries=[];
        let size=0;
        for (const [index,page] of pages.entries()) {
            const source=await coloredArtwork(page,options.colored);
            if (!source) continue;
            const bytes=dataUrlBytes(source);
            size+=bytes.length;
            if (size>256*1024*1024) throw new Error('The ZIP exceeds 256 MB. Export fewer pages.');
            entries.push([String(index+1).padStart(3,'0')+' - '+safeFilename(page.title)+'.png',bytes]);
        }
        downloadBlob(publicationZip(entries,'application/zip'),safeFilename(activeBook().title)+' - outlines.zip');
        publicationStatus=entries.length + ' PNG files prepared.';
    } else if (mode === 'package') {
        const pages=publicationPages(options).filter(page=>!page.reverse_of);
        const entries=[]; let total=0;
        const add=(name,bytes)=>{total+=typeof bytes==='string' ? publishEncoder.encode(bytes).length : bytes.length; if(total>256*1024*1024) throw new Error('The ZIP exceeds 256 MB. Export fewer pages.'); entries.push([name,bytes]);};
        const manifest={title:activeBook().title, format:'Fable Realm coloring materials', pages:[]};
        for (const [index,page] of pages.entries()) {
            const stem=String(index+1).padStart(3,'0')+' - '+safeFilename(page.title);
            const record={title:page.title,source:page.source.kind,outline:null,colored:null,reference:null,text:null};
            const outline=activeOutline(page);
            if (outline) { record.outline='outlines/'+stem+'.png'; add(record.outline,dataUrlBytes(outline)); }
            if (outline && page.color_layers?.[page.active_outline]?.image) { record.colored='colored/'+stem+'.png'; add(record.colored,dataUrlBytes(await coloredArtwork(page,true))); }
            const reference=publicationSource(page,publication);
            if (reference) { const ext=reference.startsWith('data:image/jpeg')?'jpg':'png'; record.reference='references/'+stem+'.'+ext; add(record.reference,dataUrlBytes(reference)); }
            const copy=publicationText(page,publication);
            if (copy) { record.text='text/'+stem+'.txt'; add(record.text,copy); }
            manifest.pages.push(record);
        }
        add('manifest.json',JSON.stringify(manifest,null,2));
        add('README.txt','Coloring project materials. PDF files are exported separately through the browser print dialog.');
        if (publicationReportRevision===publication.revision && publicationReportBook===publication.book && publicationReportDpi===options.dpi && publicationReportColored===options.colored) add('quality-report.json',JSON.stringify(publicationReport,null,2));
        downloadBlob(publicationZip(entries,'application/zip'),safeFilename(activeBook().title)+' - materials.zip');
        publicationStatus='Project materials prepared. Export PDF files separately.';
    }
    renderPublishingPanel();
}

const observer = new MutationObserver(bindPanel);
observer.observe(shell.body, {subtree: true, childList: true});
window.addEventListener('pagehide', () => {
    observer.disconnect();
    clearTimeout(timeout);
    clearTimeout(queueTimer);
    const owner = host.__fableColorQueue;
    setTimeout(() => {
        if (host.__fableColorQueue === owner && owner?.controller === queueController) host.__fableColorQueue = null;
    }, 3000);
    listeners.abort();
}, {once: true});

window.addEventListener('message', event => {
    if (event.source !== host || event.origin !== location.origin ||
        event.data?.type !== 'streamlit:render') return;
    const previousData = data;
    data = event.data.args;
    const panelChanged = !previousData || previousData.revision !== data.revision ||
        previousData.ack !== data.ack || previousData.message !== data.message ||
        previousData.unavailable !== data.unavailable || previousData.title !== data.title ||
        previousData.outlineImage !== data.outlineImage || previousData.coverImage !== data.coverImage ||
        previousData.outlineCandidate?.id !== data.outlineCandidate?.id ||
        JSON.stringify(previousData.scenes) !== JSON.stringify(data.scenes) ||
        JSON.stringify(previousData.archives) !== JSON.stringify(data.archives);
    if (data.outlineCandidate?.id && data.outlineCandidate.id !== previousData?.outlineCandidate?.id) {
        comparison = null;
        previewMode = 'outline';
    }
    let openGalleryWork = false;
    if (pending && data.ack === pending && galleryOpening?.request === pending) {
        openGalleryWork = !data.message && selectedPage()?.id === galleryOpening.page && selectedPage()?.active_outline === galleryOpening.variant;
        galleryOpening = null;
        if (openGalleryWork) colorWorkspaceTab = 'studio';
    }
    if (pending && data.ack === pending) {
        if (lastControl === 'color-save') {
            colorSaving = false;
            if (data.message) { colorStatus = data.message; if (colorSession) colorSession.dirty = true; }
            else if (colorSession) {
                colorSession.dirty = false;
                colorStatus = 'Coloring saved.';
            }
        }
        if (lastControl === 'art-settings' || lastControl === 'art-reset') settingsDraft = null;
        if (lastControl === 'cover-save') { coverDraft = null; coverImageDraft = null; }
        if (queueInFlight) queueInFlight = false;
        if (data.message && host.__fableColorQueue?.scope === data.scope) host.__fableColorQueue = null;
        if (lastControl === 'design-save' || lastControl === 'design-reset') {
            designDraft = null;
            pageTextDraft = null;
        }
        clearTimeout(timeout);
        pending = '';
        message = '';
    }
    renderPreview();
    const previous = mounted;
    bindPanel();
    if (mounted === previous && panelChanged) renderPanel();
    renderColorPanel();
    renderPublishingPanel();
    if (openGalleryWork) {
        colorMode=true;
        openColorCanvas().catch(error=>setColorStatus(error.message));
    }
    const exportRequest = host.__colorPublication;
    if (exportRequest && exportRequest.scope === data.scope && exportRequest.request === data.ack) {
        host.__colorPublication = null;
        if (data.message) {
            publicationStatus = data.message;
            renderPublishingPanel();
        } else {
            performPublication(exportRequest.mode, data.publication, exportRequest.options).catch(error => {
                publicationStatus = error.message || 'Could not prepare the export.';
                renderPublishingPanel();
            });
        }
    }
    if (queueOwner()) {
        host.__fableColorQueue.controller = queueController;
        clearTimeout(queueTimer);
        queueTimer = setTimeout(advanceQueue, 350);
    }
}, options);
send('componentReady', {apiVersion: 1});
send('setFrameHeight', {height: 600});
