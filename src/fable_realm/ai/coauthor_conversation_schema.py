"""Typed response to a single author message."""
from typing import Literal
from pydantic import BaseModel
from .coauthor_interjections import InterjectionCue


# ============================================================
# DIALOGUE CONVERSATION RESPONSE
# ============================================================

class DialogueConversationResponse(BaseModel):
    intent: Literal["discuss", "propose", "select_version", "accept", "reject", "clarify"]
    comment: str
    delivery: InterjectionCue | None = None
    proposed_text: str | None
    version_number: int | None


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    reply = DialogueConversationResponse(intent="discuss", comment="Yes.", proposed_text=None, version_number=None)
    print("Discussion:", reply)
    assert reply.proposed_text is None
