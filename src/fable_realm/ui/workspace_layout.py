"""Shared, opt-in workspace geometry and collapsible panel control."""
import streamlit as st

from ._assets import read_ui_asset


DRAWER_HANDLE_VARIANTS = {
    "workspace": {
        "orientation": "horizontal",
        "palette": "blue",
        "expand_label": "»",
        "collapse_label": "«",
    },
    "workflow": {
        "orientation": "vertical",
        "palette": "gold",
        "expand_label": "⌄",
        "collapse_label": "⌃",
    },
}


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


def render_drawer_toggle(prefix, variant="workspace"):
    """Render a drawer toggle and return its collapsed state."""
    config = DRAWER_HANDLE_VARIANTS[variant]
    state_key = f"{prefix}_drawer_closed"
    collapsed = bool(st.session_state.get(state_key, True))
    action = "expand" if collapsed else "collapse"
    label = config["expand_label"] if collapsed else config["collapse_label"]
    if prefix == "creative_sidebar":
        help_text = None
    elif variant == "workflow":
        help_text = "Show workflow progress" if collapsed else "Hide workflow progress"
    else:
        help_text = "Show workspace navigation" if collapsed else "Hide workspace navigation"

    st.button(
        label,
        key=f"{prefix}_{action}",
        help=help_text,
        on_click=lambda: st.session_state.update({state_key: not collapsed}),
        use_container_width=True,
    )
    return collapsed


def render_sidebar_toggle(prefix):
    """Preserve compatibility with existing workspace screens."""
    return render_drawer_toggle(prefix, variant="workspace")


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    workspace = DRAWER_HANDLE_VARIANTS["workspace"]
    workflow = DRAWER_HANDLE_VARIANTS["workflow"]
    assert workspace["orientation"] == "horizontal"
    assert workspace["palette"] == "blue"
    assert workflow["orientation"] == "vertical"
    assert workflow["palette"] == "gold"
    print("DRAWER HANDLE VARIANTS PASSED")
