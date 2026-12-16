"""Identify the Concept elements that an assistant turn invites the author to develop."""

import re

from .coauthor_dialogue import load_dialogue
from .coauthor_concept_groups import GROUP_TOPICS

QUESTIONS = load_dialogue("tars", "concept", "en", "questions")
QUESTION_TOPICS = {}
for topic, pools in QUESTIONS.items():
    for lines in pools.values():
        for question in lines:
            QUESTION_TOPICS[question] = topic


def invited_topics(text):
    """Read questions and invitations, excluding statements about earlier work."""
    if text in GROUP_TOPICS:
        return set(GROUP_TOPICS[text])
    if text in QUESTION_TOPICS:
        return {QUESTION_TOPICS[text]}
    topics = {
        "story_idea": r"ideas?|inspirations?|premises?|themes?|story concepts?|story seeds?",
        "genre": r"genres?",
        "world": r"worlds?|settings?|where .*takes? place",
        "main_characters": r"characters?|protagonists?|heroes|hero|key players?|cast|who .*story about",
        "atmosphere": r"atmosphere|mood|tone|how .*story (?:to )?feel",
        "main_conflict": r"conflicts?|central struggle|what stands in .*way|main obstacle|challenges or obstacles",
        "story_direction": r"story direction|plot direction|direction .*for (?:the|your) story|"
                           r"where .*story (?:to )?go|plot unfold(?:ing)?",
    }
    fields = set()
    for sentence in re.findall(r"[^.!?]+[.!?]?", text.casefold()):
        sentence = sentence.strip()
        # A recap and a request can share a sentence. Start at the request.
        invitation = re.search(
            r"\b(?:let['’]s|could you|can you|would you|feel free to|you can start|"
            r"we can start|start by sharing|start with|begin with|let me know|"
            r"we still need to define|we can explore|we can focus on)\b|"
            r"^(?:share|describe|tell me|outline|give me|start with|begin with|"
            r"explore|introduce me to|focus on|you can share)\b",
            sentence,
        )
        # Keep the first option when a direct question offers another one later.
        direct_question = sentence.endswith("?") and re.match(
            r"^(?:what|which|who|where|how|when|why|do you|would you|could you|"
            r"can you|should we|shall we|are you|have you|is there)\b",
            sentence,
        )
        if invitation and not direct_question:
            sentence = sentence[invitation.start():]
        elif not sentence.endswith("?"):
            continue
        elif not direct_question:
            question = re.search(r"\b(?:what|which|who|where|how|when|why)\b", sentence)
            if question:
                sentence = sentence[question.start():]
        for field, topic in topics.items():
            if re.search(rf"\b(?:{topic})\b", sentence):
                fields.add(field)
    return fields


def recent_topics(history):
    """Give the author room to skip a topic for two turns."""
    topics = set()
    for turn in history[-4:]:
        if turn.role == "assistant":
            topics.update(message_topics(turn))
    return topics


def message_topics(message):
    fields = getattr(message, "focused_sections", ())
    return invited_topics(message.content.strip()) | set(fields)


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    from types import SimpleNamespace

    reply = SimpleNamespace(content="Who would answer the signal?", focused_sections=["main_characters", "world"])
    fields = message_topics(reply)
    print("Stored focus", fields)
    assert fields == {"main_characters", "world"}
