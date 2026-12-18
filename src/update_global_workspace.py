"""Pilot a reusable workspace layout and collapsible rail in Creative Studio."""
from datetime import datetime
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
UI = Path('src/fable_realm/ui')
PAGE = UI / 'creative_studio_page.py'
STYLES = UI / 'assets/interface/creative_studio/styles.html'
TARS = UI / 'assets/interface/coauthor/layout.html'
MODULE = UI / 'workspace_layout.py'
ASSET = UI / 'assets/interface/workspace/layout.html'

# Opt-in shared component: the caller supplies its own keyed containers.
MODULE_SOURCE = '''"""Shared, opt-in workspace geometry and collapsible panel control."""
import streamlit as st

from ._assets import read_ui_asset


def render_workspace_layout(host, navigation, right, frame, prefix):
    """Use shared geometry with the screen's existing stage bounds."""
    styles = read_ui_asset("workspace/layout.html")
    for placeholder, key in (
        ("__HOST__", host),
        ("__NAV__", navigation),
        ("__RIGHT__", right),
        ("__FRAME__", frame),
        ("__EXPAND__", f"{prefix}_expand"),
        ("__COLLAPSE__", f"{prefix}_collapse"),
    ):
        styles = styles.replace(placeholder, f".st-key-{key}")
    st.html(styles)


def render_sidebar_toggle(prefix):
    """Return the persistent, per-screen collapsed state."""
    state_key = f"{prefix}_collapsed"
    collapsed = bool(st.session_state.get(state_key, False))
    action = "expand" if collapsed else "collapse"
    st.button(
        "»" if collapsed else "«",
        key=f"{prefix}_{action}",
        help="Expand navigation" if collapsed else "Collapse navigation",
        on_click=lambda: st.session_state.update({state_key: not collapsed}),
        use_container_width=True,
    )
    return collapsed
'''

