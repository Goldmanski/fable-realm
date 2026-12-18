"""Creative Studio — project management and future asset workspaces."""

import logging
from html import escape
from base64 import b64encode
from random import choice
from io import BytesIO

from PIL import Image, ImageOps

import streamlit as st

from ._assets import read_ui_asset
from .workspace_layout import render_workspace_layout, render_sidebar_toggle
from .buttons import BUTTON_GOLD, BUTTON_GOLD_MOVING, BUTTON_BLUEPRINT_RED, render_button_system
from .coauthor_panel import gold_frame_corner_css, render_coauthor_header, render_coauthor_workspace
from .coauthor_theme import focus_styles
from .my_stories_navigation import open_saved_project
from .navigation import render_navigation, start_new_story


# ============================================================
# WORKSPACE CONFIGURATION
# ============================================================

WORKSPACES = {
    "stories": "My Stories",
    "codex": "Story Codex",
    "library": "Creative Library",
}

CODEX_CATEGORIES = [
    ("Characters", "Profiles, motivations and scene appearances"),
    ("World", "World rules, cultures and history"),
    ("Locations", "Places and associated scenes"),
    ("Artifacts", "Objects and their narrative significance"),
    ("Relationships", "Connections between characters"),
    ("Illustrations", "Scene artwork and visual references"),
]

LIBRARY_CATEGORIES = [
    ("Characters", "Reusable character profiles"),
    ("Worlds", "Independent world templates"),
    ("Locations", "Reusable settings and places"),
    ("Artifacts", "Objects for future stories"),
]


# ============================================================
# STYLES AND SHARED BUTTONS
# ============================================================

def render_creative_styles(workspace):
    styles = read_ui_asset("creative_studio/styles.html")
    # Opt in to the shared TARS geometry only on this screen.
    layout = read_ui_asset("coauthor/layout.html")
    layout = layout.replace("__HOST__", ".st-key-creative_workbench")
    layout = layout.replace("__FRAME__", ".st-key-creative_tars_frame")
    layout = layout.replace("__WORKSPACE__", ".st-key-fable-coauthor-workspace-creative-main")
    st.html(layout)
    frames = gold_frame_corner_css(
        (".st-key-creative_header", ".st-key-creative_navigation",
         ".st-key-creative_workspace", ".st-key-creative_details"),
        inner_radius=12,
    )
    st.html(styles.replace("</style>", frames + "\n</style>", 1))
    render_workspace_layout(
        host="creative_workbench", navigation="creative_navigation",
        right="creative_details", frame="creative_tars_frame", prefix="creative_sidebar",
    )

    st.html(focus_styles())

    targets = [
        {"selector": ".st-key-creative_delete button", "variant": BUTTON_BLUEPRINT_RED},
    ]
    keys = ["creative_studio_new", "creative_studio_retry",
            "creative_open", "creative_read", "creative_edit", "creative_codex",
            "creative_rename", "creative_complete", "creative_right_toggle"]
    for key in keys:
        targets.append({"selector": f".st-key-{key} button", "variant": BUTTON_GOLD})
    for key in ("creative_sidebar_expand", "creative_sidebar_collapse"):
        targets.append({"selector": f".st-key-{key} button", "variant": BUTTON_GOLD,
                        "icon": True, "moving_light": False})
    for key in WORKSPACES:
        variant = BUTTON_GOLD
        if key == workspace:
            variant = BUTTON_GOLD_MOVING
        targets.append({"selector": f".st-key-creative_nav_{key} button", "variant": variant})
    render_button_system(targets, helper_key="creative_studio_buttons")


def section_heading(title, subtitle=""):
    st.html(
        f'<div class="creative-section-title">{escape(title)}</div>'
        f'<div class="creative-section-subtitle">{escape(subtitle)}</div>'
    )


# ============================================================
# PROJECT ACTIONS
# ============================================================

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


