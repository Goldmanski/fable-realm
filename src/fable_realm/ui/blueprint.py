from html import escape
import hashlib
import re

import streamlit as st
import streamlit.components.v1 as components

from src.fable_realm.ui.navigation import navigate_to, render_navigation
from src.fable_realm.ui.workflow_progress import render_workflow_progress
from src.fable_realm.ui.ai_coauthor import (
    render_coauthor_header,
    render_coauthor_workspace,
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


def _request_blueprint_overview():
    scroll_request = st.session_state.get("blueprint_overview_scroll_counter", 0) + 1
    st.session_state["blueprint_overview_scroll_counter"] = scroll_request
    st.session_state["blueprint_scroll_to_overview"] = scroll_request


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
                ".st-key-blueprint_context .fable-coauthor-heading--bios",
                '.st-key-blueprint_context [class*="st-key-fable-coauthor-workspace-"]',
                '.st-key-blueprint_context [data-testid="stTextArea"] textarea',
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


def _render_blueprint_script(script, helper_key):
    """Render a controller script without adding vertical space to Blueprint."""

    with st.container(key=helper_key):
        try:
            st.html(script, unsafe_allow_javascript=True)
        except TypeError:
            components.html(script, height=0)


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

    with st.container(key="blueprint_overview"):
        with st.container(key="blueprint_topbar"):
            header_copy_column, header_progress_column, header_action_column = st.columns(
                [1.1, 2.2, 1.35],
                gap="medium",
            )

            with header_copy_column:
                st.html("""
                  <div class="blueprint-page-head">
                    <div class="blueprint-eyebrow">STORY DEVELOPMENT · STEP TWO</div>
                    <div class="blueprint-heading" style="position: relative;">The Story Blueprint<span class="fable-stage-subtitle" style="position: absolute; top: calc(100% + 6px); left: 0; display: block; font: 400 11px/1.4 Georgia, serif; color: rgba(224,214,196,.55); letter-spacing: normal; margin: 0; white-space: nowrap; pointer-events: none;">Develop your story’s structure.</span></div>
                  </div>
                """)

            with header_progress_column:
                st.html(f"""
                  <div class="blueprint-approval-copy blueprint-top-progress">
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

    with st.container(key="blueprint_edit_view"):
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

                overview_column, save_column, accept_column = st.columns(
                    [0.34, 1.0, 1.0],
                    gap="small",
                )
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

                with overview_column:
                    with st.container(key="blueprint_overview_action"):
                        st.button(
                            "OVERVIEW  ↑",
                            key="blueprint_back_to_overview",
                            type="secondary",
                            use_container_width=True,
                            on_click=_request_blueprint_overview,
                        )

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
            render_coauthor_header(
                wrapper_class="blueprint-context-head",
                show_description=False,
                show_bios_tabs=True,
                frame_container_key="blueprint_context",
                draw_bios_corner=False,
                compact=True,
            )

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
            cached_signature_matches = (
                cached_suggestion is not None
                and cached_suggestion.get("signature") == review_signature
            )
            if has_changes:
                suggestion_text = (
                    "Save your draft to let me review the latest story decisions for "
                    "creative opportunities and consistency."
                )
                draft_animation_signature = (
                    "unsaved-draft",
                    str(project_id),
                    active_section,
                    editor_revision,
                )
                should_animate = draft_animation_signature not in animated_suggestions
                current_animation_signature = draft_animation_signature
            elif cached_signature_matches:
                suggestion_text = cached_suggestion["text"]
                should_animate = animation_signature not in animated_suggestions
                current_animation_signature = animation_signature
            else:
                suggestion_text = "thinking about this section..."
                should_animate = False
                current_animation_signature = None

            suggestion_message_id = hashlib.sha1(
                f"{project_id}:{active_section}:{review_signature}:{current_animation_signature!r}:{suggestion_text}".encode("utf-8")
            ).hexdigest()[:12]
            instruction = render_coauthor_workspace(
                message=suggestion_text,
                message_id=f"blueprint-{suggestion_message_id}",
                command_key=f"blueprint-{project_id}-{active_section}",
                command_placeholder="message input >_",
                command_label="USER INPUT TERMINAL · BLUEPRINT",
                submit_label="SEND  ↵",
                animate=should_animate,
                thinking=not has_changes and not cached_signature_matches,
                thinking_message="fable realm // reviewing section",
                min_height=0,
                workspace_height="fill",
                command_height=70,
                compact=True,
                frame_mode="none",
            )

            if should_animate and current_animation_signature is not None:
                animated_suggestions.add(current_animation_signature)

            if not has_changes and not cached_signature_matches:
                if instruction is not None:
                    st.session_state["_blueprint_pending_coauthor_instruction"] = {
                        "project_id": str(project_id),
                        "section": active_section,
                        "text": instruction,
                    }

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

                # The compact Co-Author shell is already rendered with its loading
                # text and input. Rerender once the review is cached so the same
                # workspace can reveal the finished answer with the shared animation.
                st.rerun()

            pending_instruction = st.session_state.pop(
                "_blueprint_pending_coauthor_instruction", None
            )
            if (
                instruction is None
                and pending_instruction
                and pending_instruction.get("project_id") == str(project_id)
                and pending_instruction.get("section") == active_section
            ):
                instruction = pending_instruction.get("text")

            if instruction is not None:
                if not instruction.strip():
                    st.warning("Add a direction for your co-author first.")
                elif has_changes:
                    st.warning("Save your draft before asking the co-author to refine it.")
                else:
                    try:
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

    to_overview = st.session_state.pop("blueprint_scroll_to_overview", None)
    to_editor = st.session_state.pop("blueprint_scroll_to_editor", None)
    to_studio_action = st.session_state.pop("blueprint_scroll_to_studio", False)
    if to_overview is not None or to_editor is not None or to_studio_action:
        target = "overview" if to_overview is not None or to_studio_action else "edit_view"

        # Give every scroll request unique HTML, even for the same section.
        scroll_id = st.session_state.get("blueprint_view_scroll_id", 0) + 1
        st.session_state["blueprint_view_scroll_id"] = scroll_id
        scroll_script = r"""
          <script>
            (() => {
              const doc = window.parent.document;
              const appWindow = doc.defaultView;
              const requestId = __REQUEST_ID__;
              const selector = '.st-key-blueprint___VIEW__';
              appWindow.__blueprintLatestScrollRequest = requestId;
              const startedAt = appWindow.performance.now();
              let previousLayout = null;
              let stableFrames = 0;

              const revealSection = () => {
                // A newer click supersedes any pending scroll.
                if (appWindow.__blueprintLatestScrollRequest !== requestId) return;
                const elapsed = appWindow.performance.now() - startedAt;
                const main = doc.querySelector('[data-testid="stMain"]');
                const section = doc.querySelector(selector);

                if (main && section && main.isConnected && section.isConnected) {
                  const rect = section.getBoundingClientRect();
                  const mainRect = main.getBoundingClientRect();
                  if (rect.height > 0 && rect.width > 0 && main.clientHeight > 0) {
                    const inset = Number.parseFloat(appWindow.getComputedStyle(main).scrollPaddingTop) || 0;
                    const top = main.scrollTop + rect.top - mainRect.top - inset;
                    const layout = [top, rect.height, main.scrollHeight, main.clientHeight]
                      .map(Math.round).join(':');
                    stableFrames = layout === previousLayout ? stableFrames + 1 : 0;
                    previousLayout = layout;

                    if ((elapsed >= 180 && stableFrames >= 4) || elapsed >= 2000) {
                      const reduceMotion = appWindow.matchMedia('(prefers-reduced-motion: reduce)').matches;
                      main.scrollTo({ top: Math.max(0, top), behavior: reduceMotion ? 'instant' : 'smooth' });
                      return;
                    }
                  }
                }
                if (elapsed < 2500) appWindow.requestAnimationFrame(revealSection);
              };
              appWindow.requestAnimationFrame(revealSection);
            })();
          </script>
        """.replace("__VIEW__", target).replace("__REQUEST_ID__", str(scroll_id))
        _render_blueprint_script(scroll_script, "blueprint_view_scroll_helper")

    coauthor_height_sync_script = r"""
      <script>
        (() => {
          const appDocument = (() => {
            try { return window.parent.document; }
            catch (error) { return document; }
          })();
          const appWindow = appDocument.defaultView || window;
          const contextSelector = '.st-key-blueprint_context';
          const editorSelector = '.st-key-blueprint_editor';

          const setFixedHeight = (element, height) => {
            if (!element) return;
            const value = `${Math.round(height)}px`;
            element.style.setProperty('height', value, 'important');
            element.style.setProperty('min-height', value, 'important');
            element.style.setProperty('max-height', value, 'important');
            element.style.setProperty('box-sizing', 'border-box', 'important');
          };

          const clearFixedHeight = (element) => {
            if (!element) return;
            ['height', 'min-height', 'max-height', 'box-sizing'].forEach((name) => {
              element.style.removeProperty(name);
            });
          };

          const syncCoauthorFrame = () => {
            const context = appDocument.querySelector(contextSelector);
            const editor = appDocument.querySelector(editorSelector);
            if (!context || !editor) return;

            const contextRect = context.getBoundingClientRect();
            const editorRect = editor.getBoundingClientRect();
            if (contextRect.width <= 0 || editorRect.width <= 0 || editorRect.height <= 0) return;

            const sideBySide =
              Math.abs(contextRect.top - editorRect.top) < 80 &&
              editorRect.right <= contextRect.left + 32;
            const contextColumn = context.closest('[data-testid="column"]');

            if (sideBySide) {
              const height = editorRect.height;
              setFixedHeight(context, height);

              // Align both outer edges; the frame height stays exactly equal
              // to the editor card even when their columns start at different y positions.
              const priorOffset = Number.parseFloat(
                context.dataset.blueprintEditorTopOffset || '0'
              ) || 0;
              const unshiftedTop = contextRect.top - priorOffset;
              const offset = editorRect.top - unshiftedTop;
              context.style.setProperty('position', 'relative', 'important');
              context.style.setProperty('top', `${offset}px`, 'important');
              context.style.setProperty('overflow', 'hidden', 'important');
              context.dataset.blueprintEditorTopOffset = String(offset);

              const workspace = context.querySelector(
                '[class*="st-key-fable-coauthor-workspace-"]'
              );
              if (workspace) {
                const initialWorkspaceRect = workspace.getBoundingClientRect();
                const legacyContextBlock = context.querySelector(
                  '[data-testid="stVerticalBlock"]'
                );
                if (legacyContextBlock && legacyContextBlock !== workspace) {
                  [
                    'position', 'display', 'flex-direction', 'align-items',
                    'gap', 'height', 'min-height', 'max-height', 'overflow'
                  ].forEach((name) => {
                    legacyContextBlock.style.removeProperty(name);
                  });
                }

                // Streamlit's current DOM puts the keyed chat block several
                // wrappers below the frame, without a stElementContainer
                // around it. Position the keyed block against the measured
                // frame itself so its percentage height cannot collapse to
                // the height of its content wrapper.
                [
                  'display', 'flex-direction', 'align-items', 'gap', 'position',
                  'top', 'right', 'bottom', 'left', 'width', 'height',
                  'min-height', 'max-height', 'overflow', 'box-sizing', 'flex',
                  'align-self', 'margin'
                ].forEach((name) => workspace.style.removeProperty(name));

                workspace.style.setProperty(
                  'position', 'absolute', 'important'
                );
                const biosHeader = context.querySelector(
                  '.fable-coauthor-heading--bios'
                );
                const headerRect = biosHeader?.getBoundingClientRect();
                const containingBlock = workspace.offsetParent || context;
                const containingBlockRect = containingBlock.getBoundingClientRect();
                const containingBlockBorderTop = Number.parseFloat(
                  appWindow.getComputedStyle(containingBlock).borderTopWidth || '0'
                ) || 0;
                // Preserve Streamlit's measured gap between the BIOS tabs and
                // the chat workspace. In the live Blueprint DOM it is 16px.
                const workspaceGap = headerRect && initialWorkspaceRect.height > 0
                  ? Math.max(0, initialWorkspaceRect.top - headerRect.bottom)
                  : 16;
                const workspaceTop = headerRect && headerRect.height > 0
                  ? Math.max(
                      0,
                      headerRect.bottom - containingBlockRect.top -
                        containingBlockBorderTop + workspaceGap
                    )
                  : 78;
                const workspaceHeight = Math.max(
                  0,
                  Math.round(containingBlock.clientHeight - workspaceTop)
                );
                workspace.style.setProperty(
                  'top', `${Math.round(workspaceTop)}px`, 'important'
                );
                workspace.style.setProperty('right', '0', 'important');
                workspace.style.setProperty('bottom', 'auto', 'important');
                workspace.style.setProperty('left', '0', 'important');
                workspace.style.setProperty('width', 'auto', 'important');
                workspace.style.setProperty(
                  'height', `${workspaceHeight}px`, 'important'
                );
                workspace.style.setProperty(
                  'min-height', '0', 'important'
                );
                workspace.style.setProperty(
                  'max-height', 'none', 'important'
                );
                workspace.style.setProperty(
                  'box-sizing', 'border-box', 'important'
                );
                workspace.style.setProperty(
                  'overflow', 'hidden', 'important'
                );
              }
            } else {
              clearFixedHeight(context);
              if (contextColumn) clearFixedHeight(contextColumn);
              const workspace = context.querySelector(
                '[class*="st-key-fable-coauthor-workspace-"]'
              );
              if (workspace) {
                const mobileHeight = '360px';
                [
                  'position', 'top', 'right', 'bottom', 'left', 'width',
                  'height', 'min-height', 'max-height', 'box-sizing', 'display',
                  'flex', 'flex-direction', 'align-items', 'align-self', 'gap',
                  'overflow', 'margin'
                ].forEach((name) => {
                  workspace.style.removeProperty(name);
                });
                workspace.style.setProperty('height', mobileHeight, 'important');
                workspace.style.setProperty('min-height', mobileHeight, 'important');
                workspace.style.setProperty('max-height', mobileHeight, 'important');
              }
              ['position', 'top'].forEach((name) => context.style.removeProperty(name));
              delete context.dataset.blueprintEditorTopOffset;
            }
          };

          let frame = null;
          const scheduleSync = () => {
            if (frame !== null) appWindow.cancelAnimationFrame(frame);
            frame = appWindow.requestAnimationFrame(() => {
              frame = null;
              syncCoauthorFrame();
            });
          };

          appWindow.__blueprintCoauthorHeightObserver?.disconnect();
          if (appWindow.ResizeObserver) {
            const observer = new appWindow.ResizeObserver(scheduleSync);
            appWindow.__blueprintCoauthorHeightObserver = observer;
            const context = appDocument.querySelector(contextSelector);
            const editor = appDocument.querySelector(editorSelector);
            if (context) observer.observe(context);
            if (editor) observer.observe(editor);
          }
          if (appWindow.__blueprintCoauthorHeightResize) {
            appWindow.removeEventListener(
              'resize',
              appWindow.__blueprintCoauthorHeightResize
            );
          }
          appWindow.__blueprintCoauthorHeightResize = scheduleSync;
          appWindow.addEventListener('resize', scheduleSync, { passive: true });
          appWindow.requestAnimationFrame(() => appWindow.requestAnimationFrame(scheduleSync));
          appWindow.setTimeout(scheduleSync, 150);
          appWindow.setTimeout(scheduleSync, 420);
        })();
      </script>
    """
    _render_blueprint_script(
        coauthor_height_sync_script,
        "blueprint_coauthor_height_helper",
    )

    _signal_blueprint_render_ready()


