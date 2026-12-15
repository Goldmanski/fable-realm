"""Studio dialogue proposals and the TARS panel."""

import hashlib
from .coauthor_impact_dialog import clear_preview
import logging
import streamlit as st
from src.fable_realm.application.coauthor_changes import DialogueDraft
from src.fable_realm.application.coauthor_editing import prepare_dialogue_change
from src.fable_realm.ui.coauthor_panel import render_coauthor_header, render_coauthor_workspace
from .coauthor_terminal import tars_home_panel
from .studio_selection import (
    _id_match,
    _scene_element_data,
    _scene_element_items,
)


from ..application.coauthor_conversation_service import respond, DEFAULT_MODEL


# ============================================================
# GET STUDIO SELECTED ELEMENT
# ============================================================

def _get_studio_selected_element(story, selected_scene):
    selected_state = st.session_state.get("studio_selected_scene_element") or {}
    if (
        selected_scene is None
        or selected_state.get("scene_id") != str(selected_scene.id)
    ):
        if selected_state:
            st.session_state.pop("studio_selected_scene_element", None)
            st.session_state.pop("studio_coauthor_current_output", None)
        return None, None

    selected_key = selected_state.get("key")
    element_id = selected_state.get("element_id")
    context_kind = selected_state.get("kind", "story_element")

    if context_kind == "illustration":
        illustration_id = getattr(selected_scene, "illustration_id", None)
        if illustration_id is not None:
            illustration = story.get_illustration(illustration_id)
        else:
            illustration = None
        if illustration is None or str(illustration_id) != str(element_id):
            st.session_state.pop("studio_selected_scene_element", None)
            st.session_state.pop("studio_coauthor_current_output", None)
            return None, None

        description_parts = []
        for attribute in (
            "prompt",
            "prompt_text",
            "image_prompt",
            "generation_prompt",
            "visual_prompt",
            "visual_description",
            "image_description",
            "description",
            "alt_text",
            "caption",
        ):
            try:
                value = getattr(illustration, attribute, None)
            except Exception:
                value = None
            if isinstance(value, str) and value.strip():
                description_parts.append(f"{attribute.replace('_', ' ').title()}: {value.strip()}")
        detail = "\n".join(description_parts) or (
            "No text prompt or description is available for this illustration. "
            "Use the scene narrative and related story elements as context; the image pixels are not available for inspection."
        )
        return (
            "SCENE ILLUSTRATION",
            {"kind": "illustration", "label": "SCENE ILLUSTRATION", "detail": detail},
        )

    if context_kind == "dialogue":
        line = _id_match(selected_scene.dialogue, element_id)
        if line is None:
            st.session_state.pop("studio_selected_scene_element", None)
            st.session_state.pop("studio_coauthor_current_output", None)
            return None, None
        character = story.get_character(line.speaker_character_id)
        if character is not None:
            speaker = character.name
        else:
            speaker = 'Unknown speaker'
        label = f"DIALOGUE · {speaker}"
        detail = f"Speaker: {speaker}\nSelected line: {line.text}"
        return label, {"kind": "dialogue", "label": label, "detail": detail}

    category = _scene_element_items(story, selected_scene).get(selected_key, {})
    item = None
    for candidate in category.get("items", []):
        if str(candidate["id"]) == str(element_id):
            item = candidate
            break
    if item is not None:
        return (
            f"{category.get('label', selected_key)}: {item['title']}",
            {
                "kind": "story_element",
                "label": f"{category.get('label', selected_key)}: {item['title']}",
                "detail": item["detail"],
            },
        )

    # Restore a category-level focus created by an earlier Studio session.
    category_summary = _scene_element_data(story, selected_scene).get(selected_key)
    if category_summary is not None:
        category_summary = {**category_summary, "kind": "story_element"}
    return selected_key, category_summary


# ============================================================
# REQUIRES RESTART
# ============================================================

