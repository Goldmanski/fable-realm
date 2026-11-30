from html import escape

import streamlit as st
import streamlit.components.v1 as components

from src.fable_realm.ui.navigation import render_navigation

DEFAULT_MODEL = "gpt-4o"

BLUEPRINT_SECTIONS = {
    "title": "Title",
    "synopsis": "Synopsis",
    "genre": "Genre",
    "world": "World",
    "main_characters": "Main Characters",
    "atmosphere": "Atmosphere",
    "main_conflict": "Main Conflict",
    "plot_outline": "Plot Outline",
    "story_direction": "Story Direction",
}

LIST_SECTIONS = [
    "main_characters",
    "plot_outline",
]


def format_value(value):

    if isinstance(value, list):
        return "\n".join(value)

    return value or ""


def parse_value(section_name, value):

    if section_name in LIST_SECTIONS:
        return [
            line.strip()
            for line in value.splitlines()
            if line.strip()
        ]

    return value.strip()


def _select_blueprint_section(section_name):
    st.session_state["blueprint_active_section"] = section_name
    st.session_state["blueprint_scroll_to_editor"] = True


def render_blueprint(services, user_id):

    project_id = st.session_state.get("concept_project_id")

    if project_id is None:
        st.error("No active project found.")
        return

    blueprint_service = services["blueprint_service"]
    project_creation_service = services["project_creation_service"]

    # LOAD OR GENERATE BLUEPRINT

    blueprint = blueprint_service.get_blueprint(
        project_id=project_id,
        user_id=user_id,
    )

    if blueprint is None:

        try:

            with st.spinner("Generating your Story Blueprint..."):

                _, blueprint = project_creation_service.generate_project_blueprint(
                    project_id=project_id,
                    model=DEFAULT_MODEL,
                    user_id=user_id,
                )

        except Exception as error:
            st.error(f"Could not generate the Blueprint: {error}")
            return

    # INITIALIZE SELECTED SECTION

    if "blueprint_active_section" not in st.session_state:
        st.session_state["blueprint_active_section"] = "title"

    active_section = st.session_state["blueprint_active_section"]

    if active_section not in BLUEPRINT_SECTIONS:
        active_section = "title"
        st.session_state["blueprint_active_section"] = active_section

    editor_revision = st.session_state.get("blueprint_editor_revision", 0)

    accepted_sections = 0
    sections_in_review = 0
    sections_missing = 0
    for section_name in BLUEPRINT_SECTIONS:
        section = getattr(blueprint, section_name)
        if section.accepted:
            accepted_sections += 1
        elif section.value:
            sections_in_review += 1
        else:
            sections_missing += 1

    total_sections = len(BLUEPRINT_SECTIONS)
    progress_percentage = accepted_sections / total_sections * 100
    section_number = list(BLUEPRINT_SECTIONS).index(active_section) + 1
    section = getattr(blueprint, active_section)
    label = BLUEPRINT_SECTIONS[active_section]

    st.html("""
    <style>
      [data-testid="stMainBlockContainer"], .block-container { padding-top:0 !important; }
      .st-key-blueprint_workspace_top { position:fixed !important; z-index:1000000 !important; top:0 !important; left:0 !important; right:0 !important; width:100vw !important; height:190px !important; min-height:190px !important; max-height:190px !important; padding:28px clamp(24px,4vw,64px) 14px !important; box-sizing:border-box !important; overflow:visible !important; background:#080b11 !important; }
      .st-key-blueprint_workspace_top > [data-testid="stVerticalBlock"] { gap:0 !important; overflow:visible !important; }
      .st-key-blueprint_workspace_top [data-testid="stElementContainer"] { overflow:visible !important; }
      .st-key-blueprint_workspace_top .app-navigation-spacer { height:40px !important; }
      .blueprint-top-spacer { height:190px; }
      .blueprint-stage-flow { position:relative; width:100%; margin:12px 0 0; padding:0 10px; box-sizing:border-box; --stage-progress:66.6667%; }
      .blueprint-stage-direction { position:relative; height:10px; margin:0 16.5% 4px; }
      .blueprint-stage-direction::before { content:""; position:absolute; top:5px; left:0; right:0; height:1px; background:rgba(214,183,126,.24); }
      .blueprint-stage-direction::after { content:""; position:absolute; top:2px; right:0; width:6px; height:6px; border-top:1px solid rgba(214,183,126,.55); border-right:1px solid rgba(214,183,126,.55); transform:rotate(45deg); }
      .blueprint-stage-progress { position:absolute; z-index:1; top:5px; left:0; width:var(--stage-progress); height:1px; background:linear-gradient(90deg,rgba(214,183,126,.48),rgba(214,183,126,.18)); -webkit-mask-image:linear-gradient(90deg,#000 0%,#000 72%,transparent 100%); mask-image:linear-gradient(90deg,#000 0%,#000 72%,transparent 100%); transition:width .7s ease; }
      .blueprint-stage-list { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px; }
      .blueprint-stage { min-width:0; display:flex; justify-content:center; text-align:center; padding:7px 10px 8px; border-bottom:1px solid rgba(255,255,255,.1); color:rgba(224,214,196,.38); }
      .blueprint-stage.active { color:#F1E6D2; border-bottom-color:rgba(214,183,126,.72); background:linear-gradient(180deg,rgba(214,183,126,.07),transparent); }
      .blueprint-stage-heading { display:flex; align-items:baseline; justify-content:center; gap:7px; line-height:1; }
      .blueprint-stage-number { color:#D6B77E; font:700 10px/1.1 Arial,sans-serif; letter-spacing:1px; }
      .blueprint-stage-name { font:600 15px/1.1 Georgia,serif; letter-spacing:.4px; }
      .blueprint-stage-state { display:block; margin-top:5px; color:rgba(214,183,126,.8); font:700 9px Arial,sans-serif; letter-spacing:1.5px; }
      .blueprint-page-head { scroll-margin-top:230px; display:flex; justify-content:space-between; align-items:flex-end; gap:24px; margin:0 0 20px; }
      .blueprint-eyebrow { color:#C99A52; font:700 10px Arial,sans-serif; letter-spacing:2px; text-transform:uppercase; }
      .blueprint-heading { margin-top:7px; color:#F1E6D2; font:28px Georgia,serif; }
      .blueprint-summary { min-width:300px; display:flex; justify-content:flex-end; gap:25px; color:#C9B99E; font:12px Georgia,serif; }
      .blueprint-summary strong { display:block; color:#D6B77E; font:22px Georgia,serif; text-align:right; }
      .blueprint-progress { height:3px; margin:0 0 23px; overflow:hidden; border-radius:3px; background:rgba(224,214,196,.12); }
      .blueprint-progress-fill { height:100%; background:linear-gradient(90deg,#A7834A,#D6B77E); }
      .blueprint-map-copy { max-width:700px; margin:8px 0 0; color:rgba(224,214,196,.55); font:13px/1.55 Georgia,serif; }
      .blueprint-map-grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px; margin-bottom:20px; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_group_seed) { align-items:stretch; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_group_seed) > div[data-testid="column"] { display:flex; align-items:stretch; }
      .st-key-blueprint_group_seed, .st-key-blueprint_group_world, .st-key-blueprint_group_arc { min-width:0; width:100%; height:100%; box-sizing:border-box; display:flex; flex-direction:column; padding:16px; border:1px solid rgba(184,154,98,.24); border-radius:12px; background:linear-gradient(145deg,rgba(21,26,34,.96),rgba(11,15,22,.98)); }
      .blueprint-group-head { position:relative; display:flex; align-items:center; gap:11px; padding:14px 16px 13px; margin:-16px -16px 14px; border:0; border-bottom:1px solid rgba(214,183,126,.28); border-radius:11px 11px 0 0; overflow:hidden; background:linear-gradient(100deg,rgba(214,183,126,.075),rgba(214,183,126,.025) 58%,transparent); }
      .blueprint-group-head::before { content:""; position:absolute; top:0; bottom:0; left:0; width:2px; border-radius:11px 0 0 0; background:linear-gradient(180deg,rgba(214,183,126,.98) 0%,rgba(214,183,126,.78) 18%,rgba(214,183,126,.5) 48%,rgba(214,183,126,.22) 76%,rgba(214,183,126,0) 100%); box-shadow:0 0 10px rgba(214,183,126,.48),0 0 22px rgba(214,183,126,.2); }
      .blueprint-group-head::after { content:""; position:absolute; top:0; right:0; left:0; height:2px; background:linear-gradient(90deg,rgba(214,183,126,.98) 0%,rgba(214,183,126,.78) 18%,rgba(214,183,126,.5) 48%,rgba(214,183,126,.22) 76%,rgba(214,183,126,0) 100%); box-shadow:0 0 10px rgba(214,183,126,.48),0 0 22px rgba(214,183,126,.2); }
      .blueprint-group-mark { width:34px; height:34px; display:grid; place-items:center; flex:0 0 34px; border:1px solid rgba(214,183,126,.46); border-radius:50%; color:#D6B77E; background:rgba(214,183,126,.045); font:17px/1 Georgia,serif; box-shadow:0 0 18px rgba(214,183,126,.08); }
      .blueprint-group-kicker { color:#C99A52; font:700 8px Arial,sans-serif; letter-spacing:1.8px; text-transform:uppercase; }
      .blueprint-group-title { margin-top:3px; color:#F1E6D2; font:19px Georgia,serif; }
      .blueprint-group-note { margin-top:3px; color:rgba(224,214,196,.46); font:11px Georgia,serif; }
      .st-key-blueprint_item_title, .st-key-blueprint_item_synopsis, .st-key-blueprint_item_genre, .st-key-blueprint_item_world, .st-key-blueprint_item_main_characters, .st-key-blueprint_item_atmosphere, .st-key-blueprint_item_main_conflict, .st-key-blueprint_item_plot_outline, .st-key-blueprint_item_story_direction { height:158px; margin:0 0 8px; }
      .st-key-blueprint_item_title [data-testid="stButton"], .st-key-blueprint_item_synopsis [data-testid="stButton"], .st-key-blueprint_item_genre [data-testid="stButton"], .st-key-blueprint_item_world [data-testid="stButton"], .st-key-blueprint_item_main_characters [data-testid="stButton"], .st-key-blueprint_item_atmosphere [data-testid="stButton"], .st-key-blueprint_item_main_conflict [data-testid="stButton"], .st-key-blueprint_item_plot_outline [data-testid="stButton"], .st-key-blueprint_item_story_direction [data-testid="stButton"] { height:100%; margin:0; }
      .st-key-blueprint_item_title [data-testid="stButton"] button, .st-key-blueprint_item_synopsis [data-testid="stButton"] button, .st-key-blueprint_item_genre [data-testid="stButton"] button, .st-key-blueprint_item_world [data-testid="stButton"] button, .st-key-blueprint_item_main_characters [data-testid="stButton"] button, .st-key-blueprint_item_atmosphere [data-testid="stButton"] button, .st-key-blueprint_item_main_conflict [data-testid="stButton"] button, .st-key-blueprint_item_plot_outline [data-testid="stButton"] button, .st-key-blueprint_item_story_direction [data-testid="stButton"] button { display:block; width:100%; height:158px; min-height:158px; padding:14px 13px; border:1px solid rgba(224,214,196,.1); border-radius:9px; background:linear-gradient(145deg,rgba(24,29,38,.96),rgba(15,20,28,.98)); color:#D8C9AE; text-align:left; white-space:pre-wrap; transition:border-color .2s ease,background .2s ease,transform .2s ease; }
      .st-key-blueprint_item_title [data-testid="stButton"] button [data-testid="stMarkdownContainer"], .st-key-blueprint_item_synopsis [data-testid="stButton"] button [data-testid="stMarkdownContainer"], .st-key-blueprint_item_genre [data-testid="stButton"] button [data-testid="stMarkdownContainer"], .st-key-blueprint_item_world [data-testid="stButton"] button [data-testid="stMarkdownContainer"], .st-key-blueprint_item_main_characters [data-testid="stButton"] button [data-testid="stMarkdownContainer"], .st-key-blueprint_item_atmosphere [data-testid="stButton"] button [data-testid="stMarkdownContainer"], .st-key-blueprint_item_main_conflict [data-testid="stButton"] button [data-testid="stMarkdownContainer"], .st-key-blueprint_item_plot_outline [data-testid="stButton"] button [data-testid="stMarkdownContainer"], .st-key-blueprint_item_story_direction [data-testid="stButton"] button [data-testid="stMarkdownContainer"] { width:100%; height:100%; display:flex; flex-direction:column; align-items:flex-start; text-align:left; }
      .st-key-blueprint_item_title [data-testid="stButton"] button p, .st-key-blueprint_item_synopsis [data-testid="stButton"] button p, .st-key-blueprint_item_genre [data-testid="stButton"] button p, .st-key-blueprint_item_world [data-testid="stButton"] button p, .st-key-blueprint_item_main_characters [data-testid="stButton"] button p, .st-key-blueprint_item_atmosphere [data-testid="stButton"] button p, .st-key-blueprint_item_main_conflict [data-testid="stButton"] button p, .st-key-blueprint_item_plot_outline [data-testid="stButton"] button p, .st-key-blueprint_item_story_direction [data-testid="stButton"] button p { margin:0; text-align:left; }
      .st-key-blueprint_item_title [data-testid="stButton"] button p:first-child, .st-key-blueprint_item_synopsis [data-testid="stButton"] button p:first-child, .st-key-blueprint_item_genre [data-testid="stButton"] button p:first-child, .st-key-blueprint_item_world [data-testid="stButton"] button p:first-child, .st-key-blueprint_item_main_characters [data-testid="stButton"] button p:first-child, .st-key-blueprint_item_atmosphere [data-testid="stButton"] button p:first-child, .st-key-blueprint_item_main_conflict [data-testid="stButton"] button p:first-child, .st-key-blueprint_item_plot_outline [data-testid="stButton"] button p:first-child, .st-key-blueprint_item_story_direction [data-testid="stButton"] button p:first-child { margin-bottom:12px; color:#E9D9BD; font:600 16px Georgia,serif; }
      .st-key-blueprint_item_title [data-testid="stButton"] button p:nth-child(2), .st-key-blueprint_item_synopsis [data-testid="stButton"] button p:nth-child(2), .st-key-blueprint_item_genre [data-testid="stButton"] button p:nth-child(2), .st-key-blueprint_item_world [data-testid="stButton"] button p:nth-child(2), .st-key-blueprint_item_main_characters [data-testid="stButton"] button p:nth-child(2), .st-key-blueprint_item_atmosphere [data-testid="stButton"] button p:nth-child(2), .st-key-blueprint_item_main_conflict [data-testid="stButton"] button p:nth-child(2), .st-key-blueprint_item_plot_outline [data-testid="stButton"] button p:nth-child(2), .st-key-blueprint_item_story_direction [data-testid="stButton"] button p:nth-child(2) { color:rgba(214,183,126,.72); font:700 8px Arial,sans-serif; letter-spacing:1.15px; }
      .st-key-blueprint_item_title [data-testid="stButton"] button p:last-child, .st-key-blueprint_item_synopsis [data-testid="stButton"] button p:last-child, .st-key-blueprint_item_genre [data-testid="stButton"] button p:last-child, .st-key-blueprint_item_world [data-testid="stButton"] button p:last-child, .st-key-blueprint_item_main_characters [data-testid="stButton"] button p:last-child, .st-key-blueprint_item_atmosphere [data-testid="stButton"] button p:last-child, .st-key-blueprint_item_main_conflict [data-testid="stButton"] button p:last-child, .st-key-blueprint_item_plot_outline [data-testid="stButton"] button p:last-child, .st-key-blueprint_item_story_direction [data-testid="stButton"] button p:last-child { margin-top:auto; color:rgba(224,214,196,.48); font:11px/1.45 Georgia,serif; }
      .st-key-blueprint_item_title [data-testid="stButton"] button:hover, .st-key-blueprint_item_synopsis [data-testid="stButton"] button:hover, .st-key-blueprint_item_genre [data-testid="stButton"] button:hover, .st-key-blueprint_item_world [data-testid="stButton"] button:hover, .st-key-blueprint_item_main_characters [data-testid="stButton"] button:hover, .st-key-blueprint_item_atmosphere [data-testid="stButton"] button:hover, .st-key-blueprint_item_main_conflict [data-testid="stButton"] button:hover, .st-key-blueprint_item_plot_outline [data-testid="stButton"] button:hover, .st-key-blueprint_item_story_direction [data-testid="stButton"] button:hover { border-color:rgba(214,183,126,.52); background:linear-gradient(145deg,rgba(39,37,32,.98),rgba(18,22,29,.98)); transform:translateY(-1px); }
      .st-key-blueprint_item_title:has(button[kind="primary"]) button, .st-key-blueprint_item_synopsis:has(button[kind="primary"]) button, .st-key-blueprint_item_genre:has(button[kind="primary"]) button, .st-key-blueprint_item_world:has(button[kind="primary"]) button, .st-key-blueprint_item_main_characters:has(button[kind="primary"]) button, .st-key-blueprint_item_atmosphere:has(button[kind="primary"]) button, .st-key-blueprint_item_main_conflict:has(button[kind="primary"]) button, .st-key-blueprint_item_plot_outline:has(button[kind="primary"]) button, .st-key-blueprint_item_story_direction:has(button[kind="primary"]) button { border-color:rgba(214,183,126,.78); background:linear-gradient(125deg,rgba(184,154,98,.2),rgba(20,23,29,.98)); box-shadow:inset 3px 0 #D6B77E,0 4px 18px rgba(0,0,0,.12); }
      .blueprint-workbench { display:grid; grid-template-columns:minmax(0,2.07fr) minmax(260px,1fr); gap:14px; align-items:stretch; }
      .st-key-blueprint_editor, .st-key-blueprint_context { min-width:0; padding:22px; border:1px solid rgba(184,154,98,.28); border-radius:13px; background:linear-gradient(145deg,#111720,#0c1118); }
      .st-key-blueprint_editor { position:relative; height:auto !important; min-height:0 !important; max-height:none !important; box-sizing:border-box; overflow:visible !important; scroll-margin-top:24px; }
      .st-key-blueprint_editor > [data-testid="stVerticalBlock"] { height:auto !important; min-height:0 !important; overflow:visible !important; }
      .st-key-blueprint_editor::before { content:none; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) { align-items:stretch; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"] { display:flex; align-items:stretch; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"] > [data-testid="stVerticalBlock"] { height:100%; min-height:100%; display:flex; flex-direction:column; }
      .st-key-blueprint_context { min-width:0; width:100%; height:100% !important; min-height:560px; max-height:none; flex:1 1 auto; box-sizing:border-box; overflow:hidden !important; background:linear-gradient(160deg,rgba(25,27,31,.96),rgba(12,16,23,.98)); }
      .st-key-blueprint_context > [data-testid="stVerticalBlock"] { min-width:0; width:100%; height:100% !important; overflow-y:auto !important; }
      .st-key-blueprint_context [data-testid="stElementContainer"] { min-width:0 !important; width:100% !important; box-sizing:border-box !important; }
      .st-key-blueprint_context [data-testid="stButton"] { min-width:0 !important; width:100% !important; max-width:100% !important; }
      .st-key-blueprint_context [data-testid="stButton"] button { width:100% !important; max-width:100% !important; box-sizing:border-box !important; border:1px solid rgba(214,183,126,.38) !important; border-radius:8px !important; background:rgba(214,183,126,.07) !important; color:#E8D7B9 !important; transition:background .2s ease,border-color .2s ease,transform .2s ease !important; }
      .st-key-blueprint_context [data-testid="stButton"] button:hover { border-color:rgba(214,183,126,.72) !important; background:rgba(214,183,126,.14) !important; transform:translateY(-1px); }
      .st-key-blueprint_context [data-testid="stTextInput"] input { box-sizing:border-box; border:1px solid rgba(184,154,98,.24); border-radius:8px; background:#0b1017; color:#E0D6C4; font:14px Georgia,serif; }
      .st-key-blueprint_editor [data-testid="stTextArea"] textarea { min-height:220px; border:1px solid rgba(184,154,98,.22); border-radius:9px; background:#0b1017; color:#E0D6C4; font:15px/1.65 Georgia,serif; }
      .st-key-blueprint_editor [data-testid="stTextArea"] textarea:focus { border-color:rgba(214,183,126,.62); box-shadow:0 0 0 1px rgba(214,183,126,.12); }
      .st-key-blueprint_editor button[kind="primary"] { border:1px solid rgba(214,183,126,.72) !important; border-radius:8px !important; background:linear-gradient(100deg,#D6B77E,#A7834A) !important; color:#101319 !important; transition:filter .2s ease,transform .2s ease !important; }
      .st-key-blueprint_editor button[kind="primary"]:hover:not(:disabled) { filter:brightness(1.08); transform:translateY(-1px); }
      .blueprint-context-head { position:relative; margin:-22px -22px 0; padding:18px 20px 16px 24px; overflow:hidden; border-bottom:1px solid rgba(214,183,126,.24); border-radius:12px 12px 0 0; background:linear-gradient(100deg,rgba(214,183,126,.075),rgba(214,183,126,.025) 58%,transparent); box-shadow:inset 0 0 22px rgba(214,183,126,.035); }
      .blueprint-context-head::before { content:""; position:absolute; top:0; bottom:0; left:0; width:2px; border-radius:12px 0 0 0; background:linear-gradient(180deg,rgba(214,183,126,.98) 0%,rgba(214,183,126,.78) 18%,rgba(214,183,126,.5) 48%,rgba(214,183,126,.22) 76%,rgba(214,183,126,0) 100%); box-shadow:0 0 10px rgba(214,183,126,.48),0 0 22px rgba(214,183,126,.2); }
      .blueprint-context-head::after { content:""; position:absolute; top:0; right:0; left:0; height:2px; background:linear-gradient(90deg,rgba(214,183,126,.98) 0%,rgba(214,183,126,.78) 18%,rgba(214,183,126,.5) 48%,rgba(214,183,126,.22) 76%,rgba(214,183,126,0) 100%); box-shadow:0 0 10px rgba(214,183,126,.48),0 0 22px rgba(214,183,126,.2); }
      .blueprint-context-kicker, .blueprint-approval-kicker { color:#C99A52; font:700 8px Arial,sans-serif; letter-spacing:1.8px; text-transform:uppercase; }
      .blueprint-context-title { margin-top:5px; color:#F1E6D2; font:19px Georgia,serif; }
      .blueprint-context-copy { margin-top:5px; color:rgba(224,214,196,.5); font:12px/1.5 Georgia,serif; }
      .blueprint-source, .st-key-blueprint_source { height:160px; min-height:160px; max-height:160px; overflow-y:auto; box-sizing:border-box; margin:16px 0 20px; padding:15px 17px; border-left:2px solid rgba(214,183,126,.62); border-radius:0 8px 8px 0; background:rgba(214,183,126,.055); color:#CFC3B0; font:14px/1.6 Georgia,serif; }
      .st-key-blueprint_source p { margin:0; color:#CFC3B0; font:14px/1.6 Georgia,serif; }
      .blueprint-section-meta { position:relative; display:flex; justify-content:space-between; align-items:center; gap:20px; margin:-22px -22px 0; padding:18px 22px 16px 24px; overflow:hidden; border-bottom:1px solid rgba(214,183,126,.24); border-radius:12px 12px 0 0; background:linear-gradient(100deg,rgba(214,183,126,.075),rgba(214,183,126,.025) 58%,transparent); box-shadow:inset 0 0 22px rgba(214,183,126,.035); }
      .blueprint-section-meta::before { content:""; position:absolute; top:0; bottom:0; left:0; width:2px; border-radius:12px 0 0 0; background:linear-gradient(180deg,rgba(214,183,126,.98) 0%,rgba(214,183,126,.78) 18%,rgba(214,183,126,.5) 48%,rgba(214,183,126,.22) 76%,rgba(214,183,126,0) 100%); box-shadow:0 0 10px rgba(214,183,126,.48),0 0 22px rgba(214,183,126,.2); }
      .blueprint-section-meta::after { content:""; position:absolute; top:0; right:0; left:0; height:2px; background:linear-gradient(90deg,rgba(214,183,126,.98) 0%,rgba(214,183,126,.78) 18%,rgba(214,183,126,.5) 48%,rgba(214,183,126,.22) 76%,rgba(214,183,126,0) 100%); box-shadow:0 0 10px rgba(214,183,126,.48),0 0 22px rgba(214,183,126,.2); }
      .blueprint-panel-kicker { color:#C99A52; font:700 9px Arial,sans-serif; letter-spacing:1.8px; text-transform:uppercase; }
      .blueprint-panel-title { margin-top:6px; color:#F1E6D2; font:25px Georgia,serif; }
      .blueprint-editor-note { margin-top:5px; color:rgba(224,214,196,.46); font:11px Georgia,serif; letter-spacing:normal; text-transform:none; }
      .blueprint-status-chip { padding:7px 11px; border:1px solid rgba(214,183,126,.3); border-radius:999px; color:#D6B77E; font:700 9px Arial,sans-serif; letter-spacing:1.2px; text-transform:uppercase; white-space:nowrap; }
      .blueprint-ai-box { position:relative; margin:4px 0 14px; padding:12px 14px 13px 18px; overflow:hidden; border:1px solid rgba(214,183,126,.18); border-radius:8px; background:linear-gradient(100deg,rgba(214,183,126,.055),rgba(214,183,126,.015) 70%,transparent); box-shadow:inset 0 0 18px rgba(214,183,126,.025); }
      .blueprint-ai-box::before { content:""; position:absolute; top:0; bottom:0; left:0; width:2px; background:linear-gradient(180deg,rgba(214,183,126,.58),rgba(214,183,126,.1)); box-shadow:0 0 9px rgba(214,183,126,.3); }
      .blueprint-ai-title { color:#E8D7B9; font:17px Georgia,serif; }
      .blueprint-ai-copy { margin-top:5px; color:rgba(224,214,196,.52); font:12px/1.5 Georgia,serif; }
      .st-key-blueprint_approval { position:relative; min-height:0; box-sizing:border-box; margin-top:12px; padding:18px 24px; overflow:hidden; border:1px solid rgba(184,154,98,.24); border-radius:13px; background:linear-gradient(110deg,rgba(214,183,126,.055),rgba(16,21,29,.88) 48%); box-shadow:inset 0 0 24px rgba(214,183,126,.035); }
      .st-key-blueprint_approval::before { content:""; position:absolute; top:0; bottom:0; left:0; width:2px; border-radius:12px 0 0 0; background:linear-gradient(180deg,rgba(214,183,126,.98) 0%,rgba(214,183,126,.78) 18%,rgba(214,183,126,.5) 48%,rgba(214,183,126,.22) 76%,rgba(214,183,126,0) 100%); box-shadow:0 0 10px rgba(214,183,126,.48),0 0 22px rgba(214,183,126,.2); }
      .st-key-blueprint_approval::after { content:""; position:absolute; top:0; right:0; left:0; height:2px; border-radius:12px 12px 0 0; background:linear-gradient(90deg,rgba(214,183,126,.98) 0%,rgba(214,183,126,.78) 18%,rgba(214,183,126,.5) 48%,rgba(214,183,126,.22) 76%,rgba(214,183,126,0) 100%); box-shadow:0 0 10px rgba(214,183,126,.48),0 0 22px rgba(214,183,126,.2); }
      .st-key-blueprint_approval > [data-testid="stVerticalBlock"] { width:100%; min-height:0; display:flex; flex-direction:column; justify-content:center; }
      .st-key-blueprint_approval [data-testid="stHorizontalBlock"] { width:100%; align-items:stretch !important; }
      .st-key-blueprint_approval [data-testid="column"] { display:flex; flex-direction:column; justify-content:center !important; align-self:stretch; }
      .st-key-blueprint_approval [data-testid="column"] > [data-testid="stVerticalBlock"] { width:100%; height:100% !important; min-height:0; display:flex; flex:1 1 auto; flex-direction:column; justify-content:center !important; }
      .blueprint-approval-copy { padding-left:3px; text-align:left; }
      .blueprint-approval-title { margin-top:8px; color:#E8D7B9; font:21px Georgia,serif; }
      .blueprint-approval-count { margin-top:7px; color:rgba(224,214,196,.55); font:13px Georgia,serif; }
      .blueprint-approval-progress { width:min(100%, 340px); height:3px; margin-top:11px; overflow:hidden; border-radius:999px; background:rgba(224,214,196,.12); }
      .blueprint-approval-progress-fill { height:100%; border-radius:inherit; background:linear-gradient(90deg,#A7834A,#D6B77E); box-shadow:0 0 8px rgba(214,183,126,.28); transition:width .3s ease; }
      .st-key-blueprint_approval [data-testid="column"]:last-child [data-testid="stVerticalBlock"] { align-items:flex-end; }
      .st-key-blueprint_approval [data-testid="stElementContainer"]:has([data-testid="stButton"]) { width:100%; }
      .st-key-blueprint_approval [data-testid="stButton"] { display:flex; justify-content:flex-end; }
      .st-key-blueprint_approval [data-testid="stButton"] button { width:300px !important; max-width:300px !important; min-width:0 !important; min-height:46px; white-space:nowrap; border:1px solid rgba(214,183,126,.42) !important; border-radius:8px !important; background:rgba(214,183,126,.075) !important; color:#E8D7B9 !important; }
      @media(max-width:980px) {
        .blueprint-map-grid { grid-template-columns:1fr; gap:10px; }
        .st-key-blueprint_group_seed, .st-key-blueprint_group_world, .st-key-blueprint_group_arc { padding:15px; }
        .blueprint-group-head { margin:-15px -15px 13px; }
        .blueprint-workbench { grid-template-columns:1fr; }
        .st-key-blueprint_editor { height:auto !important; min-height:0 !important; max-height:none !important; flex:0 0 auto !important; overflow:visible !important; }
        .st-key-blueprint_editor > [data-testid="stVerticalBlock"] { height:auto !important; min-height:0 !important; overflow:visible !important; }
        div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"] > [data-testid="stVerticalBlock"] { height:auto; min-height:0; }
        .st-key-blueprint_context { height:auto !important; min-height:420px !important; max-height:none !important; flex:0 0 auto !important; }
        .blueprint-map-intro { align-items:flex-start; flex-direction:column; }
        .blueprint-page-head { align-items:flex-start; flex-direction:column; }
        .blueprint-summary { min-width:0; justify-content:flex-start; }
        .blueprint-summary strong { text-align:left; }
        .st-key-blueprint_approval > [data-testid="stVerticalBlock"] { min-height:0; }
        .st-key-blueprint_approval [data-testid="stHorizontalBlock"] { min-height:0; flex-direction:column; gap:14px; }
        .st-key-blueprint_approval [data-testid="column"], .st-key-blueprint_approval [data-testid="column"] > [data-testid="stVerticalBlock"] { width:100% !important; height:auto !important; min-height:0; align-items:stretch; }
        .st-key-blueprint_approval [data-testid="column"]:last-child [data-testid="stVerticalBlock"] { align-items:stretch; }
        .st-key-blueprint_approval { height:auto; min-height:0; max-height:none; padding:18px 20px 18px 24px; }
        .st-key-blueprint_approval [data-testid="stElementContainer"]:has([data-testid="stButton"]) { width:100% !important; }
        .st-key-blueprint_approval [data-testid="stButton"], .st-key-blueprint_approval [data-testid="stButton"] button { width:100% !important; max-width:none !important; }
      }
      @media(max-width:600px) {
        .blueprint-stage-flow { margin-bottom:22px; }
        .blueprint-stage-direction { margin-left:16%; margin-right:16%; }
        .blueprint-stage-list { gap:5px; }
        .blueprint-stage { min-height:58px; }
        .blueprint-stage-name { font-size:10px; }
        .blueprint-stage-state { font-size:7px; letter-spacing:.6px; }
        .st-key-blueprint_editor, .st-key-blueprint_context { padding:16px; }
        .blueprint-section-meta { margin:-16px -16px 0; padding:16px 16px 14px 20px; }
        .blueprint-context-head { margin:-16px -16px 0; padding:16px 16px 14px 20px; }
        .st-key-blueprint_approval { padding:16px 18px 16px 22px; }
      }
    </style>
    """)

    # Shared workflow header: match Concept's vertical placement and spacing.
    with st.container(key="blueprint_workspace_top"):
      render_navigation("blueprint", back_page="concept")
      st.html("""
      <div class="blueprint-stage-flow">
        <div class="blueprint-stage-direction"><div class="blueprint-stage-progress"></div></div>
        <div class="blueprint-stage-list">
          <div class="blueprint-stage"><div><div class="blueprint-stage-heading"><span class="blueprint-stage-number">STEP 1</span><span class="blueprint-stage-name">CONCEPT</span></div><span class="blueprint-stage-state">COMPLETED</span></div></div>
          <div class="blueprint-stage active"><div><div class="blueprint-stage-heading"><span class="blueprint-stage-number">STEP 2</span><span class="blueprint-stage-name">BLUEPRINT</span></div><span class="blueprint-stage-state">YOU ARE HERE</span></div></div>
          <div class="blueprint-stage"><div><div class="blueprint-stage-heading"><span class="blueprint-stage-number">STEP 3</span><span class="blueprint-stage-name">STUDIO</span></div><span class="blueprint-stage-state">UPCOMING</span></div></div>
        </div>
      </div>
      """)
    st.html('<div class="blueprint-top-spacer"></div>')

    st.html(f"""
      <div class="blueprint-page-head">
        <div><div class="blueprint-eyebrow">STORY DEVELOPMENT · STEP TWO</div>
        <div class="blueprint-heading">Shape the story blueprint</div>
        <p class="blueprint-map-copy">Follow the threads of your story. Choose any piece to shape it, revisit it, or ask your co-author for a fresh take.</p></div>
        <div class="blueprint-summary">
          <div><strong>{accepted_sections}/{total_sections}</strong>ACCEPTED</div>
          <div><strong>{sections_in_review}</strong>IN REVIEW</div>
          <div><strong>{sections_missing}</strong>TO COMPLETE</div>
        </div>
      </div>
      <div class="blueprint-progress"><div class="blueprint-progress-fill" style="width:{progress_percentage:.0f}%"></div></div>
    """)

    groups = [
        ("seed", "✦", "THE SPARK", "The heart of the idea", ("title", "synopsis", "genre")),
        ("world", "◎", "THE WORLD", "Where it all unfolds", ("world", "main_characters", "atmosphere")),
        ("arc", "↗", "THE STORY ARC", "What drives the tale", ("main_conflict", "plot_outline", "story_direction")),
    ]
    group_columns = st.columns(3, gap="medium")
    for group_column, (group_key, group_number, group_title, group_note, section_names) in zip(group_columns, groups):
        with group_column:
            with st.container(key=f"blueprint_group_{group_key}"):
                st.html(f"""
                  <div class="blueprint-group-head">
                    <div class="blueprint-group-mark">{group_number}</div>
                    <div><div class="blueprint-group-kicker">STORY THREAD</div>
                    <div class="blueprint-group-title">{group_title}</div>
                    <div class="blueprint-group-note">{group_note}</div></div>
                  </div>
                """)
                for section_name in section_names:
                    current = getattr(blueprint, section_name)
                    index = list(BLUEPRINT_SECTIONS).index(section_name) + 1
                    if current.accepted:
                        state = "✓  ACCEPTED"
                    elif current.value:
                        state = "◌  READY FOR REVIEW"
                    else:
                        state = "＋  NEEDS A FIRST DRAFT"
                    excerpt = format_value(current.value) or format_value(current.source_value)
                    excerpt = " ".join(excerpt.split())
                    if len(excerpt) > 90:
                        excerpt = excerpt[:87].rsplit(" ", 1)[0] + "…"
                    if not excerpt:
                        excerpt = "A blank page, ready for your idea."
                    with st.container(key=f"blueprint_item_{section_name}"):
                        st.button(
                            f"**{index:02d} {BLUEPRINT_SECTIONS[section_name]}**\n\n{state}\n\n{excerpt}",
                            key=f"nav_{section_name}",
                            use_container_width=True,
                            type="primary" if section_name == active_section else "secondary",
                            on_click=_select_blueprint_section,
                            args=(section_name,),
                        )

    editor_column, context_column = st.columns([2.07, 1], gap="medium")
    with editor_column:
      with st.container(key="blueprint_editor"):
            if section.accepted:
                status_label = "ACCEPTED"
            elif section.value:
                status_label = "READY FOR REVIEW"
            else:
                status_label = "NEEDS A FIRST DRAFT"

            st.html(f"""
              <div class="blueprint-section-meta">
                <div><div class="blueprint-panel-kicker">SECTION {section_number:02d} / {total_sections:02d}</div>
                <div class="blueprint-panel-title">{label}</div>
                <div class="blueprint-editor-note">Your working draft · edit freely</div></div>
                <div class="blueprint-status-chip">{status_label}</div>
              </div>
            """)

            current_value = st.text_area(
                "Edit your proposal",
                value=format_value(section.value),
                height=220,
                label_visibility="collapsed",
                key=f"blueprint_editor_{active_section}_{editor_revision}",
                placeholder=f"Develop the {label.lower()} for your story…",
            )
            has_changes = current_value != format_value(section.value)

            save_column, accept_column = st.columns([1, 1])
            with save_column:
                if st.button("SAVE DRAFT", key=f"save_{active_section}", use_container_width=True, disabled=not has_changes):
                    try:
                        blueprint_service.update_section(
                            project_id=project_id,
                            section_name=active_section,
                            value=parse_value(active_section, current_value),
                            user_id=user_id,
                        )
                        st.session_state["blueprint_editor_revision"] = editor_revision + 1
                        st.rerun()
                    except Exception as error:
                        st.error(f"Could not save changes: {error}")

            with accept_column:
                if st.button(
                    "ACCEPT THIS SECTION  →",
                    key=f"accept_{active_section}",
                    type="primary",
                    use_container_width=True,
                    disabled=not section.value or has_changes or section.accepted,
                ):
                    try:
                        blueprint_service.accept_section(
                            project_id=project_id,
                            section_name=active_section,
                            user_id=user_id,
                        )
                        st.rerun()
                    except Exception as error:
                        st.error(f"Could not accept section: {error}")

            if has_changes:
                st.caption("Save this draft before accepting the section.")

      with st.container(key="blueprint_approval"):
        approval_copy_column, approval_action_column = st.columns([1.5, 1], gap="medium")
        with approval_copy_column:
            st.html(f"""
              <div class="blueprint-approval-copy">
                <div class="blueprint-approval-kicker">YOUR STORY PLAN</div>
                <div class="blueprint-approval-title">Approve finished sections</div>
                <div class="blueprint-approval-count">{accepted_sections} of {total_sections} sections approved</div>
                <div class="blueprint-approval-progress" role="progressbar" aria-label="Approved story sections" aria-valuemin="0" aria-valuemax="{total_sections}" aria-valuenow="{accepted_sections}">
                  <div class="blueprint-approval-progress-fill" style="width:{progress_percentage:.1f}%"></div>
                </div>
              </div>
            """)
        with approval_action_column:
            if st.button(
                "APPROVE ALL READY SECTIONS  →",
                use_container_width=True,
                disabled=accepted_sections == total_sections,
            ):
                try:
                    blueprint_service.accept_all(project_id=project_id, user_id=user_id)
                    st.rerun()
                except Exception as error:
                    st.error(f"Could not accept sections: {error}")

    with context_column:
      with st.container(key="blueprint_context"):
        st.html("""
          <div class="blueprint-context-head">
            <div class="blueprint-context-kicker">STORY IDEA</div>
            <div class="blueprint-context-title">Your original story idea</div>
            <div class="blueprint-context-copy">The part of your concept connected to this section.</div>
          </div>
        """)
        source_value = format_value(section.source_value)
        if source_value:
            with st.container(key="blueprint_source"):
                st.write(source_value)
        else:
            st.markdown(
                '<div class="blueprint-source">A new layer of the story, ready to be discovered.</div>',
                unsafe_allow_html=True,
            )
        st.html("""
          <div class="blueprint-ai-box">
            <div class="blueprint-ai-title">✦ Get help from AI</div>
            <div class="blueprint-ai-copy">Ask for ideas, more detail, or a rewrite of this section.</div>
          </div>
        """)
        instruction = st.text_input(
            "AI instruction",
            placeholder="What should AI change or improve?",
            key=f"ai_instruction_{active_section}",
            label_visibility="collapsed",
        )
        improve_clicked = st.button("IMPROVE THIS SECTION  →", key=f"improve_{active_section}", use_container_width=True)

        if improve_clicked:
            if not instruction.strip():
                st.warning("Add a direction for your co-author first.")
            elif has_changes:
                st.warning("Save your draft before asking the co-author to refine it.")
            else:
                try:
                    with st.spinner("Your co-author is refining this section…"):
                        blueprint_service.generate_section_update(
                            project_id=project_id,
                            section_name=active_section,
                            user_instruction=instruction,
                            model=DEFAULT_MODEL,
                            user_id=user_id,
                        )
                    st.session_state["blueprint_editor_revision"] = editor_revision + 1
                    st.rerun()
                except Exception as error:
                    st.error(f"Could not improve section: {error}")

    if st.session_state.pop("blueprint_scroll_to_editor", False):
        scroll_script = """
          <script>
            requestAnimationFrame(() => {
              requestAnimationFrame(() => {
                try {
                  window.parent.document.querySelector('.st-key-blueprint_editor')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
                } catch (error) {
                  document.querySelector('.st-key-blueprint_editor')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
              });
            });
          </script>
        """
        try:
            st.html(scroll_script, unsafe_allow_javascript=True)
        except TypeError:
            components.html(scroll_script, height=0)

