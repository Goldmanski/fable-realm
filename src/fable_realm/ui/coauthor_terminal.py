"""Co-Author header, message formatting and terminal surfaces."""
from ._assets import read_ui_asset
from .coauthor_developer_tools import can_access_developer_tools, developer_session_message

from html import escape
import re
import streamlit as st
from markdown_it import MarkdownIt
from src.fable_realm.ai.coauthor_personalities import get_personality
from .coauthor_theme import (
    BIOS_ACTIVE_SURFACE,
    BIOS_BACKGROUND,
    BIOS_TABS_BLUE,
    BIOS_TAB_ACTIVE,
    BIOS_TEXT,
    BIOS_TITLE_BLUE,
    COAUTHOR_DESCRIPTION,
    COAUTHOR_FONT,
    COAUTHOR_GLOW,
    COAUTHOR_GREEN,
    GOLD_FRAME_CORNER_SVG,
    gold_frame_corner_css,
)


TERMINAL_CURSOR = '<span class="coop-cursor" aria-hidden="true"></span>'


def _reply_cursor(markup):
    """Keep the resting cursor inside the last paragraph when there is one."""
    markup = markup.rstrip()
    for closing_tag in ("</p>", "</li></ul>", "</li></ol>", "</pre>"):
        if markup.endswith(closing_tag):
            if closing_tag == "</pre>":
                break
            return markup[:-len(closing_tag)] + TERMINAL_CURSOR + closing_tag
    return markup + TERMINAL_CURSOR


_MARKDOWN = MarkdownIt("commonmark", {"html": False, "linkify": False})


# ============================================================
# RENDER ANIMATED LIST ITEM OPEN
# ============================================================

def _render_animated_list_item_open(tokens, index, options, env):
    """Render list markers as text so the typewriter reveals them in order."""
    token = tokens[index]
    if token.info:
        marker = f'{escape(token.info)}. '
    else:
        marker = '• '
    return (
        '<li><span class="fable-coauthor-list-marker" aria-hidden="true">'
        f"{marker}</span>"
    )


_MARKDOWN.renderer.rules['list_item_open'] = _render_animated_list_item_open


# ============================================================
# SAFE CLASSES
# ============================================================

def _safe_classes(value):
    """Keep caller-provided wrapper classes to simple CSS identifiers."""
    if not value:
        return ""
    classes = []
    for token in str(value).split():
        if re.fullmatch(r"[A-Za-z0-9_-]+", token):
            classes.append(token)

    return " ".join(classes)


# ============================================================
# SAFE MESSAGE ID
# ============================================================

def _safe_message_id(value):
    safe = re.sub(r"[^A-Za-z0-9_-]", "-", str(value or "coauthor"))
    return safe[:100] or "coauthor"


# ============================================================
# RENDER COAUTHOR HEADER
# ============================================================

def tars_navigation_button(label, target, command_key):
    return (
        f'<button type="button" data-tars-key="{escape(_safe_message_id(command_key))}" '
        f'data-tars-target="{escape(target)}">{escape(label)}</button>'
    )


def tars_home_panel(heading, message, resume_label, command_key):
    resume = tars_navigation_button(resume_label, "resume", command_key)
    return (
        '<div class="coop-review coop-decision">'
        f'<div class="fable-tars-status">{escape(heading)}</div>'
        f'<div class="coop-decision-content"><span data-tars-copy="saved">{escape(message)}</span></div>'
        '<div class="coop-decision-footer"><nav aria-label="TARS actions">'
        f'{resume}</nav></div></div>'
    )


