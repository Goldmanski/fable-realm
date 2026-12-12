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
    active_version: int | None = None

    # --------------------------------------------------------
    # RECORD CONVERSATION AND PROPOSALS
    # --------------------------------------------------------

    def add_exchange(self, instruction, reply, intent="discuss", proposed_text=None, version_number=None):
        if not instruction.strip() or not reply.strip():
            raise ValueError("A conversation exchange cannot be empty.")
        if intent not in {"discuss", "propose", "select_version", "accept", "reject", "clarify"}:
            raise ValueError("Unknown conversation intent.")
        if intent != "propose" and proposed_text is not None:
            raise ValueError("Only a new proposal may include proposed text.")
        if intent != "select_version" and version_number is not None:
            raise ValueError("Only a version selection may include a version number.")
        if intent == "propose":
            if proposed_text is None:
                raise ValueError("A dialogue proposal is required.")
            if not proposed_text.strip():
                raise ValueError("A dialogue proposal cannot be empty.")
            self.versions.append(proposed_text)
            self.active_version = len(self.versions) - 1
        elif intent == "select_version":
            if version_number is None or not 1 <= version_number <= len(self.versions):
                raise ValueError("That proposal version is not available.")
            self.active_version = version_number - 1
        elif intent in {"accept", "reject"}:
            if self.current_proposal() is None:
                raise ValueError("There is no active proposal.")
            if intent == "reject":
                self.active_version = None
        self.conversation.append((instruction, reply))

    def current_proposal(self):
        if self.active_version is None:
            return None
        return self.versions[self.active_version]

    # --------------------------------------------------------
    # PREPARE CONTEXT FOR THE AI CO-AUTHOR
    # --------------------------------------------------------

    def context(self):
        return {
            "original": self.original,
            "current_proposal": self.current_proposal(),
            "active_version": self.active_version + 1 if self.active_version is not None else None,
            "previous_versions": list(self.versions),
            "recent_conversation": self.conversation[-6:],
        }
