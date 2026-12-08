from html import escape
import hashlib
import re

import streamlit as st
import streamlit.components.v1 as components

from src.fable_realm.ui.navigation import navigate_to, render_navigation
from src.fable_realm.ui.workflow_progress import render_workflow_progress
from src.fable_realm.ui.ai_coauthor import (
    render_coauthor_header,
    render_coauthor_surface,
    render_coauthor_typewriter_runtime,
    render_workflow_progress_palette,
)

DEFAULT_MODEL = "gpt-4o"

BLUEPRINT_SECTIONS = {
    "title": "Title",
    "synopsis": "Synopsis",
    "genre": "Genre",
    "world": "World",
    "main_characters": "Main Characters",
    "atmosphere": "Atmosphere",
    "main_conflict": "Main Conflict",
    "plot_outline": "Plot Outline",
    "story_direction": "Story Direction",
}

LIST_SECTIONS = [
    "main_characters",
    "plot_outline",
]


def format_value(value):

    if isinstance(value, list):
        return "\n".join(value)

    return value or ""


def parse_value(section_name, value):

    if section_name in LIST_SECTIONS:
        return [
            line.strip()
            for line in value.splitlines()
            if line.strip()
        ]

    return value.strip()


def _blueprint_review_signature(blueprint):
    """Return a stable signature for all story decisions used in AI review."""

    section_state = []
    for section_name in BLUEPRINT_SECTIONS:
        section = getattr(blueprint, section_name)
        section_state.append((
            section_name,
            format_value(section.value),
            format_value(section.source_value),
        ))

    return hashlib.sha256(repr(section_state).encode("utf-8")).hexdigest()


def _generate_coauthor_suggestion(story_ai_service, blueprint, section_name):
    """Generate one concise story-development suggestion without rewriting prose."""

    if story_ai_service is None:
        raise RuntimeError("The AI Co-Author service is not configured.")

    selected_section = getattr(blueprint, section_name)
    section_context = []
    concept_context = []

    for name, label in BLUEPRINT_SECTIONS.items():
        current = getattr(blueprint, name)
        value = format_value(current.value).strip() or "[not drafted yet]"
        source_value = format_value(current.source_value).strip()
        section_context.append(f"{label}: {value}")
        if source_value:
            concept_context.append(f"{label}: {source_value}")

    system_message = """
You are Fable Realm's AI Co-Author: a thoughtful creative partner, not a copy editor.

Review the selected Blueprint section in the context of the complete story and its original Concept.
Focus only on meaningful STORY DEVELOPMENT and STORY CONSISTENCY:
- a concrete creative opportunity involving character motivation, relationships, conflict, stakes,
  mystery, worldbuilding, consequences, plot possibilities, or emotional arcs; OR
- a genuine contradiction, missing causal link, or unclear motivation that affects the story.

Do NOT suggest grammar, punctuation, vocabulary, sentence structure, tone polishing, shortening,
lengthening, or rewriting for style. Do NOT rewrite the selected section. Do NOT invent a problem
just to criticize, and do not automatically praise every section.
Choose the single most valuable observation. When there is a meaningful opportunity, suggest one
specific story-level idea. When the section is already coherent and well-developed, recommend keeping
it only when that is genuinely the best assessment. Balance creative suggestions, consistency notes,
and keep-as-is recommendations according to the actual section; do not force a fixed ratio.
Base observations only on the supplied Concept and Blueprint, and preserve established story facts.

IMPORTANT OUTPUT FORMAT:
- Return exactly ONE short sentence, ideally 12-22 words and never more than 28 words.
- Address the author directly in a natural, conversational voice.
- Make one concrete point, not a list or explanation.
- Vary the opening naturally (for example: "I'd suggest...", "What about...", "Maybe let's...",
  "Would you consider...", or "I think this section works well...").
- No heading, bullets, paragraph, quotation marks, or rewritten section.
""".strip()

    user_message = (
        "FULL STORY BLUEPRINT:\n"
        + "\n".join(section_context)
        + "\n\nORIGINAL CONCEPT NOTES:\n"
        + ("\n".join(concept_context) if concept_context else "No separate Concept notes were saved.")
        + "\n\nSELECTED SECTION: " + BLUEPRINT_SECTIONS[section_name]
        + "\nCURRENT CONTENT: "
        + (format_value(selected_section.value).strip() or "No draft has been created for this section yet.")
        + "\n\nProvide one concise Co-Author observation for this section, focusing on creative story development or a real consistency issue—not text editing."
    )

    response = story_ai_service.generate_text(
        user_message=user_message,
        system_message=system_message,
        model=DEFAULT_MODEL,
        temperature=0.8,
        max_tokens=75,
        operation="blueprint_coauthor_suggestion",
        project_id=blueprint.project_id,
    )

    suggestion = response.content
    if not isinstance(suggestion, str) or not suggestion.strip():
        raise ValueError("The AI Co-Author returned an empty suggestion.")

    # Keep the gray review surface easy to scan: one sentence, never a mini-essay.
    suggestion = " ".join(suggestion.strip().split())
    sentence_match = re.search(r"[.!?](?:[\"'”’)]*)?(?=\s|$)", suggestion)
    if sentence_match:
        suggestion = suggestion[:sentence_match.end()].strip()

    words = suggestion.split()
    if len(words) > 28:
        suggestion = " ".join(words[:28]).rstrip(" ,;:") + "…"

    if suggestion and suggestion[-1] not in ".!?…":
        suggestion += "."

    return suggestion


def _select_blueprint_section(section_name):
    st.session_state["blueprint_active_section"] = section_name
    scroll_request = st.session_state.get("blueprint_editor_scroll_counter", 0) + 1
    st.session_state["blueprint_editor_scroll_counter"] = scroll_request
    st.session_state["blueprint_scroll_to_editor"] = scroll_request


