"""One entry point for project access, initial generation and guarded Studio edits."""
from uuid import uuid4
from ..domain.story_origin import BLUEPRINT_FIELDS


# ============================================================
# PROJECT ACCESS AND STAGE AVAILABILITY
# ============================================================

def initial_stages():
    return {
        "get-started": "completed", "concept": "available",
        "blueprint": "locked", "studio": "locked", "final-story": "locked",
    }


class StudioService:
    def __init__(self, creation, blueprints, projects, concepts, stories, images):
        self.projects = projects
        self.concepts = concepts
        self.stories = stories
        self.images = images
        self.creation = creation
        self.blueprints = blueprints

    def project(self, project_id, user_id):
        project = self.projects.get_by_id_for_user(project_id, user_id)
        if project is None:
            raise ValueError("This project is unavailable.")
        return project

    def stages(self, project_id, user_id):
        states = initial_stages()
        if project_id is None:
            return states
        project = self.project(project_id, user_id)
        if project.story_id is not None:
            states.update(concept="completed", blueprint="completed", studio="available", read_only=True)
            states["final-story"] = "available"
            return states

        concept, _ = self.concepts.get_concept(project_id, user_id)
        if concept is None or concept.status != "Ready":
            return states
        states.update(concept="completed", blueprint="available")
        blueprint = self.blueprints.get_blueprint(project_id, user_id)
        if blueprint is None:
            return states
        for field in BLUEPRINT_FIELDS:
            if not getattr(blueprint, field).accepted:
                return states
        states.update(blueprint="completed", studio="available")
        return states

    # --------------------------------------------------------
    # OPEN AND SAVE
    # --------------------------------------------------------

    def initialize(self, project, user_id, model, requirements=None):
        blueprint = self.blueprints.get_blueprint(project.id, user_id)
        if blueprint is None:
            raise ValueError("No approved Blueprint is available.")
        project, _ = self.creation.complete_project_from_blueprint(
            project, blueprint, str(uuid4()), str(uuid4()), model, user_id, requirements=requirements
        )
        return project

    def load(self, project):
        result = self.stories.get_by_id(project.story_id, with_revision=True)
        if result is None:
            raise ValueError("The story linked to this project could not be loaded.")
        return result

    def save(self, story, project_id, user_id, revision):
        self.stories.save_studio_edit(story, project_id, user_id, revision)

    def image(self, storage_key):
        return self.images.get(storage_key)


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    from unittest.mock import MagicMock
    service = StudioService(MagicMock(), MagicMock(), MagicMock(), MagicMock(), MagicMock(), MagicMock())
    project = service.project("project", "user")
    project.story_id = "story"
    stages = service.stages("project", "user")
    print("After initialization:", stages)
    assert stages["studio"] == "available"
    assert stages["blueprint"] == "completed"
    service.blueprints.get_blueprint.assert_not_called()
