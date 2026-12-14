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
    instructions_by_version: dict[int, tuple[str, ...]] = field(default_factory=dict)


    def active_instructions(self):
        # A later discussion or selection does not rewrite the author's request.
        if self.active_version is None:
            return ()
        return self.instructions_by_version.get(self.active_version, ())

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
            # A request like "make it shorter" inherits the selected version's intent.
            # Keep the first request and the most recent refinements on this branch.
            history = list(self.active_instructions())
            history.append(instruction)
            if len(history) > 6:
                history = history[:1] + history[-5:]

            self.versions.append(proposed_text)
            self.active_version = len(self.versions) - 1
            self.instructions_by_version[self.active_version] = tuple(history)

        elif intent == "select_version":
            if type(version_number) is not int or version_number < 1 or version_number > len(self.versions):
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
        version_number = None
        if self.active_version is not None:
            version_number = self.active_version + 1
        return {
            "original": self.original,
            "active_instructions": self.active_instructions(),
            "current_proposal": self.current_proposal(),
            "active_version": version_number,
            "previous_versions": list(self.versions),
            "recent_conversation": self.conversation[-6:],
        }

# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    # --------------------------------------------------------
    # TEST 1: KEEP THE ORIGINAL INTENT WHEN REFINING A PROPOSAL
    # --------------------------------------------------------

    draft = DialogueDraft("project", "story", "scene", "line", "iren", "I heard the bell.", "1")
    draft.add_exchange("Make Iren lie.", "Version one", "propose", "The bell never rang.")
    draft.add_exchange("Shorter.", "Version two", "propose", "No bell.")

    assert draft.current_proposal() == "No bell."
    assert draft.active_instructions() == ("Make Iren lie.", "Shorter.")

    print("TEST 1 PASSED")

    # --------------------------------------------------------
    # TEST 2: DISCUSS A VERSION WITHOUT SELECTING IT
    # --------------------------------------------------------

    draft.add_exchange("Show me version one.", "The bell never rang.", "discuss")

    assert draft.current_proposal() == "No bell."
    assert draft.context()["active_version"] == 2

    print("TEST 2 PASSED")

    # --------------------------------------------------------
    # TEST 3: SELECT AND ACCEPT AN EARLIER VERSION
    # --------------------------------------------------------

    draft.add_exchange("Select version one.", "Selected.", "select_version", version_number=1)
    draft.add_exchange("I agree.", "Ready.", "accept")

    assert draft.current_proposal() == "The bell never rang."
    assert draft.active_instructions() == ("Make Iren lie.",)

    print("TEST 3 PASSED")

    print("\n--- ALL TESTS PASSED ---")
