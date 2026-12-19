"""Fable Realm - Coloring Book 10P.1 + 10P.2."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/assets/interface/coloring_book_layout.html': [('</style>',
                                                                    '.rr-outline-methods '
                                                                    '{display:flex;gap:4px;flex-wrap:wrap;margin:6px '
                                                                    '0;}\n'
                                                                    '.rr-outline-methods '
                                                                    'button[aria-pressed="true"] '
                                                                    '{background:#263779;color:#fff;}\n'
                                                                    '.rr-outline-styles '
                                                                    '{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px;margin:6px '
                                                                    '0;}\n'
                                                                    '.rr-outline-styles[hidden] '
                                                                    '{display:none;}\n'
                                                                    '.rr-outline-styles button '
                                                                    '{min-width:0;min-height:44px;white-space:normal;}\n'
                                                                    '.rr-outline-styles '
                                                                    'button[aria-pressed="true"] '
                                                                    '{background:#263779;color:#fff;}\n'
                                                                    '</style>')],
 'src/fable_realm/ui/coloring_book_frontend/index.html': [('nav { display:flex;',
                                                           '.rr-repair-canvas '
                                                           '{width:auto;height:auto;max-width:100%;max-height:100%;touch-action:none;cursor:crosshair;}\n'
                                                           'nav { display:flex;')],
 'src/fable_realm/ui/coloring_book_frontend/workspace.js': [("    const panel = section('Create outline');",
                                                             "    const panel = section('Outline Studio');"),
                                                            ('    panel.append(scopeLabel, methodLabel, '
                                                             'styleLabel, controls, aiOptions, detail, save, '
                                                             'reset, preview);',
                                                             "    const methodButtons = node('div', '', "
                                                             "'rr-outline-methods');\n"
                                                             '    for (const [value, label] of '
                                                             "[['local','LOCAL'], ['redraw','AI REDRAW'], "
                                                             "['generate','AI GENERATE']]) {\n"
                                                             "        const button = node('button', label);\n"
                                                             "        button.type = 'button'; "
                                                             "button.setAttribute('aria-pressed', "
                                                             'String(method.value === value));\n'
                                                             "        button.addEventListener('click', () => "
                                                             '{ artMethod = value; renderPanel(); });\n'
                                                             '        methodButtons.append(button);\n'
                                                             '    }\n'
                                                             "    const styleCards = node('div', '', "
                                                             "'rr-outline-styles');\n"
                                                             '    styleCards.hidden = method.value === '
                                                             "'local';\n"
                                                             '    for (const item of data.artStyles) {\n'
                                                             "        const card = node('button', "
                                                             'item.label);\n'
                                                             "        card.type = 'button'; "
                                                             "card.setAttribute('aria-pressed', "
                                                             'String(settings.style === item.key));\n'
                                                             "        card.addEventListener('click', () => { "
                                                             'settingsDraft = {...settings, style:item.key}; '
                                                             'renderPanel(); });\n'
                                                             '        styleCards.append(card);\n'
                                                             '    }\n'
                                                             '    panel.append(scopeLabel, methodButtons, '
                                                             'styleCards, controls, aiOptions, detail, save, '
                                                             'reset, preview);\n'
                                                             '    if (data.outlineImage) '
                                                             'panel.append(outlineRepairPanel(book, page));'),
                                                            ('function variantPanel(book, page) {',
                                                             'let repairSession = null;\n'
                                                             "let repairTool = 'black';\n"
                                                             'let repairSize = 5;\n'
                                                             'function outlineRepairPanel(book, page) {\n'
                                                             "    const panel = section('Repair outline');\n"
                                                             "    const key = book.id + ':' + page.id + ':' "
                                                             '+ page.active_outline;\n'
                                                             '    const active = repairSession?.key === '
                                                             'key;\n'
                                                             "    panel.append(actionButton(active ? 'Close "
                                                             "editor' : 'Edit saved outline', 'repair-open', "
                                                             '() => {\n'
                                                             '        if (active) {\n'
                                                             '            if (repairSession.dirty && '
                                                             "!host.confirm('Discard unsaved outline "
                                                             "repairs?')) return;\n"
                                                             '            repairSession = null; '
                                                             'renderPreview(); renderPanel(); return;\n'
                                                             '        }\n'
                                                             '        openRepairEditor(key).catch(error => { '
                                                             'message = error.message; renderPanel(); });\n'
                                                             '    }));\n'
                                                             '    if (!active) return panel;\n'
                                                             "    const [toolLabel, tool] = dropdown('Tool', "
                                                             "[['black','Black brush'], ['white','White "
                                                             "eraser']], repairTool);\n"
                                                             "    tool.addEventListener('change', () => { "
                                                             'repairTool = tool.value; });\n'
                                                             "    const size = node('input'); size.type = "
                                                             "'range'; size.min = '1'; size.max = '70'; "
                                                             'size.value = String(repairSize);\n'
                                                             "    size.setAttribute('aria-label', 'Repair "
                                                             "brush size');\n"
                                                             "    size.addEventListener('input', () => { "
                                                             'repairSize = Number(size.value); });\n'
                                                             "    const sizeLabel = node('label', 'Brush "
                                                             "size'); sizeLabel.append(size);\n"
                                                             '    panel.append(toolLabel, sizeLabel);\n'
                                                             "    const actions = node('div', '', "
                                                             "'rr-coloring-actions');\n"
                                                             "    actions.append(actionButton('Undo repair', "
                                                             "'repair-undo', () => repairHistory(-1), "
                                                             'repairSession.position <= 0));\n'
                                                             "    actions.append(actionButton('Redo repair', "
                                                             "'repair-redo', () => repairHistory(1), "
                                                             'repairSession.position >= '
                                                             'repairSession.history.length - 1));\n'
                                                             "    for (const [label, mode] of [['Clean "
                                                             "noise','clean'], ['Close gaps','close'], "
                                                             "['Thicken lines','thicken'], ['Smooth "
                                                             "lines','smooth'], ['White "
                                                             "background','white']]) {\n"
                                                             '        actions.append(actionButton(label, '
                                                             "'repair-' + mode, () => filterRepair(mode)));\n"
                                                             '    }\n'
                                                             "    actions.append(actionButton('Preview "
                                                             "repairs', 'repair-preview', () => {\n"
                                                             '        if (pending) return;\n'
                                                             "        request('outline_repair', {page: "
                                                             'page.id, image: '
                                                             "repairSession.canvas.toDataURL('image/png')});\n"
                                                             '        repairSession.dirty = false;\n'
                                                             '        repairSession = null;\n'
                                                             '    }));\n'
                                                             "    panel.append(actions, node('p', 'Preview "
                                                             'repairs, then save the outline as a new '
                                                             "variant.'));\n"
                                                             '    return panel;\n'
                                                             '}\n'
                                                             'async function openRepairEditor(key) {\n'
                                                             '    const image = new Image(); image.src = '
                                                             'data.outlineImage; await image.decode();\n'
                                                             '    const scale = Math.min(1, 1800 / '
                                                             'Math.max(image.naturalWidth, '
                                                             'image.naturalHeight));\n'
                                                             '    const canvas = '
                                                             "own.createElement('canvas');\n"
                                                             '    canvas.width = Math.max(1, '
                                                             'Math.round(image.naturalWidth * scale));\n'
                                                             '    canvas.height = Math.max(1, '
                                                             'Math.round(image.naturalHeight * scale));\n'
                                                             "    canvas.className = 'rr-repair-canvas';\n"
                                                             "    const ctx = canvas.getContext('2d', "
                                                             '{willReadFrequently:true});\n'
                                                             "    ctx.fillStyle = 'white'; "
                                                             'ctx.fillRect(0,0,canvas.width,canvas.height); '
                                                             'ctx.drawImage(image,0,0,canvas.width,canvas.height);\n'
                                                             '    repairSession = {key, canvas, ctx, '
                                                             'dirty:false, '
                                                             'history:[ctx.getImageData(0,0,canvas.width,canvas.height)], '
                                                             'position:0};\n'
                                                             '    let drawing = false;\n'
                                                             '    function point(event) {\n'
                                                             '        const rect = '
                                                             'canvas.getBoundingClientRect();\n'
                                                             '        return [(event.clientX - rect.left) * '
                                                             'canvas.width / rect.width, (event.clientY - '
                                                             'rect.top) * canvas.height / rect.height];\n'
                                                             '    }\n'
                                                             "    canvas.addEventListener('pointerdown', "
                                                             'event => {\n'
                                                             '        drawing = true; '
                                                             'canvas.setPointerCapture(event.pointerId);\n'
                                                             '        const [x,y] = point(event); '
                                                             'ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(x '
                                                             '+ .01,y + .01);\n'
                                                             '        ctx.strokeStyle = repairTool === '
                                                             "'black' ? '#000' : '#fff'; ctx.lineWidth = "
                                                             "repairSize; ctx.lineCap = 'round'; "
                                                             "ctx.lineJoin = 'round'; ctx.stroke();\n"
                                                             '    });\n'
                                                             "    canvas.addEventListener('pointermove', "
                                                             'event => { if (!drawing) return; const [x,y] = '
                                                             'point(event); ctx.lineTo(x,y); ctx.stroke(); '
                                                             '});\n'
                                                             "    canvas.addEventListener('pointerup', () => "
                                                             '{ if (!drawing) return; drawing = false; '
                                                             'rememberRepair(); renderPanel(); });\n'
                                                             "    canvas.addEventListener('pointercancel', "
                                                             '() => { if (drawing) { drawing = false; '
                                                             'rememberRepair(); renderPanel(); } });\n'
                                                             '    renderPreview(); renderPanel();\n'
                                                             '}\n'
                                                             'function rememberRepair() {\n'
                                                             '    const session = repairSession; if '
                                                             '(!session) return;\n'
                                                             '    session.history = session.history.slice(0, '
                                                             'session.position + 1);\n'
                                                             '    '
                                                             'session.history.push(session.ctx.getImageData(0,0,session.canvas.width,session.canvas.height));\n'
                                                             '    if (session.history.length > 8) '
                                                             'session.history.shift();\n'
                                                             '    session.position = session.history.length '
                                                             '- 1; session.dirty = true;\n'
                                                             '}\n'
                                                             'function repairHistory(direction) {\n'
                                                             '    const session = repairSession; if '
                                                             '(!session) return;\n'
                                                             '    session.position = Math.max(0, '
                                                             'Math.min(session.history.length - 1, '
                                                             'session.position + direction));\n'
                                                             '    '
                                                             'session.ctx.putImageData(session.history[session.position],0,0); '
                                                             'session.dirty = true; renderPanel();\n'
                                                             '}\n'
                                                             'function filterRepair(mode) {\n'
                                                             '    const s = repairSession; if (!s) return;\n'
                                                             '    const width=s.canvas.width, '
                                                             'height=s.canvas.height;\n'
                                                             '    const '
                                                             'input=s.ctx.getImageData(0,0,width,height), '
                                                             'output=s.ctx.createImageData(width,height);\n'
                                                             '    const pixels=input.data, '
                                                             'result=output.data;\n'
                                                             '    const gray = (x,y) => { const '
                                                             'i=(Math.max(0,Math.min(height-1,y))*width+Math.max(0,Math.min(width-1,x)))*4; '
                                                             'return '
                                                             '.299*pixels[i]+.587*pixels[i+1]+.114*pixels[i+2]; '
                                                             '};\n'
                                                             '    for (let y=0;y<height;y++) for (let '
                                                             'x=0;x<width;x++) {\n'
                                                             '        const value=gray(x,y); let dark=0;\n'
                                                             '        for(let dy=-1;dy<=1;dy++) for(let '
                                                             'dx=-1;dx<=1;dx++) if(gray(x+dx,y+dy)<160) '
                                                             'dark++;\n'
                                                             '        let out=value;\n'
                                                             "        if(mode==='white') "
                                                             'out=value>180?255:value;\n'
                                                             "        else if(mode==='thicken') "
                                                             'out=dark>0?0:255;\n'
                                                             "        else if(mode==='clean') out=value<160 "
                                                             '&& dark>=3?0:255;\n'
                                                             "        else if(mode==='close') out=(value<160 "
                                                             '|| dark>=5)?0:255;\n'
                                                             "        else if(mode==='smooth') "
                                                             'out=dark>=5?0:255;\n'
                                                             '        const i=(y*width+x)*4; '
                                                             'result[i]=result[i+1]=result[i+2]=out; '
                                                             'result[i+3]=255;\n'
                                                             '    }\n'
                                                             '    s.ctx.putImageData(output,0,0); '
                                                             'rememberRepair(); renderPanel();\n'
                                                             '}\n'
                                                             '\n'
                                                             'function variantPanel(book, page) {'),
                                                            ('    const design = applyPageDesign(book, '
                                                             'page);\n',
                                                             '    const design = applyPageDesign(book, '
                                                             'page);\n'
                                                             '    if (repairSession && page && '
                                                             "repairSession.key === book.id + ':' + page.id "
                                                             "+ ':' + page.active_outline) {\n"
                                                             '        '
                                                             'visual.replaceChildren(repairSession.canvas);\n'
                                                             "        paper.classList.remove('empty');\n"
                                                             '        '
                                                             "own.getElementById('companion-paper').hidden = "
                                                             'true;\n'
                                                             '        '
                                                             "own.getElementById('caption').textContent = "
                                                             "'Outline repair';\n"
                                                             '        return;\n'
                                                             '    }\n'),
                                                            ('    if (changesPage && colorSession?.dirty && '
                                                             "!host.confirm('This coloring has unsaved "
                                                             "changes. Continue without saving?')) return;",
                                                             '    if (changesPage && repairSession?.dirty && '
                                                             "!host.confirm('Discard unsaved outline "
                                                             "repairs?')) return;\n"
                                                             '    if (changesPage && repairSession) '
                                                             'repairSession = null;\n'
                                                             '    if (changesPage && colorSession?.dirty && '
                                                             "!host.confirm('This coloring has unsaved "
                                                             "changes. Continue without saving?')) return;")],
 'src/fable_realm/ui/coloring_book_page.py': [('("outline_preview", "outline_save", "outline_discard")',
                                               '("outline_preview", "outline_save", "outline_discard", '
                                               '"outline_repair")'),
                                              ('        method = action.get("method")\n',
                                               '        if operation == "outline_repair":\n'
                                               '            encoded = action.get("image")\n'
                                               '            if not isinstance(encoded, str) or not '
                                               'encoded.startswith("data:image/png;base64,") or len(encoded) '
                                               '> 12_000_000:\n'
                                               '                raise ValueError("Invalid repair image.")\n'
                                               '            raw = base64.b64decode(encoded.split(",", 1)[1], '
                                               'validate=True)\n'
                                               '            if len(raw) > 8 * 1024 * 1024:\n'
                                               '                raise ValueError("Repair image is larger '
                                               'than 8 MB.")\n'
                                               '            image = normalized_png(raw)\n'
                                               '            result["candidate"] = {\n'
                                               '                "id": uuid4().hex, "book": book["id"], '
                                               '"page": page["id"], "method": "local",\n'
                                               '                "image": "data:image/png;base64," + '
                                               'base64.b64encode(image).decode("ascii"),\n'
                                               '                "settings": '
                                               'normalized_art_settings(page.get("art_settings") or '
                                               'book.get("art_settings") or {}),\n'
                                               '                "difficulty": page.get("difficulty") or '
                                               'book["difficulty"],\n'
                                               '                "created_at": '
                                               'datetime.now(timezone.utc).isoformat(),\n'
                                               '            }\n'
                                               '            result["message"] = "Repair preview ready. Save '
                                               'outline to keep it as a new variant."\n'
                                               '            return result\n'
                                               '\n'
                                               '        method = action.get("method")\n')]}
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
    backup=root / datetime.now().strftime("reading_room_10p_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Coloring Book 10P.1 + 10P.2. Kopia:",backup)

if __name__=="__main__":
    main()

