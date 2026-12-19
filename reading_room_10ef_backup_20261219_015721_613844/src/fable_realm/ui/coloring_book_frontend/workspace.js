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
    }, op === 'outline_preview' ? 240000 : 14000);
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
        const scene = data.scenes.find(item => item.id === page.source.id);
        const item = node('li');
        const pick = actionButton((index + 1) + '. ' + page.title, 'select', button =>
            request('select', {page: page.id}, button));
        if (page.id === book.selected) pick.setAttribute('aria-current', 'page');
        let status = page.active_outline ? 'Outline saved' : 'Awaiting outline';
        if (page.source.kind === 'blank') status = 'Blank page';
        else if (!scene) status = 'Scene unavailable';
        else if (!scene.illustrated) status = 'Scene has no illustration';
        if (!page.included) status += ' · Excluded';
        pick.append(node('small', (scene ? scene.chapter + ' · ' : '') + status));
        item.draggable = !data.unavailable;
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
            if (!dragging || dragging === page.id) return;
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
    panel.append(picker, actionButton('Add blank page', 'blank', control => request('blank', {}, control)));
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
    const index = book.pages.indexOf(page);
    const actions = node('div', '', 'rr-coloring-actions');
    const pageAction = (op, other = {}) => control => request(op, {page: page.id, ...other}, control);
    actions.append(
        actionButton('Move up', 'up', pageAction('move', {where: 'up'}), index === 0),
        actionButton('Move down', 'down', pageAction('move', {where: 'down'}), index === book.pages.length - 1),
        actionButton('Duplicate', 'duplicate', pageAction('duplicate')),
        actionButton(page.included ? 'Exclude' : 'Include', 'exclude', pageAction('exclude')),
        actionButton('Remove…', 'remove-confirm', control => {
            control.replaceWith(actionButton('Confirm removal', 'remove', pageAction('remove')),
                actionButton('Cancel', 'cancel', () => renderPanel()));
            actions.querySelector('[data-color-action="remove"]').focus();
        }),
    );
    panel.append(actions);
    return panel;
}

function artPanel(book, page) {
    const panel = section('Create outline');
    const scene = data.scenes.find(item => item.id === page.source.id);
    const [label, method] = dropdown('Method', [
        ['local', 'Local conversion'],
        ['redraw', 'AI Redraw · paid API'],
        ['generate', 'AI Generate · paid API'],
    ], 'local');
    const [sensitivityLabel, sensitivity] = dropdown('Local line detail', [
        ['25', 'Low'], ['45', 'Medium'], ['70', 'High'],
    ], '45');
    const detail = node('p', 'AI requests use the configured OpenAI account and may incur charges.');
    const preview = actionButton('Generate preview', 'outline-preview', control => {
        request('outline_preview', {page: page.id, method: method.value,
            sensitivity: Number(sensitivity.value)}, control);
    });
    function updateMethod() {
        sensitivityLabel.hidden = method.value !== 'local';
        detail.hidden = method.value === 'local';
        const needsImage = method.value !== 'generate';
        preview.disabled = data.unavailable || !scene || (needsImage && !scene.illustrated);
    }
    method.addEventListener('change', updateMethod);
    updateMethod();
    panel.append(label, sensitivityLabel, detail, preview);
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
        mounted.append(pageCollection(book), management(book, page));
        if (page) mounted.append(artPanel(book, page));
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
    const scene = page && data.scenes.find(item => item.id === page.source.id);
    const paper = own.getElementById('paper');
    const visual = own.getElementById('visual');
    own.getElementById('page-title').textContent = page?.title || book?.title || 'Coloring Book';
    visual.replaceChildren();
    const candidate = data.outlineCandidate && data.outlineCandidate.page === page?.id && data.outlineCandidate.book === book?.id
        ? data.outlineCandidate.image : '';
    const displayImage = candidate || data.outlineImage || data.image;
    paper.classList.toggle('empty', !displayImage);
    if (displayImage && page) {
        const image = node('img', '', '', own);
        image.src = displayImage;
        image.alt = (candidate ? 'Outline preview for ' : data.outlineImage ? 'Saved outline for ' : 'Original illustration for ') + page.title;
        visual.append(image);
    } else {
        let description = 'Create a coloring book from the Pages tab in TARS.';
        if (book && !page) description = 'Add a scene or blank page in TARS.';
        if (page?.source.kind === 'scene') description = scene ? 'No illustration is available for this scene.' : 'The source scene is unavailable.';
        if (page?.source.kind === 'blank') description = '';
        if (description) visual.append(node('p', description, '', own));
    }
    const caption = candidate ? 'Outline preview · not yet saved' : data.outlineImage ? 'Saved outline' : data.image ? 'Original illustration' : '';
    own.getElementById('caption').textContent = page ? caption +
        (!page.included ? (caption ? ' · ' : '') + 'Excluded' : '') : '';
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

own.getElementById('previous').onclick = () => turn(-1);
own.getElementById('next').onclick = () => turn(1);
own.getElementById('fit').onclick = event => {
    const zoom = own.getElementById('paper').classList.toggle('zoom');
    event.currentTarget.textContent = zoom ? 'Fit' : 'Zoom';
    event.currentTarget.setAttribute('aria-pressed', String(!zoom));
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
        previousData.outlineImage !== data.outlineImage ||
        previousData.outlineCandidate?.id !== data.outlineCandidate?.id ||
        JSON.stringify(previousData.scenes) !== JSON.stringify(data.scenes);
    if (pending && data.ack === pending) {
        clearTimeout(timeout);
        pending = '';
        message = '';
    }
    renderPreview();
    const previous = mounted;
    bindPanel();
    if (mounted === previous && panelChanged) renderPanel();
}, options);
send('componentReady', {apiVersion: 1});
send('setFrameHeight', {height: 600});
