"""Shared AI Co-Author presentation for Concept, Blueprint and Studio.

This module owns the common Co-Author header, terminal-style response surfaces,
and the irregular typewriter animation. Page modules provide only message data
and their existing conversation/business logic.
"""

from html import escape
import base64
import re

import streamlit as st
import streamlit.components.v1 as components
from markdown_it import MarkdownIt


COAUTHOR_GREEN = "#59B96D"
COAUTHOR_GLOW = (
    "0 0 1px rgba(145,224,158,.38), "
    "0 0 4px rgba(74,190,103,.18)"
)
USER_TERMINAL_TEXT = "#A6ADB7"
BIOS_BACKGROUND = "#252630"
BIOS_SURFACE = "#252630"
BIOS_DARK_SURFACE = "#161A20"
BIOS_ACTIVE_SURFACE = "#454B54"
BIOS_BORDER = "#5A6069"
BIOS_TITLE_BLUE = "#0B126C"
BIOS_TABS_BLUE = "#101760"
BIOS_TAB_ACTIVE = BIOS_SURFACE
BIOS_TEXT = "#A6ADB7"
BIOS_MUTED = "#7F8998"
COAUTHOR_DESCRIPTION = "SYSTEM READY // ENTER STORY DATA TO CONTINUE..."
GOLD_FRAME_CORNER_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 18 18">'
    '<defs><linearGradient id="fable-gold-frame-corner" '
    'gradientUnits="userSpaceOnUse" x1="18" y1="1" x2="1" y2="18">'
    '<stop offset="0%" stop-color="#D6B77E" stop-opacity=".76"/>'
    '<stop offset="14.7%" stop-color="#D6B77E" stop-opacity=".88"/>'
    '<stop offset="30%" stop-color="#D6B77E" stop-opacity=".95"/>'
    '<stop offset="50%" stop-color="#D6B77E" stop-opacity=".98"/>'
    '<stop offset="70%" stop-color="#D6B77E" stop-opacity=".95"/>'
    '<stop offset="85.3%" stop-color="#D6B77E" stop-opacity=".88"/>'
    '<stop offset="100%" stop-color="#D6B77E" stop-opacity=".88"/>'
    '</linearGradient></defs>'
    '<path d="M18 1 H13 A12 12 0 0 0 1 13 V18" fill="none" '
    'stroke="url(#fable-gold-frame-corner)" stroke-width="2.5" '
    'stroke-linecap="butt" stroke-linejoin="round"/>'
    '</svg>'
)
GOLD_FRAME_CORNER_DATA_URI = (
    "url('data:image/svg+xml;base64,"
    + base64.b64encode(GOLD_FRAME_CORNER_SVG.encode("utf-8")).decode("ascii")
    + "')"
)
COAUTHOR_STARTUP_MESSAGE = (
    "fable realm // ai core boot\n"
    "$ core.load --profile=co-author\n"
    "[ok] story context attached\n"
    "[ok] narrative engine online\n"
    "[ready] preparing welcome message..."
)
COAUTHOR_FONT = '"Fixedsys", "Terminal", "Lucida Console", monospace'

_MARKDOWN = MarkdownIt("commonmark", {"html": False, "linkify": False})


def gold_frame_corner_css(selectors, inner_radius=12):
    """Return the shared gold gradient corner treatment for outer UI frames."""
    selectors = tuple(selectors)
    base_selectors = ",\n".join(selectors)
    before_selectors = ",\n".join(f"{selector}::before" for selector in selectors)
    after_selectors = ",\n".join(f"{selector}::after" for selector in selectors)
    return f"""
    {base_selectors} {{
        isolation: isolate !important;
    }}
    {before_selectors} {{
        content: "" !important;
        position: absolute !important;
        inset: 0 !important;
        width: auto !important;
        height: auto !important;
        box-sizing: border-box !important;
        border: 0 !important;
        border-radius: {int(inner_radius)}px !important;
        background:
            {GOLD_FRAME_CORNER_DATA_URI} left top / 18px 18px no-repeat,
            linear-gradient(180deg,transparent 0,transparent 18px,rgba(214,183,126,.88) 18px,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%) left top / 2px 100% no-repeat !important;
        pointer-events: none !important;
        z-index: 2 !important;
    }}
    {after_selectors} {{
        content: "" !important;
        position: absolute !important;
        inset: 0 !important;
        width: auto !important;
        height: auto !important;
        border-radius: {int(inner_radius)}px !important;
        background: linear-gradient(90deg,transparent 0,transparent 18px,rgba(214,183,126,.76) 18px,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%) left top / 100% 2px no-repeat !important;
        pointer-events: none !important;
        z-index: 1 !important;
    }}
    """


def _render_animated_list_item_open(tokens, index, options, env):
    """Render list markers as text so the typewriter reveals them in order."""
    token = tokens[index]
    marker = f"{escape(token.info)}. " if token.info else "• "
    return (
        '<li><span class="fable-coauthor-list-marker" aria-hidden="true">'
        f"{marker}</span>"
    )


_MARKDOWN.renderer.rules["list_item_open"] = _render_animated_list_item_open


def _safe_classes(value):
    """Keep caller-provided wrapper classes to simple CSS identifiers."""
    if not value:
        return ""
    return " ".join(
        token for token in str(value).split()
        if re.fullmatch(r"[A-Za-z0-9_-]+", token)
    )


def _safe_message_id(value):
    safe = re.sub(r"[^A-Za-z0-9_-]", "-", str(value or "coauthor"))
    return safe[:100] or "coauthor"


