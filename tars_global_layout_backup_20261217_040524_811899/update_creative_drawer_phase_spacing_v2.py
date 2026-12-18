"""Make the drawer crossing deliberate and separate the three visual phases."""
from pathlib import Path
from datetime import datetime
import shutil

JS = Path('src/fable_realm/ui/assets/interface/app/fullscreen.html')
CSS = Path('src/fable_realm/ui/assets/interface/workspace/layout.html')
OLD = '/* Creative drawer: outside-first sequence */'
MARK = '/* Creative drawer: distinct motion phases */'


def once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f'Unexpected current code: {old[:90]!r}. No files changed.')
    return source.replace(old, new, 1)


def patch(layout, runtime):
    layout = layout.replace("\r\n", "\n")
    runtime = runtime.replace("\r\n", "\n")
    if MARK in layout and MARK in runtime:
        return layout, runtime
    if MARK in layout or MARK in runtime or OLD not in layout or OLD not in runtime:
        raise ValueError('Expected outside-first drawer update. No files changed.')
    runtime = once(runtime, 'const SIDE = 220;', MARK + '''
    const SIDE = 220, SIDE_OUT = 320, PHASE_GAP = 80;
    function afterPhase(done) {
        const transition = pending;
        if (!transition) return;
        transition.timer = host.setTimeout(() => {
            if (pending === transition) done();
        }, PHASE_GAP);
    }''')
    runtime = once(runtime, "g.handle.classList.add('fable-drawer-outside');\n        phase(", "g.handle.classList.add('fable-drawer-side-out');\n        // Flush the initial radius before changing sides.\n        void g.handle.offsetWidth;\n        g.handle.classList.add('fable-drawer-outside');\n        phase(")
    runtime = once(runtime, "[g.handle,shiftKeys(0,g.outside)]],SIDE,'ease-in-out',done);", """[g.handle,shiftKeys(0,g.outside)]],SIDE_OUT,'ease-in-out',()=>{
            g.handle.classList.remove('fable-drawer-side-out');
            afterPhase(done);
        });""")
    runtime = once(runtime, "pending.outsideHandle?.classList.remove('fable-drawer-outside');", "pending.outsideHandle?.classList.remove('fable-drawer-outside','fable-drawer-side-out');")
    runtime = once(runtime, "if (transition.opening) nativeClick(button);\n                    else slide(button,false,()=>nativeClick(button));", "afterPhase(()=>{\n                        if (!button.isConnected) {clearPending();return;}\n                        if (transition.opening) nativeClick(button);\n                        else slide(button,false,()=>nativeClick(button));\n                    });")
    # Hold the finished slide in place before the inward crossing.
    runtime = once(runtime, "edge.remove(); transition.edge=null;\n            if (opening) {", "edge.remove(); transition.edge=null;\n            if (opening) {")
    runtime = once(runtime, "phase([[nav,maskKeys(g,r.width,r.width)],\n                       [handle,shiftKeys(outside,0)]],SIDE,'ease-in-out',()=>{\n                    handle.classList.remove('fable-drawer-outside');\n                    done();\n                });", """afterPhase(()=>phase([[nav,maskKeys(g,r.width,r.width)],
                       [handle,shiftKeys(outside,0)]],SIDE,'ease-in-out',()=>{
                    handle.classList.remove('fable-drawer-outside');
                    done();
                }));""")
    # CSS transitions outrank the existing !important radius/clip declarations.
    # Scope the extra transition to the outward crossing only.
    base = '__HOST__.st-key-creative_workbench __NAV__:has(__COLLAPSE__) __COLLAPSE__.fable-drawer-side-out'
    selectors = [base, base+'::before', base+'::after', base+' button', base+' button::before', base+' button::after', base+' button p']
    extra = '\n'+MARK+'\n'+',\n'.join(selectors)+''' {
    transition: border-radius 320ms ease-in-out, clip-path 320ms ease-in-out !important;
}
'''
    pos = layout.rfind('</style>')
    if pos < 0: raise ValueError('Missing stylesheet end. No files changed.')
    return layout[:pos]+extra+layout[pos:], runtime


def main():
    root = Path.cwd()
    if not (root/JS).is_file(): root = Path(__file__).resolve().parent
    paths = [root/CSS, root/JS]
    originals = [p.read_bytes() for p in paths]
    decoded = tuple(x.decode('utf-8-sig').replace("\r\n", "\n") for x in originals)
    updated = patch(*decoded)
    if decoded == updated:
        print('Already installed.'); return
    backup = root/('creative_drawer_phase_spacing_backup_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    for p in paths:
        dest = backup/p.relative_to(root); dest.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(p,dest)
    try:
        for p,s,raw in zip(paths,updated,originals):
            if b'\r\n' in raw: s = s.replace('\n', '\r\n')
            p.write_bytes(s.encode('utf-8-sig' if raw.startswith(b'\xef\xbb\xbf') else 'utf-8'))
    except Exception:
        for p,raw in zip(paths,originals): p.write_bytes(raw)
        raise
    print('Outward crossing: 320 ms; inward: 220 ms; phase gaps: 80 ms.')
    print('Rotation and frame travel unchanged. Backup:',backup)
    print('Restart Streamlit and refresh browser.')

if __name__ == '__main__': main()
