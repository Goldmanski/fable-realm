"""Resolve saved projects and the page that can be reopened without generation."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SavedProject:
    project: object
    page: str
    chapter_id: str | None = None
    scene_id: str | None = None
    visited: bool = False


class MyStoriesService:
    def __init__(self, projects, activity, blueprints, images=None):
        self.projects = projects
        self.activity = activity
        self.blueprints = blueprints
        self.images = images

    def list_projects(self, user_id):
        projects = self.projects.get_by_user(user_id)
        remaining = {str(project.id): project for project in projects}
        entries = []
        for project_id, page, chapter_id, scene_id in self.activity.list_recent(user_id):
            project = remaining.pop(str(project_id), None)
            if project is not None:
                entries.append(self._entry(project, page, chapter_id, scene_id))
        for project in remaining.values():
            entries.append(self._entry(project))
        return entries

    def list_previews(self, user_id):
        return self.projects.list_previews(user_id)

    def preview_image(self, storage_key):
        if self.images is None:
            return None
        return self.images.get(storage_key)

    def open_project(self, user_id, project_id=None, page=None):
        for entry in self.list_projects(user_id):
            if project_id is None or str(entry.project.id) == str(project_id):
                project = entry.project
                if page is not None:
                    if page not in ("studio", "final_story") or project.story_id is None:
                        return None
                    return SavedProject(project, page, entry.chapter_id, entry.scene_id, entry.visited)
                if project.story_id is not None or (entry.visited and entry.page == "concept"):
                    return entry
                blueprint = self.blueprints.get_by_project_id(project.id, user_id)
                if blueprint is not None:
                    return SavedProject(project, "blueprint")
                return SavedProject(project, "concept")
        return None

    def _entry(self, project, page=None, chapter_id=None, scene_id=None):
        if project.story_id is not None:
            reader_page = "studio"
            if page == "final_story":
                reader_page = page
            return SavedProject(project, reader_page, chapter_id, scene_id, page is not None)
        if page == "blueprint":
            return SavedProject(project, "blueprint", visited=True)
        return SavedProject(project, "concept", visited=page is not None)

    def mark_completed(self, user_id, project_id):
        project = self.projects.get_by_id_for_user(project_id, user_id)
        if project is None or project.story_id is None:
            raise ValueError("This story is unavailable.")
        self.projects.mark_completed(project.id, user_id)

    def delete_project(self, user_id, project_id):
        self.projects.delete_project(project_id, user_id)

    def rename(self, user_id, project_id, title):
        title = title.strip()
        if not 1 <= len(title) <= 120:
            raise ValueError("Enter a title between 1 and 120 characters.")
        self.projects.rename(project_id, user_id, title)


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    from unittest.mock import Mock
    from ..domain.story_project import StoryProject

    story = StoryProject("story", "Saved story", story_id="existing")
    draft = StoryProject("draft", "Draft")
    projects = Mock()
    projects.get_by_user.side_effect = lambda owner: [draft, story] if owner == "one" else []
    activity = Mock()
    activity.list_recent.return_value = [("story", "studio", "c", "s")]
    blueprints = Mock()
    blueprints.get_by_project_id.return_value = None
    service = MyStoriesService(projects, activity, blueprints)

    resumed = service.open_project("one")
    print("Resume", resumed.page, resumed.scene_id)
    assert resumed == SavedProject(story, "studio", "c", "s", True)
    assert service.open_project("two", "story") is None
    assert service.open_project("one", "draft").page == "concept"
    blueprints.get_by_project_id.return_value = object()
    assert service.open_project("one", "draft").page == "blueprint"