def _requires_restart(project_id, story, selected_scene, selected_element):
    # A revision mismatch invalidates the proposal, even when its text still matches.
    if selected_element and selected_element.get("kind") == "dialogue":
        selected = st.session_state["studio_selected_scene_element"]
        line = _id_match(selected_scene.dialogue, selected["element_id"])
        key = (str(project_id), str(story.id), str(selected_scene.id), str(line.id))
        drafts = st.session_state.setdefault("studio_dialogue_drafts", {})
        draft = drafts.get(key)
        if draft and (draft.base_revision != st.session_state["studio_edit_revision"]
                      or draft.original != line.text or draft.speaker_id != str(line.speaker_character_id)):
            st.warning("The story changed. Review the current line before starting a new draft.")
            if draft.current_proposal():
                st.text(draft.current_proposal())
            if st.button("Start a new draft", key="studio_restart_draft"):
                drafts.pop(key)
                clear_preview()
                st.session_state.pop("studio_coauthor_current_output", None)
                st.rerun()
            return True
    return False


# ============================================================
# SHOW TERMINAL
# ============================================================

def _show_terminal(message, context_signature, project_id, scene_id, needs_review, *, focus_label=None,
                   scene_label=None, at_home=False, paused_impact=False):
    message_signature = hashlib.sha256(
        f"{context_signature}:{message}".encode("utf-8")
    ).hexdigest()
    animated_signatures = st.session_state.setdefault(
        "studio_coauthor_animated_signatures", set()
    )
    should_animate = message_signature not in animated_signatures
    command_key = f"studio-{hashlib.sha1(f'{project_id}:{scene_id}'.encode('utf-8')).hexdigest()[:16]}"
    path = [("TARS HOME", "home")]
    if not at_home:
        path.append(((scene_label or "Scene review").upper(), "scene"))
        if focus_label:
            path.append((focus_label.upper(), None))
    review_panel = None
    review_tab = "SCENE REVIEW"
    if at_home:
        resume_label = "Resume scene review"
        if paused_impact:
            resume_label = "Resume impact analysis"
            review_tab = "IMPACT ANALYSIS"
        review_panel = tars_home_panel("STUDIO", f"Current scene · {scene_label}",
                                       resume_label, command_key)

    with st.container(key="studio_coauthor_frame"):
        render_coauthor_header(
            wrapper_class="studio-coauthor-header",
            show_description=False,
            show_bios_tabs=True,
            frame_container_key="studio_coauthor_frame",
            draw_bios_corner=False,
            compact=True,
            breadcrumbs=path,
            home_tabs=[(review_tab, "resume" if at_home else None)],
            command_key=command_key,
        )
        instruction = render_coauthor_workspace(
            message=message,
            message_id=f"studio-{message_signature[:12]}",
            status_text=str(focus_label or scene_label or "Scene review").upper(),
            command_key=command_key,
            review_panel=review_panel,
            immediate_command=lambda text: True if text.startswith("@tars:") else None,
            command_placeholder="message input >_",
            command_label="USER INPUT TERMINAL · STUDIO",
            submit_label="SEND  ↵",
            animate=should_animate,
            thinking=needs_review,
            min_height=0,
            workspace_height="fill",
            workspace_id="studio-main",
            command_height=70,
            compact=True,
            frame_mode="none",
        )

    if should_animate and not needs_review and not at_home:
        animated_signatures.add(message_signature)

    return instruction


# ============================================================
# RENDER RIGHT AI PANEL
# ============================================================

