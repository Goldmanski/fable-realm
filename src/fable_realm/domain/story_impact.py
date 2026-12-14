# ============================================================
# IMPORTS
# ============================================================

from dataclasses import dataclass

# ============================================================
# CONTEXT FOR A DIALOGUE CHANGE
# ============================================================

@dataclass(frozen=True)
class RelatedElement:
    kind: str
    element_id: str
    title: str
    reason: str
    content: str

@dataclass(frozen=True)
class DialogueContext:
    chapter_title: str
    scene_title: str
    elements: tuple[RelatedElement, ...]

# ============================================================
# FIND THE SELECTED DIALOGUE AND ITS LOCAL CONTEXT
# ============================================================

def find_unique(items, item_id, label):
    # UI IDs are strings. Keep the original domain object and its native ID.
    result = None
    for item in items or []:
        if str(item.id) == str(item_id):
            if result is not None:
                raise ValueError(f"Ambiguous {label}.")
            result = item

    if result is None:
        raise ValueError(f"Missing {label}.")
    return result


def dialogue_target(story, scene_id, line_id, speaker_id, before, chapter_id=None):
    # During preview the draft identifies the scene. During review we also
    # know the chapter and can check that the scene still belongs to it.
    if chapter_id is None:
        matches = []
        for chapter in story.chapters or []:
            for scene in chapter.scenes or []:
                if str(scene.id) == str(scene_id):
                    matches.append((chapter, scene))

        if len(matches) != 1:
            raise ValueError("The selected scene is missing or ambiguous.")
        chapter, scene = matches[0]
        find_unique(story.chapters, chapter.id, "chapter")
    else:
        chapter = find_unique(story.chapters, chapter_id, "chapter")
        scene = find_unique(chapter.scenes, scene_id, "scene")

    line = find_unique(scene.dialogue, line_id, "dialogue line")
    speaker = find_unique(story.characters, speaker_id, "speaker")

    if str(line.speaker_character_id) != str(speaker.id) or line.text != before:
        raise ValueError("The selected dialogue has changed. Reopen the edit.")
    return chapter, scene, line, speaker


def speaker_name(story, line):
    try:
        speaker = find_unique(story.characters, line.speaker_character_id, "speaker")
        return speaker.name
    except ValueError:
        return "Unknown speaker"


def local_context(story, chapter, scene, line, speaker):
    dialogue = scene.dialogue
    for position, candidate in enumerate(dialogue):
        if candidate is line:
            break
    elements = [
        RelatedElement(
            kind="character",
            element_id=str(speaker.id),
            title=speaker.name or "Unnamed character",
            reason="This character speaks the selected line.",
            content=speaker.description or "No character description is available.",
        ),
        RelatedElement(
            kind="narration",
            element_id=str(scene.id),
            title="Scene narration",
            reason="The narration provides context for this dialogue.",
            content=scene.content or "No narration is available.",
        ),
    ]

    # The nearest lines are context candidates, not confirmed conflicts.
    for neighbor_position, label, reason in (
        (position - 1, "Previous dialogue", "This line comes before the selected dialogue."),
        (position + 1, "Next dialogue", "This line follows the selected dialogue."),
    ):
        if neighbor_position >= 0 and neighbor_position < len(dialogue):
            neighbor = dialogue[neighbor_position]
            name = speaker_name(story, neighbor)
            elements.append(RelatedElement(
                kind="dialogue",
                element_id=str(neighbor.id),
                title=f"{label} · {name}",
                reason=reason,
                content=neighbor.text,
            ))

    return DialogueContext(
        chapter_title=chapter.title or "Untitled chapter",
        scene_title=scene.title or "Untitled scene",
        elements=tuple(elements),
    )


def find_dialogue_context(story, chapter_id, scene_id, line_id, speaker_id, before):
    chapter, scene, line, speaker = dialogue_target(
        story, scene_id, line_id, speaker_id, before, chapter_id
    )
    return local_context(story, chapter, scene, line, speaker)

# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    from types import SimpleNamespace
    from .scene import DialogueLine, Scene

    # --------------------------------------------------------
    # TEST 1: FIND THE SPEAKER, NARRATION AND ADJACENT LINES
    # --------------------------------------------------------

    speaker = SimpleNamespace(id="iren", name="Iren", description="A bellkeeper.")
    line = DialogueLine("line", "iren", "I heard the bell.")
    scene = Scene("scene", "The tower", "The bell rang once.", [line])
    chapter = SimpleNamespace(id="chapter", title="Orra", scenes=[scene])
    story = SimpleNamespace(id="story", chapters=[chapter], characters=[speaker])

    # Two lines share the same text. The selected ID determines the context.
    previous_line = DialogueLine("previous", "iren", line.text)
    next_line = DialogueLine("next", "iren", "It rang once.")
    scene.dialogue = [previous_line, line, next_line]

    context = find_dialogue_context(story, "chapter", "scene", "line", "iren", line.text)

    assert context.chapter_title == "Orra"
    assert context.scene_title == "The tower"
    assert len(context.elements) == 4
    assert context.elements[0].title == "Iren"
    assert context.elements[1].content == scene.content
    assert context.elements[2].element_id == "previous"
    assert context.elements[3].element_id == "next"

    print("TEST 1 PASSED")

    # --------------------------------------------------------
    # TEST 2: REJECT AN AMBIGUOUS DIALOGUE ID
    # --------------------------------------------------------

    scene.dialogue.append(DialogueLine("line", "iren", "Another line."))
    try:
        find_dialogue_context(story, "chapter", "scene", "line", "iren", line.text)
    except ValueError as error:
        assert "Ambiguous" in str(error)
    else:
        raise AssertionError("An ambiguous dialogue ID was accepted.")

    print("TEST 2 PASSED")

    print("\n--- ALL TESTS PASSED ---")
