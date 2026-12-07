"""Shared AI Co-Author presentation for Concept, Blueprint and Studio.

This module owns the common Co-Author header, terminal-style response surfaces,
and the irregular typewriter animation. Page modules provide only message data
and their existing conversation/business logic.
"""

from html import escape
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
COAUTHOR_DESCRIPTION = "Share your thoughts and develop the story together."
COAUTHOR_FONT = '"Lucida Console", "Courier New", monospace'

_MARKDOWN = MarkdownIt("commonmark", {"html": False, "linkify": False})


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


def render_coauthor_header(wrapper_class="", right_label=None, description=None):
    """Render the same AI Co-Author heading in any page's existing panel."""
    extra_class = _safe_classes(wrapper_class)
    classes = "fable-coauthor-heading"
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
    st.html(
        f"""
        <style>
        .fable-coauthor-heading-title {{
            color: #F1E6D2;
            font: 19px/1.2 Georgia, serif;
            margin: 0;
        }}
        .fable-coauthor-heading-copy {{
            margin-top: 5px;
            color: rgba(224,214,196,.68);
            font: 12px/1.45 Georgia, serif;
        }}
        .fable-coauthor-heading-right {{
            color: rgba(224,214,196,.55);
            font: 700 8px Arial, sans-serif;
            letter-spacing: 1.1px;
            white-space: nowrap;
        }}
        </style>
        <div class="{classes}">
            <div class="fable-coauthor-heading-main">
                <div class="fable-coauthor-heading-title">✦ AI CO-AUTHOR</div>
                <div class="fable-coauthor-heading-copy">{copy}</div>
            </div>
            {right_html}
        </div>
        """
    )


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
            background: #252630 !important;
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
            <div id="{target_id}" class="fable-coauthor-text"
                 data-message-id="{safe_id}" aria-label="{safe_message}" {typewriter_attr}>{safe_message}</div>
        </div>
        """
    )


def render_coauthor_bubble(
    message,
    message_id,
    *,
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
    source = str(message or "")
    # MarkdownIt keeps headings, emphasis and lists while rejecting raw HTML.
    message_html = _MARKDOWN.render(source).replace(">\n<", "><")
    visibility = "hidden" if animate else "visible"
    typewriter_attr = 'data-typewriter="true"' if animate else ""
    thinking_attrs = (
        f'data-thinking="true" data-input-length="{max(0, int(thinking_input_length))}"'
        if thinking else ""
    )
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
            background: #252630 !important;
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
            <div id="{target_id}" class="fable-coauthor-text"
                 data-message-id="{safe_id}" {typewriter_attr} {thinking_attrs}>{message_html}</div>
        </div>
        """
    )


def render_coauthor_typewriter_runtime():
    """Install one shared, rerun-safe irregular typewriter for all Co-Author views."""
    script = r"""
    <script>
    (() => {
      const appDocument = (() => {
        try { return window.parent.document; }
        catch (error) { return document; }
      })();
      const appWindow = appDocument.defaultView || window;
      const selector = '.fable-coauthor-text[data-typewriter="true"]';
      const states = appWindow.__fableCoauthorTypingStates ||
        (appWindow.__fableCoauthorTypingStates = new Map());
      const compilerStates = appWindow.__fableCoauthorCompilerStates ||
        (appWindow.__fableCoauthorCompilerStates = new Map());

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

          // Keep the irregular terminal rhythm while making normal replies
          // readable at conversation speed rather than character-by-character
          // at a very slow pace.
          let delay = 24 + Math.floor(Math.random() * 20);
          if (character === ' ' && Math.random() < 0.48) {
            delay += 24 + Math.floor(Math.random() * 42);
          } else if (',;:'.includes(character)) {
            delay += 80 + Math.floor(Math.random() * 90);
          } else if ('.!?'.includes(character)) {
            delay += 120 + Math.floor(Math.random() * 110);
          } else if (Math.random() < 0.06) {
            delay += 55 + Math.floor(Math.random() * 90);
          }
          delay = Math.max(18, delay);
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
        const output = outputOverride || workspace?.querySelector(".fable-coauthor-text");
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
            const delay = char === "\n"
              ? 45 + Math.floor(Math.random() * 45)
              : 5 + Math.floor(Math.random() * 7);
            state.timerId = appWindow.setTimeout(tick, delay);
            return;
          }

          state.displayText = `${state.source}\n${statuses[state.statusIndex]}`;
          currentOutput.textContent = state.displayText;
          state.statusIndex = (state.statusIndex + 1) % statuses.length;
          state.timerId = appWindow.setTimeout(
            tick,
            560 + Math.floor(Math.random() * 260)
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
        const targets = Array.from(appDocument.querySelectorAll(selector));
        targets.forEach((target) => {
          startTarget(target);
        });

        appDocument.querySelectorAll(
          '.fable-coauthor-text[data-thinking="true"]'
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

      if (!appWindow.__fableCoauthorTypingObserver) {
        const observer = new appWindow.MutationObserver(() => scanTargets());
        appWindow.__fableCoauthorTypingObserver = observer;
        observer.observe(appDocument.body, { childList: true, subtree: true });
      }

      appWindow.requestAnimationFrame(scanTargets);
      appWindow.setTimeout(scanTargets, 60);
      appWindow.setTimeout(scanTargets, 220);
    })();
    </script>
    """
    components.html(script, height=0, scrolling=False)



