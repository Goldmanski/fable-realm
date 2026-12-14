import hashlib
import streamlit as st
from .blueprint_state import DEFAULT_MODEL
from ..application.coauthor_blueprint_service import (
    blueprint_review_signature,
    generate_coauthor_suggestion,
)
from .coauthor_panel import render_coauthor_header, render_coauthor_workspace
from ..ai.coauthor_personalities import build_coauthor_prompt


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
    render_coauthor_header(
        wrapper_class="blueprint-context-head",
        show_description=False,
        show_bios_tabs=True,
        frame_container_key="blueprint_context",
        draw_bios_corner=False,
        compact=True,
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
            suggestion_text = generate_coauthor_suggestion(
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