LAYOUT_SOURCE = '''<style>
/* FABLE REALM — GLOBAL WORKSPACE SYSTEM (opt-in). */
__HOST__ {
    --fable-workspace-left-width: clamp(200px, 18%, 280px);
    --fable-workspace-rail-width: 52px;
    --fable-workspace-gap: 16px;
    --fable-workspace-transition: 250ms;
    --fable-workspace-tars-max-width: 42%;
    --fable-workspace-tars-ratio: var(--fable-tars-height-ratio, 1.15);
    --fable-workspace-tars-width: min(
        calc(var(--fable-tars-available-height, 510px) / var(--fable-workspace-tars-ratio)),
        var(--fable-workspace-tars-max-width)
    );
}

/* The existing screen defines its top/bottom and stage width. Only columns
   are controlled here. No content-driven sizing of the TARS column. */
@media (min-width: 1100px) {
    __HOST__ [data-testid="stHorizontalBlock"]:has(__NAV__) {
        display: grid !important;
        grid-template-columns: minmax(0, var(--fable-workspace-left-width))
            minmax(0, 1fr) minmax(0, var(--fable-workspace-tars-width)) !important;
        gap: var(--fable-workspace-gap) !important;
        align-items: start !important;
        transition: grid-template-columns var(--fable-workspace-transition) ease;
    }
    __HOST__ [data-testid="stHorizontalBlock"]:has(__NAV__):has(__EXPAND__) {
        grid-template-columns: minmax(0, var(--fable-workspace-rail-width))
            minmax(0, 1fr) minmax(0, var(--fable-workspace-tars-width)) !important;
    }
}

__HOST__ [data-testid="stHorizontalBlock"]:has(__NAV__)
    > :is([data-testid="stColumn"], [data-testid="column"]) {
    width: 100% !important;
    min-width: 0 !important;
    max-width: none !important;
}

/* On narrow windows use normal page scrolling, with the terminal below. */
@media (max-width: 1099px) {
    __HOST__ [data-testid="stHorizontalBlock"]:has(__NAV__) {
        display: grid !important;
        grid-template-columns: minmax(0, 1fr) !important;
        gap: var(--fable-workspace-gap) !important;
        align-items: start !important;
    }
    __HOST__ [data-testid="stHorizontalBlock"]:has(__NAV__):has(__EXPAND__) {
        grid-template-columns: minmax(0, var(--fable-workspace-rail-width)) minmax(0, 1fr) !important;
    }
    __HOST__ [data-testid="stHorizontalBlock"]:has(__NAV__):has(__EXPAND__)
        > :is([data-testid="stColumn"], [data-testid="column"]):has(__RIGHT__) {
        grid-column: 1 / -1;
    }
    __HOST__ __NAV__ { min-height: 0 !important; }
    __HOST__ __RIGHT__:has(__FRAME__) {
        width: min(100%, calc(var(--fable-tars-available-height, 510px) / var(--fable-workspace-tars-ratio))) !important;
        margin-left: auto !important;
    }
}

/* Actual width is the input to the shared TARS aspect ratio. */
__HOST__ __RIGHT__:has(__FRAME__) { container-type: inline-size; }
__HOST__ __FRAME__ {
    --fable-tars-compact-height: calc(100cqw * var(--fable-workspace-tars-ratio));
    align-self: flex-start !important;
}

/* Toggle uses the existing global gold button theme. Only geometry here. */
__HOST__ __NAV__ :is(__COLLAPSE__, __EXPAND__) {
    width: 38px !important;
    min-width: 0 !important;
    align-self: flex-end !important;
    margin-left: auto !important;
}
__HOST__ __NAV__ :is(__COLLAPSE__, __EXPAND__) button {
    width: 38px !important;
    min-width: 0 !important;
    min-height: 36px !important;
    height: 36px !important;
    padding: 0 !important;
}
__HOST__ __NAV__:has(__EXPAND__) {
    padding: 6px !important;
    overflow-x: hidden !important;
    scrollbar-width: none;
}
__HOST__ __NAV__:has(__EXPAND__) button {
    box-sizing: border-box !important;
    width: 100% !important;
    min-width: 0 !important;
    height: 38px !important;
    min-height: 38px !important;
    max-height: 38px !important;
    padding: 0 !important;
    justify-content: center !important;
}
__HOST__ __NAV__:has(__EXPAND__) button p {
    font-size: 19px !important;
    line-height: 1 !important;
    letter-spacing: 0 !important;
}
__HOST__ __NAV__:has(__EXPAND__) :is(__EXPAND__, [data-testid="stButton"]) {
    width: 100% !important;
    min-width: 0 !important;
}
@media (prefers-reduced-motion: reduce) {
    __HOST__ [data-testid="stHorizontalBlock"]:has(__NAV__) { transition: none !important; }
}
</style>
'''

# Exact prior pilot rules: replace, rather than stack more competing CSS.
OLD_GRID = '''@media (min-width: 1100px) {
    .st-key-creative_workbench
    [data-testid="stHorizontalBlock"]:has(.st-key-creative_navigation) {
        display: grid !important;
        grid-template-columns: minmax(0, 18fr) minmax(0, 52fr)
            minmax(0, var(--fable-tars-share, 30fr)) !important;
        gap: var(--fable-tars-panel-gap, 16px) !important;
        align-items: start !important;
    }
    .st-key-creative_workbench
    [data-testid="stHorizontalBlock"]:has(.st-key-creative_navigation)
    > :is([data-testid="stColumn"], [data-testid="column"]) {
        width: 100% !important;
        min-width: 0 !important;
        max-width: none !important;
    }
}
'''
OLD_COMPACT = '''/* Compact TARS: use the actual width of the right-hand panel. */
.st-key-creative_workbench .st-key-creative_details:has(.st-key-creative_tars_frame) {
    container-type: inline-size;
}
.st-key-creative_workbench .st-key-creative_tars_frame {
    --fable-tars-compact-height: calc(100cqw * var(--fable-tars-height-ratio, 1.15));
    align-self: flex-start !important;
}
'''
COLLAPSED = '''        collapsed = render_sidebar_toggle("creative_sidebar")
        if collapsed:
            icons = {"stories": "▤", "codex": "◇", "library": "▧"}
            for key, label in WORKSPACES.items():
                st.button(
                    icons[key], key=f"creative_nav_{key}",
                    help=label, on_click=select_workspace, args=(key,),
                    use_container_width=True,
                )
            show_details = st.session_state.get("creative_show_details", False)
            st.button(
                "⌨" if show_details else "ⓘ",
                key="creative_right_toggle",
                help="Show TARS" if show_details else "Project Details",
                on_click=lambda: st.session_state.update(creative_show_details=not show_details),
                use_container_width=True,
            )
            return
'''


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f'Unexpected local version: {old[:85]!r}. No files changed.')
    return source.replace(old, new, 1)