def render_coauthor_header(
    wrapper_class="",
    right_label=None,
    description=None,
    show_description=True,
    show_bios_tabs=False,
    frame_container_key=None,
    draw_bios_corner=True,
    compact=False,
    breadcrumbs=None,
    home_tabs=(),
    command_key=None,
    context_tabs=(),
):
    """Render the same AI Co-Author heading in any page's existing panel."""
    extra_class = _safe_classes(wrapper_class)
    classes = "fable-coauthor-heading"
    if show_bios_tabs:
        classes += " fable-coauthor-heading--bios"
    if extra_class:
        classes += " " + extra_class

    right_html = ""
    if right_label:
        right_html = (
            '<div class="fable-coauthor-heading-right">'
            + escape(str(right_label))
            + "</div>"
        )

    copy = escape(description or COAUTHOR_DESCRIPTION)
    if show_description:
        copy_html = f'<div class="fable-coauthor-heading-copy">{copy}</div>'
    else:
        copy_html = ''
    if breadcrumbs:
        parts = ['<nav class="fable-coauthor-header-tabs tars-breadcrumbs" aria-label="TARS navigation">']
        for index, (label, target) in enumerate(breadcrumbs):
            if index == len(breadcrumbs) - 1:
                if target in ("home", "record"):
                    parts.append(
                        f'<button type="button" class="is-active" aria-current="page" '
                        f'data-bios-current-tab="{target}" disabled>{escape(label)}</button>'
                    )
                else:
                    parts.append(f'<span class="is-active" aria-current="page">{escape(label)}</span>')
            elif target:
                parts.append(tars_navigation_button(label, target, command_key))
            else:
                parts.append(f'<span>{escape(label)}</span>')
        extra_tabs = context_tabs
        if len(breadcrumbs) == 1:
            extra_tabs = home_tabs
        for label, target in extra_tabs:
            if target:
                parts.append(tars_navigation_button(label, target, command_key))
            else:
                parts.append(f'<span aria-disabled="true">{escape(label)}</span>')
        parts.append('<button type="button" class="bios-toggle" aria-expanded="false">BIOS SETUP</button>')
        user_id = st.session_state.get("account_id")
        if user_id is not None:
            parts.append('<button type="button" data-tars-analytics aria-haspopup="dialog">ANALYTICS</button>')
        if can_access_developer_tools(user_id):
            parts.append('<button type="button" data-tars-dev aria-haspopup="dialog">DEV</button>')
        parts.append('</nav>')
        bios_tabs_html = "".join(parts)
    elif show_bios_tabs:
        bios_tabs_html = '<nav class="fable-coauthor-header-tabs" aria-label="BIOS setup tabs"><span>MAIN</span><span class="is-active">ADVANCED</span><span>SECURITY</span><span>BOOT</span><span class="is-exit">EXIT</span></nav>'
    else:
        bios_tabs_html = ''
    if show_bios_tabs and draw_bios_corner:
        bios_corner_html = GOLD_FRAME_CORNER_SVG.replace('<svg ', '<svg class="fable-coauthor-bios-corner" aria-hidden="true" focusable="false" ', 1)
    else:
        bios_corner_html = ''
    frame_key = _safe_classes(frame_container_key).split()
    frame_styles = ""
    if frame_key:
        frame_selector = f".st-key-{frame_key[0]}"
        if extra_class:
            header_wrapper_match = f':has(.{extra_class.split()[0]})'
        else:
            header_wrapper_match = ''
        frame_styles = read_ui_asset("coauthor/frame.html").format(
                           frame_selector=frame_selector,
                           BIOS_BACKGROUND=BIOS_BACKGROUND,
                           header_wrapper_match=header_wrapper_match,
                           corner=gold_frame_corner_css((frame_selector,), inner_radius=12),
                       )
    compact_styles = ""
    if compact and extra_class:
        compact_styles = (
            f'.{extra_class} .fable-coauthor-header-tabs '
            '{ font-size: 12px; --bios-tab-padding: 10px; }'
        )
    header_html = read_ui_asset("coauthor/header.html").format(
                      frame_styles=frame_styles,
                      BIOS_TEXT=BIOS_TEXT,
                      BIOS_TITLE_BLUE=BIOS_TITLE_BLUE,
                      COAUTHOR_FONT=COAUTHOR_FONT,
                      BIOS_TABS_BLUE=BIOS_TABS_BLUE,
                      BIOS_TAB_ACTIVE=BIOS_TAB_ACTIVE,
                      BIOS_ACTIVE_SURFACE=BIOS_ACTIVE_SURFACE,
                      compact_styles=compact_styles,
                      classes=classes,
                      bios_corner_html=bios_corner_html,
                      title=escape(get_personality().title),
                      bios_tabs_html=bios_tabs_html,
                      copy_html=copy_html,
                      right_html=right_html,
                  )
    # Keep the header and its tabs in the same document as the terminal.
    st.html(header_html)



# ============================================================
# RENDER COAUTHOR SURFACE
# ============================================================

def render_coauthor_surface(
    message,
    message_id,
    *,
    height=370,
    padding_top=19,
    padding_left=17,
    animate=False,
):
    """Render the fixed-size gray response surface used by Blueprint."""
    safe_id = _safe_message_id(message_id)
    root_id = f"fable-coauthor-surface-{safe_id}"
    target_id = f"fable-coauthor-text-{safe_id}"
    safe_message = escape(str(message or ""), quote=True)
    height = max(120, int(height))
    padding_top = max(0, int(padding_top))
    padding_left = max(0, int(padding_left))
    if animate:
        typewriter_attr = 'data-typewriter="true"'
    else:
        typewriter_attr = ''
    # Keep the response as a visible fallback. The typewriter reveals it from
    # the first character when its runtime is ready, but a missed scan must
    # never leave the AI panel blank after the left-side concept has updated.
    visibility = "visible"

    st.html(
        read_ui_asset("coauthor/surface.html").format(
            root_id=root_id,
            height=height,
            BIOS_BACKGROUND=BIOS_BACKGROUND,
            target_id=target_id,
            padding_top=padding_top,
            padding_left=padding_left,
            COAUTHOR_GREEN=COAUTHOR_GREEN,
            COAUTHOR_FONT=COAUTHOR_FONT,
            COAUTHOR_GLOW=COAUTHOR_GLOW,
            visibility=visibility,
            safe_id=safe_id,
            safe_message=safe_message,
            typewriter_attr=typewriter_attr,
        )
    )


