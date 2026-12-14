# ============================================================
# IMPORTS
# ============================================================

from dataclasses import dataclass


# These limits apply only to the initial generation. Later drafts may be empty.
@dataclass(frozen=True)
class OpeningRequirements:
    chapters: int = 1
    scenes_per_chapter: int = 1
    dialogue_lines: int = 0


# ============================================================
# STORY SETTINGS
# ============================================================

class StorySettings:

    # --------------------------------------------------------
    # INITIALIZATION
    # --------------------------------------------------------

    def __init__(
        self,
        genre,
        tone,
        length,
        creativity,
    ):
        self.genre = genre
        self.tone = tone
        self.length = length
        self.creativity = creativity


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    # --------------------------------------------------------
    # TEST STORY SETTINGS
    # --------------------------------------------------------

    settings = StorySettings("Fantasy", "Dark", "Short", 0.7)
    assert settings.genre == "Fantasy"
    assert settings.tone == "Dark"
    assert settings.length == "Short"
    assert settings.creativity == 0.7

    print("STORY SETTINGS PASSED")

    print("\n--- ALL TESTS PASSED ---")