@st.dialog("Delete project")
def delete_project_dialog(service, user_id, project, title):
    st.text(title)
    st.warning("This permanently deletes the project and its saved story. This action cannot be undone.")
    render_button_system([
        {"selector": ".st-key-creative_delete_cancel button", "variant": BUTTON_GOLD},
        {"selector": ".st-key-creative_delete_confirm button", "variant": BUTTON_BLUEPRINT_RED},
    ], helper_key="creative_delete_dialog_buttons")
    cancel, confirm = st.columns(2)
    with cancel:
        if st.button("CANCEL", key="creative_delete_cancel", use_container_width=True):
            st.rerun()
    with confirm:
        if st.button("DELETE PROJECT", key="creative_delete_confirm", use_container_width=True):
            try:
                service.delete_project(user_id, project.id)
            except Exception:
                logging.getLogger(__name__).exception("Project deletion failed.")
                st.error("Could not delete the project. Refresh the project list before retrying.")
                return

            session = st.session_state
            # If the deleted project is also the active editor project, discard
            # its unsaved workspace state, but retain the authenticated account.
            if str(session.get("concept_project_id")) == str(project.id):
                for key in list(session.keys()):
                    if not key.startswith("account_"):
                        del session[key]
                st.query_params.clear()
                session["current_page"] = "creative_studio"
            else:
                session.pop("creative_selection", None)
                covers = session.get("creative_random_covers", {})
                covers.pop(str(project.id), None)
            session["creative_active_workspace"] = "stories"
            st.rerun()


def mark_project_completed(service, user_id, project):
    try:
        service.mark_completed(user_id, project.id)
    except Exception:
        logging.getLogger(__name__).exception("Could not mark story complete.")
        st.error("Could not update the project. Please try again.")
    else:
        st.rerun()


def select_project(project_id, user_id):
    st.session_state["creative_selection"] = (user_id, project_id)


def select_workspace(workspace):
    st.session_state["creative_active_workspace"] = workspace


def get_selected_entry(entries, user_id):
    selection = st.session_state.get("creative_selection")
    for entry in entries:
        if selection == (user_id, entry.project.id):
            return entry
    if entries:
        select_project(entries[0].project.id, user_id)
        return entries[0]
    st.session_state.pop("creative_selection", None)
    return None


# ============================================================
# HEADER AND NAVIGATION
# ============================================================

def render_header(service, user_id, selected_entry):
    map_project = None
    if selected_entry is not None:
        map_project = (service, user_id, selected_entry.project.id)
    render_navigation("creative_studio", map_project=map_project)

    with st.container(key="creative_header"):
        title, action = st.columns([4, 1], gap="small")
        with title:
            st.html('''<div class="creative-eyebrow">FABLE REALM · CREATIVE WORKSPACE</div>
                <div class="creative-title">CREATIVE STUDIO</div>
                <div class="creative-tagline">Manage your stories. Shape your worlds.</div>''')
        with action:
            st.button("NEW STORY", key="creative_studio_new", on_click=start_new_story,
                      use_container_width=True)


def render_workspace_navigation(workspace, entries, selected_entry, user_id, previews):
    with st.container(key="creative_navigation"):
        collapsed = render_sidebar_toggle("creative_sidebar")
        if collapsed:
            icons = {"stories": "▤", "codex": "◇", "library": "▧"}
            for key, label in WORKSPACES.items():
                st.button(
                    icons[key], key=f"creative_nav_{key}",
                    help=label, on_click=select_workspace, args=(key,),
                    use_container_width=True,
                )
            show_details = st.session_state.get("creative_show_details", False)
            st.button(
                "⌨" if show_details else "ⓘ",
                key="creative_right_toggle",
                help="Show TARS" if show_details else "Project Details",
                on_click=lambda: st.session_state.update(creative_show_details=not show_details),
                use_container_width=True,
            )
            return
        section_heading("WORKSPACE", "Choose your creative area")
        for key, label in WORKSPACES.items():
            if key == workspace:
                label = "› " + label
            st.button(label.upper(), key=f"creative_nav_{key}",
                      on_click=select_workspace, args=(key,), use_container_width=True)
        st.divider()
        show_details = st.session_state.get("creative_show_details", False)
        st.button(
            "TARS" if show_details else "PROJECT DETAILS",
            key="creative_right_toggle",
            on_click=lambda: st.session_state.update(creative_show_details=not show_details),
            use_container_width=True,
        )
        st.divider()
        section_heading("ACTIVE PROJECT")
        if selected_entry is None:
            st.caption("No saved project selected.")
        else:
            st.text(project_display_title(selected_entry.project, previews))
            st.caption(selected_entry.project.status)
        if workspace == "codex" and entries:
            # Select by stable project ID rather than by a mutable title or list index.
            projects = {entry.project.id: project_display_title(entry.project, previews) for entry in entries}
            project_ids = list(projects)
            selected_id = st.selectbox("Choose project", project_ids,
                                       index=project_ids.index(selected_entry.project.id),
                                       format_func=projects.__getitem__,
                                       key=f"creative_codex_project_{user_id}")
            if selected_id != selected_entry.project.id:
                select_project(selected_id, user_id)
                st.rerun()


