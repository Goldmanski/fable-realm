"""Shared, opt-in workspace geometry and collapsible panel control."""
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
    state_key = f"{prefix}_drawer_closed"
    collapsed = bool(st.session_state.get(state_key, True))
    action = "expand" if collapsed else "collapse"
    st.button(
        "»" if collapsed else "«",
        key=f"{prefix}_{action}",
        help=None if prefix == "creative_sidebar" and collapsed else ("Show workspace navigation" if collapsed else "Hide workspace navigation"),
        on_click=lambda: st.session_state.update({state_key: not collapsed}),
        use_container_width=True,
    )
    return collapsed