def render_coauthor_header(
    wrapper_class="",
    right_label=None,
    description=None,
    show_description=True,
    show_bios_tabs=False,
    frame_container_key=None,
    draw_bios_corner=True,
    compact=False,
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
    copy_html = (
        f'<div class="fable-coauthor-heading-copy">{copy}</div>'
        if show_description
        else ""
    )
    bios_tabs_html = (
        '<nav class="fable-coauthor-header-tabs" aria-label="BIOS setup tabs">'
        '<span>MAIN</span><span class="is-active">ADVANCED</span>'
        '<span>SECURITY</span><span>BOOT</span><span class="is-exit">EXIT</span>'
        '</nav>'
        if show_bios_tabs
        else ""
    )
    bios_corner_html = (
        GOLD_FRAME_CORNER_SVG.replace(
            "<svg ",
            '<svg class="fable-coauthor-bios-corner" aria-hidden="true" focusable="false" ',
            1,
        )
        if show_bios_tabs and draw_bios_corner
        else ""
    )
    frame_key = _safe_classes(frame_container_key).split()
    frame_styles = ""
    if frame_key:
        frame_selector = f".st-key-{frame_key[0]}"
        header_wrapper_match = (
            f":has(.{extra_class.split()[0]})" if extra_class else ""
        )
        frame_styles = f"""
        {frame_selector} {{
            position: relative !important;
            display: flex !important;
            flex-direction: column !important;
            width: 100% !important;
            min-width: 0 !important;
            box-sizing: border-box !important;
            padding: 0 !important;
            border: 1px solid rgba(184,154,98,.28) !important;
            border-radius: 13px !important;
            background: {BIOS_BACKGROUND} !important;
            overflow: hidden !important;
        }}
        {frame_selector} > [data-testid="stVerticalBlock"] {{
            display: flex !important;
            flex-direction: column !important;
            width: 100% !important;
            height: 100% !important;
            min-width: 0 !important;
            min-height: 0 !important;
            max-height: 100% !important;
            flex: 1 1 auto !important;
            align-items: stretch !important;
            gap: 0 !important;
            padding: 0 !important;
            margin: 0 !important;
            overflow: hidden !important;
        }}
        {frame_selector} > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] {{
            width: 100% !important;
            min-width: 0 !important;
            min-height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
        }}
        {frame_selector} > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]{header_wrapper_match} {{
            flex: 0 0 62px !important;
            height: 62px !important;
            max-height: 62px !important;
        }}
        {frame_selector} > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has([class*="st-key-fable-coauthor-workspace-"]) {{
            display: flex !important;
            flex: 1 1 0% !important;
            height: 0 !important;
            min-height: 0 !important;
            max-height: none !important;
            box-sizing: border-box !important;
            overflow: hidden !important;
        }}
        {frame_selector} [class*="st-key-fable-coauthor-workspace-"] {{
            height: 100% !important;
            min-height: 0 !important;
            max-height: 100% !important;
        }}
        {gold_frame_corner_css((frame_selector,), inner_radius=12)}
        """
    header_html = f"""
        <style>
        {frame_styles}
        .fable-coauthor-heading {{
            display: flex;
            flex-direction: column;
            gap: 7px;
            padding: 8px 10px 0;
        }}
        .fable-coauthor-heading-main {{
            width: 100%;
        }}
        .fable-coauthor-heading--bios {{
            gap: 0;
            position: relative;
            width: 100%;
            height: 62px;
            min-height: 62px;
            box-sizing: border-box;
            min-width: 0;
            margin: 0;
            padding: 0;
            /* The conversation card owns the rounded clipping and frame. */
            border-radius: 0;
            overflow: hidden;
        }}
        .fable-coauthor-bios-corner {{
            position: absolute;
            top: 0;
            left: 0;
            width: 18px;
            height: 18px;
            display: block;
            pointer-events: none;
            z-index: 2;
        }}
        .fable-coauthor-heading-title {{
            box-sizing: border-box;
            display: flex;
            align-items: center;
            justify-content: center;
            width: 100%;
            height: 35px;
            min-height: 35px;
            padding: 0 12px;
            color: {BIOS_TEXT};
            background: linear-gradient(90deg, {BIOS_TITLE_BLUE}, #1828B0 50%, {BIOS_TITLE_BLUE});
            border: 0;
            text-align: center;
            font: 16px/1.2 {COAUTHOR_FONT};
            font-weight: 400;
            letter-spacing: 0;
            text-shadow: 0 1px 0 rgba(0,0,24,.7);
            margin: 0;
            flex: 0 0 35px;
        }}
        .fable-coauthor-header-tabs {{
            display: flex;
            align-items: stretch;
            width: 100%;
            height: 27px;
            min-height: 27px;
            box-sizing: border-box;
            overflow: hidden;
            border-bottom: 0;
            background: {BIOS_TABS_BLUE};
            color: {BIOS_TEXT};
            font: 14px/1 {COAUTHOR_FONT};
            white-space: nowrap;
            flex: 0 0 27px;
        }}
        .fable-coauthor-header-tabs span {{
            display: flex;
            align-items: center;
            padding: 0 13px;
            border: 1px solid transparent;
            border-bottom: 0;
        }}
        .fable-coauthor-header-tabs .is-active {{
            color: {BIOS_TEXT};
            border-color: transparent;
            background: {BIOS_TAB_ACTIVE};
        }}
        .fable-coauthor-header-tabs .is-exit {{
            margin-left: 0;
            opacity: 1;
        }}
        .fable-coauthor-heading-copy {{
            margin: 0;
            box-sizing: border-box;
            width: 100%;
            min-height: 27px;
            padding: 5px 9px;
            border-left: 0;
            background: #252630;
            color: #A6ADB7;
            font: 15px/1.35 {COAUTHOR_FONT};
            letter-spacing: 0;
        }}
        .fable-coauthor-heading-right {{
            color: #A6ADB7;
            font: 12px/1.2 {COAUTHOR_FONT};
            letter-spacing: 1.1px;
            white-space: nowrap;
        }}
        {f'.{extra_class} .fable-coauthor-header-tabs {{ font-size: 12px; }} .{extra_class} .fable-coauthor-header-tabs span {{ padding-right: 5px; padding-left: 5px; }}' if compact and extra_class else ''}
        </style>
        <div class="{classes}">
            <div class="fable-coauthor-heading-main">
                {bios_corner_html}
                <div class="fable-coauthor-heading-title">AI CO-AUTHOR</div>
                {bios_tabs_html}
                {copy_html}
            </div>
            {right_html}
        </div>
        """
    if show_bios_tabs:
        # Keep the BIOS header in the page DOM. An iframe can paint over the
        # conversation card's frame and make its top-left edge look broken.
        # Remove Python's multiline-string indentation from every line;
        # otherwise Streamlit Markdown can treat the HTML as a code block.
        header_html = "\n".join(line.lstrip() for line in header_html.splitlines())
        st.markdown(header_html, unsafe_allow_html=True)
    else:
        st.html(header_html)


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
    typewriter_attr = 'data-typewriter="true"' if animate else ""
    # Keep the response as a visible fallback. The typewriter reveals it from
    # the first character when its runtime is ready, but a missed scan must
    # never leave the AI panel blank after the left-side concept has updated.
    visibility = "visible"

    st.html(
        f"""
        <style>
        #{root_id} {{
            position: relative !important;
            display: block !important;
            box-sizing: border-box !important;
            width: 100% !important;
            height: {height}px !important;
            min-height: {height}px !important;
            max-height: {height}px !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
            border: 0 !important;
            border-radius: 8px !important;
            background: {BIOS_BACKGROUND} !important;
            text-align: left !important;
        }}
        #{target_id} {{
            position: absolute !important;
            top: {padding_top}px !important;
            left: {padding_left}px !important;
            right: {padding_left}px !important;
            display: block !important;
            width: auto !important;
            margin: 0 !important;
            padding: 0 !important;
            color: {COAUTHOR_GREEN} !important;
            font-family: {COAUTHOR_FONT} !important;
            font-size: 13px !important;
            font-weight: 500 !important;
            line-height: 1.8 !important;
            letter-spacing: .12px !important;
            white-space: pre-wrap !important;
            overflow-wrap: anywhere !important;
            text-align: left !important;
            text-indent: 0 !important;
            text-shadow: {COAUTHOR_GLOW};
            visibility: {visibility};
        }}
        #{target_id} .fable-coauthor-cursor {{
            position: absolute;
            display: inline-block;
            left: 0;
            top: 0;
            margin: 0;
            pointer-events: none;
            color: {COAUTHOR_GREEN};
            font: 700 13px/1 {COAUTHOR_FONT};
            text-shadow: {COAUTHOR_GLOW};
            animation: fable-coauthor-cursor-blink 1.05s steps(2, start) infinite;
        }}
        @keyframes fable-coauthor-cursor-blink {{
            0%, 100% {{ opacity: 1; }}
            50% {{ opacity: 0; }}
        }}
        @media (prefers-reduced-motion: reduce) {{
            #{target_id} .fable-coauthor-cursor {{ animation: none; opacity: 1; }}
        }}
        </style>
        <div id="{root_id}" class="fable-coauthor-surface">
            <div id="{target_id}" class="fable-coauthor-text fable-coauthor-animated"
                 data-message-id="{safe_id}" aria-label="{safe_message}" {typewriter_attr}>{safe_message}</div>
        </div>
        """
    )


def render_coauthor_bubble(
    message,
    message_id,
    *,
    intro_message=None,
    animate=False,
    thinking=False,
    thinking_input_length=0,
    min_height=0,
    padding="14px 16px",
    fill_parent=False,
    scrollable=False,
    height=None,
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
    typewriter_attr = 'data-typewriter="true"' if animate else ""
    thinking_attrs = (
        f'data-thinking="true" data-input-length="{max(0, int(thinking_input_length))}"'
        if thinking else ""
    )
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
        visibility = "hidden" if animate else "visible"
        target_html = message_html
    min_height = max(0, int(min_height))
    fill_parent_css = (
        "height: 100% !important;"
        "min-height: 0 !important;"
        "max-height: 100% !important;"
        if fill_parent else ""
    )
    scroll_css = (
        "overflow-x: hidden !important;"
        "overflow-y: auto !important;"
        if scrollable else "overflow: visible !important;"
    )
    height_css = (
        f"height: {height} !important;"
        f"min-height: {height} !important;"
        f"max-height: {height} !important;"
        if height else ""
    )

    st.html(
        f"""
        <style>
        #{root_id} {{
            display: block !important;
            box-sizing: border-box !important;
            width: 100% !important;
            {fill_parent_css}
            {scroll_css}
            min-height: {min_height}px !important;
            {height_css}
            margin: 0 !important;
            padding: {padding} !important;
            overflow-wrap: anywhere !important;
            border: 0 !important;
            border-radius: 8px !important;
            background: {BIOS_BACKGROUND} !important;
        }}
        #{target_id} {{
            position: relative !important;
            display: block !important;
            margin: 0 !important;
            padding: 0 !important;
            color: {COAUTHOR_GREEN} !important;
            font-family: {COAUTHOR_FONT} !important;
            font-size: 13px !important;
            font-weight: 500 !important;
            line-height: 1.8 !important;
            letter-spacing: .12px !important;
            overflow-wrap: anywhere !important;
            text-align: left !important;
            text-shadow: {COAUTHOR_GLOW};
            visibility: {visibility};
        }}
        #{target_id}, #{target_id} * {{
            color: {COAUTHOR_GREEN} !important;
            font-family: {COAUTHOR_FONT} !important;
            text-shadow: {COAUTHOR_GLOW};
        }}
        #{target_id} .fable-coauthor-system-intro {{
            margin: 0 0 10px !important;
            transition: opacity .18s linear !important;
            white-space: pre-wrap !important;
        }}
        #{intro_id}.fable-coauthor-system-intro--leaving {{ opacity: 0 !important; }}
        #{target_id} p {{ margin: 0 0 10px !important; font-size: 13px !important; line-height: 1.8 !important; }}
        #{target_id} p:last-child {{ margin-bottom: 0 !important; }}
        #{target_id} h1, #{target_id} h2, #{target_id} h3 {{
            margin: 0 0 9px !important;
            font-size: 13px !important;
            line-height: 1.8 !important;
            font-weight: 700 !important;
        }}
        #{target_id} ul, #{target_id} ol {{
            margin: 5px 0 10px !important;
            padding-left: 22px !important;
            list-style: none !important;
        }}
        #{target_id} li {{ margin: 0 0 4px !important; padding-left: 2px !important; font-size: 13px !important; line-height: 1.8 !important; }}
        #{target_id} pre, #{target_id} code {{ font-family: {COAUTHOR_FONT} !important; font-size: 12px !important; }}
        #{target_id} .fable-coauthor-cursor {{
            position: absolute;
            display: inline-block;
            left: 0;
            top: 0;
            margin: 0;
            pointer-events: none;
            color: {COAUTHOR_GREEN};
            font: 700 13px/1 {COAUTHOR_FONT};
            text-shadow: {COAUTHOR_GLOW};
            animation: fable-coauthor-cursor-blink 1.05s steps(2, start) infinite;
        }}
        @keyframes fable-coauthor-cursor-blink {{
            0%, 100% {{ opacity: 1; }}
            50% {{ opacity: 0; }}
        }}
        @media (prefers-reduced-motion: reduce) {{
            #{target_id} .fable-coauthor-cursor {{ animation: none; opacity: 1; }}
        }}
        </style>
        <div id="{root_id}" class="fable-coauthor-bubble">
            <div id="{target_id}" class="{target_class}" {target_attrs} style="visibility:{visibility}">
                {target_html}
            </div>
        </div>
        """
    )


def render_workflow_progress_palette():
    """Match workflow upcoming arrows to the BIOS blue across app pages."""
    script = r"""
    <script>
    (() => {
      const appDocument = (() => {
        try { return window.parent.document; }
        catch (error) { return document; }
      })();
      const appWindow = appDocument.defaultView || window;
      const styleId = 'fable-workflow-palette-style';
      let style = appDocument.getElementById(styleId);
      if (!style) {
        style = appDocument.createElement('style');
        style.id = styleId;
        appDocument.head.appendChild(style);
      }
      style.textContent = `
        .fable-workflow-progress .fable-workflow-upcoming-arrow {
          color: #2638CC !important;
          -webkit-text-fill-color: #2638CC !important;
        }
        .fable-workflow-progress .fable-workflow-completed-check,
        .fable-workflow-progress .fable-workflow-completed-check-pseudo::before,
        .fable-workflow-progress .fable-workflow-completed-check-pseudo::after {
          color: #59B96D !important;
          -webkit-text-fill-color: #59B96D !important;
        }
        .blueprint-status-check {
          color: #59B96D !important;
        }
        .blueprint-item-status-marker--accepted,
        .blueprint-item-status-marker--accepted::before,
        .blueprint-item-status-marker--accepted::after,
        .fable-blueprint-accepted-check,
        .fable-blueprint-accepted-check-pseudo::before,
        .fable-blueprint-accepted-check-pseudo::after {
          color: #59B96D !important;
          -webkit-text-fill-color: #59B96D !important;
        }
      `;

      const tintWorkflowStatusGlyphs = () => {
        appDocument.querySelectorAll('.fable-workflow-progress').forEach((root) => {
          const walker = appDocument.createTreeWalker(
            root,
            appWindow.NodeFilter.SHOW_TEXT
          );
          const textNodes = [];
          while (walker.nextNode()) textNodes.push(walker.currentNode);

          textNodes.forEach((node) => {
            const parent = node.parentElement;
            if (!parent || parent.closest(
              '.fable-workflow-upcoming-arrow, .fable-workflow-completed-check'
            )) return;
            const value = node.nodeValue || '';
            const arrowIndex = value.indexOf('→');
            let glyphIndex = -1;
            let glyph = '';
            let className = '';
            if (arrowIndex >= 0) {
              let upcomingContext = parent;
              while (
                upcomingContext &&
                upcomingContext !== root &&
                !/\bUPCOMING\b/i.test(upcomingContext.textContent || '')
              ) {
                upcomingContext = upcomingContext.parentElement;
              }
              if (!upcomingContext || upcomingContext === root) return;
              glyphIndex = arrowIndex;
              glyph = '→';
              className = 'fable-workflow-upcoming-arrow';
            } else {
              glyphIndex = Math.max(value.indexOf('✓'), value.indexOf('✔'));
              if (glyphIndex < 0) return;
              glyph = value[glyphIndex];
              className = 'fable-workflow-completed-check';
            }

            const marker = appDocument.createElement('span');
            marker.className = className;
            marker.textContent = glyph;
            const before = value.slice(0, glyphIndex);
            const after = value.slice(glyphIndex + 1);
            if (before) node.parentNode.insertBefore(appDocument.createTextNode(before), node);
            node.parentNode.insertBefore(marker, node);
            node.nodeValue = after;
          });

          root.querySelectorAll('*').forEach((element) => {
            const before = appWindow.getComputedStyle(element, '::before').content || '';
            const after = appWindow.getComputedStyle(element, '::after').content || '';
            if (/[✓✔]|\\2713|\\2714/i.test(before + after)) {
              element.classList.add('fable-workflow-completed-check-pseudo');
            }
          });
        });

        appDocument.querySelectorAll('[class*="st-key-blueprint_item_"]').forEach((item) => {
          const button = item.querySelector('button');
          if (!button || !/\bACCEPTED\b/i.test(button.textContent || '')) return;

          const walker = appDocument.createTreeWalker(
            button,
            appWindow.NodeFilter.SHOW_TEXT
          );
          const textNodes = [];
          while (walker.nextNode()) textNodes.push(walker.currentNode);
          textNodes.forEach((node) => {
            if (node.parentElement?.classList.contains('fable-blueprint-accepted-check')) return;
            const match = (node.nodeValue || '').match(/^(\s*)([✓✔])(?=\s|$)/);
            if (!match) return;
            const check = appDocument.createElement('span');
            check.className = 'fable-blueprint-accepted-check';
            check.textContent = match[2];
            const before = match[1];
            const after = (node.nodeValue || '').slice(match[0].length);
            if (before) node.parentNode.insertBefore(appDocument.createTextNode(before), node);
            node.parentNode.insertBefore(check, node);
            node.nodeValue = after;
          });

          [button, ...button.querySelectorAll('*')].forEach((element) => {
            const before = appWindow.getComputedStyle(element, '::before').content || '';
            const after = appWindow.getComputedStyle(element, '::after').content || '';
            if (/[✓✔]/.test(before + after)) {
              element.classList.add('fable-blueprint-accepted-check-pseudo');
            }
          });
        });

        appDocument.querySelectorAll('.blueprint-item-status-marker--accepted').forEach((marker) => {
          marker.classList.add('fable-blueprint-accepted-check');
        });
      };

      tintWorkflowStatusGlyphs();
      if (!appWindow.__fableWorkflowPaletteObserver) {
        const observer = new appWindow.MutationObserver(tintWorkflowStatusGlyphs);
        appWindow.__fableWorkflowPaletteObserver = observer;
        observer.observe(appDocument.body, { childList: true, subtree: true });
      }
    })();
    </script>
    """
    components.html(script, width=1, height=0, scrolling=False)


def render_coauthor_typewriter_runtime():
    """Install one shared, rerun-safe irregular typewriter for all Co-Author views."""
    script = r"""
    <script>
    (() => {
      // Older Streamlit runs this script inside an iframe. Chrome blocks
      // programmatic focus there unless the host iframe delegates the feature.
      // Set permission on this runtime iframe, then reload its srcdoc once so
      // the new document inherits it before autofocus runs.
      const focusPolicy = "focus-without-user-activation";
      try {
        const runtimeFrame = window.frameElement;
        const currentAllow = runtimeFrame?.getAttribute("allow") || "";
        const alreadyDelegated = currentAllow
          .split(";")
          .some((rule) => rule.trim().split(/\s+/)[0] === focusPolicy);
        const parentDocument = window.parent.document;
        const parentAllowsFocus = !parentDocument.featurePolicy ||
          !parentDocument.featurePolicy.allowsFeature ||
          parentDocument.featurePolicy.allowsFeature(focusPolicy);
        const frameSource = runtimeFrame?.getAttribute("srcdoc");

        if (
          runtimeFrame &&
          !alreadyDelegated &&
          parentAllowsFocus &&
          frameSource !== null
        ) {
          runtimeFrame.setAttribute(
            "allow",
            `${currentAllow}${currentAllow.trim() ? "; " : ""}${focusPolicy}`
          );
          window.parent.__fableCoauthorInputIdentity = null;
          window.parent.__fableCoauthorTypingObserver?.disconnect();
          window.parent.__fableCoauthorTypingObserver = null;
          window.parent.__fableCoauthorTypingObserverVersion = null;
          runtimeFrame.srcdoc = `${frameSource}\n<!-- fable-coauthor-focus-policy -->`;
          return;
        }
      } catch (error) {
        // Keep the shared typewriter active if the host browser disallows access.
      }

      const appDocument = (() => {
        try { return window.parent.document; }
        catch (error) { return document; }
      })();
      const appWindow = appDocument.defaultView || window;
      const selector = '.fable-coauthor-animated[data-typewriter="true"]';
      const coauthorInputSelector =
        '[class*="st-key-fable-coauthor-input-panel-"] textarea:not(:disabled), ' +
        '[class*="st-key-fable-coauthor-user-input-"] textarea:not(:disabled), ' +
        'textarea[placeholder*="STORY INPUT"]:not(:disabled), ' +
        '[data-testid="stChatInput"] textarea:not(:disabled), ' +
        '[class*="st-key-blueprint_improve_"] textarea:not(:disabled), ' +
        '[class*="st-key-blueprint_improve_"] input:not(:disabled), ' +
        '.st-key-studio_ai_message textarea:not(:disabled)';
      const coauthorInputFocusSelector = '.fable-coauthor-input:not(:disabled)';
      const findCoauthorInputs = () => {
        const inputs = Array.from(appDocument.querySelectorAll(coauthorInputSelector));
        const activeInputs = new Set(inputs);
        appDocument.querySelectorAll('.fable-coauthor-input').forEach((input) => {
          if (!activeInputs.has(input)) input.classList.remove('fable-coauthor-input');
        });
        inputs.forEach((input) => input.classList.add('fable-coauthor-input'));
        return Array.from(appDocument.querySelectorAll(coauthorInputFocusSelector));
      };
      const states = appWindow.__fableCoauthorTypingStates ||
        (appWindow.__fableCoauthorTypingStates = new Map());
      const compilerStates = appWindow.__fableCoauthorCompilerStates ||
        (appWindow.__fableCoauthorCompilerStates = new Map());
      // One shared pacing multiplier for the intro, post-user processing,
      // and AI response typewriters: 20% more time per animation beat.
      const COAUTHOR_TIMING_SCALE = 1.2;
      const scaleCoauthorDelay = (milliseconds) =>
        Math.round(milliseconds * COAUTHOR_TIMING_SCALE);
      const COAUTHOR_TIMING = Object.freeze({
        characterBase: 6,
        characterJitter: 5,
        spacePauseChance: 0.34,
        spacePauseBase: 7,
        spacePauseJitter: 12,
        commaPauseBase: 42,
        commaPauseJitter: 34,
        sentencePauseBase: 58,
        sentencePauseJitter: 42,
        occasionalPauseChance: 0.035,
        occasionalPauseBase: 24,
        occasionalPauseJitter: 30,
        lineBreakBase: 24,
        lineBreakJitter: 18,
        statusBase: 320,
        statusJitter: 120,
      });
      const coauthorCharacterDelay = (character) => {
        if (character === "\n") {
          return scaleCoauthorDelay(
            COAUTHOR_TIMING.lineBreakBase +
              Math.floor(Math.random() * COAUTHOR_TIMING.lineBreakJitter)
          );
        }
        let delay = COAUTHOR_TIMING.characterBase +
          Math.floor(Math.random() * COAUTHOR_TIMING.characterJitter);
        if (character === " " && Math.random() < COAUTHOR_TIMING.spacePauseChance) {
          delay += COAUTHOR_TIMING.spacePauseBase +
            Math.floor(Math.random() * COAUTHOR_TIMING.spacePauseJitter);
        } else if (",;:".includes(character)) {
          delay += COAUTHOR_TIMING.commaPauseBase +
            Math.floor(Math.random() * COAUTHOR_TIMING.commaPauseJitter);
        } else if (".!?".includes(character)) {
          delay += COAUTHOR_TIMING.sentencePauseBase +
            Math.floor(Math.random() * COAUTHOR_TIMING.sentencePauseJitter);
        } else if (Math.random() < COAUTHOR_TIMING.occasionalPauseChance) {
          delay += COAUTHOR_TIMING.occasionalPauseBase +
            Math.floor(Math.random() * COAUTHOR_TIMING.occasionalPauseJitter);
        }
        return scaleCoauthorDelay(Math.max(8, delay));
      };

      const getCoauthorInputIdentity = (input) => {
        if (!input) return null;
        const owner = input.closest(
          '[class*="st-key-fable-coauthor-input-panel-"], ' +
          '[class*="st-key-fable-coauthor-user-input-"], ' +
          '[class*="st-key-blueprint_improve_"], ' +
          '.st-key-studio_ai_message, [data-testid="stChatInput"]'
        );
        const ownerClass = Array.from(owner?.classList || []).find((name) =>
          name.startsWith("st-key-fable-coauthor-input-panel-") ||
          name.startsWith("st-key-fable-coauthor-user-input-") ||
          name.startsWith("st-key-blueprint_improve_") ||
          name === "st-key-studio_ai_message"
        );
        return ownerClass || owner?.id ||
          input.getAttribute("aria-label") || input.getAttribute("placeholder") || input.id;
      };

      const syncCoauthorInputAutofocus = () => {
        const input = findCoauthorInputs()[0];
        const inputIdentity = getCoauthorInputIdentity(input);
        if (!inputIdentity) {
          appWindow.__fableCoauthorInputIdentity = null;
          return;
        }
        if (appWindow.__fableCoauthorInputIdentity === inputIdentity) return;
        appWindow.__fableCoauthorInputIdentity = inputIdentity;
        const startingActiveElement = appDocument.activeElement;
        const retryDelays = [0, 90, 220, 480];
        const focusAttempt = (attemptIndex) => {
          const currentInput = findCoauthorInputs()[0];
          if (!currentInput) {
            if (attemptIndex + 1 < retryDelays.length) {
              appWindow.setTimeout(
                () => focusAttempt(attemptIndex + 1),
                retryDelays[attemptIndex + 1]
              );
            } else {
              appWindow.__fableCoauthorInputIdentity = null;
            }
            return;
          }
          if (getCoauthorInputIdentity(currentInput) !== inputIdentity) return;

          const activeElement = appDocument.activeElement;
          if (
            attemptIndex > 0 &&
            activeElement !== startingActiveElement &&
            activeElement !== currentInput
          ) return;

          currentInput.focus({ preventScroll: true });
          if (
            appDocument.activeElement !== currentInput &&
            attemptIndex + 1 < retryDelays.length
          ) {
            appWindow.setTimeout(
              () => focusAttempt(attemptIndex + 1),
              retryDelays[attemptIndex + 1]
            );
          } else if (appDocument.activeElement !== currentInput) {
            appWindow.__fableCoauthorInputIdentity = null;
          }
        };
        appWindow.requestAnimationFrame(() => focusAttempt(0));
      };

      const getNodes = (target) => {
        const walker = appDocument.createTreeWalker(
          target,
          appWindow.NodeFilter.SHOW_TEXT,
          {
            acceptNode(node) {
              if (node.parentElement && node.parentElement.closest('.fable-coauthor-cursor')) {
                return appWindow.NodeFilter.FILTER_REJECT;
              }
              // Keep empty text nodes in the traversal. The typewriter clears
              // each node while preparing its first frame; dropping a node as
              // soon as its value becomes empty shifts every later segment
              // and makes appendAtIndex address a missing node on the next
              // timer tick.
              return appWindow.NodeFilter.FILTER_ACCEPT;
            }
          }
        );
        const nodes = [];
        let node;
        while ((node = walker.nextNode())) nodes.push(node);
        return nodes;
      };

      const ensureCursor = (target) => {
        let cursor = target.querySelector('.fable-coauthor-cursor');
        if (cursor) return cursor;
        cursor = appDocument.createElement('span');
        cursor.className = 'fable-coauthor-cursor';
        cursor.setAttribute('aria-hidden', 'true');
        cursor.textContent = '▌';
        target.appendChild(cursor);
        return cursor;
      };

      const positionCursor = (target, nodes, segments, characterIndex) => {
        const cursor = ensureCursor(target);
        if (!nodes.length) return;

        let remaining = Math.max(0, characterIndex);
        let node = nodes[nodes.length - 1];
        let offset = (segments[segments.length - 1] || '').length;
        for (let itemIndex = 0; itemIndex < segments.length; itemIndex += 1) {
          const segmentLength = (segments[itemIndex] || '').length;
          if (remaining <= segmentLength) {
            node = nodes[itemIndex];
            offset = remaining;
            break;
          }
          remaining -= segmentLength;
        }

        const range = appDocument.createRange();
        range.setStart(node, Math.min(offset, node.nodeValue.length));
        range.collapse(true);
        let caretRect = range.getBoundingClientRect();
        let caretLeft = caretRect.left;
        let caretTop = caretRect.top;
        if ((!caretRect.height || !caretRect.width) && offset > 0) {
          range.setStart(node, offset - 1);
          range.setEnd(node, offset);
          caretRect = range.getBoundingClientRect();
          caretLeft = caretRect.right;
          caretTop = caretRect.top;
        }

        const targetRect = target.getBoundingClientRect();
        if (caretRect.height) {
          cursor.style.left = `${caretLeft - targetRect.left + target.scrollLeft}px`;
          cursor.style.top = `${caretTop - targetRect.top + target.scrollTop}px`;
        }
      };

      const writePrefix = (nodes, segments, index) => {
        let remaining = index;
        nodes.forEach((node, itemIndex) => {
          const segment = segments[itemIndex] || '';
          const count = Math.max(0, Math.min(remaining, segment.length));
          node.nodeValue = segment.slice(0, count);
          remaining -= count;
        });
      };

      const appendAtIndex = (nodes, segments, index) => {
        let offset = index;
        for (let itemIndex = 0; itemIndex < segments.length; itemIndex += 1) {
          const segment = segments[itemIndex] || '';
          if (offset < segment.length) {
            nodes[itemIndex].nodeValue = segment.slice(0, offset + 1);
            return;
          }
          offset -= segment.length;
        }
      };

      const startTarget = (target) => {
        const messageId = target.getAttribute('data-message-id') || target.id;
        if (!messageId) return false;
        let nodes = getNodes(target);
        if (!nodes.length) return false;

        let state = states.get(messageId);
        if (!state) {
          const segments = nodes.map((node) => node.nodeValue || '');
          const fullText = segments.join('');
          if (!fullText) return false;
          state = {
            segments,
            fullText,
            index: 0,
            running: false,
            complete: false,
            timerId: null,
            lastProgressAt: 0,
            missingTargetAttempts: 0,
          };
          states.set(messageId, state);
        } else if (state.complete) {
          // A completed response must remain fully visible after Streamlit reruns.
          target.style.visibility = 'visible';
          const completeNodes = getNodes(target);
          positionCursor(target, completeNodes, state.segments, state.fullText.length);
          return true;
        }

        if (nodes.length !== state.segments.length) {
          const currentSegments = nodes.map((node) => node.nodeValue || '');
          if (currentSegments.join('').length >= state.index) {
            state.segments = currentSegments;
            state.fullText = currentSegments.join('');
          }
        }

        const now = appWindow.Date.now();
        if (state.running) {
          writePrefix(nodes, state.segments, state.index);
          target.style.visibility = 'visible';
          positionCursor(target, nodes, state.segments, state.index);
          const timerPending = state.timerId !== null && state.timerId !== undefined;
          if (timerPending && now - state.lastProgressAt < 1800) return false;
          if (now - state.lastProgressAt < 1800) return false;
          state.running = false;
          state.timerId = null;
        }

        state.running = true;
        state.lastProgressAt = now;
        target.style.visibility = 'visible';
        writePrefix(nodes, state.segments, state.index);
        positionCursor(target, nodes, state.segments, state.index);

        const finish = () => {
          const currentTarget = appDocument.getElementById(target.id);
          if (!currentTarget || !currentTarget.isConnected) {
            state.running = false;
            state.timerId = null;
            return false;
          }
          const currentNodes = getNodes(currentTarget);
          writePrefix(currentNodes, state.segments, state.fullText.length);
          currentTarget.style.visibility = 'visible';
          positionCursor(currentTarget, currentNodes, state.segments, state.fullText.length);
          state.index = state.fullText.length;
          state.running = false;
          state.complete = true;
          state.timerId = null;
          state.lastProgressAt = appWindow.Date.now();
          const nextTargetId = currentTarget.getAttribute('data-typewriter-next');
          if (nextTargetId && !state.followupScheduled) {
            state.followupScheduled = true;
            const holdDuration = Math.max(
              0,
              Number(currentTarget.getAttribute('data-typewriter-hold') || 0)
            );
            state.followupTimer = appWindow.setTimeout(() => {
              const introTarget = appDocument.getElementById(messageId);
              if (!introTarget) return;
              introTarget.classList.add('fable-coauthor-system-intro--leaving');
              state.followupTimer = appWindow.setTimeout(() => {
                appDocument.getElementById(messageId)?.remove();
                const nextTarget = appDocument.getElementById(nextTargetId);
                if (!nextTarget) return;
                nextTarget.style.visibility = 'visible';
                nextTarget.setAttribute('data-typewriter', 'true');
                startTarget(nextTarget);
              }, 180);
            }, holdDuration);
          }
          return true;
        };

        if (appWindow.matchMedia('(prefers-reduced-motion: reduce)').matches) {
          return finish();
        }

        const typeNextCharacter = () => {
          const currentTarget = appDocument.getElementById(target.id);
          if (!currentTarget || !currentTarget.isConnected) {
            state.missingTargetAttempts = (state.missingTargetAttempts || 0) + 1;
            if (state.missingTargetAttempts >= 100) {
              state.running = false;
              state.timerId = null;
              return;
            }
            state.lastProgressAt = appWindow.Date.now();
            state.timerId = appWindow.setTimeout(typeNextCharacter, 60);
            return;
          }

          nodes = getNodes(currentTarget);
          if (nodes.length !== state.segments.length) {
            const currentSegments = nodes.map((node) => node.nodeValue || '');
            if (currentSegments.join('').length >= state.index) {
              state.segments = currentSegments;
              state.fullText = currentSegments.join('');
            }
          }
          state.timerId = null;
          state.missingTargetAttempts = 0;
          writePrefix(nodes, state.segments, state.index);
          if (state.index >= state.fullText.length) {
            finish();
            return;
          }

          const character = state.fullText.charAt(state.index);
          appendAtIndex(nodes, state.segments, state.index);
          state.index += 1;
          state.lastProgressAt = appWindow.Date.now();
          positionCursor(currentTarget, nodes, state.segments, state.index);

          const delay = coauthorCharacterDelay(character);
          state.timerId = appWindow.setTimeout(typeNextCharacter, delay);
        };

        typeNextCharacter();
        return false;
      };

      // Enter sends the BIOS-style chat input; Shift+Enter inserts a newline.
      // The hidden Streamlit form button provides the normal server-side submit
      // event, so the textarea stays a native multiline widget.
      const previousEnterSubmitHandler = appDocument.__fableCoauthorEnterSubmitHandler;
      if (previousEnterSubmitHandler) {
        appDocument.removeEventListener("keydown", previousEnterSubmitHandler, true);
      }

      const startCompilerAnimation = (input, outputOverride = null) => {
        const workspace = input?.closest(
          '[class*="st-key-fable-coauthor-workspace-"]'
        );
        const output = outputOverride ||
          workspace?.querySelector(".fable-coauthor-response") ||
          workspace?.querySelector(".fable-coauthor-text");
        if (!output) return;
        const messageId = output.getAttribute("data-message-id") || output.id;
        if (!messageId) return;

        let state = compilerStates.get(messageId);
        if (!state) {
          const inputLength = input
            ? String(input.value || "").length
            : Number(output.getAttribute("data-input-length") || 0);
          const source = [
            "FABLE REALM // STORY COMPILER v1.4",
            "$ kernel.load --profile=co-author",
            `[OK] context attached | input=${inputLength} chars`,
            "scene = await weave(context, prompt);",
            "continuity.check(scene);",
          ].join("\n");
          state = {
            messageId,
            source,
            displayText: "",
            index: 0,
            statusIndex: 0,
            timerId: null,
            output,
          };
          compilerStates.set(messageId, state);
        }

        // Streamlit replaces st.html output nodes during a rerun. Reattach the
        // in-flight compiler state to the replacement node so it continues at
        // its current character instead of flashing and starting over.
        state.output = output;
        output.__fableCoauthorCompiling = true;
        output.setAttribute("data-thinking", "true");
        if (input) {
          output.setAttribute("data-input-length", String(String(input.value || "").length));
        }
        states.delete(messageId);
        output.removeAttribute("data-typewriter");
        output.querySelectorAll(".fable-coauthor-cursor").forEach((cursor) => cursor.remove());
        output.style.visibility = "visible";
        output.style.whiteSpace = "pre-wrap";
        if (output.textContent !== state.displayText) {
          output.textContent = state.displayText;
        }
        const statuses = [
          "> waiting for language core",
          "> aligning story continuity",
          "> compiling response",
        ];

        const tick = () => {
          state.timerId = null;
          const currentOutput = state.output;
          // The server removes data-thinking when the real AI response arrives.
          // Stop immediately so the compiler animation cannot overwrite it.
          if (
            !currentOutput ||
            !currentOutput.isConnected ||
            currentOutput.getAttribute("data-thinking") !== "true"
          ) {
            if (currentOutput) currentOutput.__fableCoauthorCompiling = false;
            compilerStates.delete(messageId);
            return;
          }
          if (state.index < state.source.length) {
            const char = state.source.charAt(state.index);
            state.displayText += char;
            currentOutput.textContent = state.displayText;
            state.index += 1;
            const delay = coauthorCharacterDelay(char);
            state.timerId = appWindow.setTimeout(tick, delay);
            return;
          }

          state.displayText = `${state.source}\n${statuses[state.statusIndex]}`;
          currentOutput.textContent = state.displayText;
          state.statusIndex = (state.statusIndex + 1) % statuses.length;
          state.timerId = appWindow.setTimeout(
            tick,
            scaleCoauthorDelay(
              COAUTHOR_TIMING.statusBase +
                Math.floor(Math.random() * COAUTHOR_TIMING.statusJitter)
            )
          );
        };

        if (state.timerId === null) tick();
      };

      const enterSubmitHandler = (event) => {
        const target = event.target;
        if (
          !target ||
          target.tagName !== "TEXTAREA" ||
          event.key !== "Enter" ||
          event.shiftKey ||
          event.altKey ||
          event.isComposing ||
          event.keyCode === 229
        ) return;

        const inputWrapper = target.closest(
          '[class*="st-key-fable-coauthor-input-panel-"]'
        ) || target.closest('[class*="st-key-fable-coauthor-user-input-"]');
        if (!inputWrapper) return;

        const form = target.closest('[data-testid="stForm"]') ||
          target.closest("form") ||
          inputWrapper.querySelector('[data-testid="stForm"]') ||
          inputWrapper;
        // Streamlit's generated submit button has no literal type attribute;
        // its DOM property is "submit". Find it by property, not CSS selector.
        const submitButton = Array.from(form?.querySelectorAll("button") || [])
          .find((button) => button.type === "submit");
        if (!submitButton || submitButton.disabled) return;

        event.preventDefault();
        event.stopImmediatePropagation();
        startCompilerAnimation(target);
        submitButton.click();
      };
      appDocument.__fableCoauthorEnterSubmitHandler = null;

      const scanTargets = () => {
        syncCoauthorInputAutofocus();
        const targets = Array.from(appDocument.querySelectorAll(selector));
        targets.forEach((target) => {
          startTarget(target);
        });

        appDocument.querySelectorAll(
          '.fable-coauthor-animated[data-thinking="true"]'
        ).forEach((target) => startCompilerAnimation(null, target));

        const inputs = Array.from(appDocument.querySelectorAll("textarea"))
          .filter((target) => target.closest(
            '[class*="st-key-fable-coauthor-input-panel-"], ' +
            '[class*="st-key-fable-coauthor-user-input-"]'
          ));
        inputs.forEach((target) => {
          const previousHandler = target.__fableCoauthorEnterSubmitHandler;
          if (previousHandler === enterSubmitHandler) return;
          if (previousHandler) {
            target.removeEventListener("keydown", previousHandler, true);
          }
          target.__fableCoauthorEnterSubmitHandler = enterSubmitHandler;
          target.addEventListener("keydown", enterSubmitHandler, true);
        });
      };

      const runtimeVersion = "coauthor-main-document-v2";
      if (appWindow.__fableCoauthorTypingObserverVersion !== runtimeVersion) {
        appWindow.__fableCoauthorTypingObserver?.disconnect();
        const observer = new appWindow.MutationObserver(() => scanTargets());
        appWindow.__fableCoauthorTypingObserver = observer;
        appWindow.__fableCoauthorTypingObserverVersion = runtimeVersion;
        observer.observe(appDocument.body, { childList: true, subtree: true });
      }

      appWindow.requestAnimationFrame(scanTargets);
      appWindow.setTimeout(scanTargets, 60);
      appWindow.setTimeout(scanTargets, 220);
    })();
    </script>
    """
    # Newer Streamlit versions can run this in the app document, which lets
    # autofocus work. Older versions do not accept unsafe_allow_javascript;
    # fall back to the component iframe so this runtime cannot abort the page
    # render (the iframe fallback still supports the shared animations).
    try:
        st.html(script, unsafe_allow_javascript=True)
    except TypeError as error:
        if "unsafe_allow_javascript" not in str(error):
            raise
        components.html(script, width=1, height=0, scrolling=False)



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
    compact=False,
    frame_mode="default",
):
    """Render the AI and user windows in a 2:1 content-height ratio.

    The Concept page positions the workspace between the header and the
    bottom edge of the conversation card. When workspace_height is None,
    this function leaves the absolute dimensions to that parent.
    """
    safe_id = _safe_message_id(message_id)
    safe_command_key = _safe_message_id(command_key or f"{safe_id}-command")

    workspace_key = f"fable-coauthor-workspace-{safe_id}"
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
    workspace_padding = "14px 8px 8px" if compact else "23px 9px 9px"
    workspace_compact_css = ""
    if compact:
        workspace_compact_css = f"""
        .{ai_heading_class}, .{user_heading_class} {{ font-size: 12px !important; }}
        .{mic_button_class} {{ padding-right: 6px !important; padding-left: 6px !important; font-size: 12px !important; }}
        .{mic_content_class} {{ gap: 5px !important; }}
        """

    st.markdown(
        f"""
                <style>
        .st-key-{workspace_key} {{
            display: block !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
            {workspace_sizing_css}
        }}

        .{ai_heading_class}, .{user_heading_class} {{
            display: flex !important;
            align-items: flex-end !important;
            justify-content: flex-start !important;
            gap: 6px !important;
            width: 100% !important;
            height: 100% !important;
            box-sizing: border-box !important;
            padding-left: 16px !important;
            color: {USER_TERMINAL_TEXT} !important;
            font: 14px/1.2 {COAUTHOR_FONT} !important;
            letter-spacing: 0 !important;
            white-space: nowrap !important;
        }}
        .{ai_heading_class}::before, .{user_heading_class}::before {{
            content: ">";
            display: inline-block;
            flex: 0 0 auto;
            font: 14px/1 {COAUTHOR_FONT};
        }}
        .{ai_heading_class}::before, .{user_heading_class}::before {{
            color: {USER_TERMINAL_TEXT};
        }}
        .{channel_meta_class} {{
            color: currentColor !important;
            opacity: .66 !important;
            font-size: 10px !important;
            font-weight: 400 !important;
            letter-spacing: .35px !important;
        }}

        /* This is the same Streamlit block anchored by Concept's top/right/
           bottom/left insets. Auto dimensions are essential: the insets own
           its bounds, then the grid divides the available height. */
        .st-key-{workspace_key}[data-testid="stVerticalBlock"] {{
            display: grid !important;
            grid-template-columns: minmax(0, 1fr) !important;
            grid-template-rows: 22px minmax(0, 2fr) 21px 22px minmax({user_min_height}px, 1fr) !important;
            grid-auto-rows: 0 !important;
            row-gap: 2px !important;
            box-sizing: border-box !important;
            {workspace_sizing_css}
            padding: {workspace_padding} !important;
            {workspace_frame_css}
            border-radius: 0 !important;
            box-shadow: none !important;
            margin: 0 !important;
            overflow: hidden !important;
        }}

        /* One shared computer display with two distinct retro windows. */
        .{ai_heading_class}, .{user_heading_class} {{
            display: flex !important;
            align-items: center !important;
            justify-content: flex-start !important;
            gap: 6px !important;
            width: 100% !important;
            height: 100% !important;
            box-sizing: border-box !important;
            padding: 0 !important;
            border: 0 !important;
            border-radius: 0 !important;
            color: #A6ADB7 !important;
            font: 14px/1.2 {COAUTHOR_FONT} !important;
            letter-spacing: 0 !important;
            white-space: nowrap !important;
            overflow: hidden !important;
        }}
        .{ai_heading_class} {{
            background: transparent !important;
            transform: translateY(3px) !important;
        }}
        .{user_heading_class} {{
            color: #A6ADB7 !important;
            background: transparent !important;
            border-top: 0 !important;
            justify-content: space-between !important;
            overflow: visible !important;
        }}
        .{user_heading_labels_class} {{
            display: inline-flex !important;
            align-items: center !important;
            gap: 0 !important;
            min-width: 0 !important;
        }}
        .{mic_button_class} {{
            display: inline-flex !important;
            align-items: flex-start !important;
            align-self: flex-start !important;
            justify-content: center !important;
            flex: 0 0 auto !important;
            box-sizing: border-box !important;
            height: 27px !important;
            min-height: 27px !important;
            max-height: 27px !important;
            margin: 0 1px 0 auto !important;
            padding: 0 8px !important;
            border: 0 !important;
            border-radius: 0 !important;
            background: {BIOS_TABS_BLUE} !important;
            color: {BIOS_TEXT} !important;
            font: 14px/1.2 {COAUTHOR_FONT} !important;
            font-weight: 400 !important;
            letter-spacing: 0 !important;
            white-space: nowrap !important;
            cursor: default !important;
            opacity: 1 !important;
            transition: transform 100ms ease, box-shadow 100ms ease !important;
            -webkit-text-fill-color: {BIOS_TEXT} !important;
            filter: none !important;
            text-shadow: none !important;
        }}
        .{mic_content_class} {{
            display: inline-flex !important;
            align-items: center !important;
            gap: 7px !important;
            height: 22px !important;
            white-space: nowrap !important;
        }}
        .{mic_button_class}:disabled,
        .{mic_button_class} {{
            background-color: {BIOS_TABS_BLUE} !important;
            background-image: none !important;
            color: {BIOS_TEXT} !important;
            -webkit-text-fill-color: {BIOS_TEXT} !important;
            opacity: 1 !important;
        }}
        .{mic_button_class}:disabled span,
        .{mic_button_class} span,
        .{mic_icon_class} {{
            color: {BIOS_TEXT} !important;
            -webkit-text-fill-color: {BIOS_TEXT} !important;
            opacity: 1 !important;
        }}
        .{mic_button_class}:hover,
        .{mic_button_class}:disabled:hover {{
            background-color: #D8D2C4 !important;
            background-image: none !important;
            color: {BIOS_ACTIVE_SURFACE} !important;
            -webkit-text-fill-color: {BIOS_ACTIVE_SURFACE} !important;
            cursor: pointer !important;
        }}
        .{mic_button_class}:hover span,
        .{mic_button_class}:disabled:hover span,
        .{mic_button_class}:hover .{mic_icon_class} {{
            color: {BIOS_ACTIVE_SURFACE} !important;
            -webkit-text-fill-color: {BIOS_ACTIVE_SURFACE} !important;
        }}
        .{mic_button_class}:active:not(:disabled) {{
            transform: translate(1px, 1px) !important;
            box-shadow: inset 1px 1px 0 rgba(0, 0, 0, .24) !important;
        }}
        @media (prefers-reduced-motion: reduce) {{
            .{mic_button_class} {{ transition: none !important; }}
        }}
        .{mic_icon_class} {{
            display: block !important;
            flex: 0 0 14px !important;
            width: 14px !important;
            height: 14px !important;
            background:
                linear-gradient(currentColor, currentColor) 5px 0 / 4px 1px,
                linear-gradient(currentColor, currentColor) 4px 1px / 1px 6px,
                linear-gradient(currentColor, currentColor) 9px 1px / 1px 6px,
                linear-gradient(currentColor, currentColor) 5px 7px / 4px 1px,
                linear-gradient(currentColor, currentColor) 2px 4px / 1px 4px,
                linear-gradient(currentColor, currentColor) 3px 8px / 1px 1px,
                linear-gradient(currentColor, currentColor) 4px 9px / 1px 1px,
                linear-gradient(currentColor, currentColor) 5px 10px / 4px 1px,
                linear-gradient(currentColor, currentColor) 9px 9px / 1px 1px,
                linear-gradient(currentColor, currentColor) 10px 8px / 1px 1px,
                linear-gradient(currentColor, currentColor) 11px 4px / 1px 4px,
                linear-gradient(currentColor, currentColor) 6px 11px / 2px 2px,
                linear-gradient(currentColor, currentColor) 4px 13px / 6px 1px !important;
            background-repeat: no-repeat !important;
            color: {BIOS_TEXT} !important;
        }}
        .{ai_heading_class}::before, .{user_heading_class}::before {{
            content: none !important;
        }}
        .{channel_meta_class} {{
            margin-left: 6px !important;
            padding-left: 0 !important;
            border: 0 !important;
            color: currentColor !important;
            opacity: 1 !important;
            font-size: inherit !important;
            font-weight: 400 !important;
            letter-spacing: 0 !important;
        }}
        .st-key-{workspace_key} #{output_id} {{
            box-sizing: border-box !important;
            border: 1px solid {BIOS_BORDER} !important;
            border-radius: 0 !important;
            background: {BIOS_BACKGROUND} !important;
            box-shadow: none !important;
        }}

        .st-key-{workspace_key}[data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] {{
            position: relative !important;
            inset: auto !important;
            box-sizing: border-box !important;
            width: 100% !important;
            min-width: 0 !important;
            min-height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
        }}
        .st-key-{workspace_key}[data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:nth-child(1) {{
            height: 22px !important;
            min-height: 22px !important;
            max-height: 22px !important;
        }}
        .st-key-{workspace_key}[data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:nth-child(3) {{
            height: 22px !important;
            min-height: 22px !important;
            max-height: 22px !important;
            overflow: visible !important;
        }}
        .st-key-{workspace_key}[data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:nth-child(3) {{
            grid-row: 4 !important;
        }}
        .st-key-{workspace_key}[data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:nth-child(2) {{
            display: flex !important;
            grid-row: 2 !important;
            height: 100% !important;
            max-height: 100% !important;
        }}
        .st-key-{workspace_key}[data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:nth-child(2) [data-testid="stHtml"],
        .st-key-{workspace_key}[data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:nth-child(2) iframe {{
            display: block !important;
            flex: 1 1 auto !important;
            width: 100% !important;
            height: 100% !important;
            min-width: 0 !important;
            min-height: 0 !important;
            max-height: 100% !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
        }}
        .st-key-{workspace_key}[data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:nth-child(4) {{
            grid-row: 5 !important;
            display: flex !important;
            height: 100% !important;
            max-height: 100% !important;
        }}
        .st-key-{workspace_key}[data-testid="stVerticalBlock"] > *:has(.st-key-{input_panel_key}) {{
            grid-row: 5 !important;
            display: flex !important;
            width: 100% !important;
            height: 100% !important;
            min-width: 0 !important;
            min-height: 0 !important;
            max-height: 100% !important;
            overflow: hidden !important;
        }}
        /* BIOS terminal: blue setup palette, square single frame, and
           Enter handled by the shared runtime. */
        .st-key-{input_panel_key} {{
            position: relative !important;
            display: flex !important;
            flex-direction: column !important;
            flex: 1 1 0% !important;
            box-sizing: border-box !important;
            width: 100% !important;
            height: 100% !important;
            min-width: 0 !important;
            min-height: 0 !important;
            max-height: 100% !important;
            gap: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            border: 1px solid {BIOS_BORDER} !important;
            border-radius: 0 !important;
            background: {BIOS_BACKGROUND} !important;
            box-shadow: none !important;
            overflow: hidden !important;
        }}
        .st-key-{input_panel_key}:focus-within {{
            border-color: #A6ADB7 !important;
            box-shadow: none !important;
        }}

        .st-key-{input_panel_key} [data-testid="stForm"] {{
            position: relative !important;
            display: flex !important;
            flex: 1 1 0% !important;
            flex-direction: column !important;
            box-sizing: border-box !important;
            width: 100% !important;
            height: 100% !important;
            min-width: 0 !important;
            min-height: 0 !important;
            max-height: 100% !important;
            gap: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
        }}

        .st-key-{input_panel_key} [data-testid="stVerticalBlockBorderWrapper"],
        .st-key-{input_panel_key} [data-testid="stVerticalBlockBorderWrapper"] > div,
        .st-key-{input_panel_key} [data-testid="stForm"] [data-testid="stVerticalBlock"] {{
            display: flex !important;
            flex: 1 1 0% !important;
            flex-direction: column !important;
            box-sizing: border-box !important;
            width: 100% !important;
            height: 100% !important;
            min-width: 0 !important;
            min-height: 0 !important;
            max-height: none !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
        }}

        .st-key-{input_panel_key} [data-testid="stVerticalBlock"] {{
            position: static !important;
            display: flex !important;
            flex-direction: column !important;
            align-items: stretch !important;
            box-sizing: border-box !important;
            width: 100% !important;
            height: 100% !important;
            min-width: 0 !important;
            min-height: 0 !important;
            gap: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
        }}

        .st-key-{input_panel_key} [data-testid="stElementContainer"]:has([data-testid="stTextArea"]) {{
            display: flex !important;
            flex: 1 1 auto !important;
            width: 100% !important;
            height: 100% !important;
            min-width: 0 !important;
            min-height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            max-height: none !important;
            flex-basis: 0% !important;
            overflow: hidden !important;
        }}

        .st-key-{input_key},
        .st-key-{input_panel_key} [data-testid="stTextArea"],
        .st-key-{input_panel_key} [data-testid="stTextAreaRootElement"],
        .st-key-{input_panel_key} [data-baseweb="textarea"],
        .st-key-{input_key} [data-testid="stTextArea"],
        .st-key-{input_key} [data-testid="stTextAreaRootElement"],
        .st-key-{input_key} [data-baseweb="textarea"],
        .st-key-{input_panel_key} [data-baseweb="textarea"] {{
            box-sizing: border-box !important;
            display: flex !important;
            flex-direction: column !important;
            align-items: stretch !important;
            width: 100% !important;
            height: 100% !important;
            min-width: 0 !important;
            min-height: 0 !important;
            max-height: none !important;
            flex: 1 1 0% !important;
            margin: 0 !important;
            border-radius: 0 !important;
            overflow: hidden !important;
            clip-path: none !important;
            background: {BIOS_BACKGROUND} !important;
        }}

        .st-key-{input_key} [data-baseweb="textarea"],
        .st-key-{input_panel_key} [data-baseweb="textarea"] {{
            flex: 1 1 auto !important;
            border: 0 !important;
            border-radius: 0 !important;
            background: {BIOS_SURFACE} !important;
            box-shadow: none !important;
            overflow: hidden !important;
            clip-path: none !important;
            background-clip: padding-box !important;
        }}

        /* BaseWeb paints the visible textarea surface on this inner wrapper;
           rounding only the outer textarea root leaves a square strip below. */
        .st-key-{input_key} [data-baseweb="base-input"],
        .st-key-{input_panel_key} [data-baseweb="base-input"] {{
            box-sizing: border-box !important;
            width: 100% !important;
            height: 100% !important;
            min-height: 0 !important;
            border: 0 !important;
            border-radius: 0 !important;
            overflow: hidden !important;
            background: {BIOS_SURFACE} !important;
            background-clip: padding-box !important;
        }}

        .st-key-{input_key} textarea,
        .st-key-{input_panel_key} textarea {{
            box-sizing: border-box !important;
            display: block !important;
            flex: 1 1 auto !important;
            width: 100% !important;
            height: 100% !important;
            min-height: 0 !important;
            max-height: none !important;
            border-radius: 0 !important;
            padding: 13px 15px !important;
            border: 0 !important;
            outline: 0 !important;
            background: transparent !important;
            color: {BIOS_TEXT} !important;
            caret-color: {BIOS_TEXT} !important;
            caret-shape: block !important;
            font-family: {COAUTHOR_FONT} !important;
            font-size: 13px !important;
            line-height: 1.55 !important;
            letter-spacing: .15px !important;
            text-align: left !important;
            vertical-align: top !important;
            white-space: pre-wrap !important;
            overflow-wrap: anywhere !important;
            word-break: break-word !important;
            overflow-x: hidden !important;
            overflow-y: auto !important;
            resize: none !important;
            box-shadow: none !important;
            background-clip: padding-box !important;
        }}

        .st-key-{input_key} textarea::placeholder,
        .st-key-{input_panel_key} textarea::placeholder {{
            color: {BIOS_MUTED} !important;
            font-family: {COAUTHOR_FONT} !important;
            opacity: 1 !important;
        }}

        .st-key-{input_panel_key} [data-testid="stElementContainer"]:has(button[type="submit"]),
        .st-key-{input_panel_key} [data-testid="stElementContainer"]:has([data-testid="stFormSubmitButton"]),
        .st-key-{input_panel_key} [data-testid="stFormSubmitButton"],
        .st-key-{input_panel_key} button[type="submit"] {{
            display: none !important;
            width: 0 !important;
            height: 0 !important;
            min-height: 0 !important;
            max-height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            border: 0 !important;
        }}
        {workspace_compact_css}
        </style>
        """,
        unsafe_allow_html=True,
    )

    pending_command = str(
        st.session_state.get(submitted_key, "") or ""
    ).strip()
    is_thinking = bool(pending_command) or bool(thinking)
    if pending_command:
        message = "FABLE REALM // STORY COMPILER v1.4"
    elif thinking:
        message = str(thinking_message or "FABLE REALM // STORY COMPILER v1.4")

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
            animate=animate and not is_thinking,
            thinking=is_thinking,
            thinking_input_length=len(pending_command),
            min_height=min_height,
            padding="14px 16px",
            fill_parent=True,
            scrollable=True,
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

    render_coauthor_typewriter_runtime()
    return submitted_command

