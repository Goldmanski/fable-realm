"""Creative Studio's account panel and owned project list."""

import logging

import streamlit as st

from .account_session import render_account_button
from .account_usage_view import show_account_usage
from .buttons import BUTTON_GOLD, render_button_system
from .my_stories_navigation import open_saved_project
from .navigation import navigate_to, start_new_story


@st.dialog("Rename project")
def rename_project(service, user_id, project):
    with st.form("rename_project"):
        title = st.text_input("Project title", value=project.title, max_chars=120)
        if st.form_submit_button("SAVE"):
            try:
                service.rename(user_id, project.id, title)
            except ValueError as error:
                st.error(str(error))
            except Exception:
                logging.getLogger(__name__).exception("Project rename failed.")
                st.error("Could not rename the project. Please try again.")
            else:
                st.rerun()


def render_creative_studio(service, user_id, usage_service):
    home, new_story, account = st.columns([1, 1, 2])
    with home:
        st.button("← HOME", key="creative_studio_home", on_click=navigate_to, args=("home",))
    with new_story:
        st.button("NEW STORY", key="creative_studio_new", on_click=start_new_story)
    with account:
        with st.popover("ACCOUNT"):
            st.text(st.session_state["account_display_name"])
            email = st.session_state.get("account_email")
            if email:
                st.text(email)
            if st.button("AI USAGE", key="account_usage"):
                show_account_usage(usage_service, user_id)
            render_account_button("creative_studio_logout")

    st.title("Creative Studio")
    st.subheader("My Stories")
    try:
        entries = service.list_projects(user_id)
    except Exception:
        logging.getLogger(__name__).exception("Project list could not be loaded.")
        st.error("Could not load your projects. Please try again.")
        st.button("TRY AGAIN", key="creative_studio_retry")
        return
    if not entries:
        st.info("You have no saved projects yet.")
        return

    render_button_system(
        [
            {"selector": ".st-key-creative_studio_home button", "variant": BUTTON_GOLD},
            {"selector": ".st-key-creative_studio_new button", "variant": BUTTON_GOLD},
            {"selector": '.st-key-creative_studio_cards [class*="st-key-open_saved_"] button', "variant": BUTTON_GOLD},
        ],
        helper_key="creative_studio_buttons",
    )
    with st.container(key="creative_studio_cards"):
        for offset in range(0, len(entries), 3):
            columns = st.columns(3)
            for column, entry in zip(columns, entries[offset:offset + 3]):
                project = entry.project
                with column, st.container(border=True):
                    st.text(project.title or "Untitled Story")
                    if project.story_id is not None or entry.visited:
                        page_label = "Final Story" if entry.page == "final_story" else entry.page.title()
                        st.caption(f"{project.status} · {page_label}")
                    else:
                        st.caption(project.status)
                    if st.button("OPEN", key=f"open_saved_{project.id}"):
                        open_saved_project(service, user_id, project.id)
                    if project.story_id is not None:
                        if st.button("READ STORY", key=f"read_saved_{project.id}"):
                            open_saved_project(service, user_id, project.id, "final_story")
                        if entry.page == "final_story":
                            if st.button("EDIT IN STUDIO", key=f"edit_saved_{project.id}"):
                                open_saved_project(service, user_id, project.id, "studio")
                    with st.popover("PROJECT OPTIONS"):
                        if st.button("Rename", key=f"rename_saved_{project.id}"):
                            rename_project(service, user_id, project)
                        if project.story_id is not None and project.status != "Completed":
                            if st.button("Mark as completed", key=f"complete_saved_{project.id}"):
                                try:
                                    service.mark_completed(user_id, project.id)
                                except Exception:
                                    logging.getLogger(__name__).exception("Could not mark story complete.")
                                    st.error("Could not update the project. Please try again.")
                                else:
                                    st.rerun()


# ============================================================
# MANUAL TESTS
# ============================================================
# Open My Stories as two test accounts. Each sees only their own titles.
# Rename a project and mark a saved story as completed. Both changes persist.
