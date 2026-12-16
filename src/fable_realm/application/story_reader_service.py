"""Read the latest saved story after checking project ownership."""

def load_story_for_reading(studio, project_id, user_id):
    project = studio.project(project_id, user_id)
    if project.story_id is None:
        raise ValueError("This project has no saved story.")
    story, _ = studio.load(project)
    return project, story


def reading_order(story):
    scenes = []
    for chapter in story.chapters:
        for scene in chapter.scenes:
            scenes.append((chapter, scene))
    return scenes


def reading_position(scenes, location):
    for index, (chapter, scene) in enumerate(scenes):
        if (str(chapter.id), str(scene.id)) == location:
            return index
    return 0


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    from types import SimpleNamespace
    from unittest.mock import Mock

    studio = Mock()
    project = SimpleNamespace(story_id="story")
    scene = SimpleNamespace(id="scene")
    chapter = SimpleNamespace(id="chapter", scenes=[scene])
    story = SimpleNamespace(chapters=[chapter])
    studio.project.return_value = project
    studio.load.return_value = (story, "revision")
    loaded = load_story_for_reading(studio, "project", "owner")
    print("Saved story loaded:", loaded == (project, story))
    assert loaded == (project, story)
    studio.project.assert_called_once_with("project", "owner")
    studio.initialize.assert_not_called()
    scenes = reading_order(story)
    assert scenes == [(chapter, scene)]
    assert reading_position(scenes, ("chapter", "deleted")) == 0

    studio.project.side_effect = ValueError("Unavailable project")
    try:
        load_story_for_reading(studio, "project", "other user")
    except ValueError:
        print("Foreign project refused.")
    else:
        raise AssertionError("Reader must reject an unavailable project.")
    studio.load.assert_called_once_with(project)
