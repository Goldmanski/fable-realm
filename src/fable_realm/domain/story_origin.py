"""Original creative decisions, independent of later edits to the story."""
from dataclasses import dataclass
from datetime import datetime

# ============================================================
# SECTION ORDER
# ============================================================

CONCEPT_FIELDS = ("story_idea", "genre", "world", "main_characters",
                  "atmosphere", "main_conflict", "story_direction")
BLUEPRINT_FIELDS = ("title", "synopsis", "genre", "world", "main_characters",
                    "atmosphere", "main_conflict", "plot_outline", "story_direction")


@dataclass(frozen=True)
class StoryOrigin:
    concept: dict
    blueprint: dict
    created_at: datetime | None


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    origin = StoryOrigin({}, {}, None)
    print("Legacy project:", origin)
    assert origin.created_at is None
    assert len(CONCEPT_FIELDS) == 7
    assert len(BLUEPRINT_FIELDS) == 9
