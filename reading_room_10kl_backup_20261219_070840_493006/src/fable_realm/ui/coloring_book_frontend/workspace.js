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
    if (['select', 'open', 'create', 'add', 'add_archive', 'add_extra', 'blank', 'duplicate'].includes(op)) {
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

function pageCollection(book) {
    const panel = section('Page collection');
    const list = node('ol', '', 'rr-coloring-order');
    for (const [index, page] of book.pages.entries()) {
        const scene = page.source.kind === 'scene' ? data.scenes.find(item => item.id === page.source.id) : null;
        const archive = data.archives.find(item => item.kind === page.source.kind && item.id === page.source.id);
        const item = node('li');
        const pick = actionButton((index + 1) + '. ' + page.title, 'select', button =>
            request('select', {page: page.id}, button));
        if (page.id === book.selected) pick.setAttribute('aria-current', 'page');
        let status = page.active_outline ? 'Outline saved' : 'Awaiting outline';
        if (page.source.kind === 'extra') status = page.reverse_of ? 'Automatic blank reverse' : 'Extra page';
        else if (page.source.kind === 'blank') status = 'Blank page';
        else if (page.source.kind === 'scene' && !scene) status = 'Scene unavailable';
        else if (page.source.kind === 'scene' && !scene.illustrated && !page.active_outline) status = 'Scene has no illustration';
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
        label.append(check, node('span', scene.title + (scene.illustrated ? '' : ' · No illustration')));
        selections.push(check);
        picker.append(label);
    }
    const add = actionButton('Add selected scenes', 'add', control => {
        const scenes = selections.filter(check => check.checked).map(check => check.value);
        if (!scenes.length) return;
        request('add', {scenes}, control);
    }, true);
    picker.addEventListener('change', () => { add.disabled = !selections.some(check => check.checked) || data.unavailable; });
    picker.append(add);
    panel.append(picker, archivePicker(), extraPages(), actionButton('Add blank page', 'blank', control => request('blank', {}, control)));
    return panel;
}

function management(book, page) {
    const panel = section('Page management');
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
    const panel = section('Create outline');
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
    panel.append(scopeLabel, methodLabel, styleLabel, controls, aiOptions, detail, save, reset, preview);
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

function variantPanel(book, page) {
    const panel = section('Outline history');
    const variants = page.outline_variants || [];
    if (!variants.length) {
        panel.append(node('p', 'No saved outlines yet.'));
        return panel;
    }
    const list = node('ol', '', 'rr-variant-list');
    for (const [index, variant] of variants.entries()) {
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
        if (variant.id === page.active_outline) button.setAttribute('aria-current', 'page');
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
        ['typeface', 'Typeface', [['georgia', 'Georgia'], ['cambria', 'Cambria'], ['arial', 'Arial']]],
    ];
    panel.append(scopeLabel);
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
        ink:'#f8e9c9', accent:'#d2ae6c', art:'', art_mode:'original'};
    if (coverBook !== book.id) {
        coverBook = book.id;
        coverDraft = null;
        coverView = '';
    }
    const settings = {...defaults, ...(book.cover || {}), ...(coverDraft || {})};
    const [templateLabel, template] = dropdown('Cover template', [
        ['classic', 'Classic'], ['storybook', 'Storybook'], ['minimal', 'Minimal'], ['outline', 'Monochrome'],
    ], settings.template);
    const [imageLabel, image] = dropdown('Illustration', [
        ['', 'None'], ...data.scenes.filter(scene => scene.illustrated).map(scene => [scene.id, scene.title]),
    ], settings.art);
    const [artLabel, art] = dropdown('Illustration style', [['original', 'Original'], ['outline', 'Saved outline']], settings.art_mode);
    for (const [select, key] of [[template, 'template'], [image, 'art'], [art, 'art_mode']]) {
        select.addEventListener('change', () => {
            settings[key] = select.value;
            coverDraft = {...settings};
            if (key === 'art' || key === 'art_mode') {
                coverImageDraft = '';
                const imageScene = data.scenes.find(item => item.id === settings.art);
                if (imageScene && settings.art_mode === 'original' && selectedPage()?.source.kind === 'scene' &&
                    selectedPage().source.id === settings.art) coverImageDraft = data.image;
                if (settings.art_mode === 'outline') {
                    const match = book.pages.find(item => item.source.kind === 'scene' &&
                        item.source.id === settings.art && item.active_outline);
                    coverImageDraft = match?.outline_variants.find(item => item.id === match.active_outline)?.image || '';
                }
            }
            renderCover();
        });
    }
    panel.append(templateLabel, imageLabel, artLabel);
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
    if (!coverView || !activeBook()) return;
    const book = activeBook();
    const settings = {template:'classic', title:'', author:'', back:'', ground:'#17343b',
        ink:'#f8e9c9', accent:'#d2ae6c', art:'', art_mode:'original', ...(book.cover || {}), ...(coverDraft || {})};
    const paper = own.getElementById('paper');
    const companion = own.getElementById('companion-paper');
    companion.hidden = true;
    paper.classList.remove('has-companion', 'empty');
    paper.dataset.cover = settings.template;
    paper.style.setProperty('--cover-ground', settings.ground);
    paper.style.setProperty('--cover-ink', settings.ink);
    paper.style.setProperty('--cover-accent', settings.accent);
    own.getElementById('page-title').hidden = false;
    own.getElementById('page-title').textContent = settings.title || book.title;
    const visual = own.getElementById('visual');
    visual.classList.remove('two-images');
    visual.replaceChildren();
    const imageSrc = coverImageDraft !== null ? coverImageDraft : data.coverImage;
    if (coverView === 'front' && imageSrc) {
        const image = node('img', '', 'rr-cover-image', own);
        image.src = imageSrc;
        image.alt = 'Cover illustration';
        visual.append(image);
    }
    const copy = node('div', coverView === 'back' ? settings.back : settings.author, 'rr-cover-copy', own);
    visual.append(copy);
    own.getElementById('story-excerpt').hidden = true;
    own.getElementById('page-number').textContent = '';
    own.getElementById('caption').textContent = coverView === 'front' ? 'Front cover' : 'Back cover';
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
            total.textContent = pages.length + ' pages · estimated $' + totalCost.toFixed(4);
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
    panel.append(node('p', queue.status.toUpperCase() + ' · ' + done + ' / ' + queue.jobs.length + ' saved · ' + waiting + ' waiting'));
    panel.append(node('p', 'Estimated commitments: $' + (Number(queue.estimate) * queue.attempts).toFixed(4) +
        ' / $' + Number(queue.budget).toFixed(4) + '. Actual AI charges may differ.'));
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
    if (!job) {
        host.__fableColorQueue = null;
        return;
    }
    queueInFlight = true;
    request('queue_step', {book: book.id, queue: queue.id, job: job.id});
}

function renderPanel() {
    if (!data || !mounted?.isConnected) return;
    const book = activeBook();
    const page = selectedPage();
    const status = node('p', message || data.message, 'rr-coloring-status');
    status.setAttribute('role', 'status');
    mounted.replaceChildren(status, projectPanel(book));
    const retry = node('button', 'Retry storage');
    retry.type = 'button';
    retry.addEventListener('click', () => request('refresh'));
    if (data.unavailable || message || data.message) mounted.append(retry);
    if (book) {
        mounted.append(pageCollection(book), coverDesigner(book), management(book, page), queuePanel(book));
        if (page) {
            mounted.append(pageDesigner(book, page));
            if (!['extra', 'blank'].includes(page.source.kind)) mounted.append(artPanel(book, page), variantPanel(book, page));
        }
        const count = book.pages.filter(item => item.included).length;
        const collection = section('Collection status');
        collection.append(node('p', count + ' included · ' + (book.pages.length - count) + ' excluded'));
        mounted.append(collection);
    }
    mounted.setAttribute('aria-busy', String(Boolean(pending)));
    if (lastControl) {
        const button = mounted.querySelector('[data-color-action="' + lastControl + '"]:enabled');
        if (button && shell.activeElement === shell.body) button.focus({preventScroll: true});
        lastControl = '';
    }
}

function bindPanel() {
    if (!data) return;
    const panel = shell.querySelector('.rr-coloring-panel[data-coloring-scope="' + data.scope + '"]');
    if (!panel || panel === mounted) return;
    mounted = panel;
    renderPanel();
}

function renderPreview() {
    const book = activeBook();
    const page = selectedPage();
    if (book && coverBook !== book.id) {
        coverBook = book.id;
        coverDraft = null;
        coverView = '';
        coverImageDraft = null;
    }
    if (coverView && book) { renderCover(); return; }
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
    visual.replaceChildren();
    const candidate = data.outlineCandidate && data.outlineCandidate.page === page?.id && data.outlineCandidate.book === book?.id
        ? data.outlineCandidate.image : '';
    const outline = candidate || data.outlineImage;
    updatePreviewModes(Boolean(data.image), Boolean(outline));
    visual.replaceChildren();
    paper.classList.toggle('empty', !data.image && !outline);
    if (previewMode === 'compare' && data.image && outline) {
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
            visual.append(image);
        } else {
            let description = 'Create a coloring book from the Pages tab in TARS.';
            if (book && !page) description = 'Add a scene or blank page in TARS.';
            if (page?.source.kind === 'scene') description = scene ? 'No illustration is available for this scene.' : 'The source scene is unavailable.';
            if (page?.source.kind === 'blank') description = '';
            if (description) visual.append(node('p', description, '', own));
        }
    }
    const caption = previewMode === 'compare' ? 'Original · Outline' :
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

let currentMarginRatio = 12 / 210;
function resizePageMargins() {
    for (const id of ['paper', 'companion-paper']) {
        const element = own.getElementById(id);
        const size = element.getBoundingClientRect().width;
        if (size) element.style.padding = (size * currentMarginRatio) + 'px';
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
    currentMarginRatio = design.margin / width;
    resizePageMargins();
    const families = {georgia: 'Georgia, serif', cambria: 'Cambria, Georgia, serif', arial: 'Arial, sans-serif'};
    own.documentElement.style.setProperty('--page-type', families[design.typeface] || families.georgia);
    own.documentElement.style.setProperty('--page-font', design.text_size + 'px');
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
    previewMode = button.dataset.previewMode;
    renderPreview();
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
        previewMode = 'outline';
    }
    if (pending && data.ack === pending) {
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
    if (queueOwner()) {
        host.__fableColorQueue.controller = queueController;
        clearTimeout(queueTimer);
        queueTimer = setTimeout(advanceQueue, 350);
    }
}, options);
send('componentReady', {apiVersion: 1});
send('setFrameHeight', {height: 600});