def render_coauthor_workspace(
    message,
    message_id,
    *,
    command_key=None,
    command_placeholder=r"C:\FABLE_REALM\STORY\INPUT.TXT >_",
    command_label="USER INPUT TERMINAL · REV 1.0",
    submit_label="SEND  ↵",
    animate=False,
    min_height=0,
    workspace_height=None,
    command_height=86,
):
    """Render the AI and user windows in a 4:1 content-height ratio.

    The Concept page positions the workspace between the header and the
    bottom edge of the conversation card. When workspace_height is None,
    this function deliberately leaves the absolute dimensions to that parent.
    """
    safe_id = _safe_message_id(message_id)
    safe_command_key = _safe_message_id(command_key or f"{safe_id}-command")

    workspace_key = f"fable-coauthor-workspace-{safe_id}"
    ai_heading_class = f"{workspace_key}-ai-heading"
    user_heading_class = f"{workspace_key}-user-heading"
    input_panel_key = f"fable-coauthor-input-panel-{safe_command_key}"
    form_key = f"fable-coauthor-form-{safe_command_key}"
    input_key = f"fable-coauthor-user-input-{safe_command_key}"
    submitted_key = f"fable-coauthor-submitted-{safe_command_key}"
    output_id = f"fable-coauthor-bubble-{safe_id}-output"

    # Older screen callers still pass the generic chat placeholder explicitly.
    # Replace it with the BIOS-style file path while preserving custom copy.
    if str(command_placeholder or "").strip().casefold() in {
        "",
        "write your message...",
        "write your message…",
    }:
        command_placeholder = r"C:\FABLE_REALM\STORY\INPUT.TXT >_"

    # When used in Concept, its parent supplies top/right/bottom/left.
    # Keep both dimensions automatic so those insets define the final box.
    # Forcing 100% here makes the offset start plus a full parent size, which
    # pushes the lower input outside the card.
    if workspace_height is None:
        workspace_sizing_css = (
            "width: auto !important;"
            "height: auto !important;"
            "min-width: 0 !important;"
            "min-height: 0 !important;"
            "max-width: none !important;"
            "max-height: none !important;"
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

        /* This is the same Streamlit block anchored by Concept's top/right/
           bottom/left insets. Auto dimensions are essential: the insets own
           its bounds, then the grid divides the available height. */
        .st-key-{workspace_key}[data-testid="stVerticalBlock"] {{
            display: grid !important;
            grid-template-columns: minmax(0, 1fr) !important;
            grid-template-rows: 20px minmax(0, 4fr) 20px minmax({user_min_height}px, 1fr) !important;
            grid-auto-rows: 0 !important;
            gap: 8px !important;
            box-sizing: border-box !important;
            {workspace_sizing_css}
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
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
        .st-key-{workspace_key}[data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:nth-child(1),
        .st-key-{workspace_key}[data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:nth-child(3) {{
            height: 20px !important;
            min-height: 20px !important;
            max-height: 20px !important;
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
            grid-row: 4 !important;
            display: flex !important;
            height: 100% !important;
            max-height: 100% !important;
        }}
        .st-key-{workspace_key}[data-testid="stVerticalBlock"] > *:has(.st-key-{input_panel_key}) {{
            grid-row: 4 !important;
            display: flex !important;
            width: 100% !important;
            height: 100% !important;
            min-width: 0 !important;
            min-height: 0 !important;
            max-height: 100% !important;
            overflow: hidden !important;
        }}
        /* BIOS terminal: monochrome display, text begins at the top, and
           Enter is handled by the shared runtime. */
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
            overflow: hidden !important;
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
            border-radius: 8px !important;
            overflow: hidden !important;
            clip-path: inset(0 round 8px) !important;
            background: #252630 !important;
        }}

        .st-key-{input_key} [data-baseweb="textarea"],
        .st-key-{input_panel_key} [data-baseweb="textarea"] {{
            flex: 1 1 auto !important;
            border: 0 !important;
            border-radius: 8px !important;
            background: #070909 !important;
            box-shadow: none !important;
            overflow: hidden !important;
            clip-path: inset(0 round 8px) !important;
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
            border-radius: 8px !important;
            overflow: hidden !important;
            background: #262730 !important;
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
            border-radius: 8px !important;
            padding: 13px 15px !important;
            border: 0 !important;
            outline: 0 !important;
            background: transparent !important;
            color: {USER_TERMINAL_TEXT} !important;
            caret-color: {USER_TERMINAL_TEXT} !important;
            caret-shape: block !important;
            font-family: "Lucida Console", "Consolas", "Courier New", monospace !important;
            font-size: 12px !important;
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
            color: rgba(166, 173, 183, .56) !important;
            font-family: "Lucida Console", "Consolas", "Courier New", monospace !important;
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
        </style>
        """,
        unsafe_allow_html=True,
    )

    pending_command = str(
        st.session_state.get(submitted_key, "") or ""
    ).strip()
    is_thinking = bool(pending_command)
    if is_thinking:
        message = "FABLE REALM // STORY COMPILER v1.4"

    submitted_command = None
    with st.container(key=workspace_key):
        st.html(
            f"""
            <div class="{ai_heading_class}" style="
                display:flex;align-items:center;width:100%;height:100%;
                color:#F1E6D2;font:700 13px/1.3 Arial,sans-serif;">
                AI OUTPUT · CHANNEL 01
            </div>
            """
        )

        render_coauthor_bubble(
            message,
            message_id=f"{safe_id}-output",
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
            <div class="{user_heading_class}" style="
                display:flex;align-items:center;width:100%;height:100%;
                color:#F1E6D2;font:700 13px/1.3 Arial,sans-serif;">
                USER MESSAGE · CHANNEL 02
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

