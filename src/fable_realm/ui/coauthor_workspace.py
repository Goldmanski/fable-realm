"""Co-Author message and command workspace."""
from ._assets import read_ui_asset

import streamlit as st

from .coauthor_setup import render_setup_bridge
from .coauthor_theme import (
    COAUTHOR_STARTUP_MESSAGE,
    BIOS_ACTIVE_SURFACE,
    BIOS_BACKGROUND,
    BIOS_BORDER,
    BIOS_MUTED,
    BIOS_SURFACE,
    BIOS_TABS_BLUE,
    BIOS_TEXT,
    COAUTHOR_FONT,
    COAUTHOR_GREEN,
    USER_TERMINAL_TEXT,
)
from .coauthor_terminal import (
    _safe_message_id,
    render_coauthor_bubble,
)
from .coauthor_runtime import (
    render_coauthor_typewriter_runtime,
)


# ============================================================
# RENDER COAUTHOR WORKSPACE
# ============================================================

def render_coauthor_workspace(
    message,
    message_id,
    *,
    intro_message=None,
    command_key=None,
    command_placeholder="message input >_",
    command_label="USER INPUT TERMINAL · REV 1.0",
    submit_label="SEND  ↵",
    animate=False,
    thinking=False,
    thinking_message=None,
    min_height=0,
    workspace_height=None,
    command_height=86,
    review_panel=None,
    status_text=None,
    immediate_command=None,
    compact=False,
    frame_mode="default",
    workspace_id=None,
):
    """Render the AI and user windows in a 2:1 content-height ratio.

    The Concept page positions the workspace between the header and the
    bottom edge of the conversation card. When workspace_height is None,
    this function leaves the absolute dimensions to that parent.
    """
    safe_id = _safe_message_id(message_id)
    safe_command_key = _safe_message_id(command_key or f"{safe_id}-command")

    if workspace_id:
        layout_id = _safe_message_id(workspace_id)
    else:
        layout_id = safe_command_key if command_key else safe_id
    workspace_key = f"fable-coauthor-workspace-{layout_id}"
    ai_heading_class = f"{workspace_key}-ai-heading"
    user_heading_class = f"{workspace_key}-user-heading"
    user_heading_labels_class = f"{workspace_key}-user-heading-labels"
    channel_meta_class = f"{workspace_key}-channel-meta"
    mic_button_class = f"{workspace_key}-mic-button"
    mic_icon_class = f"{workspace_key}-mic-icon"
    mic_content_class = f"{workspace_key}-mic-content"
    input_panel_key = f"fable-coauthor-input-panel-{safe_command_key}"
    form_key = f"fable-coauthor-form-{safe_command_key}"
    input_key = f"fable-coauthor-user-input-{safe_command_key}"
    submitted_key = f"fable-coauthor-submitted-{safe_command_key}"
    if safe_command_key == "concept":
        generation_key = "concept_input_generation"
        failed_draft = st.session_state.pop("concept_submission_draft", "")
        if failed_draft:
            st.session_state[generation_key] = st.session_state.get(generation_key, 0) + 1
        input_key += "-" + str(st.session_state.get(generation_key, 0))
        if failed_draft:
            st.session_state[input_key] = failed_draft
    receipt_key = f"fable-coauthor-navigation-receipt-{safe_command_key}"
    ticket_key = f"fable-coauthor-navigation-ticket-{safe_command_key}"
    output_id = f"fable-coauthor-bubble-{safe_id}-output"

    # Older screen callers still pass the generic chat placeholder explicitly.
    # Replace it with BIOS-style copy while preserving custom text.
    if str(command_placeholder or "").strip().casefold() in {
        "",
        "write your message...",
        "write your message…",
    }:
        command_placeholder = "message input >_"

    # Concept's positioned parent supplies the workspace bounds with insets.
    if workspace_height is None:
        workspace_sizing_css = (
            "width: auto !important;"
            "height: auto !important;"
            "min-width: 0 !important;"
            "min-height: 0 !important;"
            "max-width: none !important;"
            "max-height: none !important;"
        )
    elif workspace_height == "fill":
        workspace_sizing_css = (
            "width: auto !important;"
            "height: 100% !important;"
            "min-width: 0 !important;"
            "min-height: 0 !important;"
            "max-width: none !important;"
            "max-height: 100% !important;"
        )
    else:
        workspace_height = max(360, int(workspace_height))
        workspace_sizing_css = (
            "width: auto !important;"
            f"height: {workspace_height}px !important;"
            "min-width: 0 !important;"
            f"min-height: {workspace_height}px !important;"
            "max-width: none !important;"
            f"max-height: {workspace_height}px !important;"
        )
    user_min_height = min(120, max(64, int(command_height)))
    if frame_mode == "none":
        workspace_frame_css = "border: 0 !important; background: transparent !important;"
    elif frame_mode == "concept" or (frame_mode == "default" and safe_id.startswith("concept-")):
        workspace_frame_css = f"border: 0 !important; background: {BIOS_BACKGROUND} !important;"
    else:
        workspace_frame_css = f"border: 1px solid {BIOS_BORDER} !important; background: {BIOS_BACKGROUND} !important;"
    if compact:
        workspace_padding = '14px 8px 8px'
    else:
        workspace_padding = '23px 9px 9px'
    workspace_compact_css = ""
    if compact:
        workspace_compact_css = f"""
        .{ai_heading_class}, .{user_heading_class} {{ font-size: 12px !important; }}
        .{mic_button_class} {{ padding-right: 6px !important; padding-left: 6px !important; font-size: 12px !important; }}
        .{mic_content_class} {{ gap: 5px !important; }}
        """

    st.html(
        read_ui_asset("coauthor/workspace.html").format(
            workspace_key=workspace_key,
            workspace_sizing_css=workspace_sizing_css,
            ai_heading_class=ai_heading_class,
            user_heading_class=user_heading_class,
            USER_TERMINAL_TEXT=USER_TERMINAL_TEXT,
            COAUTHOR_FONT=COAUTHOR_FONT,
            COAUTHOR_GREEN=COAUTHOR_GREEN,
            channel_meta_class=channel_meta_class,
            user_min_height=user_min_height,
            workspace_padding=workspace_padding,
            workspace_frame_css=workspace_frame_css,
            user_heading_labels_class=user_heading_labels_class,
            mic_button_class=mic_button_class,
            BIOS_TABS_BLUE=BIOS_TABS_BLUE,
            BIOS_TEXT=BIOS_TEXT,
            mic_content_class=mic_content_class,
            mic_icon_class=mic_icon_class,
            BIOS_ACTIVE_SURFACE=BIOS_ACTIVE_SURFACE,
            output_id=output_id,
            BIOS_BORDER=BIOS_BORDER,
            BIOS_BACKGROUND=BIOS_BACKGROUND,
            input_panel_key=input_panel_key,
            input_key=input_key,
            BIOS_SURFACE=BIOS_SURFACE,
            BIOS_MUTED=BIOS_MUTED,
            workspace_compact_css=workspace_compact_css,
        ),
    )

    pending_command = str(
        st.session_state.get(submitted_key, "") or ""
    ).strip()
    command_needs_thinking = bool(pending_command)
    if pending_command and immediate_command is not None:
        command_needs_thinking = immediate_command(pending_command) is None
    is_thinking = command_needs_thinking or bool(thinking)
    if command_needs_thinking:
        message = "FABLE REALM // STORY COMPILER v1.4"
    elif thinking:
        message = str(thinking_message or "FABLE REALM // STORY COMPILER v1.4")

    # Boot once per screen, even when the author changes scene or section.
    screen = safe_command_key.split("-")[0]
    boot_key = "coauthor_booted_" + screen
    if not is_thinking and not review_panel and screen in ("concept", "studio", "blueprint"):
        if not st.session_state.get(boot_key):
            intro_message = COAUTHOR_STARTUP_MESSAGE
        st.session_state[boot_key] = True
    if is_thinking:
        review_panel = None
        intro_message = None

    submitted_command = None
    with st.container(key=workspace_key):
        st.html(
            f"""
            <div class="{ai_heading_class}" aria-label="AI OUTPUT // BIOS CH_01">
                <span>AI OUTPUT</span>
                <span class="{channel_meta_class}">BIOS // CH_01</span>
            </div>
            """
        )

        render_coauthor_bubble(
            message,
            message_id=f"{safe_id}-output",
            intro_message=intro_message,
            review_panel=review_panel,
            status_text=status_text,
            animate=animate and not is_thinking,
            thinking=is_thinking,
            thinking_input_length=len(pending_command),
            min_height=min_height,
            padding="14px 16px",
            fill_parent=True,
            scrollable=True,
            navigation_receipt=st.session_state.get(receipt_key, ""),
        )

        st.html(
            f"""
            <div class="{user_heading_class}" aria-label="USER MESSAGE // BIOS CH_02">
                <span class="{user_heading_labels_class}">
                    <span>USER MESSAGE</span>
                    <span class="{channel_meta_class}">BIOS // CH_02</span>
                </span>
                <button class="{mic_button_class}" type="button" aria-disabled="true"
                        aria-label="Microphone status: ready; voice input is not connected">
                    <span class="{mic_content_class}">
                        <span class="{mic_icon_class}" aria-hidden="true"></span>
                        <span>MIC // READY</span>
                    </span>
                </button>
            </div>
            """
        )

        # Enter submits the draft; Shift+Enter remains available for new lines.
        def _submit_user_message():
            command_value = str(
                st.session_state.get(input_key, "")
            ).strip()
            if command_value.startswith("@tars-nav:"):
                ticket, _, command = command_value.removeprefix("@tars-nav:").partition(":")
                if command and len(ticket) == 32 and all(char in "0123456789abcdef" for char in ticket):
                    st.session_state[ticket_key] = ticket
                    command_value = command
            if safe_command_key == "concept":
                target = command_value.removeprefix("@tars:")
                browse = command_value.startswith("@tars:") and (
                    target in {"home", "record", "element", "resume", "review", "affected", "review-item", "full"}
                    or target.startswith("outline-")
                )
                if browse:
                    # Navigation handles the command on one run and renders its result on the next.
                    st.session_state["concept_navigation_reads"] = 2
                else:
                    st.session_state.pop("concept_navigation_reads", None)
            if command_value:
                st.session_state[submitted_key] = command_value
            st.session_state[input_key] = ""

        with st.container(key=input_panel_key):
            with st.form(
                key=form_key,
                clear_on_submit=True,
                enter_to_submit=False,
                border=False,
            ):
                st.text_area(
                    command_label,
                    placeholder=command_placeholder,
                    label_visibility="collapsed",
                    key=input_key,
                    height=max(64, int(command_height)),
                )
                st.form_submit_button(
                    submit_label,
                    on_click=_submit_user_message,
                    type="secondary",
                )

    submitted_command = st.session_state.pop(submitted_key, None)
    ticket = st.session_state.pop(ticket_key, "")
    if ticket:
        # Only the next render may acknowledge this command. This render
        # still contains the outgoing view, which the caller now replaces.
        st.session_state[receipt_key] = ticket

    render_setup_bridge()
    render_coauthor_typewriter_runtime()
    return submitted_command


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Type two lines using Shift+Enter and submit with Enter.
# 2. Check for a single response and an empty input afterwards.
