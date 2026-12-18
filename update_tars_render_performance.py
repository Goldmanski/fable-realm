"""Optimize the shared Smooth Energy Wave without changing drawer code or glow parameters."""
from pathlib import Path
from datetime import datetime
import shutil

PATH = Path('src/fable_realm/ui/assets/interface/app/fullscreen.html')
START = '/* GLOBAL TARS SMOOTH ENERGY WAVE — shared renderer */'
MARK = '// Smooth Energy Wave: visible surfaces and cached perimeter'


def once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f'Unexpected runtime fragment: {old[:100]!r}. No files changed.')
    return source.replace(old, new, 1)


def patch(source):
    if MARK in source:
        return source
    if source.count(START) != 1:
        raise ValueError('Expected Smooth Energy Wave runtime. No files changed.')
    start = source.index(START)
    end = source.index('\n})();', start) + len('\n})();')
    js = source[start:end]
    js = once(js, '    let scanTimer = null;', '''    let scanTimer = null;
    ''' + MARK + '''
    const visibilityObservers = new Map(), canvasEntries = new WeakMap();
    const listeners = new Map();
    let scanFrame = null;
    function scheduleScan() {
        if (!disposed && scanFrame === null) scanFrame = host.requestAnimationFrame(() => {
            scanFrame = null;
            scan();
        });
    }
    function observeVisibility(entry) {
        const doc = entry.element.ownerDocument;
        const win = doc.defaultView;
        if (!win?.IntersectionObserver) return;
        let observer = visibilityObservers.get(doc);
        if (!observer) {
            observer = new win.IntersectionObserver(changes => {
                for (const change of changes) {
                    const item = canvasEntries.get(change.target);
                    if (item) item.visible = change.isIntersecting;
                }
                wake();
            });
            visibilityObservers.set(doc, observer);
        }
        canvasEntries.set(entry.canvas, entry);
        observer.observe(entry.canvas);
    }
    function watchDocument(doc) {
        if (listeners.has(doc)) return;
        const listener = event => {
            if (pulseNames.has(event.animationName)) scheduleScan();
        };
        for (const type of ['animationstart','animationend','animationcancel'])
            doc.addEventListener(type,listener,true);
        listeners.set(doc,listener);
    }
    function unwatchDocument(doc) {
        const listener = listeners.get(doc);
        if (listener) for (const type of ['animationstart','animationend','animationcancel'])
            doc.removeEventListener(type,listener,true);
        listeners.delete(doc);
        visibilityObservers.get(doc)?.disconnect();
        visibilityObservers.delete(doc);
    }
    function hasVisibleEntries() {
        for (const group of entries.values()) for (const entry of group.values())
            if (entry.visible && entry.canvas.isConnected && entry.width && entry.height) return true;
        return false;
    }''')
    js = once(js, '        entry.canvas.remove();', '''        visibilityObservers.get(entry.element.ownerDocument)?.unobserve(entry.canvas);
        canvasEntries.delete(entry.canvas);
        entry.canvas.remove();''')
    js = once(js, 'opacity:1,seen:true};', 'opacity:1,seen:true,visible:true,points:[],pointSize:""};')
    js = once(js, '        entries.get(element).set(pseudo,entry);', '        entries.get(element).set(pseudo,entry);\n        observeVisibility(entry);')
    js = once(js, '        entry.width = w; entry.height = h;', '''        const pointSize = `${w}|${h}`;
        if (entry.pointSize !== pointSize) {
            const perimeter = 2*(w+h);
            const points = [];
            for(let s=0;s<perimeter;s+=STEP) {
                let x,y;
                if(s<w){x=s;y=0;}
                else if(s<w+h){x=w;y=s-w;}
                else if(s<2*w+h){x=2*w+h-s;y=h;}
                else{x=0;y=perimeter-s;}
                const angle = 4*Math.PI*s/perimeter;
                points.push([x,y,Math.sin(angle),Math.cos(angle)]);
            }
            entry.points = points;
            entry.pointSize = pointSize;
        }
        entry.width = w; entry.height = h;''')
    js = once(js, '''        for(let s=0;s<perimeter;s+=STEP) {
            let x,y;
            if(s<w){x=s;y=0;}
            else if(s<w+h){x=w;y=s-w;}
            else if(s<2*w+h){x=2*w+h-s;y=h;}
            else{x=0;y=perimeter-s;}
            const wave = (1+Math.sin(4*Math.PI*s/perimeter-phase))/2;''', '''        const sinPhase = Math.sin(phase), cosPhase = Math.cos(phase);
        for(const [x,y,sinAngle,cosAngle] of entry.points) {
            const wave = Math.max(0,Math.min(1,(1+sinAngle*cosPhase-cosAngle*sinPhase)/2));''')
    js = once(js, 'root.hidden || !entries.size) return;', 'root.hidden || !hasVisibleEntries()) return;')
    js = once(js, 'if (entry.canvas.isConnected && entry.width && entry.height) paint(entry,now);', 'if (entry.visible && entry.canvas.isConnected && entry.width && entry.height) paint(entry,now);')
    js = once(js, '!root.hidden && entries.size && frame === null)', '!root.hidden && hasVisibleEntries() && frame === null)')
    js = once(js, '        const docs = documents(root);', '''        const docs = documents(root);
        for (const doc of listeners.keys()) if (!docs.includes(doc)) unwatchDocument(doc);
        for (const doc of docs) watchDocument(doc);''')
    js = once(js, '        host.clearInterval(scanTimer);', '''        host.clearInterval(scanTimer);
        if (scanFrame !== null) host.cancelAnimationFrame(scanFrame);
        for (const doc of [...listeners.keys()]) unwatchDocument(doc);''')
    js = once(js, '    scanTimer = host.setInterval(scan,150);', '    scanTimer = host.setInterval(scan,300);')
    return source[:start]+js+source[end:]


def main():
    if not PATH.is_file():
        raise SystemExit('Run from Fable Realm repository root.')
    raw = PATH.read_bytes()
    encoding = 'utf-8-sig' if raw.startswith(b'\xef\xbb\xbf') else 'utf-8'
    source = raw.decode(encoding).replace('\r\n','\n')
    updated = patch(source)
    if updated == source:
        print('Already installed.'); return
    backup = PATH.with_name(PATH.name+'.render_performance_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.bak')
    shutil.copy2(PATH,backup)
    if b'\r\n' in raw:
        updated = updated.replace('\n','\r\n')
    try:
        PATH.write_bytes(updated.encode(encoding))
    except Exception:
        PATH.write_bytes(raw); raise
    print('Optimized Smooth Energy Wave renderer. Drawer and visual settings unchanged.')
    print('Backup:',backup)
    print('Restart Streamlit and refresh the browser.')

if __name__ == '__main__':
    main()