def _render_right_ai_panel(story, selected_scene, story_ai_service, project_id, origin):
    selected_element_key, selected_element = _get_studio_selected_element(
        story, selected_scene
    )
    if _requires_restart(project_id, story, selected_scene, selected_element):
        return
    if selected_scene is not None:
        scene_id = str(selected_scene.id)
    else:
        scene_id = 'no-scene'
    dialogue = []
    for line in getattr(selected_scene, "dialogue", None) or []:
        dialogue.append((line.speaker_character_id, line.text))
    context = (
        str(project_id), scene_id, st.session_state.get("studio_edit_revision"),
        selected_element_key, selected_element, getattr(selected_scene, "title", ""),
        getattr(selected_scene, "content", ""), dialogue,
    )
    context_signature = hashlib.sha256(repr(context).encode("utf-8")).hexdigest()

    suggestion_cache = st.session_state.setdefault("studio_coauthor_suggestions", {})
    suggestion = suggestion_cache.get(context_signature)
    # A failed review can be retried explicitly without starting a rerun loop.
    failed = st.session_state.get("studio_review_failed") == context_signature
    needs_review = suggestion is None and selected_element is not None
    if failed and needs_review:
        if st.button("Retry review", key="studio_retry_review"):
            st.session_state.pop("studio_review_failed", None)
        else:
            needs_review = False
            suggestion = "I couldn't review this element. Retry or send a message."
    if suggestion is None and not needs_review:
        suggestion = (
            "Choose a story element, the illustration, or a dialogue line for a focused review, or send me a message about the whole scene."
        )
        suggestion_cache[context_signature] = suggestion

    current_output = st.session_state.get("studio_coauthor_current_output") or {}
    if current_output.get('context_signature') == context_signature:
        message = current_output.get('text')
    else:
        message = suggestion
    focus_label = None
    if selected_element:
        focus_label = selected_element.get("label")
    home_key = "studio_tars_home"
    home_context = (str(project_id), scene_id, selected_element_key)
    paused = st.session_state.get("studio_tars_paused_impact")
    paused_here = bool(
        paused and paused.project_id == str(project_id) and paused.scene_id == scene_id
        and (st.session_state.get("studio_selected_scene_element") or {}).get("element_id") == paused.line_id
    )
    at_home = paused_here or st.session_state.get(home_key) == home_context
    instruction = _show_terminal(
        message, context_signature, project_id, scene_id, needs_review and not at_home,
        focus_label=focus_label, scene_label=getattr(selected_scene, "title", None),
        at_home=at_home, paused_impact=paused_here,
    )
    if instruction == "@tars:home" and not at_home:
        st.session_state[home_key] = home_context
        st.rerun()
    if instruction == "@tars:resume" and at_home:
        st.session_state.pop(home_key, None)
        if paused_here:
            st.session_state["studio_pending_dialogue_preview"] = paused
            st.session_state.pop("studio_tars_paused_impact", None)
        st.rerun()
    if instruction == "@tars:scene" and selected_element and not at_home:
        st.session_state.pop("studio_selected_scene_element", None)
        st.rerun()
    if instruction and instruction.startswith("@tars:"):
        return
    if at_home and instruction is None:
        return

    memory = st.session_state.setdefault("tars_interjections", {}).setdefault(str(project_id), {})

    # Render the terminal before starting the automatic review.
    if needs_review and instruction is None:
        try:
            suggestion, _ = respond(
                origin=origin,
                interjections=memory,
                story_ai_service=story_ai_service,
                project_id=project_id,
                story=story,
                scene=selected_scene,
                selected_element=selected_element,
            )
        except Exception:
            logging.exception("Studio Co-Author suggestion failed")
            st.session_state["studio_review_failed"] = context_signature
        else:
            st.session_state.pop("studio_review_failed", None)
            suggestion_cache[context_signature] = suggestion
        st.rerun()

    if instruction is not None:
        if not instruction.strip():
            st.warning("Add a message for your Co-Author first.")
            return
        try:
            draft = None
            selected_state = st.session_state.get("studio_selected_scene_element") or {}
            if selected_element and selected_element.get("kind") == "dialogue":
                line = _id_match(selected_scene.dialogue, selected_state.get("element_id"))
                if line is None:
                    raise ValueError("The selected dialogue is no longer available.")
                key = (str(project_id), str(story.id), scene_id, str(line.id))
                drafts = st.session_state.setdefault("studio_dialogue_drafts", {})
                draft = drafts.get(key)
                if draft is None:
                    draft = DialogueDraft(
                        project_id=str(project_id),
                        story_id=str(story.id),
                        scene_id=scene_id,
                        line_id=str(line.id),
                        speaker_id=str(line.speaker_character_id),
                        original=line.text,
                        base_revision=st.session_state["studio_edit_revision"],
                    )
                    drafts[key] = draft
                elif draft.original != line.text or draft.base_revision != st.session_state["studio_edit_revision"]:
                    raise ValueError("The story changed. Reopen this edit after reviewing the latest story.")
            response_text, open_preview = respond(
                origin=origin,
                interjections=memory,
                story_ai_service=story_ai_service,
                project_id=project_id,
                story=story,
                scene=selected_scene,
                selected_element=selected_element,
                author_message=instruction,
                draft=draft,
            )
            if open_preview:
                st.session_state["studio_pending_dialogue_preview"] = prepare_dialogue_change(story, draft)
            if needs_review:
                suggestion_cache[context_signature] = response_text
            st.session_state["studio_coauthor_current_output"] = {
                "context_signature": context_signature,
                "text": response_text,
                "instruction": instruction.strip(),
            }
            st.rerun()
        except ValueError as error:
            logging.warning("Studio Co-Author message rejected: %s", error)
            st.session_state["studio_coauthor_current_output"] = {
                "context_signature": context_signature,
                "text": str(error),
            }
            st.rerun()
        except Exception:
            logging.exception("Studio Co-Author message failed")
            if needs_review:
                suggestion_cache[context_signature] = "I couldn't review this scene element just now; please try again."
            st.session_state["studio_coauthor_current_output"] = {
                "context_signature": context_signature,
                "text": "I couldn't prepare a response just now; please try again.",
            }
            st.rerun()


