"""Verify native drawer geometry before handoff; reject stale painted handles.
Only the Creative Studio drawer runtime and its visibility guard are changed.
"""
from datetime import datetime
from pathlib import Path
import shutil

RUNTIME = Path('src/fable_realm/ui/assets/interface/app/fullscreen.html')
LAYOUT = Path('src/fable_realm/ui/assets/interface/workspace/layout.html')
START = '/* CREATIVE STUDIO — kinetic spring single chevron */'
MARK = '// Creative drawer: geometry-verified single handle'
CSS_MARK = '/* Creative drawer: geometry-verified single handle */'
PREV = '// Creative drawer: race-safe native handoff'

HELPERS = '''    // Creative drawer: geometry-verified single handle
    let closedGate = null, gateFrame = null;
    const ghostAttr = 'data-fable-drawer-ghost';
    const ghostSelector = `[${ghostAttr}]`;
    const workbenchSelector = '.st-key-creative_workbench';
    function wrapperOf(button) { return button?.closest(handleSelector); }
    function gateAnchor(gate) {
        const root = doc.querySelector(workbenchSelector);
        if (!root || !root.querySelector('.st-key-creative_navigation')) return null;
        const gallery = root.querySelector('.st-key-creative_workspace:has(.st-key-creative_gallery_scroll)');
        if (gallery && gate.galleryOffset) {
            const r = gallery.getBoundingClientRect();
            return {left:r.left+gate.galleryOffset.x, top:r.top+r.height/2+gate.galleryOffset.y};
        }
        const r = root.getBoundingClientRect();
        return {left:r.left+gate.x, top:r.top+gate.y};
    }
    function atAnchor(button, gate, natural = false) {
        const wrapper = wrapperOf(button), anchor = gateAnchor(gate);
        if (!wrapper || !anchor || !button.isConnected) return false;
        // A reused native widget must be correct WITHOUT the temporary pin.
        const style = wrapper.style;
        const saved = style.getPropertyValue('translate');
        const priority = style.getPropertyPriority('translate');
        let rect;
        try {
            if (natural) style.removeProperty('translate');
            rect = wrapper.getBoundingClientRect();
        } finally {
            if (natural && saved) style.setProperty('translate',saved,priority);
        }
        return rect.width > 0 && rect.height > 0 &&
            Math.abs(rect.left-anchor.left) <= 3 && Math.abs(rect.top-anchor.top) <= 4;
    }
    function markGhost(wrapper, hidden) {
        if (!wrapper) return;
        if (hidden) {
            if (!wrapper.hasAttribute(ghostAttr)) wrapper.setAttribute(ghostAttr,'');
        } else if (wrapper.hasAttribute(ghostAttr)) wrapper.removeAttribute(ghostAttr);
    }
    function startClosedGate(transition, parkedRect) {
        const root = transition.closedNav?.closest(workbenchSelector);
        if (!root) return;
        const r = root.getBoundingClientRect();
        const gallery = root.querySelector('.st-key-creative_workspace:has(.st-key-creative_gallery_scroll)');
        const gr = gallery?.getBoundingClientRect();
        closedGate = {transition, x:parkedRect.left-r.left, y:parkedRect.top-r.top,
            winner:transition.closedHandle, native:null,
            galleryOffset:gr ? {x:parkedRect.left-gr.left,y:parkedRect.top-gr.top-gr.height/2} : null};
    }
    function stopClosedGate(keepGhosts = false) {
        closedGate = null;
        if (gateFrame !== null) host.cancelAnimationFrame(gateFrame);
        gateFrame = null;
        if (!keepGhosts) doc.querySelectorAll(ghostSelector).forEach(el=>markGhost(el,false));
    }
    function guardClosed() {
        const gate = closedGate;
        if (!gate) return;
        if (!gateAnchor(gate) || (!pending && !doc.querySelector(workbenchSelector+' .st-key-creative_gallery_scroll'))) { stopClosedGate(); return; }
        // Only one wrapper can be painted. A later React commit can restore
        // the old key or replace its contents: identity alone is not enough.
        const candidates = [...doc.querySelectorAll(selector)];
        const winner = gate.winner;
        for (const button of candidates) {
            const wrapper = wrapperOf(button);
            if (!wrapper) continue;
            const valid = wrapper === winner && atAnchor(button,gate);
            markGhost(wrapper,!valid);
        }
    }
    function scheduleGate() {
        if (closedGate && gateFrame === null) gateFrame = host.requestAnimationFrame(gateTick);
    }
    function gateTick() {
        gateFrame = null;
        if (!closedGate || disposed) return;
        guardClosed();
        if (pending && !pending.opening && pending.nativeCloseSent) scan();
        else if (!pending) {
            // Revalidate after layout-only changes, without any DOM mutations.
            const fresh = nativeExpand(closedGate.transition);
            if (fresh && wrapperOf(fresh) !== closedGate.winner) scan();
        }
        // Once the sole native widget is stable, mutations/resize wake the
        // guard again. No additional per-frame polling during normal idle.
        if (closedGate && (pending || doc.querySelectorAll(selector).length !== 1 ||
            !closedGate.native || !atAnchor(closedGate.native,closedGate,true))) scheduleGate();
    }
'''