# ============================================================
# MAIN WORKSPACE
# ============================================================

def random_project_covers(previews, user_id):
    """Keep one cover per project until entry or explicit Refresh."""
    session = st.session_state
    previous = session.get("creative_random_covers", {})
    reset = (
        session.get("_fable_last_rendered_page") != "creative_studio"
        or session.get("app_refresh_button", False)
        or session.get("creative_cover_owner") != user_id
    )
    if session.get("creative_cover_owner") != user_id:
        previous = {}
    covers = {}
    result = {}
    for project_id, (story_title, blueprint_title, storage_keys) in previews.items():
        options = storage_keys or []
        old = previous.get(project_id)
        if old in options and not reset:
            selected = old
        elif options:
            alternatives = [key for key in options if key != old]
            selected = choice(alternatives or options)
        else:
            selected = None
        covers[project_id] = selected
        result[project_id] = (story_title, blueprint_title, selected)
    session["creative_random_covers"] = covers
    session["creative_cover_owner"] = user_id
    return result


def project_display_title(project, previews):
    title = (project.title or "").strip()
    if title and title.casefold() != "untitled story":
        return title
    story_title, blueprint_title, _ = previews.get(project.id, (None, None, None))
    for candidate in (story_title, blueprint_title):
        if candidate and candidate.strip() and candidate.strip().casefold() != "untitled story":
            return candidate.strip()
    return "Untitled Story"


@st.cache_data(ttl=300, max_entries=256, show_spinner=False)
def opening_thumbnail(user_id, storage_key, _service):
    """Keep small previews; never cache full-size source images."""
    data = _service.preview_image(storage_key)
    if not data:
        return ""
    with Image.open(BytesIO(data)) as original:
        image = ImageOps.exif_transpose(original).convert("RGB")
        image.thumbnail((640, 360))
        output = BytesIO()
        image.save(output, format="JPEG", quality=82)
    return b64encode(output.getvalue()).decode("ascii")


def render_project_cards(entries, selected_entry, user_id, service, previews):
    section_heading("MY STORIES", f"{len(entries)} saved projects")
    if not entries:
        st.info("You have no saved projects yet. Create a story to begin.")
        return
    for offset in range(0, len(entries), 2):
        columns = st.columns(2, gap="small")
        for column, entry in zip(columns, entries[offset:offset + 2]):
            project = entry.project
            selected = project.id == selected_entry.project.id
            card_class = "creative-project-card"
            if selected:
                card_class += " creative-project-selected"
            page_label = "Final Story" if entry.page == "final_story" else entry.page.title()
            status = escape(str(project.status or "Draft"))
            if project.story_id is not None or entry.visited:
                status += " · " + escape(page_label)
            with column, st.container(key=f"creative_card_{project.id}"):
                cover = '<div class="creative-cover" aria-hidden="true">&#9672;</div>'
                _, _, storage_key = previews.get(project.id, (None, None, None))
                if storage_key:
                    try:
                        thumbnail = opening_thumbnail(user_id, storage_key, service)
                        if thumbnail:
                            cover = (
                                '<div class="creative-cover" style="overflow:hidden;">'
                                '<img alt="Story scene illustration" '
                                'style="width:100%;height:100%;object-fit:cover;display:block;min-height:0;" '
                                f'src="data:image/jpeg;base64,{thumbnail}"></div>'
                            )
                    except Exception:
                        logging.getLogger(__name__).exception("Story cover could not be loaded.")
                title = escape(project_display_title(project, previews))
                st.html(f'''<div class="{card_class}">
                    {cover}
                    <div class="creative-card-title">{title}</div>
                    <div class="creative-card-meta">{status}</div></div>''')
                # A native Streamlit button covers the entire card. Its label
                # is accessible to keyboard and screen-reader users.
                st.button(project_display_title(project, previews),
                          key=f"creative_select_{project.id}",
                          on_click=select_project, args=(project.id, user_id), use_container_width=True)


