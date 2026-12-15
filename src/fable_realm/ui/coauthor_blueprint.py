import hashlib
import streamlit as st
from .blueprint_state import DEFAULT_MODEL
from ..application.coauthor_blueprint_service import (
    blueprint_review_signature,
    generate_coauthor_suggestion,
)
from .coauthor_panel import render_coauthor_header, render_coauthor_workspace
from .coauthor_terminal import tars_home_panel
from .coauthor_theme import focus_styles
from ..ai.coauthor_personalities import build_coauthor_prompt
from ..ai.coauthor_interjections import CoauthorReviewReply, add_interjection
from ..domain.blueprint_section import BLUEPRINT_SECTIONS


# ============================================================
# COAUTHOR BLUEPRINT
# ============================================================

def render_suggestions(
    blueprint_service,
    project_id,
    user_id,
    blueprint,
    active_section,
    section,
    editor_revision,
    has_changes,
    visible_revision,
):
    command_key = f"blueprint-{project_id}-{active_section}"
    home_key = "blueprint_tars_home"
    at_home = st.session_state.get(home_key) == command_key
    title = BLUEPRINT_SECTIONS[active_section].upper()
    if not at_home:
        st.html(focus_styles())
    path = [("TARS HOME", "home")]
    if not at_home:
        path.append((title, None))
    render_coauthor_header(
        wrapper_class="blueprint-context-head",
        show_description=False,
        show_bios_tabs=True,
        frame_container_key="blueprint_context",
        draw_bios_corner=False,
        compact=True,
        breadcrumbs=path,
        home_tabs=[(title, "resume")],
        command_key=command_key,
    )

    review_signature = blueprint_review_signature(blueprint)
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
    status_text = title + " · AWAITING CONFIRMATION"
    if has_changes:
        status_text = title + " · UNSAVED DRAFT"
    elif section.accepted:
        status_text = title + " · CONFIRMED"
    review_panel = None
    if at_home:
        review_panel = tars_home_panel(
            "BLUEPRINT", f"Current section · {BLUEPRINT_SECTIONS[active_section]}",
            "Resume section review", command_key,
        )
    instruction = render_coauthor_workspace(
        message=suggestion_text,
        message_id=f"blueprint-{suggestion_message_id}",
        status_text=status_text,
        command_key=command_key,
        review_panel=review_panel,
        immediate_command=lambda message: True if message.startswith("@tars:") or at_home else None,
        command_placeholder="message input >_",
        command_label="USER INPUT TERMINAL · BLUEPRINT",
        submit_label="SEND  ↵",
        animate=should_animate,
        thinking=not at_home and not has_changes and not cached_signature_matches,
        thinking_message="fable realm // reviewing section",
        min_height=0,
        workspace_height="fill",
        command_height=70,
        compact=True,
        frame_mode="none",
    )
    if instruction == "@tars:home" and not at_home:
        st.session_state[home_key] = command_key
        st.rerun()
    if at_home and instruction:
        st.session_state.pop(home_key, None)
        if not instruction.startswith("@tars:"):
            st.session_state["_blueprint_pending_coauthor_instruction"] = {
                "project_id": str(project_id), "section": active_section, "text": instruction,
            }
        st.rerun()
    if at_home or (instruction and instruction.startswith("@tars:")):
        return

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
            suggestion_text = generate_coauthor_suggestion(
                story_ai_service=blueprint_service.story_ai_service,
                blueprint=blueprint,
                section_name=active_section,
                include_delivery=True,
            )
            observation = suggestion_text
            if isinstance(suggestion_text, CoauthorReviewReply):
                observation = suggestion_text.comment.strip()
                memory = st.session_state.setdefault("tars_interjections", {}).setdefault(str(project_id), {})
                suggestion_text = add_interjection(observation, suggestion_text.delivery, memory)
            cached_suggestion = {
                "signature": review_signature,
                "text": suggestion_text,
                "observation": observation,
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
                cached = suggestion_cache.get(suggestion_cache_key, {})
                current_suggestion = cached.get("observation", cached.get("text", ""))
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
                    user_instruction=build_coauthor_prompt(coauthor_instruction),
                    model=DEFAULT_MODEL,
                    user_id=user_id,
                    expected_revision=visible_revision,
                )
                st.session_state["blueprint_editor_revision"] = editor_revision + 1
                st.rerun()
            except Exception as error:
                st.error(f"Could not improve section: {error}")


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Open a saved section and ask for a shorter version.
# 2. Check that only the selected draft changes and it still requires approval.
