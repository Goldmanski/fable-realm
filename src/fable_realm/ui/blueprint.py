from html import escape

import streamlit as st
import streamlit.components.v1 as components

from src.fable_realm.ui.navigation import navigate_to, render_navigation
from src.fable_realm.ui.gold_button_border import build_gold_button_border_helper_html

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
                ".st-key-blueprint_workspace_top .blueprint-stage-flow",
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
      st.html("""
      <div class="blueprint-stage-flow">
        <div class="blueprint-stage-direction"><div class="blueprint-stage-progress"></div></div>
        <div class="blueprint-stage-list">
          <div class="blueprint-stage"><div><div class="blueprint-stage-heading"><span class="blueprint-stage-number">STEP 1</span><span class="blueprint-stage-name">CONCEPT</span></div><span class="blueprint-stage-state">COMPLETED</span></div></div>
          <div class="blueprint-stage active"><div><div class="blueprint-stage-heading"><span class="blueprint-stage-number">STEP 2</span><span class="blueprint-stage-name">BLUEPRINT</span></div><span class="blueprint-stage-state">YOU ARE HERE</span></div></div>
          <div class="blueprint-stage"><div><div class="blueprint-stage-heading"><span class="blueprint-stage-number">STEP 3</span><span class="blueprint-stage-name">STUDIO</span></div><span class="blueprint-stage-state">UPCOMING</span></div></div>
        </div>
      </div>
      """)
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
            # Style the actual keyed Streamlit widget, not its surrounding
            # layout container. This overrides the theme's gold secondary style.
            st.html("""
              <style>
              .st-key-blueprint_go_studio [data-testid="stButton"] button,
              .st-key-blueprint_go_studio button {
                  background: #11151d !important;
                  background-image: none !important;
                  color: #D6B77E !important;
                  border: 1px solid rgba(214,183,126,.42) !important;
                  box-shadow: inset 0 0 12px rgba(214,183,126,.035) !important;
                  font-family: Georgia, serif !important;
                  font-weight: 400 !important;
              }
              .st-key-blueprint_go_studio [data-testid="stButton"] button:hover:not(:disabled),
              .st-key-blueprint_go_studio button:hover:not(:disabled) {
                  background: #383326 !important;
                  background-image: none !important;
                  color: #F0D39A !important;
                  border-color: #D6B77E !important;
                  box-shadow:
                      inset 0 0 24px rgba(214,183,126,.20),
                      inset 0 1px  rgba(255,244,218,.12),
                      0 0 16px rgba(214,183,126,.18),
                      0 0 28px rgba(193,143,65,.12) !important;
                  transition: background .22s ease, color .22s ease,
                              border-color .22s ease, box-shadow .22s ease !important;
              }
              .st-key-blueprint_go_studio [data-testid="stButton"] button:focus:not(:active),
              .st-key-blueprint_go_studio button:focus:not(:active) {
                  background: #11151d !important;
                  background-image: none !important;
                  color: #D6B77E !important;
                  box-shadow: inset 0 0 12px rgba(214,183,126,.035),
                              0 0 0 1px rgba(214,183,126,.18) !important;
              }
              </style>
            """)
            with st.container(key="blueprint_studio_action"):
                if studio_locked:
                    st.html(
                        """
                        <div class="blueprint-locked-action" aria-disabled="true">
                            <span>CONTINUE TO STUDIO</span>
                            <span class="blueprint-locked-lock" aria-label="Locked"></span>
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
                        state = "✓  ACCEPTED"
                        state_key = "accepted"
                    elif current.value:
                        state = "↻  READY FOR REVIEW"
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
                editor_note = "This section has been approved."
            elif section.value:
                status_label = "READY FOR REVIEW"
                editor_note = "Review the draft, then save your edits or approve it."
            else:
                status_label = "NEEDS A FIRST DRAFT"
                editor_note = "Write your draft here, then save it before approval."

            st.html(f"""
              <div class="blueprint-section-meta">
                <div><div class="blueprint-panel-kicker">SECTION {section_number:02d} / {total_sections:02d}</div>
                <div class="blueprint-panel-title">{label}</div>
                <div class="blueprint-editor-note">{editor_note}</div></div>
                <div class="blueprint-status-chip">{status_label}</div>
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
                        on_click=accept_active_section,
                    )


            accept_error = st.session_state.pop("_blueprint_accept_error", None)
            if accept_error:
                st.error(accept_error)

    with context_column:
      with st.container(key="blueprint_context"):
        st.html("""
          <div class="blueprint-context-head">
            <div class="blueprint-context-title">✦ Refine your original concept with AI</div>
            <div class="blueprint-context-copy">The part of your original concept connected to this section.</div>
          </div>
        """)
        source_value = format_value(section.source_value)
        source_text = escape(source_value) if source_value else "No related notes were included in your original concept."
        st.html(
            f'<div class="blueprint-source" '
            'style="height:370px; min-height:370px; max-height:370px; '
            f'flex:0 0 370px;">{source_text}</div>'
        )
        with st.container(key="blueprint_refining_status"):
            refining_placeholder = st.empty()
        instruction = st.chat_input(
            "Tell your AI co-author what you'd like to change...",
            key=f"blueprint_improve_{active_section}",
        )

        if instruction is not None:
            if not instruction.strip():
                st.warning("Add a direction for your co-author first.")
            elif has_changes:
                st.warning("Save your draft before asking the co-author to refine it.")
            else:
                try:
                    with refining_placeholder.container():
                        st.html("""
                          <div class="blueprint-refining-status">
                            <div class="blueprint-refining-pill">
                              <span class="blueprint-refining-ring"></span>
                              <span>Refining…</span>
                            </div>
                          </div>
                        """)
                    blueprint_service.generate_section_update(
                        project_id=project_id,
                        section_name=active_section,
                        user_instruction=instruction,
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
            # The final approval action uses one consistent red treatment:
            # red label and outline at rest, with a red inner fill and glow on hover.
            st.html("""
              <style>
              .st-key-blueprint_approve_all [data-testid="stButton"] button,
              .st-key-blueprint_approve_all button {
                  background: #0D1118 !important;
                  background-image: none !important;
                  color: #D85A5E !important;
                  border: 1px solid rgba(216,90,94,.58) !important;
                  box-shadow: inset 0 0 10px rgba(216,90,94,.035) !important;
                  transition: background .22s ease, color .22s ease,
                              border-color .22s ease, box-shadow .22s ease !important;
              }
              .st-key-blueprint_approve_all [data-testid="stButton"] button:hover:not(:disabled),
              .st-key-blueprint_approve_all button:hover:not(:disabled) {
                  background: #351D23 !important;
                  background-image: none !important;
                  color: #F05A62 !important;
                  -webkit-text-fill-color: #F05A62 !important;
                  border-color: #F05A62 !important;
                  box-shadow:
                      inset 0 0 24px rgba(216,90,94,.24),
                      inset 0 1px rgba(255,220,220,.10),
                      0 0 16px rgba(216,90,94,.22),
                      0 0 28px rgba(180,55,65,.14) !important;
              }
              .st-key-blueprint_approve_all [data-testid="stButton"] button:hover:not(:disabled) *,
              .st-key-blueprint_approve_all button:hover:not(:disabled) * {
                  color: #F05A62 !important;
                  -webkit-text-fill-color: #F05A62 !important;
              }
              .st-key-blueprint_approve_all [data-testid="stButton"] button:focus:not(:active),
              .st-key-blueprint_approve_all button:focus:not(:active) {
                  background: #0D1118 !important;
                  background-image: none !important;
                  color: #D85A5E !important;
                  border-color: rgba(216,90,94,.58) !important;
                  box-shadow: inset 0 0 10px rgba(216,90,94,.035),
                              0 0 0 1px rgba(216,90,94,.18) !important;
              }
              /* The disabled HTML version mirrors the active button's resting
                 appearance, but deliberately has no hover or moving-light effect. */
              .blueprint-approval-inactive-action {
                  box-sizing: border-box !important;
                  background: #0D1118 !important;
                  background-image: none !important;
                  color: #D85A5E !important;
                  border: 1px solid rgba(216,90,94,.58) !important;
                  box-shadow: inset 0 0 10px rgba(216,90,94,.035) !important;
                  opacity: .74 !important;
                  filter: saturate(.78) !important;
                  cursor: pointer !important;
              }
              .blueprint-approval-inactive-action,
              .blueprint-approval-inactive-action span {
                  color: #D85A5E !important;
                  -webkit-text-fill-color: #D85A5E !important;
              }
              </style>
            """)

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
          const syncSourceHeight = () => {
            const editor = appDocument.querySelector(
              '.st-key-blueprint_editor [data-testid="stTextArea"] textarea'
            );
            const source = appDocument.querySelector(
              '.st-key-blueprint_context .blueprint-source'
            ) || document.querySelector('.blueprint-source');
            if (!editor || !source) return;

            const height = `${editor.getBoundingClientRect().height}px`;
            const targets = [source, source.closest('[data-testid="stElementContainer"]')];
            targets.filter(Boolean).forEach((element) => {
              element.style.setProperty('height', height, 'important');
              element.style.setProperty('min-height', height, 'important');
              element.style.setProperty('max-height', height, 'important');
              element.style.setProperty('flex', `0 0 ${height}`, 'important');
            });

          };

          requestAnimationFrame(() => requestAnimationFrame(syncSourceHeight));
          setTimeout(syncSourceHeight, 120);
          setTimeout(syncSourceHeight, 420);
          if (window.__blueprintSourceHeightObserver) {
            window.__blueprintSourceHeightObserver.disconnect();
          }
          if (window.__blueprintSourceHeightSync) {
            window.removeEventListener('resize', window.__blueprintSourceHeightSync);
          }
          if (window.ResizeObserver) {
            const observedElements = appDocument.querySelectorAll(
              '.st-key-blueprint_editor [data-testid="stTextArea"] textarea'
            );
            if (observedElements.length) {
              window.__blueprintSourceHeightObserver = new ResizeObserver(syncSourceHeight);
              observedElements.forEach((element) => {
                window.__blueprintSourceHeightObserver.observe(element);
              });
            }
          }
          window.__blueprintSourceHeightSync = syncSourceHeight;
          window.addEventListener('resize', window.__blueprintSourceHeightSync, { passive:true });
        })();
      </script>
    """
    with st.container(key="blueprint_source_height_helper"):
        try:
            st.html(source_size_script, unsafe_allow_javascript=True)
        except TypeError:
            components.html(source_size_script, height=0)

    # One shared helper manages all three workflow buttons independently.
    # The accept button animates only while its section is ready for approval.
    with st.container(key="blueprint_button_border_helper"):
        components.html(
            build_gold_button_border_helper_html([
                {"selector": ".st-key-blueprint_save_action button"},
                {
                    "selector": f".st-key-blueprint_accept_action_{active_section} button",
                    "activeSelector": f".st-key-blueprint_accept_action_{active_section} .blueprint-accept-state-marker--ready",
                },
                {"selector": ".st-key-blueprint_studio_action button"},
                {
                    "selector": ".st-key-blueprint_approve_all button",
                    "color": "#F05A62",
                },
            ]),
            height=1,
            scrolling=False,
        )

    _signal_blueprint_render_ready()