CSS = CSS_MARK + '''
/* Never move the gallery or its containing columns. Only a competing,
   geometrically invalid toggle is prevented from painting. */
.st-key-creative_workbench [data-fable-drawer-ghost] {
    opacity: 0 !important;
    visibility: hidden !important;
    pointer-events: none !important;
}
.st-key-creative_workbench [data-fable-drawer-ghost] * {
    visibility: hidden !important;
    pointer-events: none !important;
}
'''


def once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f'Unexpected installed code: {old[:100]!r}. No files changed.')
    return source.replace(old,new,1)


def patch(layout, runtime):
    if MARK in runtime and CSS_MARK in layout:
        return layout, runtime
    if MARK in runtime or CSS_MARK in layout or PREV not in runtime:
        raise ValueError('Expected the previous handoff_race update. No files changed.')
    start = runtime.index(START)
    end = runtime.index('\n})();',start)+len('\n})();')
    js = runtime[start:end]
    js = once(js, '    '+PREV, HELPERS+'    '+PREV)
    # Do not stop compensating simply because React rewrites the wrapper class.
    js = once(js, "if (released || pending !== transition || !handle.isConnected ||\n                !handle.classList.contains('fable-drawer-handoff')) {", "if (released || pending !== transition || !handle.isConnected) {")
    # Derive the new native position from the actual layout, not merely a key.
    a = js.index('    function nativeExpand(transition) {')
    b = js.index('    // Creative drawer: stable parked handoff',a)
    js = js[:a]+'''    function nativeExpand(transition) {
        if (!transition.nativeCloseSent || !closedGate) return null;
        for (const button of doc.querySelectorAll(expandSelector)) {
            const wrapper = wrapperOf(button), label = button.querySelector('p');
            if (!wrapper || !label || !button.isConnected) continue;
            if (button === transition.button && label.textContent.trim() === transition.oldLabel) continue;
            if (wrapper !== transition.closedHandle && wrapper.classList.contains('fable-drawer-handoff')) continue;
            if (!atAnchor(button,closedGate,true)) continue;
            return button;
        }
        return null;
    }
'''+js[b:]
    # A retirement marker is not removed merely because a stale node's text
    # or child button changed. The closed-state geometry gate owns visibility.
    js = once(js, '            const button = el.querySelector(\'button\');\n            // Streamlit can reuse', '            if (closedGate && el.isConnected) continue;\n            const button = el.querySelector(\'button\');\n            // Streamlit can reuse')
    # Create the gate at the exact end of frame travel; keep the prior pin.
    js = once(js, '                parkClosingHandle(transition, handle, parkedRect);\n                done();', '''                parkClosingHandle(transition, handle, parkedRect);
                startClosedGate(transition, parkedRect);
                // The pin runs before the visibility gate on every frame.
                guardClosed();
                scheduleGate();
                done();''')
    # On a successful handoff expose the valid replacement before releasing
    # the pin. The guard persists after pending becomes null.
    js = once(js, '        if (fresh) retireHandle(transition, fresh);', '''        if (fresh && closedGate) {
            const winner = wrapperOf(fresh);
            closedGate.winner = winner;
            closedGate.native = fresh;
            markGhost(winner,false);
            winner.removeAttribute('data-fable-drawer-retired');
            winner.closest('.st-key-creative_navigation')?.classList.remove('fable-drawer-retired-nav');
            retiredHandles.delete(winner);
            guardClosed();
        }
        if (fresh) retireHandle(transition, fresh);
        if (!fresh && transition.closedHandle) stopClosedGate();''')
    js = once(js, '        pending = null;\n    }\n    function nativeClick', '        pending = null;\n        guardClosed();\n    }\n    function nativeClick')
    # On opening remove the closed gate, but never expose retired duplicates.
    # The valid native collapse widget is unmarked by scan when it arrives.
    js = once(js, '            pending = transition;\n            transition.timeout', '''            pending = transition;
            if (transition.opening) stopClosedGate(true);
            transition.timeout''')
    # Replace the scan with an explicit closed / closing / opening selection.
    a = js.index('    function scan(){')
    b = js.index('    // Creative drawer: animated project-card auto-open',a)
    js = js[:a]+'''    function scan(){
        if(disposed)return;
        cleanRetired();
        if (closedGate) scheduleGate();
        let button;
        if (pending && !pending.opening && pending.closedHandle) {
            const fresh = nativeExpand(pending);
            if (fresh) {
                clearPending(fresh);
                detach();
                button = fresh;
            } else {
                guardClosed();
                button = pending.button?.isConnected ? pending.button : null;
                if (!button || entry?.button === button) return;
            }
        } else if (closedGate && !pending) {
            button = nativeExpand(closedGate.transition);
            if (button) {
                const wrapper = wrapperOf(button);
                closedGate.winner = wrapper;
                closedGate.native = button;
                wrapper.removeAttribute('data-fable-drawer-retired');
                const nav = wrapper.closest('.st-key-creative_navigation');
                if (nav?.classList.contains('fable-drawer-retired-nav')) nav.classList.remove('fable-drawer-retired-nav');
                retiredHandles.delete(wrapper);
            }
            guardClosed();
            if (!button) return;
        } else {
            const candidates = [...doc.querySelectorAll(selector)];
            if (pending?.opening && pending.button) {
                // Prefer the actual collapse widget after native open; an
                // obsolete expand may still be mounted during the rerun.
                button = candidates.find(b => b !== pending.button &&
                    b.closest('.st-key-creative_sidebar_collapse') && b.getClientRects().length &&
                    !b.closest('[data-fable-drawer-retired],.fable-drawer-retired-nav'));
            }
            button ||= candidates.find(b =>
                !b.closest('[data-fable-drawer-retired],.fable-drawer-retired-nav,.fable-drawer-handoff,'+ghostSelector) &&
                b.getClientRects().length);
            if (button) markGhost(wrapperOf(button),false);
        }
        const label = button?.querySelector('p');
        if(entry&&entry.button===button&&entry.label===label&&entry.svg.parentNode===label)return;
        detach(); if(button&&label)attach(button,label);
    }
'''+js[b:]
    # Recheck on resize; the anchor follows the actual gallery frame.
    js = once(js, "    doc.addEventListener('click', onProjectCard, true);", "    doc.addEventListener('click', onProjectCard, true);\n    host.addEventListener('resize',scan);")
    js = once(js, "doc.removeEventListener('click',onProjectCard,true);clearPending();", "doc.removeEventListener('click',onProjectCard,true);host.removeEventListener('resize',scan);clearPending();")
    # A hidden stale duplicate must never intercept an automatic opening.
    js = once(js, "!b.closest('.fable-drawer-handoff,[data-fable-drawer-retired],.fable-drawer-retired-nav') && b.getClientRects().length", "!b.closest('.fable-drawer-handoff,[data-fable-drawer-retired],.fable-drawer-retired-nav,'+ghostSelector) && b.getClientRects().length")
    js = once(js, 'clearPending();detach();if(host[key]===runtime)', 'clearPending();stopClosedGate();detach();if(host[key]===runtime)')
    pos = layout.rfind('</style>')
    if pos < 0: raise ValueError('Missing stylesheet end. No files changed.')
    return layout[:pos]+CSS+'\n'+layout[pos:], runtime[:start]+js+runtime[end:]


def main():
    root = Path.cwd()
    if not (root/RUNTIME).is_file(): root = Path(__file__).resolve().parent
    paths = (root/LAYOUT,root/RUNTIME)
    raws = tuple(p.read_bytes() for p in paths)
    originals = tuple(b.decode('utf-8-sig').replace('\r\n','\n') for b in raws)
    updated = patch(*originals)
    if updated == originals: print('Already installed.'); return
    backup = root/('creative_drawer_stable_anchor_backup_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    for p in paths:
        dest=backup/p.relative_to(root); dest.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(p,dest)
    try:
        for p,s,raw in zip(paths,updated,raws):
            if b'\r\n' in raw: s=s.replace('\n','\r\n')
            p.write_bytes(s.encode('utf-8-sig' if raw.startswith(b'\xef\xbb\xbf') else 'utf-8'))
    except Exception:
        for p,raw in zip(paths,raws): p.write_bytes(raw)
        raise
    print('Geometry-verified drawer handoff installed. Backup:',backup)
    print('Restart Streamlit and refresh the browser.')

if __name__ == '__main__': main()