def render_category_cards(categories):
    for offset in range(0, len(categories), 2):
        columns = st.columns(2, gap="small")
        for column, category in zip(columns, categories[offset:offset + 2]):
            title, description = category
            with column:
                st.html(f'''<div class="creative-category-card">
                    <div class="creative-category-symbol">&#9671;</div>
                    <div class="creative-card-title">{escape(title)}</div>
                    <div class="creative-card-meta">{escape(description)}</div>
                    <div class="creative-placeholder">PLANNED</div></div>''')


def render_main_workspace(workspace, entries, selected_entry, user_id, service, previews):
    with st.container(key="creative_workspace"):
        if workspace == "stories":
            render_project_cards(entries, selected_entry, user_id, service, previews)
        elif workspace == "codex":
            section_heading("STORY CODEX", "Explore the elements of a single story")
            if selected_entry is None:
                st.info("Select or create a project first.")
            elif selected_entry.project.story_id is None:
                st.info("Generate your initial story in Storytelling Studio to populate the Codex.")
            render_category_cards(CODEX_CATEGORIES)
            st.caption("Category previews only — story data will be connected in a later iteration.")
        else:
            section_heading("CREATIVE LIBRARY", "Independent assets for future stories")
            render_category_cards(LIBRARY_CATEGORIES)
            st.caption("Category previews only — library management is not connected yet.")


# ============================================================
# DETAILS PANEL
# ============================================================

def render_details(workspace, entry, service, user_id, previews):
    with st.container(key="creative_details"):
        if workspace == "library":
            section_heading("ASSET DETAILS", "Account-wide resources")
            st.info("Asset selection and editing will be added in a later iteration.")
            return
        section_heading("PROJECT DETAILS", "Selected story")
        if entry is None:
            st.caption("Select a project to see its details.")
            return
        project = entry.project
        st.html(f'<div class="creative-detail-title">{escape(project_display_title(project, previews))}</div>')
        st.caption(f"Status · {project.status or 'Draft'}")
        st.caption("Stage · " + ("Final Story" if entry.page == "final_story" else entry.page.title()))
        st.divider()
        if st.button("OPEN PROJECT", key="creative_open", use_container_width=True):
            open_saved_project(service, user_id, project.id)
        if project.story_id is not None:
            if st.button("EDIT IN STUDIO", key="creative_edit", use_container_width=True):
                open_saved_project(service, user_id, project.id, "studio")
            if st.button("READ STORY", key="creative_read", use_container_width=True):
                open_saved_project(service, user_id, project.id, "final_story")
        if workspace == "stories":
            st.button("STORY CODEX", key="creative_codex", on_click=select_workspace,
                      args=("codex",), use_container_width=True)
        st.divider()
        if st.button("RENAME", key="creative_rename", use_container_width=True):
            rename_project(service, user_id, project)
        if project.story_id is not None and project.status != "Completed":
            if st.button("MARK AS COMPLETED", key="creative_complete", use_container_width=True):
                mark_project_completed(service, user_id, project)
        st.divider()
        if st.button("DELETE PROJECT", key="creative_delete", use_container_width=True):
            delete_project_dialog(service, user_id, project, project_display_title(project, previews))


# ============================================================
# PAGE ENTRY POINT
# ============================================================