def patch_page(source):
    source = replace_once(source, 'from ._assets import read_ui_asset\n',
        'from ._assets import read_ui_asset\nfrom .workspace_layout import render_workspace_layout, render_sidebar_toggle\n')
    marker = '    st.html(styles.replace("</style>", frames + "\\n</style>", 1))\n'
    source = replace_once(source, marker, marker + '''    render_workspace_layout(
        host="creative_workbench", navigation="creative_navigation",
        right="creative_details", frame="creative_tars_frame", prefix="creative_sidebar",
    )
''')
    marker = '    for key in WORKSPACES:\n'
    source = replace_once(source, marker, '''    for key in ("creative_sidebar_expand", "creative_sidebar_collapse"):
        targets.append({"selector": f".st-key-{key} button", "variant": BUTTON_GOLD,
                        "icon": True, "moving_light": False})
''' + marker)
    marker = '    with st.container(key="creative_navigation"):\n'
    source = replace_once(source, marker, marker + COLLAPSED)
    return source


def patch_styles(source):
    if source.count('</style>') != 1:
        raise ValueError('Expected one closing style tag. No files changed.')
    source = replace_once(source, OLD_GRID, '')
    source = replace_once(source, OLD_COMPACT, '')
    return source


def main():
    original = {p: (ROOT / p).read_text(encoding='utf-8-sig') for p in (PAGE, STYLES, TARS)}
    if 'render_workspace_layout(' in original[PAGE]:
        if all((ROOT / p).exists() for p in (MODULE, ASSET)):
            print('Global workspace pilot is already installed.')
            return
        raise ValueError('Partial installation detected. No files changed.')
    if any((ROOT / p).exists() for p in (MODULE, ASSET)):
        raise ValueError('Shared workspace file already exists. No files changed.')
    if '--fable-tars-height-ratio: 1.15;' not in original[TARS]:
        raise ValueError('Install the previous compact TARS layout first. No files changed.')
    updated = {PAGE: patch_page(original[PAGE]), STYLES: patch_styles(original[STYLES]),
               MODULE: MODULE_SOURCE, ASSET: LAYOUT_SOURCE}
    for path in (PAGE, MODULE):
        compile(updated[path], str(path), 'exec')
    backup = ROOT / ('workspace_layout_backup_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    for path in (PAGE, STYLES):
        dest = backup / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / path, dest)
    try:
        for path, content in updated.items():
            (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
            (ROOT / path).write_text(content, encoding='utf-8')
            print('Updated:', path)
    except Exception:
        for path in (PAGE, STYLES):
            shutil.copy2(backup / path, ROOT / path)
        for path in (MODULE, ASSET):
            (ROOT / path).unlink(missing_ok=True)
        raise
    print('Backup:', backup)
    print('Done. Restart Fable Realm. Only Creative Studio opts in.')


if __name__ == '__main__':
    main()
