# ============================================================
# IMPORTS
# ============================================================

from copy import deepcopy
from dataclasses import dataclass

from ..domain.story_impact import dialogue_target

# ============================================================
# FROZEN DIALOGUE CHANGE
# ============================================================

@dataclass(frozen=True)
class DialogueChange:
    # Keep the accepted text and its context fixed while the preview is open.
    project_id: str
    story_id: str
    chapter_id: str
    scene_id: str
    line_id: str
    speaker_id: str
    base_revision: str
    before: str
    after: str
    author_instructions: tuple[str, ...] = ()

# ============================================================
# PREPARE AND VALIDATE A CHANGE ON A COPY
# ============================================================

def prepare_dialogue_change(story, draft):
    # The draft must belong to this story and contain an actual edit.
    if str(story.id) != draft.story_id:
        raise ValueError("The draft belongs to another story.")

    after = draft.current_proposal()
    if not after or not after.strip() or after == draft.original:
        raise ValueError("Choose a non-empty proposal that changes the dialogue.")

    # Resolve IDs once on a private copy and exercise the real domain method.
    preview = deepcopy(story)
    chapter, scene, line, speaker = dialogue_target(
        preview, draft.scene_id, draft.line_id, draft.speaker_id, draft.original
    )
    updated = scene.update_dialogue_line(line.id, after)
    if not updated or line.text != after:
        raise ValueError("Could not prepare the dialogue preview.")

    return DialogueChange(
        project_id=draft.project_id,
        story_id=draft.story_id,
        chapter_id=str(chapter.id),
        scene_id=str(scene.id),
        line_id=str(line.id),
        speaker_id=str(speaker.id),
        base_revision=draft.base_revision,
        before=draft.original,
        after=after,
        author_instructions=draft.active_instructions(),
    )

# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    from types import SimpleNamespace
    from ..domain.scene import DialogueLine, Scene
    from .coauthor_changes import DialogueDraft

    # --------------------------------------------------------
    # TEST 1: PREVIEW A CHANGE ON A COPY
    # --------------------------------------------------------

    speaker = SimpleNamespace(id="iren", name="Iren", description="A bellkeeper.")
    line = DialogueLine("line", "iren", "I heard the bell.")
    scene = Scene("scene", "The tower", "The bell rang once.", [line])
    chapter = SimpleNamespace(id="chapter", title="Orra", scenes=[scene])
    story = SimpleNamespace(id="story", chapters=[chapter], characters=[speaker])

    draft = DialogueDraft("project", "story", "scene", "line", "iren", "I heard the bell.", "1")
    draft.add_exchange("Make Iren lie.", "Version one", "propose", "The bell never rang.")

    change = prepare_dialogue_change(story, draft)

    assert change.before == "I heard the bell."
    assert change.after == "The bell never rang."
    assert change.author_instructions == ("Make Iren lie.",)
    assert line.text == "I heard the bell."

    print("TEST 1 PASSED")

    # --------------------------------------------------------
    # TEST 2: REJECT A STALE DRAFT
    # --------------------------------------------------------

    line.update_text("A later edit.")
    try:
        prepare_dialogue_change(story, draft)
    except ValueError as error:
        assert "has changed" in str(error)
    else:
        raise AssertionError("A stale draft was accepted.")

    print("TEST 2 PASSED")

    print("\n--- ALL TESTS PASSED ---")