def render_creative_tars(workspace, entries, selected_entry, user_id, previews):
    """Visual pilot of the shared BIOS; no AI requests or project mutations."""
    title = "No project selected"
    if selected_entry is not None:
        title = project_display_title(selected_entry.project, previews)
    context = (user_id, workspace, str(selected_entry.project.id) if selected_entry else None)
    state = st.session_state.get("creative_tars_preview", {})
    message = (
        "CREATIVE MANAGER // SYSTEM READY\n\n"
        f"{len(entries)} saved projects detected.\n\n"
        f"Active workspace: {WORKSPACES[workspace]}\n\n"
        f"Active project: {title}\n\n"
        "Creative management commands are not connected in this preview."
    )
    if state.get("context") == context:
        message += "\n\nCommand received. AI management is not connected yet."
    with st.container(key="creative_details"):
        with st.container(key="creative_tars_frame"):
            render_coauthor_header(
                wrapper_class="creative-tars-header",
                show_description=False,
                show_bios_tabs=True,
                frame_container_key="creative_tars_frame",
                draw_bios_corner=False,
                compact=True,
                breadcrumbs=[("TARS HOME", "home")],
                command_key="creative-manager",
            )
            instruction = render_coauthor_workspace(
                message=message,
                message_id="creative-manager-preview",
                command_key="creative-manager",
                workspace_id="creative-main",
                workspace_height="fill",
                command_height=70,
                compact=True,
                frame_mode="none",
                animate=False,
                immediate_command=lambda text: True,
            )
    if instruction:
        st.session_state["creative_tars_preview"] = {"context": context}
        st.rerun()


def render_creative_studio(service, user_id, usage_service):
    workspace = st.session_state.get("creative_active_workspace", "stories")
    if workspace not in WORKSPACES:
        workspace = "stories"
    render_creative_styles(workspace)
    try:
        entries = service.list_projects(user_id)
    except Exception:
        logging.getLogger(__name__).exception("Project list could not be loaded.")
        render_header(service, user_id, None)
        st.error("Could not load your projects. Please try again.")
        st.button("TRY AGAIN", key="creative_studio_retry")
        return
    try:
        previews = random_project_covers(service.list_previews(user_id), user_id)
    except Exception:
        logging.getLogger(__name__).exception("Project previews could not be loaded.")
        previews = {}
    selected_entry = get_selected_entry(entries, user_id)
    render_header(service, user_id, selected_entry)
    with st.container(key="creative_workbench"):
        navigation, main, details = st.columns([0.18, 0.52, 0.30], gap="small")
        with navigation:
            render_workspace_navigation(workspace, entries, selected_entry, user_id, previews)
        with main:
            render_main_workspace(workspace, entries, selected_entry, user_id, service, previews)
        with details:
            if st.session_state.get("creative_show_details", False):
                render_details(workspace, selected_entry, service, user_id, previews)
            else:
                render_creative_tars(workspace, entries, selected_entry, user_id, previews)


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Open Creative Studio: three panels, shared buttons and header are visible.
# 2. Select another project: details update, selection survives a rerun.
# 3. Switch between all three workspaces, including a project without story_id.
# 4. Open, rename, complete, read and edit a saved story; verify persistence.
# 5. Log in with two different accounts: only owned projects are displayed.
# 6. Check empty project lists, failed loads and window/fullscreen scrolling.
# 7. Check Codex project selector and return to My Stories.
# 8. Verify placeholder categories neither write data nor invoke AI.

# 9. Verify Home / Map / Back match the shared navigation and NEW STORY stays in the header.
# 10. Map opens the selected owned project without generating content. Empty list: Map is locked.
# 11. Back returns to the previous screen; Account is available only in the global header.

# 12. Verify saved story and Blueprint titles, custom project names, and opening-scene covers.
# 13. Verify missing images and drafts retain the existing placeholder.
# 14. Switch accounts and check that only owned previews appear.

# Verify TARS / PROJECT DETAILS toggle, 30% width, and full-height frame.
# Verify no AI calls, and all previous project operations remain available.