# ============================================================
# RENDER COAUTHOR BUBBLE
# ============================================================

def render_coauthor_bubble(
    message,
    message_id,
    *,
    intro_message=None,
    review_panel=None,
    status_text=None,
    animate=False,
    thinking=False,
    thinking_input_length=0,
    min_height=0,
    padding="14px 16px",
    fill_parent=False,
    scrollable=False,
    height=None,
    navigation_receipt="",
):
    """Render a terminal-style response with optional explicit height."""
    safe_id = _safe_message_id(message_id)
    root_id = f"fable-coauthor-bubble-{safe_id}"
    target_id = f"fable-coauthor-text-{safe_id}"
    intro_id = f"{target_id}-intro"
    response_id = f"{target_id}-response"
    source = str(message or "")
    # MarkdownIt keeps headings, emphasis and lists while rejecting raw HTML.
    message_html = _MARKDOWN.render(source).replace(">\n<", "><")
    if source.strip() and not review_panel and not thinking:
        message_html = _reply_cursor(message_html)
    status_html = ""
    developer_message = developer_session_message(st.session_state.get("account_id"))
    if developer_message:
        status_html = (
            '<div class="fable-tars-status" role="status" aria-label="Developer session">'
            f'◈ {escape(developer_message)}</div>'
        )
    if status_text and not review_panel:
        status_html += f'<div class="fable-tars-status">{escape(status_text)}</div>'
    if review_panel:
        # Only the local review renderer supplies HTML. Story fragments are escaped there.
        message_html = read_ui_asset("coauthor/review.html") + review_panel
        animate = False
        intro_message = None
    if animate:
        typewriter_attr = 'data-typewriter="true"'
    else:
        typewriter_attr = ''
    if thinking:
        thinking_attrs = f'data-thinking="true" data-input-length="{max(0, int(thinking_input_length))}"'
    else:
        thinking_attrs = ''
    if intro_message:
        intro_html = (
            f'<div id="{intro_id}" class="fable-coauthor-text fable-coauthor-animated fable-coauthor-system-intro" '
            f'data-message-id="{intro_id}" data-typewriter="true" '
            f'data-typewriter-next="{response_id}" data-typewriter-hold="700" '
            f'style="visibility:hidden">{escape(str(intro_message))}</div>'
        )
        response_html = (
            f'<div id="{response_id}" class="fable-coauthor-text fable-coauthor-animated fable-coauthor-response" '
            f'data-message-id="{response_id}" style="visibility:hidden">'
            f"{message_html}</div>"
        )
        target_class = "fable-coauthor-content"
        target_attrs = ""
        visibility = "visible"
        target_html = intro_html + response_html
    else:
        target_class = "fable-coauthor-text fable-coauthor-animated fable-coauthor-response"
        target_attrs = f'data-message-id="{safe_id}" {typewriter_attr} {thinking_attrs}'
        if animate:
            visibility = 'hidden'
        else:
            visibility = 'visible'
        target_html = message_html
    min_height = max(0, int(min_height))
    if fill_parent:
        fill_parent_css = 'height: 100% !important;min-height: 0 !important;max-height: 100% !important;'
    else:
        fill_parent_css = ''
    if scrollable:
        scroll_css = 'overflow-x: hidden !important;overflow-y: auto !important;'
    else:
        scroll_css = 'overflow: visible !important;'
    if height:
        height_css = f'height: {height} !important;min-height: {height} !important;max-height: {height} !important;'
    else:
        height_css = ''

    st.html(
        read_ui_asset("coauthor/bubble.html").format(
            root_id=root_id,
            navigation_receipt=escape(navigation_receipt),
            fill_parent_css=fill_parent_css,
            scroll_css=scroll_css,
            min_height=min_height,
            height_css=height_css,
            padding=padding,
            BIOS_BACKGROUND=BIOS_BACKGROUND,
            target_id=target_id,
            COAUTHOR_GREEN=COAUTHOR_GREEN,
            COAUTHOR_FONT=COAUTHOR_FONT,
            COAUTHOR_GLOW=COAUTHOR_GLOW,
            visibility=visibility,
            intro_id=intro_id,
            target_class=target_class,
            target_attrs=target_attrs,
            target_html=target_html,
            status_html=status_html,
        )
    )


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Display a message containing <map> and an ampersand.
# 2. Verify both are visible as text and the header still fits the panel.
