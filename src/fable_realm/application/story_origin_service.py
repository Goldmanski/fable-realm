"""Capture the author's plan and read historical summaries."""
from copy import deepcopy
from datetime import datetime, timezone
from ..domain.story_origin import BLUEPRINT_FIELDS, CONCEPT_FIELDS, StoryOrigin


# ============================================================
# SNAPSHOT AND LEGACY FALLBACK
# ============================================================

def section_values(source, fields):
    values = {}
    if source is not None:
        for name in fields:
            section = getattr(source, name)
            values[name] = deepcopy(section.value)
    return values


class StoryOriginService:
    def __init__(self, repository, concept_service):
        self.repository = repository
        self.concept_service = concept_service

    def capture(self, project_id, user_id, blueprint):
        concept, _ = self.concept_service.get_concept(project_id, user_id)
        return StoryOrigin(
            section_values(concept, CONCEPT_FIELDS),
            section_values(blueprint, BLUEPRINT_FIELDS),
            datetime.now(timezone.utc),
        )

    def read(self, project_id, user_id):
        origin = self.repository.load(project_id, user_id)
        if origin is not None:
            return origin
        # Older projects may have a surviving Concept but no original Blueprint.
        concept, _ = self.concept_service.get_concept(project_id, user_id)
        return StoryOrigin(section_values(concept, CONCEPT_FIELDS), {}, None)


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    from types import SimpleNamespace
    plan = SimpleNamespace(genre=SimpleNamespace(value=["Fantasy"]))
    saved = section_values(plan, ["genre"])
    plan.genre.value.append("Mystery")
    print("Original genre:", saved)
    assert saved["genre"] == ["Fantasy"]
