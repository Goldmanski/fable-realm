"""Story navigation: local browser expansion, Python actions."""
from src.fable_realm.ui._assets import read_ui_asset
from ..domain.chapter import chapter_title_without_number
from pathlib import Path
import re
import streamlit as st
import streamlit.components.v1 as components

from src.fable_realm.ui.scrollbars import (
    SCROLLBAR_WIDTH,
    SCROLLBAR_COLOR,
    SCROLLBAR_HOVER_COLOR,
)

_navigation = components.declare_component(
    "fable_story_navigation", path=str(Path(__file__).parent / "story_navigation_frontend")
)


# ============================================================
# STORYNAVIGATION
# ============================================================

class StoryNavigation:
    def __init__(self, callbacks, scene_title, scene_items, token):
        self.callbacks = callbacks
        self.scene_title = scene_title
        self.scene_items = scene_items
        self.token = token

    def render(self, story, selected_chapter, selected_scene):
        actions = {}
        state = st.session_state
        current = state.get("studio_selected_scene_element") or {}

        def node(key, label, callback=None, args=(), detail=None, action=None, selected=False, children=None, disabled=False):
            if callback:
                actions[key] = (callback, args)
            if action:
                actions[key + ":delete"] = ("action", (action,))
            return dict(key=key, label=label, select=bool(callback), detail=detail,
                        delete=bool(action), selected=selected, children=children, disabled=disabled)

        def add(key, label, action, disabled=False):
            return node(key, "+ " + label.upper(), "action", (action,), disabled=disabled)

        tree = []
        for index, chapter in enumerate(story.chapters or [], 1):
            chapter_id = str(chapter.id)
            scenes = chapter.scenes or []
            scene_nodes = []
            for number, scene in enumerate(scenes, 1):
                scene_id = str(scene.id)
                categories = []
                for kind, category in self.scene_items(story, scene).items():
                    token = self.token(scene_id, kind)
                    items = []
                    for item in category["items"]:
                        item_id = str(item["id"])
                        delete_action = None
                        if item.get("assigned", True):
                            delete_action = {
                                "action": "delete", "kind": kind,
                                "id": item_id, "scene_id": scene_id,
                            }
                        selected = (
                            current.get("kind") == "story_element"
                            and current.get("scene_id") == scene_id
                            and current.get("key") == kind
                            and current.get("element_id") == item_id
                        )
                        items.append(node(
                            self.token(scene_id, kind, item_id), item["title"], "element",
                            (chapter_id, scene_id, kind, item_id), detail=item["detail"],
                            action=delete_action, selected=selected,
                        ))
                    create_action = {
                        "action": "add", "kind": kind,
                        "chapter_id": chapter_id, "scene_id": scene_id,
                    }
                    needs_characters = kind == "relationships" and len(scene.character_ids) < 2
                    items.append(add(token + ":add", category["add_label"], create_action, needs_characters))
                    categories.append(node(token, f'{category["label"]} · {len(category["items"])}', children=items))
                title = self.scene_title(scene, number)
                title = re.sub(r"^Scene\s+\d+\s*[:·–—-]\s*", "", title, flags=re.IGNORECASE)
                scene_label = f"Scene {number:02d}: {title}"
                delete_scene = {
                    "action": "delete", "kind": "scene", "id": scene_id, "chapter_id": chapter_id,
                }
                scene_nodes.append(node(
                    self.token(chapter_id, "scene", scene_id), scene_label,
                    "scene", (chapter_id, scene_id), detail=scene.content or "No description",
                    action=delete_scene, children=categories,
                    selected=selected_scene is not None and str(selected_scene.id) == scene_id,
                ))
            create_scene = {"action": "add", "kind": "scene", "chapter_id": chapter_id}
            scene_nodes.append(add(self.token(chapter_id, "add"), "Add scene", create_scene))
            first_scene_id = None
            if scenes:
                first_scene_id = str(scenes[0].id)
            # Match the scene toolbar even if an older story has gaps in its numbering.
            chapter_number = getattr(chapter, "number", index)
            chapter_title = chapter_title_without_number(chapter.title)
            chapter_label = f"Chapter {chapter_number:02d} · {chapter_title}"
            tree.append(node(
                self.token("chapter", chapter_id), chapter_label,
                "chapter", (chapter_id, first_scene_id), detail=f"{len(scenes)} scenes",
                action={"action": "delete", "kind": "chapter", "id": chapter_id},
                selected=selected_chapter is not None and str(selected_chapter.id) == chapter_id,
                children=scene_nodes,
            ))

        tree.append(add("story:add:chapter", "Add chapter", {"action":"add","kind":"chapter"}))

        with st.container(key="story_nav_tree"):
            event = _navigation(
                tree=tree,
                scrollbar={
                    "width": SCROLLBAR_WIDTH,
                    "color": SCROLLBAR_COLOR,
                    "hover_color": SCROLLBAR_HOVER_COLOR,
                },
                key="fable_navigation",
                default=None,
            )
        if isinstance(event, dict) and event.get("nonce") != state.get("story_nav_last_event"):
            state["story_nav_last_event"] = event.get("nonce")
            action = actions.get(event.get("key"))
            if action:
                callback, args = action
                self.callbacks[callback](*args)
                st.rerun()

    @staticmethod
    def styles():
        st.markdown(read_ui_asset("navigation/tree_styles.html"), unsafe_allow_html=True)

        # Measure the actual panel rather than relying on percentage heights
        # through Streamlit's intermediate component wrappers.
        script = read_ui_asset("navigation/tree_layout.html")
        try:
            st.html(script, unsafe_allow_javascript=True)
        except TypeError:
            components.html(script, width=1, height=0, scrolling=False)


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    from types import SimpleNamespace
    from unittest.mock import MagicMock, patch

    # --------------------------------------------------------
    # TEST HANDLE EACH NAVIGATION EVENT ONCE
    # --------------------------------------------------------

    story = SimpleNamespace(chapters=[])
    action = MagicMock()
    navigation = StoryNavigation({"action": action}, None, None, None)
    event = {"key": "story:add:chapter", "nonce": "click-1"}

    with patch("__main__.st") as interface, patch("__main__._navigation", return_value=event):
        interface.session_state = {}
        navigation.render(story, None, None)
        navigation.render(story, None, None)
        action.assert_called_once_with({"action": "add", "kind": "chapter"})
        interface.rerun.assert_called_once()

    print("HANDLE EACH NAVIGATION EVENT ONCE PASSED")

    # A legacy title may already contain an outdated chapter number.
    chapter = SimpleNamespace(id="c", number=3, title="Chapter 2 - Orra", scenes=[])
    story.chapters.append(chapter)
    navigation.token = MagicMock(return_value="chapter-c")
    with patch("__main__.st") as interface, patch("__main__._navigation", return_value=None) as tree:
        interface.session_state = {}
        navigation.render(story, chapter, None)
        label = tree.call_args.kwargs["tree"][0]["label"]
        print("Chapter label:", label)
        assert label == "Chapter 03 · Orra"
        assert chapter.title == "Chapter 2 - Orra"

    print("\n--- ALL TESTS PASSED ---")