# ============================================================
# RENDER RIGHT PANEL
# ============================================================

def _render_right_panel(story, selected_scene, story_ai_service, project_id, origin):
    with st.container(key="studio_right_panel"):
        _render_right_ai_panel(
            story=story,
            selected_scene=selected_scene,
            story_ai_service=story_ai_service,
            project_id=project_id,
            origin=origin,
        )


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Create two proposals and discuss the first. Preview must still show the second.
# 2. Change the story in another session. Start a fresh draft and verify the old proposal cannot be applied.

if __name__ == "__main__":
    from types import SimpleNamespace
    from unittest.mock import patch

    line = SimpleNamespace(id="l", speaker_character_id="a", text="Hello")
    scene = SimpleNamespace(id="scene", dialogue=[line])
    story = SimpleNamespace(id="story")
    key = ("p", "story", "scene", "l")
    draft = DialogueDraft(*key, "a", "Hello", "1")
    draft.add_exchange("Rewrite", "Hi", "propose", "Hi")
    state = {
        "studio_edit_revision": "2",
        "studio_selected_scene_element": {"element_id": "l"},
        "studio_dialogue_drafts": {key: draft},
        "studio_dialogue_impact_report": "expired",
    }
    with patch.object(st, "session_state", state), patch.object(st, "button", return_value=True), patch.object(st, "rerun"), patch.object(st, "text"), patch.object(st, "warning"):
        restarted = _requires_restart("p", story, scene, {"kind": "dialogue"})
        print("Stale draft removed:", restarted)
        assert restarted
        assert key not in state["studio_dialogue_drafts"]
        assert "studio_dialogue_impact_report" not in state

    # A failed request must wait for a click before calling the service again.
    import sys
    panel = sys.modules[__name__]
    state = {}
    with (
        patch.object(st, "session_state", state),
        patch.object(st, "button", return_value=False) as retry,
        patch.object(st, "rerun"),
        patch.object(panel, "_show_terminal", return_value=None),
        patch.object(panel, "_requires_restart", return_value=False),
        patch.object(panel, "_get_studio_selected_element", return_value=("line", {"kind": "dialogue"})),
        patch.object(panel, "respond", side_effect=[RuntimeError("Offline"), ("Ready", None)]) as review,
        patch.object(logging, "exception"),
    ):
        _render_right_ai_panel(story, scene, None, "p", None)
        _render_right_ai_panel(story, scene, None, "p", None)
        assert review.call_count == 1
        assert not state["studio_coauthor_suggestions"]
        retry.return_value = True
        _render_right_ai_panel(story, scene, None, "p", None)
        print("Review attempts:", review.call_count)
        assert review.call_count == 2
        assert "studio_review_failed" not in state
        assert "Ready" in state["studio_coauthor_suggestions"].values()