def _signal_blueprint_render_ready():
    with st.container(key="blueprint_render_ready_helper"):
        components.html(
            r"""
            <script>
            (() => {
              let attempts = 0;
              let firstLayoutSeenAt = null;
              let lastLayoutChangeAt = null;
              let previousLayoutSignature = null;
              let stableFrameCount = 0;
              let fallbackTimeoutId = null;

              const appDocument = (() => {
                try { return window.parent.document; }
                catch (error) { return document; }
              })();
              const appWindow = appDocument.defaultView || window;

              const requiredSelectors = [
                ".st-key-blueprint_workspace_top",
                ".st-key-blueprint_topbar",
                ".st-key-blueprint_topbar [data-testid=\"stHorizontalBlock\"]",
                ".st-key-blueprint_group_seed",
                ".st-key-blueprint_group_world",
                ".st-key-blueprint_group_arc",
                ".st-key-blueprint_item_title",
                ".st-key-blueprint_item_synopsis",
                ".st-key-blueprint_item_genre",
                ".st-key-blueprint_item_world",
                ".st-key-blueprint_item_main_characters",
                ".st-key-blueprint_item_atmosphere",
                ".st-key-blueprint_item_main_conflict",
                ".st-key-blueprint_item_plot_outline",
                ".st-key-blueprint_item_story_direction",
                ".st-key-blueprint_editor",
                ".st-key-blueprint_context",
                ".st-key-blueprint_approval",
                ".st-key-blueprint_approval [data-testid=\"stHorizontalBlock\"]",
                ".st-key-blueprint_context .blueprint-source",
                ".st-key-blueprint_editor [data-testid=\"stTextArea\"] textarea",
                '[data-testid="stMain"]',
              ];

              const removeOverlay = () => {
                const overlay = appDocument.getElementById(
                  "fable-blueprint-transition-overlay"
                );

                if (fallbackTimeoutId !== null) {
                  appWindow.clearTimeout(fallbackTimeoutId);
                  fallbackTimeoutId = null;
                }

                if (overlay) overlay.remove();
                appDocument.body.classList.remove("fable-blueprint-transition");
              };

              const getLayoutSignature = () => {
                const elements = requiredSelectors.map((selector) =>
                  appDocument.querySelector(selector)
                );

                if (elements.some((element) => !element)) return null;

                const main = appDocument.querySelector(
                  '[data-testid="stMain"]'
                );

                const measurements = elements.map((element) => {
                  const rect = element.getBoundingClientRect();
                  if (rect.width <= 0 || rect.height <= 0) return null;

                  return [
                    rect.top,
                    rect.left,
                    rect.width,
                    rect.height,
                    element.scrollHeight,
                  ].map((value) => Math.round(value * 10) / 10);
                });

                if (measurements.some((measurement) => measurement === null)) {
                  return null;
                }

                measurements.push([
                  main ? main.scrollTop : null,
                  main ? main.scrollHeight : null,
                  main ? main.clientHeight : null,
                ]);

                return JSON.stringify(measurements);
              };

              const releaseOverlay = () => {
                const overlay = appDocument.getElementById(
                  "fable-blueprint-transition-overlay"
                );
                if (!overlay) return true;

                const conceptStillMounted = Boolean(
                  appDocument.querySelector(".st-key-concept_workspace")
                );
                const blueprintMounted = Boolean(
                  appDocument.querySelector(".st-key-blueprint_workspace_top")
                );
                const errorVisible = Boolean(
                  appDocument.querySelector('[data-testid="stAlert"]') ||
                  appDocument.querySelector('[data-testid="stException"]')
                );

                if (conceptStillMounted) return false;

                if (!blueprintMounted) {
                  if (errorVisible) {
                    removeOverlay();
                    return true;
                  }
                  return false;
                }

                const signature = getLayoutSignature();
                if (signature === null) {
                  previousLayoutSignature = null;
                  lastLayoutChangeAt = null;
                  stableFrameCount = 0;
                  return false;
                }

                const now = appWindow.performance.now();
                if (firstLayoutSeenAt === null) firstLayoutSeenAt = now;

                if (signature === previousLayoutSignature) {
                  stableFrameCount += 1;
                } else {
                  previousLayoutSignature = signature;
                  lastLayoutChangeAt = now;
                  stableFrameCount = 0;
                }

                const layoutHasSettled =
                  now - firstLayoutSeenAt >= 650 &&
                  now - lastLayoutChangeAt >= 220 &&
                  stableFrameCount >= 8;

                if (!layoutHasSettled) return false;

                removeOverlay();
                return true;
              };

              const waitForPageSwap = () => {
                if (releaseOverlay()) return;

                attempts += 1;
                if (attempts >= 900) {
                  const conceptStillMounted = Boolean(
                    appDocument.querySelector(".st-key-concept_workspace")
                  );
                  const blueprintMounted = Boolean(
                    appDocument.querySelector(".st-key-blueprint_workspace_top")
                  );
                  const errorVisible = Boolean(
                    appDocument.querySelector('[data-testid="stAlert"]') ||
                    appDocument.querySelector('[data-testid="stException"]')
                  );

                  if (!conceptStillMounted && (blueprintMounted || errorVisible)) {
                    removeOverlay();
                  }
                  return;
                }

                appWindow.requestAnimationFrame(waitForPageSwap);
              };

              // Never leave an update overlay on screen indefinitely if a
              // nonessential widget is absent or Streamlit fails to finish a rerun.
              fallbackTimeoutId = appWindow.setTimeout(() => {
                const conceptStillMounted = Boolean(
                  appDocument.querySelector(".st-key-concept_workspace")
                );
                const blueprintMounted = Boolean(
                  appDocument.querySelector(".st-key-blueprint_workspace_top")
                );
                const errorVisible = Boolean(
                  appDocument.querySelector('[data-testid="stAlert"]') ||
                  appDocument.querySelector('[data-testid="stException"]')
                );

                if (!conceptStillMounted && (blueprintMounted || errorVisible)) {
                  console.warn(
                    "[FABLE_BLUEPRINT_TRANSITION] Releasing overlay via safety timeout."
                  );
                  removeOverlay();
                }
              }, 12000);

              appWindow.requestAnimationFrame(() =>
                appWindow.requestAnimationFrame(waitForPageSwap)
              );
            })();
            </script>
            """,
            height=0,
            scrolling=False,
        )


