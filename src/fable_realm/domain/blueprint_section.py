"""Shared Blueprint presentation and validation rules."""
from .story_origin import BLUEPRINT_FIELDS

# ============================================================
# SHARED SECTION RULES
# ============================================================

LIST_SECTIONS = ("main_characters", "plot_outline")
BLUEPRINT_SECTIONS = {}
for field_name in BLUEPRINT_FIELDS:
    BLUEPRINT_SECTIONS[field_name] = field_name.replace("_", " ").title()


def format_value(value):
    if isinstance(value, list):
        return "\n".join(value)
    return value or ""


def validate_section_value(name, value):
    """Use the same rules for author edits, AI responses and approvals."""
    if name in LIST_SECTIONS:
        if not isinstance(value, list) or not value:
            raise ValueError(f"{name} requires a non-empty list.")
        for item in value:
            if not isinstance(item, str) or not item.strip():
                raise ValueError(f"Remove blank entries from {name}.")
    elif not isinstance(value, str) or not value.strip():
        raise ValueError(f"Enter a value for {name}.")



# ============================================================
# BLUEPRINT SECTION
# ============================================================

class BlueprintSection:

    # --------------------------------------------------------
    # INITIALIZATION
    # --------------------------------------------------------

    def __init__(
        self,
        source_value=None,
        value=None,
        accepted=False,
    ):
        self.source_value = source_value
        self.value = value
        self.accepted = accepted

    # --------------------------------------------------------
    # PUBLIC METHODS
    # --------------------------------------------------------

    def update_value(self, value):
        self.value = value
        self.accepted = False

    def accept(self):
        self.accepted = True


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    # Reject invisible text and malformed lists before accepting a section.
    for field, value in (("title", "   "), ("main_characters", [" "]), ("plot_outline", []),
                         ("main_characters", "Ada"), ("genre", 3)):
        try:
            validate_section_value(field, value)
        except ValueError as error:
            print("Rejected invalid section:", error)
        else:
            raise AssertionError("Invalid section accepted.")


    # CREATE SECTION

    section = BlueprintSection(
        source_value="A kingdom hidden in the mountains.",
        value="An ancient kingdom hidden in a remote mountain valley.",
    )

    assert section.source_value == "A kingdom hidden in the mountains."
    assert section.value == "An ancient kingdom hidden in a remote mountain valley."
    assert section.accepted is False

    # ACCEPT SECTION

    section.accept()

    assert section.accepted is True

    # EDIT ACCEPTED SECTION

    section.update_value("A kingdom hidden deep in the mountains.")

    assert section.source_value == "A kingdom hidden in the mountains."
    assert section.value == "A kingdom hidden deep in the mountains."
    assert section.accepted is False

    # EMPTY SOURCE VALUE

    title_section = BlueprintSection(
        value="The Last Kingdom",
    )

    assert title_section.source_value is None
    assert title_section.value == "The Last Kingdom"
    assert title_section.accepted is False

    print("All BlueprintSection tests passed.")
