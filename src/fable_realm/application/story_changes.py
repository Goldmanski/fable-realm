# ============================================================
# IMPORTS
# ============================================================

from dataclasses import dataclass, field


# ============================================================
# DIALOGUE DRAFT
# ============================================================

@dataclass
class DialogueDraft:

    # --------------------------------------------------------
    # SESSION AND DIALOGUE CONTEXT
    # --------------------------------------------------------

    project_id: str
    story_id: str
    scene_id: str
    line_id: str
    speaker_id: str
    original: str
    base_revision: str
    versions: list[str] = field(default_factory=list)
    conversation: list[tuple[str, str]] = field(default_factory=list)

    # --------------------------------------------------------
    # RECORD CONVERSATION AND PROPOSALS
    # --------------------------------------------------------

    def add_exchange(self, instruction, reply, proposed_text=None):
        if not instruction.strip() or not reply.strip():
            raise ValueError("A conversation exchange cannot be empty.")
        if proposed_text is not None:
            if not proposed_text.strip():
                raise ValueError("A dialogue proposal cannot be empty.")
            # Repeating an earlier version does not make it the latest edit.
            if proposed_text not in self.versions:
                self.versions.append(proposed_text)
        self.conversation.append((instruction, reply))

    # --------------------------------------------------------
    # PREPARE CONTEXT FOR THE AI CO-AUTHOR
    # --------------------------------------------------------

    def context(self):
        return {
            "original": self.original,
            "current_proposal": self.versions[-1] if self.versions else None,
            "previous_versions": list(self.versions),
            "recent_conversation": self.conversation[-6:],
        }