def render_blueprint(services, user_id):

    project_id = st.session_state.get("concept_project_id")

    if project_id is None:
        st.error("No active project found.")
        _signal_blueprint_render_ready()
        return


    blueprint_service = services["blueprint_service"]
    project_creation_service = services["project_creation_service"]

    # LOAD AN EXISTING BLUEPRINT FIRST; SHOW THE LOADER ONLY IF GENERATION IS NEEDED

    try:
        blueprint = blueprint_service.get_blueprint(
            project_id=project_id,
            user_id=user_id,
        )
    except Exception as error:
        st.error(f"Could not load the Blueprint: {error}")
        _signal_blueprint_render_ready()
        return

    if blueprint is None:

        st.html("""
        <style>
        [data-testid="stAppViewContainer"]:has([data-testid="stSpinner"])::before {
            content: "";
            position: fixed !important;
            inset: 0 !important;
            z-index: 999999 !important;
            background: #080b11 !important;
            pointer-events: auto !important;
        }

        body:has([data-testid="stSpinner"]) .st-key-app_nav_home,
        body:has([data-testid="stSpinner"]) .st-key-app_nav_back {
            display: none !important;
        }

        [data-testid="stSpinner"] {
            position: fixed !important;
            left: 50% !important;
            top: 50% !important;
            right: auto !important;
            bottom: auto !important;
            z-index: 1000003 !important;
            display: flex !important;
            flex-direction: row !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 9px !important;
            box-sizing: border-box !important;
            width: max-content !important;
            max-width: calc(100vw - 32px) !important;
            min-height: 0 !important;
            padding: 8px 14px !important;
            transform: translate(-50%, -50%) !important;
            border: 1px solid rgba(214,183,126,.4) !important;
            border-radius: 999px !important;
            background: rgba(12,16,23,.96) !important;
            box-shadow: 0 4px 15px rgba(0,0,0,.2) !important;
            color: #E0D6C4 !important;
        }

        [data-testid="stSpinner"] > div {
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 0 !important;
            flex: 0 0 18px !important;
            width: 18px !important;
            height: 18px !important;
        }

        /* Keep Streamlit's accessible status text without a second visible label. */
        [data-testid="stSpinner"] > div > div {
            position: absolute !important;
            width: 1px !important;
            height: 1px !important;
            padding: 0 !important;
            margin: -1px !important;
            overflow: hidden !important;
            clip: rect(0, 0, 0, 0) !important;
            clip-path: inset(50%) !important;
            white-space: nowrap !important;
        }

        [data-testid="stSpinner"]::before {
            content: none !important;
            display: none !important;
        }

        [data-testid="stSpinner"]::after {
            content: "Generating your Story Blueprint...";
            display: block;
            color: #F1E6D2;
            font-family: Georgia, serif;
            font-size: 12px;
            line-height: 18px;
            white-space: nowrap;
        }

        [data-testid="stSpinner"] > div > i {
            box-sizing: content-box !important;
            flex: 0 0 14px !important;
            width: 14px !important;
            height: 14px !important;
            margin: 0 !important;
            border-width: 2px !important;
            border-color: rgba(214,183,126,.25) !important;
            border-top-color: #D6B77E !important;
            border-right-color: #D6B77E !important;
            border-radius: 50% !important;
        }
        </style>
        """)

        try:
            with st.spinner("Generating your Story Blueprint..."):
                _, blueprint = project_creation_service.generate_project_blueprint(
                    project_id=project_id,
                    model=DEFAULT_MODEL,
                    user_id=user_id,
                )
        except Exception as error:
            st.error(f"Could not generate the Blueprint: {error}")
            _signal_blueprint_render_ready()
            return

        if blueprint is None:
            st.error("Blueprint generation finished without returning a result.")
            _signal_blueprint_render_ready()
            return

    st.session_state["_blueprint_loaded_project_id"] = project_id

    # INITIALIZE SELECTED SECTION

    if "blueprint_active_section" not in st.session_state:
        st.session_state["blueprint_active_section"] = "title"

    active_section = st.session_state["blueprint_active_section"]

    if active_section not in BLUEPRINT_SECTIONS:
        active_section = "title"
        st.session_state["blueprint_active_section"] = active_section

    editor_revision = st.session_state.get("blueprint_editor_revision", 0)

    accepted_sections = 0
    sections_in_review = 0
    for section_name in BLUEPRINT_SECTIONS:
        section = getattr(blueprint, section_name)
        if section.accepted:
            accepted_sections += 1
        elif section.value:
            sections_in_review += 1

    total_sections = len(BLUEPRINT_SECTIONS)
    progress_percentage = accepted_sections / total_sections * 100
    section_number = list(BLUEPRINT_SECTIONS).index(active_section) + 1
    section = getattr(blueprint, active_section)
    label = BLUEPRINT_SECTIONS[active_section]


    # Shared workflow header: match Concept's vertical placement and spacing.
    with st.container(key="blueprint_workspace_top"):
      render_navigation("blueprint", back_page="concept")
      render_workflow_progress(
          active_step=2,
          completed_items=accepted_sections,
          total_items=total_sections,
      )
      render_workflow_progress_palette()
    studio_locked = accepted_sections < total_sections

    with st.container(key="blueprint_topbar"):
        header_copy_column, header_progress_column, header_action_column = st.columns(
            [1.35, 2.05, 1.2],
            gap="medium",
        )

        with header_copy_column:
            st.html("""
              <div class="blueprint-page-head">
                <div class="blueprint-eyebrow">STORY DEVELOPMENT · STEP TWO</div>
                <div class="blueprint-heading">Shape the story blueprint</div>
                <p class="blueprint-map-copy">Select a section to edit its draft, revisit its original concept, or ask AI to refine it.</p>
              </div>
            """)

        with header_progress_column:
            st.html(f"""
              <div class="blueprint-top-progress">
                <div class="blueprint-approval-status">
                  <span><strong>{accepted_sections}</strong> of {total_sections} sections approved</span>
                  <span class="blueprint-approval-ready">{sections_in_review} ready for review</span>
                </div>
                <div class="blueprint-approval-progress" role="progressbar" aria-label="Approved story sections" aria-valuemin="0" aria-valuemax="{total_sections}" aria-valuenow="{accepted_sections}">
                  <div class="blueprint-approval-progress-fill" style="width:{progress_percentage:.1f}%"></div>
                </div>
              </div>
            """)

        with header_action_column:
            with st.container(key="blueprint_studio_action"):
                if studio_locked:
                    st.html(
                        """
                        <div class="blueprint-locked-action" aria-disabled="true">
                            <span>CONTINUE TO STUDIO</span>
                            <span class="fable-button__lock" aria-label="Locked"></span>
                        </div>
                        """
                    )
                else:
                    st.button(
                        "CONTINUE TO STUDIO  →",
                        key="blueprint_go_studio",
                        type="secondary",
                        use_container_width=True,
                        on_click=navigate_to,
                        args=("studio",),
                    )

    groups = [
        ("seed", "✦", "THE SPARK", "The heart of the idea", ("title", "synopsis", "genre")),
        ("world", "◎", "THE WORLD", "Where it all unfolds", ("world", "main_characters", "atmosphere")),
        ("arc", "↗", "THE STORY ARC", "What drives the tale", ("main_conflict", "plot_outline", "story_direction")),
    ]
    group_columns = st.columns(3, gap="small")
    for group_column, (group_key, group_number, group_title, group_note, section_names) in zip(group_columns, groups):
        with group_column:
            with st.container(key=f"blueprint_group_{group_key}"):
                st.html(f"""
                  <div class="blueprint-group-head">
                    <div class="blueprint-group-mark">{group_number}</div>
                    <div><div class="blueprint-group-title">{group_title}</div>
                    <div class="blueprint-group-note">{group_note}</div></div>
                  </div>
                """)
                for section_name in section_names:
                    current = getattr(blueprint, section_name)
                    index = list(BLUEPRINT_SECTIONS).index(section_name) + 1
                    if current.accepted:
                        state = "ACCEPTED"
                        state_key = "accepted"
                    elif current.value:
                        state = "READY FOR REVIEW"
                        state_key = "review"
                    else:
                        state = "＋  NEEDS A FIRST DRAFT"
                        state_key = "draft"
                    excerpt = format_value(current.value) or format_value(current.source_value)
                    excerpt = " ".join(excerpt.split())
                    if len(excerpt) > 90:
                        excerpt = excerpt[:87].rsplit(" ", 1)[0] + "…"
                    if not excerpt:
                        excerpt = "A blank page, ready for your idea."
                    with st.container(key=f"blueprint_item_{section_name}"):
                        st.html(
                            f'<span class="blueprint-item-status-marker '
                            f'blueprint-item-status-marker--{state_key}" '
                            'aria-hidden="true"></span>'
                        )
                        st.button(
                            f"**{index:02d} {BLUEPRINT_SECTIONS[section_name]}**\n\n{state}\n\n{excerpt}",
                            key=f"nav_{section_name}",
                            use_container_width=True,
                            type="primary" if section_name == active_section else "secondary",
                            on_click=_select_blueprint_section,
                            args=(section_name,),
                        )

    editor_column, context_column = st.columns([2.03, 1], gap="small")
    with editor_column:
      with st.container(key="blueprint_editor"):
            if section.accepted:
                status_label = "ACCEPTED"
                status_icon_html = (
                    '<span class="blueprint-status-check" aria-hidden="true">✓</span>'
                )
                editor_note = "This section has been approved."
            elif section.value:
                status_label = "READY FOR REVIEW"
                # st.html sanitizes inline SVG in this status chip. Render the
                # exact map loop through the shared CSS icon class instead.
                status_icon_html = (
                    '<span class="blueprint-status-loop" aria-hidden="true"></span>'
                )
                editor_note = "Review the draft, then save your edits or approve it."
            else:
                status_label = "NEEDS A FIRST DRAFT"
                status_icon_html = ""
                editor_note = "Write your draft here, then save it before approval."

            st.html(f"""
              <div class="blueprint-section-meta">
                <div><div class="blueprint-panel-kicker">SECTION {section_number:02d} / {total_sections:02d}</div>
                <div class="blueprint-panel-title">{label}</div>
                <div class="blueprint-editor-note">{editor_note}</div></div>
                <div class="blueprint-status-chip" style="display:inline-flex;align-items:center;gap:5px;">{status_icon_html}{status_label}</div>
              </div>
            """)

            current_value = st.text_area(
                "Edit your proposal",
                value=format_value(section.value),
                height=220,
                label_visibility="collapsed",
                key=f"blueprint_editor_{active_section}_{editor_revision}",
                placeholder=f"Develop the {label.lower()} for your story…",
            )
            has_changes = current_value != format_value(section.value)

            save_column, accept_column = st.columns([1, 1], gap="small")
            with save_column:
                with st.container(key="blueprint_save_action"):
                    if not has_changes:
                        st.html(
                            """
                            <div class="blueprint-locked-action" aria-disabled="true">
                                <span>SAVE DRAFT</span>
                            </div>
                            """
                        )
                    elif st.button("SAVE DRAFT", key=f"save_{active_section}", use_container_width=True):
                        try:
                            blueprint_service.update_section(
                                project_id=project_id,
                                section_name=active_section,
                                value=parse_value(active_section, current_value),
                                user_id=user_id,
                            )
                            st.session_state["blueprint_editor_revision"] = editor_revision + 1
                            st.rerun()
                        except Exception as error:
                            st.error(f"Could not save changes: {error}")


            with accept_column:
                can_accept = bool(section.value) and not has_changes and not section.accepted

                def accept_active_section():
                    # The callback can be invoked only for a section that is
                    # still eligible for approval in the current render.
                    if not can_accept:
                        return

                    try:
                        blueprint_service.accept_section(
                            project_id=project_id,
                            section_name=active_section,
                            user_id=user_id,
                        )
                        if accepted_sections + 1 >= total_sections:
                            st.session_state["blueprint_scroll_to_studio"] = True
                        st.session_state.pop("_blueprint_accept_error", None)
                    except Exception as error:
                        st.session_state["_blueprint_accept_error"] = (
                            f"Could not accept section: {error}"
                        )

                # Keep the accept widget's kind and DOM identity unchanged.
                # A CSS marker controls the locked appearance without switching
                # the Streamlit button from primary to secondary after approval.
                with st.container(key=f"blueprint_accept_action_{active_section}"):
                    accept_state = "ready" if can_accept else "locked"
                    st.html(
                        f'<span class="blueprint-accept-state-marker '
                        f'blueprint-accept-state-marker--{accept_state}" '
                        'aria-hidden="true"></span>'
                    )
                    st.button(
                        "ACCEPT THIS SECTION  →",
                        key=f"accept_{active_section}",
                        type="primary",
                        use_container_width=True,
                        disabled=not can_accept,
                        on_click=accept_active_section,
                    )


            accept_error = st.session_state.pop("_blueprint_accept_error", None)
            if accept_error:
                st.error(accept_error)

    with context_column:
      with st.container(key="blueprint_context"):
        render_coauthor_header(wrapper_class="blueprint-context-head")

        # Keep the suggestion and both loading states inside the same gray
        # Co-Author surface. The spinner is anchored near its lower edge.
        suggestion_placeholder = st.empty()
        review_signature = _blueprint_review_signature(blueprint)
        suggestion_cache = st.session_state.setdefault(
            "blueprint_coauthor_suggestion_cache", {}
        )
        suggestion_cache_key = (str(project_id), active_section)
        cached_suggestion = suggestion_cache.get(suggestion_cache_key)
        animated_suggestions = st.session_state.setdefault(
            "blueprint_coauthor_animated_suggestions", set()
        )
        animation_signature = (
            str(project_id),
            active_section,
            review_signature,
            bool(section.accepted),
        )

        # Render the chat input BEFORE any synchronous AI request. This keeps
        # the Co-Author input visible while an automatic review is running.
        instruction = st.chat_input(
            "Tell your AI Co-Author what you'd like to change...",
            key=f"blueprint_improve_{active_section}",
        )

        def render_coauthor_loading(message):
            with suggestion_placeholder.container():
                st.html(f"""
                  <div class="blueprint-source blueprint-source--loading"
                       style="height:370px; min-height:370px; max-height:370px; flex:0 0 370px;">
                    <div style="flex:1 1 auto; min-height:0;"></div>
                    <div class="blueprint-coauthor-loading-status"
                         style="display:flex; justify-content:center; align-items:center; flex:0 0 52px; margin-top:auto; margin-bottom:8px;">
                      <span class="blueprint-refining-pill">
                        <span class="blueprint-refining-ring"></span>
                        <span>{escape(message)}</span>
                      </span>
                    </div>
                  </div>
                """)

        def render_coauthor_message(message, animate=False, animation_token=None):
            """Render the shared terminal-style Co-Author response surface."""
            message_id = hashlib.sha1(
                f"{project_id}:{active_section}:{review_signature}:{animation_token!r}:{message}".encode("utf-8")
            ).hexdigest()[:12]
            with suggestion_placeholder.container():
                render_coauthor_surface(
                    message,
                    message_id=f"blueprint-{message_id}",
                    height=370,
                    padding_top=19,
                    padding_left=17,
                    animate=animate,
                )

        if has_changes:
            suggestion_text = (
                "Save your draft to let me review the latest story decisions for "
                "creative opportunities and consistency."
            )
            # Animate this reminder once per editing session. Streamlit can
            # rerun while the user is editing, so editor_revision keeps the
            # same reminder from restarting on every rerun.
            draft_animation_signature = (
                "unsaved-draft",
                str(project_id),
                active_section,
                editor_revision,
            )
            should_animate = draft_animation_signature not in animated_suggestions
            render_coauthor_message(
                suggestion_text,
                animate=should_animate,
                animation_token=draft_animation_signature,
            )
            if should_animate:
                animated_suggestions.add(draft_animation_signature)
        else:
            if (
                cached_suggestion is None
                or cached_suggestion.get("signature") != review_signature
            ):
                render_coauthor_loading("Thinking about this section…")

                try:
                    suggestion_text = _generate_coauthor_suggestion(
                        story_ai_service=blueprint_service.story_ai_service,
                        blueprint=blueprint,
                        section_name=active_section,
                    )
                    cached_suggestion = {
                        "signature": review_signature,
                        "text": suggestion_text,
                    }
                    suggestion_cache[suggestion_cache_key] = cached_suggestion
                except Exception as error:
                    suggestion_text = (
                        "I couldn't review this section just now. You can still share "
                        "your thoughts and develop the story with me below."
                    )
                    cached_suggestion = {
                        "signature": review_signature,
                        "text": suggestion_text,
                        "error": str(error),
                    }
                    suggestion_cache[suggestion_cache_key] = cached_suggestion

                should_animate = animation_signature not in animated_suggestions
                render_coauthor_message(
                    suggestion_text,
                    animate=should_animate,
                    animation_token=animation_signature,
                )
                if should_animate:
                    animated_suggestions.add(animation_signature)
            else:
                suggestion_text = cached_suggestion["text"]
                should_animate = animation_signature not in animated_suggestions
                render_coauthor_message(
                    suggestion_text,
                    animate=should_animate,
                    animation_token=animation_signature,
                )
                if should_animate:
                    animated_suggestions.add(animation_signature)

        if instruction is not None:
            if not instruction.strip():
                st.warning("Add a direction for your co-author first.")
            elif has_changes:
                st.warning("Save your draft before asking the co-author to refine it.")
            else:
                try:
                    # Reuse the same gray suggestion area; do not create a
                    # second spinner below it or replace the chat input.
                    render_coauthor_loading("Refining this section…")
                    current_suggestion = suggestion_cache.get(suggestion_cache_key, {}).get(
                        "text", ""
                    )
                    coauthor_instruction = (
                        "Act as a story-development partner, not a copy editor. Focus only on meaningful "
                        "narrative development or consistency: character motivations, relationships, "
                        "stakes, conflict, worldbuilding, mysteries, causality, consequences, and plot direction. "
                        "Do not polish prose, correct grammar, change wording for style, shorten text, or "
                        "rewrite sentences unless a wording change is strictly necessary to express a requested "
                        "story-level change. Preserve all unrelated established story facts.\n\n"
                        f"CURRENT CO-AUTHOR OBSERVATION: {current_suggestion or 'No automatic observation is available.'}\n\n"
                        f"AUTHOR'S MESSAGE: {instruction}"
                    )
                    blueprint_service.generate_section_update(
                        project_id=project_id,
                        section_name=active_section,
                        user_instruction=coauthor_instruction,
                        model=DEFAULT_MODEL,
                        user_id=user_id,
                    )
                    st.session_state["blueprint_editor_revision"] = editor_revision + 1
                    st.rerun()
                except Exception as error:
                    st.error(f"Could not improve section: {error}")

    if accepted_sections == total_sections:
        approval_title = "Blueprint approved"
        approval_subtitle = (
            "Your story plan is complete."
        )
    elif sections_in_review > 0:
        approval_title = "Ready to move on?"
        approval_subtitle = "Accept every section in review at once."
    else:
        approval_title = "Approve finished sections"
        approval_subtitle = "Complete a draft to make it ready for approval."

    with st.container(key="blueprint_approval"):
        approval_summary_column, approval_progress_column, approval_action_column = st.columns(
            [1.0, 2.4, 1.35],
            gap="small",
        )

        with approval_summary_column:
            st.html(f"""
              <div class="blueprint-approval-copy">
                <div class="blueprint-approval-title">{approval_title}</div>
                <div class="blueprint-approval-subtitle">{approval_subtitle}</div>
              </div>
            """)

        with approval_progress_column:
            st.html(f"""
              <div class="blueprint-approval-copy">
                <div class="blueprint-approval-status">
                  <span><strong>{accepted_sections}</strong> of {total_sections} sections approved</span>
                  <span class="blueprint-approval-ready">{sections_in_review} ready for review</span>
                </div>
                <div class="blueprint-approval-progress" role="progressbar" aria-label="Approved story sections" aria-valuemin="0" aria-valuemax="{total_sections}" aria-valuenow="{accepted_sections}">
                  <div class="blueprint-approval-progress-fill" style="width:{progress_percentage:.1f}%"></div>
                </div>
              </div>
            """)

        with approval_action_column:
            if accepted_sections == total_sections:
                approval_button_label = "BLUEPRINT APPROVED  ✓"
                approval_button_disabled = True
            elif sections_in_review > 0:
                if sections_in_review == 1:
                    approval_button_label = "ACCEPT LAST SECTION  →"
                else:
                    approval_button_label = f"ACCEPT ALL {sections_in_review} SECTIONS  →"
                approval_button_disabled = False
            else:
                approval_button_label = "COMPLETE A DRAFT TO CONTINUE"
                approval_button_disabled = True

            if approval_button_disabled:
                st.html(
                    f"""
                    <div class="blueprint-locked-action blueprint-approval-inactive-action" aria-disabled="true">
                        <span>{escape(approval_button_label)}</span>
                    </div>
                    """
                )
            elif st.button(
                approval_button_label,
                key="blueprint_approve_all",
                use_container_width=True,
            ):
                try:
                    blueprint_service.accept_all(project_id=project_id, user_id=user_id)
                    if accepted_sections + sections_in_review >= total_sections:
                        st.session_state["blueprint_scroll_to_studio"] = True
                    st.rerun()
                except Exception as error:
                    st.error(f"Could not approve sections: {error}")

    scroll_request = st.session_state.pop("blueprint_scroll_to_editor", None)
    if scroll_request is not None:
        scroll_script = """
          <script>
            const scrollRequest = __SCROLL_REQUEST__;

            const revealBlueprintEditor = () => {
              try {
                const editor = window.parent.document.querySelector(
                  '.st-key-blueprint_editor'
                );

                if (editor) {
                  editor.dataset.scrollRequest = String(scrollRequest);
                  editor.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
              } catch (error) {
                const editor = document.querySelector('.st-key-blueprint_editor');

                if (editor) {
                  editor.dataset.scrollRequest = String(scrollRequest);
                  editor.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
              }
            };

            requestAnimationFrame(() => {
              requestAnimationFrame(revealBlueprintEditor);
            });
            setTimeout(revealBlueprintEditor, 220);
          </script>
        """.replace("__SCROLL_REQUEST__", str(scroll_request))
        try:
            st.html(scroll_script, unsafe_allow_javascript=True)
        except TypeError:
            components.html(scroll_script, height=0)

    scroll_to_studio = st.session_state.pop("blueprint_scroll_to_studio", False)
    if scroll_to_studio:
        studio_scroll_script = """
          <script>
            (() => {
              const appDocument = (() => {
                try { return window.parent.document; }
                catch (error) { return document; }
              })();
              const revealStudioButton = () => {
                const topbar = appDocument.querySelector('.st-key-blueprint_topbar');
                if (topbar) {
                  topbar.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
              };
              requestAnimationFrame(() => requestAnimationFrame(revealStudioButton));
              setTimeout(revealStudioButton, 250);
            })();
          </script>
        """
        try:
            st.html(studio_scroll_script, unsafe_allow_javascript=True)
        except TypeError:
            components.html(studio_scroll_script, height=0)

    source_size_script = """
      <script>
        (() => {
          const appDocument = (() => {
            try { return window.parent.document; }
            catch (error) { return document; }
          })();
          const appWindow = appDocument.defaultView || window;

          const setFixedSize = (element, height) => {
            if (!element) return;
            const value = `${height}px`;
            element.style.setProperty('height', value, 'important');
            element.style.setProperty('min-height', value, 'important');
            element.style.setProperty('max-height', value, 'important');
            element.style.setProperty('flex', `0 0 ${value}`, 'important');
            element.style.setProperty('box-sizing', 'border-box', 'important');
          };

          const clearFixedSize = (element) => {
            if (!element) return;
            ['height', 'min-height', 'max-height', 'flex', 'overflow'].forEach((name) => {
              element.style.removeProperty(name);
            });
          };

          // Align the chat input's vertical center with the two action buttons.
          // Keep the chat input's original CSS height and dimensions unchanged.
          // Measure the actual visible controls, not their Streamlit columns.
          const alignChatWithEditorActions = (editorPanel, contextPanel) => {
            const saveControl = editorPanel.querySelector(
              '.st-key-blueprint_save_action [data-testid="stButton"] button, ' +
              '.st-key-blueprint_save_action .blueprint-locked-action'
            );
            const acceptControl = editorPanel.querySelector(
              '[class*="st-key-blueprint_accept_action_"] [data-testid="stButton"] button, ' +
              '[class*="st-key-blueprint_accept_action_"] .blueprint-locked-action'
            );
            const chatInput = contextPanel.querySelector('[data-testid="stChatInput"]');

            if (!saveControl || !acceptControl || !chatInput) return;

            const saveRect = saveControl.getBoundingClientRect();
            const acceptRect = acceptControl.getBoundingClientRect();
            if (saveRect.height <= 0 || acceptRect.height <= 0) return;

            // Remove only inline sizing left by the earlier alignment attempt.
            // The chat field returns to its native stylesheet-defined height.
            ['height', 'min-height', 'max-height', 'flex', 'box-sizing', 'display', 'align-items']
              .forEach((name) => chatInput.style.removeProperty(name));

            const saveCenter = saveRect.top + saveRect.height / 2;
            const acceptCenter = acceptRect.top + acceptRect.height / 2;
            const targetCenter = (saveCenter + acceptCenter) / 2;

            // Clear the previous translation before measuring, so repeated
            // Streamlit reruns never accumulate offsets or change field height.
            chatInput.style.setProperty('transform', 'none', 'important');
            const chatRect = chatInput.getBoundingClientRect();
            if (chatRect.height <= 0) return;

            const chatCenter = chatRect.top + chatRect.height / 2;
            const correction = targetCenter - chatCenter;
            chatInput.style.setProperty(
              'transform',
              `translateY(${correction}px)`,
              'important'
            );
          };
          const restoreChatPosition = (contextPanel) => {
            const chatInput = contextPanel.querySelector('[data-testid="stChatInput"]');
            if (!chatInput) return;
            ['height', 'min-height', 'max-height', 'flex', 'box-sizing', 'display', 'align-items', 'transform'].forEach((name) => {
              chatInput.style.removeProperty(name);
            });
          };

          const syncSourceGeometry = () => {
            const editor = appDocument.querySelector(
              '.st-key-blueprint_editor [data-testid="stTextArea"] textarea'
            );
            const editorPanel = appDocument.querySelector('.st-key-blueprint_editor');
            const contextPanel = appDocument.querySelector('.st-key-blueprint_context');
            const source = appDocument.querySelector(
              '.st-key-blueprint_context .blueprint-source'
            ) || document.querySelector('.blueprint-source');

            if (!editor || !editorPanel || !contextPanel || !source) return;

            const editorRect = editor.getBoundingClientRect();
            const editorPanelRect = editorPanel.getBoundingClientRect();
            const contextPanelRect = contextPanel.getBoundingClientRect();
            const sourceRect = source.getBoundingClientRect();

            if (
              editorRect.width <= 0 || editorRect.height <= 0 ||
              editorPanelRect.width <= 0 || editorPanelRect.height <= 0 ||
              sourceRect.width <= 0 || sourceRect.height <= 0
            ) return;

            // Desktop: the right Co-Author card follows the LEFT editor card's
            // rendered height. The left card is never resized by this script.
            const cardsAreSideBySide =
              Math.abs(editorPanelRect.top - contextPanelRect.top) < 24 &&
              editorPanelRect.right <= contextPanelRect.left + 24;

            const contextBlock = contextPanel.querySelector(
              ':scope > [data-testid="stVerticalBlock"]'
            );
            const contextColumn = contextPanel.closest('[data-testid="column"]');

            if (cardsAreSideBySide) {
              const panelHeight = editorPanelRect.height;
              setFixedSize(contextPanel, panelHeight);
              contextPanel.style.setProperty('overflow', 'hidden', 'important');
              if (contextBlock) {
                contextBlock.style.setProperty('height', '100%', 'important');
                contextBlock.style.setProperty('min-height', '0', 'important');
                contextBlock.style.setProperty('max-height', '100%', 'important');
                contextBlock.style.setProperty('overflow', 'hidden', 'important');
              }
              if (contextColumn) {
                contextColumn.style.setProperty('height', `${panelHeight}px`, 'important');
                contextColumn.style.setProperty('min-height', `${panelHeight}px`, 'important');
                contextColumn.style.setProperty('max-height', `${panelHeight}px`, 'important');
              }
            } else {
              // On narrow layouts the cards stack vertically; do not force
              // the desktop panel height onto the responsive layout.
              clearFixedSize(contextPanel);
              contextPanel.style.removeProperty('overflow');
              if (contextBlock) {
                ['height', 'min-height', 'max-height', 'overflow'].forEach((name) => {
                  contextBlock.style.removeProperty(name);
                });
              }
              if (contextColumn) {
                ['height', 'min-height', 'max-height'].forEach((name) => {
                  contextColumn.style.removeProperty(name);
                });
              }
            }

            // Match the gray suggestion window to the left text editor field.
            // Its own overflow stays scrollable so long text cannot enlarge cards.
            const sourceHeight = editorRect.height;
            const sourceContainer = source.closest('[data-testid="stElementContainer"]') || source;
            setFixedSize(source, sourceHeight);
            setFixedSize(sourceContainer, sourceHeight);
            source.style.setProperty('overflow-y', 'auto', 'important');
            source.style.setProperty('overscroll-behavior', 'auto', 'important');

            // Align gray content with the editor field without changing flow
            // or moving the chat input below it.
            const previousOffset = Number.parseFloat(
              sourceContainer.dataset.blueprintEditorTopOffset || '0'
            ) || 0;

            if (cardsAreSideBySide) {
              const unshiftedSourceTop = sourceRect.top - previousOffset;
              const offset = editorRect.top - unshiftedSourceTop;
              sourceContainer.style.setProperty('position', 'relative', 'important');
              sourceContainer.style.setProperty('top', `${offset}px`, 'important');
              sourceContainer.dataset.blueprintEditorTopOffset = String(offset);
              // Center the chat input on the left-side action buttons.
              alignChatWithEditorActions(editorPanel, contextPanel);
            } else {
              sourceContainer.style.removeProperty('top');
              sourceContainer.style.removeProperty('position');
              delete sourceContainer.dataset.blueprintEditorTopOffset;
              restoreChatPosition(contextPanel);
            }
          };

          let syncFrame = null;
          const scheduleSync = () => {
            if (syncFrame !== null) {
              appWindow.cancelAnimationFrame(syncFrame);
            }
            syncFrame = appWindow.requestAnimationFrame(() => {
              syncFrame = null;
              syncSourceGeometry();
            });
          };

          requestAnimationFrame(() => requestAnimationFrame(scheduleSync));
          appWindow.setTimeout(scheduleSync, 100);
          appWindow.setTimeout(scheduleSync, 280);
          appWindow.setTimeout(scheduleSync, 650);

          if (appWindow.__blueprintSourceGeometryObserver) {
            appWindow.__blueprintSourceGeometryObserver.disconnect();
          }
          if (appWindow.__blueprintSourceGeometryResize) {
            appWindow.removeEventListener(
              'resize',
              appWindow.__blueprintSourceGeometryResize
            );
          }

          if (appWindow.ResizeObserver) {
            const editor = appDocument.querySelector(
              '.st-key-blueprint_editor [data-testid="stTextArea"] textarea'
            );
            const editorPanel = appDocument.querySelector('.st-key-blueprint_editor');
            const saveControl = editorPanel && editorPanel.querySelector(
              '.st-key-blueprint_save_action [data-testid="stButton"] button, ' +
              '.st-key-blueprint_save_action .blueprint-locked-action'
            );
            const acceptControl = editorPanel && editorPanel.querySelector(
              '[class*="st-key-blueprint_accept_action_"] [data-testid="stButton"] button, ' +
              '[class*="st-key-blueprint_accept_action_"] .blueprint-locked-action'
            );
            const contextPanel = appDocument.querySelector('.st-key-blueprint_context');
            const chatInput = contextPanel && contextPanel.querySelector(
              '[data-testid="stChatInput"]'
            );
            if (editor || editorPanel || saveControl || acceptControl || chatInput) {
              appWindow.__blueprintSourceGeometryObserver =
                new appWindow.ResizeObserver(scheduleSync);
              [editor, editorPanel, saveControl, acceptControl, chatInput]
                .filter(Boolean)
                .forEach((element) => {
                  appWindow.__blueprintSourceGeometryObserver.observe(element);
                });
            }
          }

          appWindow.__blueprintSourceGeometryResize = scheduleSync;
          appWindow.addEventListener(
            'resize',
            appWindow.__blueprintSourceGeometryResize,
            { passive: true }
          );

          // Re-run the existing geometry sync. This keeps the previously
          // approved chat-input position and dimensions unchanged.
          appWindow.setTimeout(scheduleSync, 120);
        })();
      </script>
    """
    with st.container(key="blueprint_source_height_helper"):
        try:
            st.html(source_size_script, unsafe_allow_javascript=True)
        except TypeError:
            components.html(source_size_script, height=0)
        render_coauthor_typewriter_runtime()

    _signal_blueprint_render_ready()


