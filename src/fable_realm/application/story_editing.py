# ============================================================
# IMPORTS
# ============================================================

from copy import deepcopy
from dataclasses import dataclass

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

    # Find the selected line by ID: different lines can have the same text.
    for chapter in story.chapters or []:
        for scene in chapter.scenes or []:
            if str(scene.id) != draft.scene_id:
                continue

            for line in scene.dialogue or []:
                if str(line.id) != draft.line_id:
                    continue

                # Do not prepare a preview based on an outdated dialogue.
                if str(line.speaker_character_id) != draft.speaker_id or line.text != draft.original:
                    raise ValueError("The selected dialogue has changed. Reopen the edit.")

                change = DialogueChange(
                    project_id=draft.project_id,
                    story_id=draft.story_id,
                    chapter_id=str(chapter.id),
                    scene_id=draft.scene_id,
                    line_id=draft.line_id,
                    speaker_id=draft.speaker_id,
                    base_revision=draft.base_revision,
                    before=draft.original,
                    after=after,
                )

                # Apply the change to a copy so the original story stays untouched.
                preview = deepcopy(story)
                for preview_chapter in preview.chapters:
                    if str(preview_chapter.id) != change.chapter_id:
                        continue

                    for preview_scene in preview_chapter.scenes:
                        if str(preview_scene.id) != change.scene_id:
                            continue

                        for preview_line in preview_scene.dialogue:
                            if str(preview_line.id) == change.line_id:
                                preview_scene.update_dialogue_line(preview_line.id, change.after)
                                return change

                raise ValueError("Could not prepare the dialogue preview.")

    raise ValueError("The selected dialogue is no longer available.")
