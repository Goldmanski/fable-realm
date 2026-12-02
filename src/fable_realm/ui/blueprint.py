from html import escape

import streamlit as st
import streamlit.components.v1 as components

from src.fable_realm.ui.navigation import navigate_to, render_navigation
from src.fable_realm.ui.concept import build_gold_button_border_helper_html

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
    scroll_request = st.session_state.get("blueprint_editor_scroll_counter", 0) + 1
    st.session_state["blueprint_editor_scroll_counter"] = scroll_request
    st.session_state["blueprint_scroll_to_editor"] = scroll_request


def _signal_blueprint_render_ready():
    components.html(
        r"""
        <script>
        (() => {
          let attempts = 0;
          const appDocument = (() => {
            try { return window.parent.document; }
            catch (error) { return document; }
          })();
          const appWindow = appDocument.defaultView || window;

          const releaseOverlay = () => {
            const overlay = appDocument.getElementById(
              "fable-blueprint-transition-overlay"
            );
            if (!overlay) return true;

            const conceptStillMounted = Boolean(
              appDocument.querySelector(".st-key-concept_workspace")
            );
            const blueprintMounted = Boolean(
              appDocument.querySelector(".st-key-blueprint_workspace_top")
            );
            const errorVisible = Boolean(
              appDocument.querySelector('[data-testid="stAlert"]') ||
              appDocument.querySelector('[data-testid="stException"]')
            );

            if (conceptStillMounted || (!blueprintMounted && !errorVisible)) {
              return false;
            }

            overlay.remove();
            appDocument.body.classList.remove("fable-blueprint-transition");
            return true;
          };

          const waitForPageSwap = () => {
            if (releaseOverlay() || attempts++ >= 40) return;
            appWindow.setTimeout(waitForPageSwap, 50);
          };

          appWindow.requestAnimationFrame(() =>
            appWindow.requestAnimationFrame(waitForPageSwap)
          );
        })();
        </script>
        """,
        height=0,
        scrolling=False,
    )


def render_blueprint(services, user_id):

    project_id = st.session_state.get("concept_project_id")

    if project_id is None:
        st.error("No active project found.")
        _signal_blueprint_render_ready()
        return

    blueprint_service = services["blueprint_service"]
    project_creation_service = services["project_creation_service"]

    # LOAD AN EXISTING BLUEPRINT FIRST; SHOW THE LOADER ONLY IF GENERATION IS NEEDED

    try:
        blueprint = blueprint_service.get_blueprint(
            project_id=project_id,
            user_id=user_id,
        )
    except Exception as error:
        st.error(f"Could not load the Blueprint: {error}")
        _signal_blueprint_render_ready()
        return

    if blueprint is None:

        st.html("""
        <style>
        [data-testid="stAppViewContainer"]:has([data-testid="stSpinner"])::before {
            content: "";
            position: fixed !important;
            inset: 0 !important;
            z-index: 999999 !important;
            background: #080b11 !important;
            pointer-events: auto !important;
        }

        body:has([data-testid="stSpinner"]) .st-key-app_nav_home,
        body:has([data-testid="stSpinner"]) .st-key-app_nav_back {
            display: none !important;
        }

        [data-testid="stSpinner"] {
            position: fixed !important;
            left: 50% !important;
            top: 50% !important;
            right: auto !important;
            bottom: auto !important;
            z-index: 1000003 !important;
            display: flex !important;
            flex-direction: row !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 9px !important;
            box-sizing: border-box !important;
            width: max-content !important;
            max-width: calc(100vw - 32px) !important;
            min-height: 0 !important;
            padding: 8px 14px !important;
            transform: translate(-50%, -50%) !important;
            border: 1px solid rgba(214,183,126,.4) !important;
            border-radius: 999px !important;
            background: rgba(12,16,23,.96) !important;
            box-shadow: 0 4px 15px rgba(0,0,0,.2) !important;
            color: #E0D6C4 !important;
        }

        [data-testid="stSpinner"] > div {
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 0 !important;
            flex: 0 0 18px !important;
            width: 18px !important;
            height: 18px !important;
        }

        /* Keep Streamlit's accessible status text without a second visible label. */
        [data-testid="stSpinner"] > div > div {
            position: absolute !important;
            width: 1px !important;
            height: 1px !important;
            padding: 0 !important;
            margin: -1px !important;
            overflow: hidden !important;
            clip: rect(0, 0, 0, 0) !important;
            clip-path: inset(50%) !important;
            white-space: nowrap !important;
        }

        [data-testid="stSpinner"]::before {
            content: none !important;
            display: none !important;
        }

        [data-testid="stSpinner"]::after {
            content: "Generating your Story Blueprint...";
            display: block;
            color: #F1E6D2;
            font-family: Georgia, serif;
            font-size: 12px;
            line-height: 18px;
            white-space: nowrap;
        }

        [data-testid="stSpinner"] > div > i {
            box-sizing: content-box !important;
            flex: 0 0 14px !important;
            width: 14px !important;
            height: 14px !important;
            margin: 0 !important;
            border-width: 2px !important;
            border-color: rgba(214,183,126,.25) !important;
            border-top-color: #D6B77E !important;
            border-right-color: #D6B77E !important;
            border-radius: 50% !important;
        }
        </style>
        """)

        try:
            with st.spinner("Generating your Story Blueprint..."):
                _, blueprint = project_creation_service.generate_project_blueprint(
                    project_id=project_id,
                    model=DEFAULT_MODEL,
                    user_id=user_id,
                )
        except Exception as error:
            st.error(f"Could not generate the Blueprint: {error}")
            _signal_blueprint_render_ready()
            return

        if blueprint is None:
            st.error("Blueprint generation finished without returning a result.")
            _signal_blueprint_render_ready()
            return

    st.session_state["_blueprint_loaded_project_id"] = project_id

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
    for section_name in BLUEPRINT_SECTIONS:
        section = getattr(blueprint, section_name)
        if section.accepted:
            accepted_sections += 1
        elif section.value:
            sections_in_review += 1

    total_sections = len(BLUEPRINT_SECTIONS)
    progress_percentage = accepted_sections / total_sections * 100
    section_number = list(BLUEPRINT_SECTIONS).index(active_section) + 1
    section = getattr(blueprint, active_section)
    label = BLUEPRINT_SECTIONS[active_section]

    st.html("""
    <style>
      [data-testid="stMainBlockContainer"], .block-container { padding-top:0 !important; padding-bottom:0 !important; }
      .st-key-blueprint_workspace_top { position:fixed !important; z-index:1000000 !important; top:0 !important; left:0 !important; right:0 !important; width:100vw !important; height:190px !important; min-height:190px !important; max-height:190px !important; padding:28px clamp(24px,4vw,64px) 14px !important; box-sizing:border-box !important; overflow:visible !important; background:#080b11 !important; }
      .st-key-blueprint_workspace_top > [data-testid="stVerticalBlock"] { gap:0 !important; overflow:visible !important; }
      .st-key-blueprint_workspace_top [data-testid="stElementContainer"] { overflow:visible !important; }
      .st-key-blueprint_workspace_top .app-navigation-spacer { height:40px !important; }
      .st-key-blueprint_topbar { scroll-margin-top:205px !important; }
      .blueprint-stage-flow { position:relative; width:100%; margin:12px 0 0; padding:0 10px; box-sizing:border-box; --stage-progress:66.6667%; }
      .blueprint-stage-direction { position:relative; height:10px; margin:0 16.5% 4px; }
      .blueprint-stage-direction::before { content:""; position:absolute; top:5px; left:0; right:0; height:1px; background:rgba(214,183,126,.24); }
      .blueprint-stage-direction::after { content:""; position:absolute; top:2px; right:0; width:6px; height:6px; border-top:1px solid rgba(214,183,126,.55); border-right:1px solid rgba(214,183,126,.55); transform:rotate(45deg); }
      .blueprint-stage-progress { position:absolute; z-index:1; top:5px; left:0; width:var(--stage-progress); height:1px; background:linear-gradient(90deg,rgba(214,183,126,.48),rgba(214,183,126,.18)); -webkit-mask-image:linear-gradient(90deg,#000 0%,#000 72%,transparent 100%); mask-image:linear-gradient(90deg,#000 0%,#000 72%,transparent 100%); transition:width .7s ease; }
      .blueprint-stage-list { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px; }
      .blueprint-stage { min-width:0; display:flex; justify-content:center; text-align:center; padding:7px 10px 8px; border-bottom:1px solid rgba(255,255,255,.1); color:#8E8A83; }
      .blueprint-stage.active { color:#F1E6D2; border-bottom-color:rgba(214,183,126,.72); background:linear-gradient(180deg,rgba(214,183,126,.07),transparent); }
      .blueprint-stage-heading { display:flex; align-items:baseline; justify-content:center; gap:7px; line-height:1; }
      .blueprint-stage-number { color:#D6B77E; font:700 10px/1.1 Arial,sans-serif; letter-spacing:1px; }
      .blueprint-stage-name { font:600 15px/1.1 Georgia,serif; letter-spacing:.4px; }
      .blueprint-stage-state { display:block; margin-top:5px; color:rgba(214,183,126,.8); font:700 9px Arial,sans-serif; letter-spacing:1.5px; }
      /* Use the persistent topbar container for the 190px header offset. */
      .st-key-blueprint_topbar { position:relative; width:100%; min-height:0; box-sizing:border-box; margin:190px 0 0 !important; padding:22px 28px; overflow:hidden; border:1px solid rgba(184,154,98,.36); border-radius:13px; background:linear-gradient(110deg,rgba(214,183,126,.085) 0%,rgba(214,183,126,.035) 34%,transparent 68%),linear-gradient(180deg,rgba(214,183,126,.76) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%) left top / 2px 100% no-repeat,#0c1118; box-shadow:inset 0 0 38px rgba(214,183,126,.025); }
      .st-key-blueprint_topbar::before { content:""; position:absolute; top:0; left:0; width:12px; height:12px; box-sizing:border-box; border-top:2px solid rgba(214,183,126,.76); border-left:2px solid rgba(214,183,126,.76); border-radius:12px 0 0 0; pointer-events:none; }
      .st-key-blueprint_topbar::after { content:""; position:absolute; top:0; right:0; left:0; height:2px; background:linear-gradient(90deg,rgba(214,183,126,.76) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%); pointer-events:none; }
      .st-key-blueprint_topbar > [data-testid="stVerticalBlock"] { gap:0 !important; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_studio_action) { align-items:center !important; gap:26px !important; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_studio_action) > [data-testid="column"] { display:flex; flex-direction:column; justify-content:center; min-width:0; }
      .blueprint-page-head { scroll-margin-top:230px; display:block; margin:0; }
      .blueprint-top-progress { width:100%; min-width:0; }
      .blueprint-eyebrow { color:#E4BE7C; font:700 10px Arial,sans-serif; letter-spacing:2px; text-transform:uppercase; }
      .blueprint-heading { margin-top:7px; color:#F1E6D2; font:28px Georgia,serif; }
      .blueprint-summary { min-width:300px; display:flex; justify-content:flex-end; gap:25px; color:rgba(224,214,196,.68); font:12px/1.45 Georgia,serif; }
      .blueprint-summary strong { display:block; color:#D6B77E; font:22px Georgia,serif; text-align:right; }
      .blueprint-progress { height:3px; margin:0 0 23px; overflow:hidden; border-radius:3px; background:rgba(224,214,196,.12); }
      .blueprint-progress-fill { height:100%; background:linear-gradient(90deg,#A7834A,#D6B77E); }
      .blueprint-top-progress .blueprint-approval-status { gap:8px 12px; }
      .blueprint-top-progress .blueprint-approval-ready { margin-right:0; }
      .blueprint-top-progress .blueprint-approval-progress { width:100%; margin-right:0; }
      .st-key-blueprint_studio_action, .st-key-blueprint_studio_action [data-testid="stButton"] { width:100%; }
      [data-testid="stElementContainer"]:has(.st-key-blueprint_button_border_helper) { position:fixed !important; top:0 !important; left:0 !important; width:1px !important; height:1px !important; min-width:1px !important; min-height:0 !important; max-width:1px !important; max-height:1px !important; margin:0 !important; padding:0 !important; overflow:hidden !important; opacity:0 !important; pointer-events:none !important; z-index:-1 !important; }
      .st-key-blueprint_button_border_helper { position:fixed !important; top:0 !important; left:0 !important; width:1px !important; height:1px !important; min-width:1px !important; min-height:1px !important; max-width:1px !important; max-height:1px !important; margin:0 !important; padding:0 !important; overflow:hidden !important; opacity:0 !important; pointer-events:none !important; z-index:-1 !important; }
      .st-key-blueprint_button_border_helper iframe { display:block !important; width:1px !important; height:1px !important; border:0 !important; }
      .st-key-blueprint_studio_action [data-testid="stButton"] button { width:100% !important; min-height:52px; padding:0 18px !important; white-space:nowrap !important; border:1px solid #D6B77E !important; border-radius:7px !important; background:linear-gradient(135deg,#D6B77E,#A7834A) !important; color:#17130D !important; font-size:12px !important; font-weight:800 !important; letter-spacing:.7px !important; box-shadow:0 5px 20px rgba(193,143,65,.24),inset 0 1px rgba(255,255,255,.26) !important; transition:background .22s ease,border-color .22s ease,box-shadow .22s ease,transform .22s ease !important; }
      .st-key-blueprint_studio_action [data-testid="stButton"] button:hover:not(:disabled) { background:linear-gradient(135deg,#FFE3B0,#E3C995) !important; border-color:#E3C995 !important; transform:translateY(-5px) !important; filter:none !important; box-shadow:0 0 16px rgba(214,183,126,.18),0 7px 22px rgba(193,143,65,.25),inset 0 1px rgba(255,255,255,.32) !important; }
      .st-key-blueprint_studio_action [data-testid="stButton"] button:active:not(:disabled) { transform:translateY(0) scale(.98) !important; filter:none !important; }
      .st-key-blueprint_studio_action [data-testid="stButton"] button:focus, .st-key-blueprint_studio_action [data-testid="stButton"] button:focus-visible { outline:none !important; border-color:#D6B77E !important; color:#17130D !important; }
      .st-key-blueprint_studio_action [data-testid="stButton"] button:disabled { border-color:rgba(142,138,131,.38) !important; background:rgba(8,11,17,.54) !important; color:#8E8A83 !important; box-shadow:none !important; transform:none !important; filter:none !important; opacity:1 !important; cursor:not-allowed !important; }
      .blueprint-locked-action { box-sizing:border-box; width:100%; min-height:52px; margin:0; padding:13px; display:flex; align-items:center; justify-content:center; gap:8px; color:#8E8A83; font:400 14px/16px Georgia,serif; text-align:center; border:1px solid rgba(142,138,131,.38); border-radius:7px; background:rgba(8,11,17,.54); user-select:none; transition:transform .22s ease; }
      .blueprint-locked-action:hover { transform:translateY(-2px); }
      .blueprint-locked-action:active { transform:translateY(0) scale(.98); }
      .blueprint-locked-lock { position:relative; display:inline-block; width:14px; height:16px; flex:0 0 14px; color:#8E8A83; }
      .blueprint-locked-lock::before { content:""; position:absolute; top:0; left:3px; width:8px; height:9px; box-sizing:border-box; border:1.5px solid currentColor; border-bottom:0; border-radius:6px 6px 0 0; }
      .blueprint-locked-lock::after { content:""; position:absolute; left:1px; bottom:0; width:12px; height:9px; box-sizing:border-box; border:1.5px solid currentColor; border-radius:2px; }
      .blueprint-approval-inactive-action { color:#B76670; border-color:rgba(183,102,112,.48); }
      .blueprint-map-copy { max-width:700px; margin:8px 0 0; color:rgba(224,214,196,.68); font:12px/1.45 Georgia,serif; }
      .blueprint-map-grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:16px; margin-bottom:16px; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_group_seed) { align-items:stretch; gap:16px !important; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_group_seed) > div[data-testid="column"] { display:flex; align-items:stretch; }
      .st-key-blueprint_group_seed > [data-testid="stVerticalBlock"], .st-key-blueprint_group_world > [data-testid="stVerticalBlock"], .st-key-blueprint_group_arc > [data-testid="stVerticalBlock"] { gap:16px !important; }
      .st-key-blueprint_group_seed, .st-key-blueprint_group_world, .st-key-blueprint_group_arc { position:relative; min-width:0; width:100%; height:100%; box-sizing:border-box; display:flex; flex-direction:column; padding:16px; border:1px solid rgba(184,154,98,.24); border-radius:12px; background:linear-gradient(180deg,rgba(214,183,126,.9) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%) left top / 2px 100% no-repeat,#0c1118; }
      .blueprint-group-head { position:relative; display:flex; align-items:center; gap:11px; padding:14px 16px 13px; margin:-16px -16px 0; border:0; border-bottom:0; border-radius:11px 11px 0 0; overflow:hidden; background:none; }
      .blueprint-group-head::before { content:""; position:absolute; top:0; left:0; width:12px; height:12px; box-sizing:border-box; border-top:2px solid rgba(214,183,126,.76); border-left:2px solid rgba(214,183,126,.76); border-radius:11px 0 0 0; }
      .blueprint-group-head::after { content:""; position:absolute; top:0; right:0; left:0; height:2px; background:linear-gradient(90deg,rgba(214,183,126,.9) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%); }
      .blueprint-group-mark { width:34px; height:34px; display:grid; place-items:center; flex:0 0 34px; border:1px solid rgba(214,183,126,.46); border-radius:50%; color:#D6B77E; background:rgba(214,183,126,.045); font:17px/1 Georgia,serif; box-shadow:none; }
      .blueprint-group-title { margin-top:0; color:#F1E6D2; font:19px Georgia,serif; }
      .blueprint-group-note { margin-top:4px; color:rgba(224,214,196,.68); font:12px/1.45 Georgia,serif; }
      [class*="st-key-blueprint_item_title"], [class*="st-key-blueprint_item_synopsis"], [class*="st-key-blueprint_item_genre"], [class*="st-key-blueprint_item_world"], [class*="st-key-blueprint_item_main_characters"], [class*="st-key-blueprint_item_atmosphere"], [class*="st-key-blueprint_item_main_conflict"], [class*="st-key-blueprint_item_plot_outline"], [class*="st-key-blueprint_item_story_direction"] { height:158px; margin:0; }
      [class*="st-key-blueprint_item_title"] [data-testid="stButton"], [class*="st-key-blueprint_item_synopsis"] [data-testid="stButton"], [class*="st-key-blueprint_item_genre"] [data-testid="stButton"], [class*="st-key-blueprint_item_world"] [data-testid="stButton"], [class*="st-key-blueprint_item_main_characters"] [data-testid="stButton"], [class*="st-key-blueprint_item_atmosphere"] [data-testid="stButton"], [class*="st-key-blueprint_item_main_conflict"] [data-testid="stButton"], [class*="st-key-blueprint_item_plot_outline"] [data-testid="stButton"], [class*="st-key-blueprint_item_story_direction"] [data-testid="stButton"] { height:100%; margin:0; }
      [class*="st-key-blueprint_item_title"] [data-testid="stButton"] button, [class*="st-key-blueprint_item_synopsis"] [data-testid="stButton"] button, [class*="st-key-blueprint_item_genre"] [data-testid="stButton"] button, [class*="st-key-blueprint_item_world"] [data-testid="stButton"] button, [class*="st-key-blueprint_item_main_characters"] [data-testid="stButton"] button, [class*="st-key-blueprint_item_atmosphere"] [data-testid="stButton"] button, [class*="st-key-blueprint_item_main_conflict"] [data-testid="stButton"] button, [class*="st-key-blueprint_item_plot_outline"] [data-testid="stButton"] button, [class*="st-key-blueprint_item_story_direction"] [data-testid="stButton"] button { display:block; width:100%; height:158px; min-height:158px; padding:14px 13px; border:1px solid rgba(224,214,196,.1); border-radius:9px; background:linear-gradient(145deg,rgba(24,29,38,.96),rgba(15,20,28,.98)); color:#D8C9AE; text-align:left; white-space:pre-wrap; transition:border-color .2s ease,background .2s ease,transform .2s ease; }
      [class*="st-key-blueprint_item_title"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"], [class*="st-key-blueprint_item_synopsis"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"], [class*="st-key-blueprint_item_genre"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"], [class*="st-key-blueprint_item_world"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"], [class*="st-key-blueprint_item_main_characters"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"], [class*="st-key-blueprint_item_atmosphere"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"], [class*="st-key-blueprint_item_main_conflict"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"], [class*="st-key-blueprint_item_plot_outline"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"], [class*="st-key-blueprint_item_story_direction"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"] { width:100%; height:100%; display:flex; flex-direction:column; align-items:flex-start; text-align:left; }
      [class*="st-key-blueprint_item_title"] [data-testid="stButton"] button p, [class*="st-key-blueprint_item_synopsis"] [data-testid="stButton"] button p, [class*="st-key-blueprint_item_genre"] [data-testid="stButton"] button p, [class*="st-key-blueprint_item_world"] [data-testid="stButton"] button p, [class*="st-key-blueprint_item_main_characters"] [data-testid="stButton"] button p, [class*="st-key-blueprint_item_atmosphere"] [data-testid="stButton"] button p, [class*="st-key-blueprint_item_main_conflict"] [data-testid="stButton"] button p, [class*="st-key-blueprint_item_plot_outline"] [data-testid="stButton"] button p, [class*="st-key-blueprint_item_story_direction"] [data-testid="stButton"] button p { margin:0; text-align:left; }
      [class*="st-key-blueprint_item_title"] [data-testid="stButton"] button p:first-child, [class*="st-key-blueprint_item_synopsis"] [data-testid="stButton"] button p:first-child, [class*="st-key-blueprint_item_genre"] [data-testid="stButton"] button p:first-child, [class*="st-key-blueprint_item_world"] [data-testid="stButton"] button p:first-child, [class*="st-key-blueprint_item_main_characters"] [data-testid="stButton"] button p:first-child, [class*="st-key-blueprint_item_atmosphere"] [data-testid="stButton"] button p:first-child, [class*="st-key-blueprint_item_main_conflict"] [data-testid="stButton"] button p:first-child, [class*="st-key-blueprint_item_plot_outline"] [data-testid="stButton"] button p:first-child, [class*="st-key-blueprint_item_story_direction"] [data-testid="stButton"] button p:first-child { margin-bottom:12px; color:#E9D9BD; font:600 16px Georgia,serif; }
      [class*="st-key-blueprint_item_title"] [data-testid="stButton"] button p:nth-child(2), [class*="st-key-blueprint_item_synopsis"] [data-testid="stButton"] button p:nth-child(2), [class*="st-key-blueprint_item_genre"] [data-testid="stButton"] button p:nth-child(2), [class*="st-key-blueprint_item_world"] [data-testid="stButton"] button p:nth-child(2), [class*="st-key-blueprint_item_main_characters"] [data-testid="stButton"] button p:nth-child(2), [class*="st-key-blueprint_item_atmosphere"] [data-testid="stButton"] button p:nth-child(2), [class*="st-key-blueprint_item_main_conflict"] [data-testid="stButton"] button p:nth-child(2), [class*="st-key-blueprint_item_plot_outline"] [data-testid="stButton"] button p:nth-child(2), [class*="st-key-blueprint_item_story_direction"] [data-testid="stButton"] button p:nth-child(2) { color:rgba(214,183,126,.72); font:700 8px Arial,sans-serif; letter-spacing:1.15px; }
      [class*="st-key-blueprint_item_"] [data-testid="stElementContainer"]:has(.blueprint-item-status-marker) { display:none !important; }
      [class*="st-key-blueprint_item_"]:has(.blueprint-item-status-marker--accepted) [data-testid="stButton"] button p:nth-child(2)::first-letter { color:#78C99A; }
      [class*="st-key-blueprint_item_"]:has(.blueprint-item-status-marker--review) [data-testid="stButton"] button p:nth-child(2)::first-letter { color:#E1BD79; }
      [class*="st-key-blueprint_item_"]:has(.blueprint-item-status-marker--draft) [data-testid="stButton"] button p:nth-child(2)::first-letter { color:#E47777; }
      [class*="st-key-blueprint_item_title"] [data-testid="stButton"] button p:last-child, [class*="st-key-blueprint_item_synopsis"] [data-testid="stButton"] button p:last-child, [class*="st-key-blueprint_item_genre"] [data-testid="stButton"] button p:last-child, [class*="st-key-blueprint_item_world"] [data-testid="stButton"] button p:last-child, [class*="st-key-blueprint_item_main_characters"] [data-testid="stButton"] button p:last-child, [class*="st-key-blueprint_item_atmosphere"] [data-testid="stButton"] button p:last-child, [class*="st-key-blueprint_item_main_conflict"] [data-testid="stButton"] button p:last-child, [class*="st-key-blueprint_item_plot_outline"] [data-testid="stButton"] button p:last-child, [class*="st-key-blueprint_item_story_direction"] [data-testid="stButton"] button p:last-child { margin-top:auto; color:rgba(224,214,196,.68); font:12px/1.45 Georgia,serif; }
      [class*="st-key-blueprint_item_title"] [data-testid="stButton"] button:hover, [class*="st-key-blueprint_item_synopsis"] [data-testid="stButton"] button:hover, [class*="st-key-blueprint_item_genre"] [data-testid="stButton"] button:hover, [class*="st-key-blueprint_item_world"] [data-testid="stButton"] button:hover, [class*="st-key-blueprint_item_main_characters"] [data-testid="stButton"] button:hover, [class*="st-key-blueprint_item_atmosphere"] [data-testid="stButton"] button:hover, [class*="st-key-blueprint_item_main_conflict"] [data-testid="stButton"] button:hover, [class*="st-key-blueprint_item_plot_outline"] [data-testid="stButton"] button:hover, [class*="st-key-blueprint_item_story_direction"] [data-testid="stButton"] button:hover { border-color:rgba(214,183,126,.52); background:linear-gradient(145deg,rgba(39,37,32,.98),rgba(18,22,29,.98)); transform:translateY(-1px); }
      [class*="st-key-blueprint_item_"] [data-testid="stButton"] button:active:not(:disabled) { transform:translateY(0) scale(.98) !important; }
      [class*="st-key-blueprint_item_"] [data-testid="stButton"] button:focus, [class*="st-key-blueprint_item_"] [data-testid="stButton"] button:focus-visible { outline:none !important; border-color:rgba(214,183,126,.58) !important; box-shadow:0 0 0 1px rgba(214,183,126,.16) !important; }
      [class*="st-key-blueprint_item_"]:has(button[kind="primary"]) [data-testid="stButton"] button:focus, [class*="st-key-blueprint_item_"]:has(button[kind="primary"]) [data-testid="stButton"] button:focus-visible { border-color:rgba(214,183,126,.78) !important; box-shadow:inset 3px 0 #D6B77E,0 0 0 1px rgba(214,183,126,.2) !important; }
      [class*="st-key-blueprint_item_title"]:has(button[kind="primary"]) button, [class*="st-key-blueprint_item_synopsis"]:has(button[kind="primary"]) button, [class*="st-key-blueprint_item_genre"]:has(button[kind="primary"]) button, [class*="st-key-blueprint_item_world"]:has(button[kind="primary"]) button, [class*="st-key-blueprint_item_main_characters"]:has(button[kind="primary"]) button, [class*="st-key-blueprint_item_atmosphere"]:has(button[kind="primary"]) button, [class*="st-key-blueprint_item_main_conflict"]:has(button[kind="primary"]) button, [class*="st-key-blueprint_item_plot_outline"]:has(button[kind="primary"]) button, [class*="st-key-blueprint_item_story_direction"]:has(button[kind="primary"]) button { border-color:rgba(214,183,126,.78); background:linear-gradient(125deg,rgba(184,154,98,.12),rgba(15,20,28,.98)); box-shadow:inset 3px 0 #D6B77E,0 4px 18px rgba(0,0,0,.12); }
      .blueprint-workbench { display:grid; grid-template-columns:minmax(0,2.07fr) minmax(260px,1fr); gap:14px; align-items:stretch; }
      .st-key-blueprint_editor, .st-key-blueprint_context { position:relative; min-width:0; padding:22px; border:1px solid rgba(184,154,98,.28); border-radius:13px; background:linear-gradient(180deg,rgba(214,183,126,.9) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%) left top / 2px 100% no-repeat,#0c1118; }
      .st-key-blueprint_editor { position:relative; display:flex; flex-direction:column; height:100% !important; min-height:540px !important; max-height:none !important; box-sizing:border-box; overflow:visible !important; scroll-margin-top:195px; }
      .st-key-blueprint_editor > [data-testid="stVerticalBlock"] { display:flex; flex:1 1 auto; flex-direction:column; height:100% !important; min-height:540px !important; overflow:visible !important; }
      .st-key-blueprint_editor::before { content:none; }
      .st-key-blueprint_editor [data-testid="stElementContainer"]:has([data-testid="stTextArea"]) { display:flex; flex:1 1 auto; flex-direction:column; min-height:0; }
      .st-key-blueprint_editor [data-testid="stTextArea"] { display:flex; flex:1 1 auto; flex-direction:column; min-height:0; }
      .st-key-blueprint_editor [data-testid="stTextArea"] [data-baseweb="textarea"] { display:flex; flex:1 1 auto; min-height:0; overflow:hidden; border:0 !important; border-radius:8px !important; outline:0 !important; box-shadow:none !important; background:transparent !important; }
      .st-key-blueprint_editor [data-testid="stTextArea"] [data-baseweb="textarea"]:focus-within { border:0 !important; outline:0 !important; box-shadow:none !important; }
      .st-key-blueprint_editor [data-testid="stHorizontalBlock"]:has(button, .blueprint-locked-action) { margin-top:22px; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) { align-items:stretch !important; gap:16px !important; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"] { display:flex; align-items:stretch; align-self:stretch; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"] > [data-testid="stVerticalBlock"] { height:100%; min-height:100%; display:flex; flex:1 1 auto; flex-direction:column; align-items:stretch; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) [data-testid="stElementContainer"]:has(.st-key-blueprint_editor), div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) [data-testid="stElementContainer"]:has(.st-key-blueprint_context) { display:flex; flex:1 1 auto; flex-direction:column; align-self:stretch; }
      .st-key-blueprint_editor { flex:1 1 auto; align-self:stretch; }
      .st-key-blueprint_context { position:relative; min-width:0; width:100%; height:100% !important; min-height:540px; max-height:none; flex:1 1 auto; align-self:stretch; box-sizing:border-box; overflow:hidden !important; background:linear-gradient(180deg,rgba(214,183,126,.9) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%) left top / 2px 100% no-repeat,#0c1118; }
      .st-key-blueprint_context .st-key-blueprint_refining_status { display:none !important; }
      .st-key-blueprint_context > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has(.st-key-blueprint_refining_status) { display:none !important; }
      .st-key-blueprint_context:has(.blueprint-refining-status) [data-testid="stChatInput"] { display:flex !important; align-items:center; justify-content:center; gap:9px; width:max-content !important; max-width:100% !important; min-width:0 !important; height:40px; min-height:40px; margin:0 auto !important; padding:8px 14px; overflow:visible; border:1px solid rgba(214,183,126,.4) !important; border-radius:999px !important; background:rgba(12,16,23,.96) !important; box-shadow:0 4px 15px rgba(0,0,0,.2) !important; color:#E0D6C4; }
      .st-key-blueprint_context:has(.blueprint-refining-status) [data-testid="stChatInput"] textarea, .st-key-blueprint_context:has(.blueprint-refining-status) [data-testid="stChatInput"] button, .st-key-blueprint_context:has(.blueprint-refining-status) [data-testid="stChatInput"] [data-baseweb="textarea"], .st-key-blueprint_context:has(.blueprint-refining-status) [data-testid="stChatInput"] [data-baseweb="base-input"] { display:none !important; }
      .st-key-blueprint_context:has(.blueprint-refining-status) [data-testid="stChatInput"]::before { content:""; display:block; flex:0 0 14px; width:14px; height:14px; border:2px solid rgba(214,183,126,.25); border-top-color:#D6B77E; border-right-color:#D6B77E; border-radius:50%; animation:blueprint-refining-spin .8s linear infinite; }
      .st-key-blueprint_context:has(.blueprint-refining-status) [data-testid="stChatInput"]::after { content:"Refining…"; display:block; color:#E0D6C4; font:12px/1.2 Georgia,serif; white-space:nowrap; }
      .st-key-blueprint_context > [data-testid="stVerticalBlock"] { display:flex; flex:1 1 auto; flex-direction:column; gap:18.5px !important; min-width:0; min-height:0; width:100%; height:100% !important; overflow-y:auto !important; }
      .st-key-blueprint_context > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] { flex:0 0 auto; }
      .st-key-blueprint_context [data-testid="stElementContainer"] { min-width:0 !important; width:100% !important; box-sizing:border-box !important; }
      .st-key-blueprint_context [data-testid="stElementContainer"]:has(.st-key-blueprint_source), .st-key-blueprint_context [data-testid="stElementContainer"]:has(.blueprint-source) { display:flex; flex:0 0 370px !important; flex-direction:column; height:370px !important; min-height:370px !important; max-height:370px !important; overflow:hidden; }
            .st-key-blueprint_context [data-testid="stButton"] { min-width:0 !important; width:100% !important; max-width:100% !important; }
      .st-key-blueprint_context [data-testid="stButton"] { transform:none; }
      .st-key-blueprint_context [data-testid="stButton"] button { width:100% !important; max-width:100% !important; box-sizing:border-box !important; border:1px solid rgba(214,183,126,.38) !important; border-radius:8px !important; background:rgba(214,183,126,.07) !important; color:#E8D7B9 !important; transition:background .2s ease,border-color .2s ease,transform .2s ease !important; }
      .st-key-blueprint_context [data-testid="stButton"] button:hover { border-color:rgba(214,183,126,.72) !important; background:rgba(214,183,126,.14) !important; transform:translateY(-1px); }
      .st-key-blueprint_context [data-testid="stChatInput"] { position:relative; top:11px !important; flex:0 0 auto; box-sizing:border-box; overflow:hidden; border:1px solid rgba(184,154,98,.42); border-radius:8px; background:#252630; box-shadow:none; margin-top:0; transform:none !important; transition:border-color .2s ease,background .2s ease; }
      .st-key-blueprint_context [data-testid="stChatInput"]:focus-within { border-color:rgba(184,154,98,.62) !important; outline:0 !important; box-shadow:none !important; }
      .st-key-blueprint_context [data-testid="stChatInput"] *, .st-key-blueprint_context [data-testid="stChatInput"] *::before, .st-key-blueprint_context [data-testid="stChatInput"] *::after, .st-key-blueprint_context [data-testid="stChatInput"] *:focus, .st-key-blueprint_context [data-testid="stChatInput"] *:focus-visible, .st-key-blueprint_context [data-testid="stChatInput"] *:focus-within, .st-key-blueprint_context [data-testid="stChatInput"] *:focus::before, .st-key-blueprint_context [data-testid="stChatInput"] *:focus::after, .st-key-blueprint_context [data-testid="stChatInput"] *:focus-visible::before, .st-key-blueprint_context [data-testid="stChatInput"] *:focus-visible::after, .st-key-blueprint_context [data-testid="stChatInput"] *:focus-within::before, .st-key-blueprint_context [data-testid="stChatInput"] *:focus-within::after { outline:0 !important; box-shadow:none !important; border-color:transparent !important; -webkit-tap-highlight-color:transparent; }
      .st-key-blueprint_context [data-testid="stChatInput"] [data-baseweb="textarea"] { display:flex !important; align-items:center !important; }
      .st-key-blueprint_context [data-testid="stChatInput"] [data-baseweb="textarea"], .st-key-blueprint_context [data-testid="stChatInput"] [data-baseweb="base-input"], .st-key-blueprint_context [data-testid="stChatInput"] textarea { border:0 !important; outline:0 !important; box-shadow:none !important; background:transparent !important; }
      .st-key-blueprint_context [data-testid="stChatInput"] textarea { transform:translateY(1px); color:#E0D6C4 !important; caret-color:#F1E6D2 !important; -webkit-text-fill-color:#E0D6C4 !important; opacity:1 !important; font:14px Georgia,serif; }
      .st-key-blueprint_context [data-testid="stChatInput"] textarea:focus, .st-key-blueprint_context [data-testid="stChatInput"] textarea:focus-visible { caret-color:#F1E6D2 !important; -webkit-text-fill-color:#E0D6C4 !important; opacity:1 !important; }
      .st-key-blueprint_context [data-testid="stChatInput"] textarea::placeholder { color:rgba(224,214,196,.68) !important; -webkit-text-fill-color:rgba(224,214,196,.68) !important; opacity:1 !important; }
      .st-key-blueprint_context [data-testid="stChatInput"] button { transition:transform .22s ease,color .2s ease,background .2s ease !important; }
      .st-key-blueprint_context [data-testid="stChatInput"] button:active:not(:disabled) { transform:translateY(0) scale(.98) !important; }
      .st-key-blueprint_context [data-testid="stChatInput"] button:focus, .st-key-blueprint_context [data-testid="stChatInput"] button:focus-visible { outline:none !important; box-shadow:none !important; color:#D6B77E !important; background:transparent !important; }
      .st-key-blueprint_editor [data-testid="stTextArea"] textarea { flex:1 1 auto; height:100% !important; min-height:280px; box-sizing:border-box; resize:none !important; border:0; border-radius:8px !important; background:#252630; color:#E0D6C4; font:15px/1.65 Georgia,serif; }
      .st-key-blueprint_editor [data-testid="stTextArea"] textarea:focus { border:0; box-shadow:none; }
      .st-key-blueprint_editor button[kind="primary"] { border:1px solid rgba(214,183,126,.72) !important; border-radius:8px !important; background:linear-gradient(100deg,#D6B77E,#A7834A) !important; color:#101319 !important; transition:filter .2s ease,transform .2s ease !important; }
      .st-key-blueprint_editor button[kind="primary"]:hover:not(:disabled) { filter:brightness(1.08); transform:translateY(-1px); }
      .st-key-blueprint_editor [data-testid="stButton"] button, .st-key-blueprint_context [data-testid="stButton"] button { min-height:50px; border:1px solid rgba(184,154,98,.4) !important; border-radius:8px !important; background:rgba(18,20,26,.85) !important; color:#D6B77E !important; font-size:13px !important; font-weight:700 !important; letter-spacing:.5px !important; box-shadow:none !important; transition:transform .22s ease,box-shadow .22s ease,border-color .22s ease,filter .22s ease,background .22s ease !important; }
      .st-key-blueprint_editor [data-testid="stButton"] button:hover:not(:disabled), .st-key-blueprint_context [data-testid="stButton"] button:hover:not(:disabled) { background:rgba(184,154,98,.2) !important; border-color:#D6B77E !important; transform:translateY(-2px) !important; filter:brightness(1.12); box-shadow:0 0 14px rgba(214,183,126,.25) !important; }
      .st-key-blueprint_editor [data-testid="stButton"] button:active:not(:disabled), .st-key-blueprint_context [data-testid="stButton"] button:active:not(:disabled) { transform:translateY(0) scale(.98) !important; }
      .st-key-blueprint_editor [data-testid="stButton"] button:not([kind="primary"]):focus, .st-key-blueprint_editor [data-testid="stButton"] button:not([kind="primary"]):focus-visible, .st-key-blueprint_context [data-testid="stButton"] button:focus, .st-key-blueprint_context [data-testid="stButton"] button:focus-visible { outline:none !important; border-color:rgba(214,183,126,.72) !important; box-shadow:none !important; color:#D6B77E !important; }
      .st-key-blueprint_editor [data-testid="stButton"] button[kind="primary"]:focus, .st-key-blueprint_editor [data-testid="stButton"] button[kind="primary"]:focus-visible { outline:none !important; border-color:#D6B77E !important; box-shadow:none !important; color:#101319 !important; }
      .st-key-blueprint_editor [data-testid="stButton"] button:disabled { border-color:rgba(142,138,131,.38) !important; background:rgba(8,11,17,.54) !important; color:#8E8A83 !important; box-shadow:none !important; transform:none !important; filter:none !important; opacity:1 !important; cursor:not-allowed !important; }
      .st-key-blueprint_editor [data-testid="stElementContainer"]:has(.blueprint-accept-state-marker) { display:none !important; }
      .st-key-blueprint_editor [class*="st-key-blueprint_accept_action_"]:has(.blueprint-accept-state-marker--locked) [data-testid="stButton"] button,
      .st-key-blueprint_editor [class*="st-key-blueprint_accept_action_"]:has(.blueprint-accept-state-marker--locked) [data-testid="stButton"] button:hover,
      .st-key-blueprint_editor [class*="st-key-blueprint_accept_action_"]:has(.blueprint-accept-state-marker--locked) [data-testid="stButton"] button:focus,
      .st-key-blueprint_editor [class*="st-key-blueprint_accept_action_"]:has(.blueprint-accept-state-marker--locked) [data-testid="stButton"] button:focus-visible,
      .st-key-blueprint_editor [class*="st-key-blueprint_accept_action_"]:has(.blueprint-accept-state-marker--locked) [data-testid="stButton"] button:active {
          pointer-events:none !important;
          cursor:not-allowed !important;
          border:1px solid rgba(142,138,131,.38) !important;
          background:rgba(8,11,17,.54) !important;
          color:#8E8A83 !important;
          box-shadow:none !important;
          transform:none !important;
          filter:none !important;
          outline:none !important;
      }
      .st-key-blueprint_editor [data-testid="stCaptionContainer"], .st-key-blueprint_editor [data-testid="stCaptionContainer"] p, .st-key-blueprint_editor [data-testid="stCaptionContainer"] p span { color:rgba(224,214,196,.68) !important; font:12px/1.45 Georgia,serif !important; opacity:1 !important; }
      .blueprint-context-head { position:relative; display:flex; flex-direction:column; justify-content:center; min-height:98px; box-sizing:border-box; margin:-22px -22px 0; padding:18px 20px 16px 24px; overflow:hidden; border-bottom:0; border-radius:12px 12px 0 0; background:none; box-shadow:none; }
      .blueprint-context-head::before { content:""; position:absolute; top:0; left:0; width:12px; height:12px; box-sizing:border-box; border-top:2px solid rgba(214,183,126,.76); border-left:2px solid rgba(214,183,126,.76); border-radius:12px 0 0 0; }
      .blueprint-context-head::after { content:""; position:absolute; top:0; right:0; left:0; height:2px; background:linear-gradient(90deg,rgba(214,183,126,.9) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%); }
      .blueprint-context-title { margin-top:0; color:#F1E6D2; font:19px Georgia,serif; }
      .blueprint-context-copy { margin-top:5px; color:rgba(224,214,196,.68); font:12px/1.45 Georgia,serif; }
      .blueprint-refining-status { display:flex; justify-content:center; align-items:center; height:52px; min-height:52px; box-sizing:border-box; padding:0; }
      .blueprint-refining-pill { display:inline-flex; align-items:center; gap:9px; padding:8px 14px; border:1px solid rgba(214,183,126,.4); border-radius:999px; background:rgba(12,16,23,.96); box-shadow:0 4px 15px rgba(0,0,0,.2); color:#E0D6C4; font:12px/1.2 Georgia,serif; }
      .blueprint-refining-ring { width:14px; height:14px; border:2px solid rgba(214,183,126,.25); border-top-color:#D6B77E; border-right-color:#D6B77E; border-radius:50%; animation:blueprint-refining-spin .8s linear infinite; }
      @keyframes blueprint-refining-spin { to { transform:rotate(360deg); } }
      @media(prefers-reduced-motion:reduce) { .blueprint-refining-ring { animation-duration:2.4s; } }
      .blueprint-source, .st-key-blueprint_source { display:flex; flex:0 0 370px !important; flex-direction:column; width:100%; height:370px !important; min-height:370px !important; max-height:370px !important; overflow-y:auto; box-sizing:border-box; margin:0; padding:19px 17px 15px; border:0; border-radius:8px !important; background:#252630; color:#CFC3B0; font:14px/1.6 Georgia,serif; white-space:pre-wrap; overflow-wrap:anywhere; }
      .st-key-blueprint_source > [data-testid="stVerticalBlock"] { flex:1 1 auto; min-height:0 !important; height:100% !important; max-height:100% !important; overflow-y:auto; }
      .st-key-blueprint_source p { margin:0; color:#CFC3B0; font:14px/1.6 Georgia,serif; }
      .blueprint-section-meta { position:relative; display:flex; justify-content:space-between; align-items:center; gap:20px; min-height:98px; box-sizing:border-box; margin:-22px -22px 0; padding:18px 22px 16px 24px; overflow:hidden; border-bottom:0; border-radius:12px 12px 0 0; background:none; box-shadow:none; }
      .blueprint-section-meta::before { content:""; position:absolute; top:0; left:0; width:12px; height:12px; box-sizing:border-box; border-top:2px solid rgba(214,183,126,.76); border-left:2px solid rgba(214,183,126,.76); border-radius:12px 0 0 0; }
      .blueprint-section-meta::after { content:""; position:absolute; top:0; right:0; left:0; height:2px; background:linear-gradient(90deg,rgba(214,183,126,.9) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%); }
      .blueprint-panel-kicker { color:#E4BE7C; font:700 9px Arial,sans-serif; letter-spacing:1.8px; text-transform:uppercase; }
      .blueprint-panel-title { margin-top:6px; color:#F1E6D2; font:25px Georgia,serif; }
      .blueprint-editor-note { margin-top:5px; color:rgba(224,214,196,.68); font:12px/1.45 Georgia,serif; letter-spacing:normal; text-transform:none; }
      .blueprint-status-chip { padding:7px 11px; border:1px solid rgba(214,183,126,.3); border-radius:999px; color:#D6B77E; font:700 9px Arial,sans-serif; letter-spacing:1.2px; text-transform:uppercase; white-space:nowrap; }
      .blueprint-ai-box { position:relative; margin:0; padding:0; border:0; background:none; box-shadow:none; }
      .blueprint-ai-copy { margin:0; color:rgba(224,214,196,.68); font:12px/1.45 Georgia,serif; }
      .st-key-blueprint_approval { position:relative; width:100%; min-height:0; box-sizing:border-box; margin:0; padding:22px 28px; overflow:hidden; border:1px solid rgba(184,154,98,.3); border-radius:13px; background:#0c1118; box-shadow:none; }
      .st-key-blueprint_approval { background:linear-gradient(180deg,rgba(214,183,126,.76) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%) left top / 2px 100% no-repeat,#0c1118; }
      .st-key-blueprint_approval::before { content:""; position:absolute; top:0; left:0; width:12px; height:12px; box-sizing:border-box; border-top:2px solid rgba(214,183,126,.76); border-left:2px solid rgba(214,183,126,.76); border-radius:12px 0 0 0; }
      .st-key-blueprint_approval::after { content:""; position:absolute; top:0; right:0; left:0; height:2px; background:linear-gradient(90deg,rgba(214,183,126,.76) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%); }
      .st-key-blueprint_approval > [data-testid="stVerticalBlock"] { width:100%; min-height:0; display:flex; flex-direction:column; justify-content:center; }
      .st-key-blueprint_approval [data-testid="stHorizontalBlock"] { display:flex !important; align-items:center !important; gap:16px !important; width:100%; }
      .st-key-blueprint_approval [data-testid="column"] { min-width:0; display:flex; flex-direction:column; justify-content:center !important; align-self:stretch; }
      .st-key-blueprint_approval [data-testid="column"]:nth-child(1) { flex:1.2 1 0% !important; }
      .st-key-blueprint_approval [data-testid="column"]:nth-child(2) { flex:2.2 1 0% !important; }
      .st-key-blueprint_approval .blueprint-approval-copy:has(.blueprint-approval-progress) { position:relative !important; left:-24px !important; }
      .st-key-blueprint_approval [data-testid="column"]:nth-child(3) { flex:1.35 1 0% !important; }
      .st-key-blueprint_approval [data-testid="column"] > [data-testid="stVerticalBlock"] { width:100%; height:100% !important; min-height:0; display:flex; flex:1 1 auto; flex-direction:column; justify-content:center !important; }
      .blueprint-approval-copy { min-width:0; height:100%; display:flex; flex-direction:column; justify-content:center; padding-left:3px; text-align:left; }
      .blueprint-approval-title { margin-top:0; color:#F1E6D2; font:22px Georgia,serif; }
      .blueprint-approval-status { display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:8px 16px; color:rgba(224,190,122,.92); font:13px Georgia,serif; }
      .blueprint-approval-status strong { color:inherit; font:inherit; font-weight:inherit; }
      .blueprint-approval-ready { margin-right:24px; color:rgba(224,214,196,.68); font:inherit; white-space:nowrap; }
      .blueprint-approval-subtitle { margin-top:5px; max-width:none; color:rgba(224,214,196,.68); font:12px/1.45 Georgia,serif; white-space:nowrap; }
      .blueprint-approval-progress { width:calc(100% - 24px); height:5px; margin:10px 24px 0 0; transform:none; overflow:hidden; border-radius:999px; background:rgba(224,214,196,.13); box-shadow:inset 0 1px 2px rgba(0,0,0,.32); }
      .blueprint-approval-progress-fill { height:100%; border-radius:inherit; background:linear-gradient(90deg,#A7834A,#D6B77E); box-shadow:0 0 10px rgba(214,183,126,.35); transition:width .35s ease; }
      .st-key-blueprint_approval [data-testid="column"]:last-child [data-testid="stVerticalBlock"] { align-items:stretch; }
      .st-key-blueprint_approval [data-testid="stElementContainer"]:has([data-testid="stButton"], .blueprint-approval-inactive-action) { width:100%; }
      .st-key-blueprint_approval [data-testid="stButton"] { display:flex; justify-content:flex-end; }
      .st-key-blueprint_approval [data-testid="stButton"] button { width:100% !important; max-width:100% !important; min-width:0 !important; min-height:52px; padding:0 20px !important; white-space:nowrap !important; overflow-wrap:normal; word-break:keep-all; border:1px solid rgba(184,154,98,.42) !important; border-radius:6px !important; background:rgba(8,10,15,.42) !important; color:#F04B5A !important; font-size:11px !important; font-weight:600 !important; letter-spacing:1px !important; box-shadow:none !important; transition:color .2s ease,border-color .2s ease,background .2s ease,transform .2s ease !important; }
      .st-key-blueprint_approval [data-testid="stButton"] button:hover:not(:disabled) { background:rgba(184,154,98,.16) !important; border-color:#F04B5A !important; color:#F04B5A !important; transform:translateY(-2px) !important; box-shadow:none !important; }
      .st-key-blueprint_approval [data-testid="stButton"] button:active:not(:disabled) { transform:translateY(0) scale(.98) !important; }
      .st-key-blueprint_approval [data-testid="stButton"] button:focus, .st-key-blueprint_approval [data-testid="stButton"] button:focus-visible { outline:none !important; box-shadow:none !important; border-color:rgba(184,154,98,.42) !important; color:#F04B5A !important; }
      .st-key-blueprint_approval [data-testid="stButton"] button:disabled { border-color:rgba(183,102,112,.48) !important; background:rgba(8,11,17,.54) !important; color:#B76670 !important; box-shadow:none !important; transform:none !important; filter:none !important; opacity:1 !important; cursor:not-allowed !important; }
      @media(max-width:980px) {
        .blueprint-approval-subtitle { white-space:normal; }
        .blueprint-approval-ready { margin-right:0; }
        .blueprint-approval-progress { width:100%; margin-right:0; }
        .st-key-blueprint_context > [data-testid="stVerticalBlock"] { gap:16px !important; }
        .blueprint-map-grid { grid-template-columns:1fr; gap:16px; }
        .st-key-blueprint_group_seed, .st-key-blueprint_group_world, .st-key-blueprint_group_arc { padding:15px; }
        .blueprint-group-head { margin:-15px -15px 0; }
        .blueprint-workbench { grid-template-columns:1fr; }
        .st-key-blueprint_editor { height:auto !important; min-height:0 !important; max-height:none !important; flex:0 0 auto !important; overflow:visible !important; }
        .st-key-blueprint_editor > [data-testid="stVerticalBlock"] { height:auto !important; min-height:0 !important; overflow:visible !important; }
        .st-key-blueprint_editor [data-testid="stElementContainer"]:has([data-testid="stTextArea"]), .st-key-blueprint_editor [data-testid="stTextArea"] { flex:0 0 auto; min-height:0; }
        .st-key-blueprint_editor [data-testid="stTextArea"] textarea { height:220px !important; min-height:220px; }
        .st-key-blueprint_editor [data-testid="stTextArea"] [data-baseweb="textarea"] { flex:0 0 auto; min-height:0; }
      .st-key-blueprint_editor [data-testid="stHorizontalBlock"]:has(button, .blueprint-locked-action) { margin-top:0; }
        div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"] > [data-testid="stVerticalBlock"] { height:auto; min-height:0; }
        .st-key-blueprint_context { height:auto !important; min-height:420px !important; max-height:none !important; flex:0 0 auto !important; }
        .st-key-blueprint_context [data-testid="stChatInput"] { top:0 !important; transform:none !important; }
        .st-key-blueprint_context [data-testid="stElementContainer"]:has(.st-key-blueprint_source), .st-key-blueprint_context [data-testid="stElementContainer"]:has(.blueprint-source) { flex:0 0 220px !important; height:220px !important; min-height:220px !important; max-height:220px !important; }
        .blueprint-source, .st-key-blueprint_source { flex:0 0 220px !important; height:220px !important; min-height:220px !important; max-height:220px !important; }
        .blueprint-map-intro { align-items:flex-start; flex-direction:column; }
        div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_studio_action) { flex-direction:column; align-items:stretch !important; gap:18px !important; }
        div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_studio_action) > [data-testid="column"] { width:100% !important; flex:0 0 100% !important; }
        .st-key-blueprint_topbar { margin:190px 0 0 !important; }
        .st-key-blueprint_studio_action [data-testid="stButton"] button { width:100% !important; }
        .blueprint-summary { min-width:0; justify-content:flex-start; }
        .blueprint-summary strong { text-align:left; }
        .st-key-blueprint_approval > [data-testid="stVerticalBlock"] { min-height:0; }
        .st-key-blueprint_approval [data-testid="stHorizontalBlock"] { flex-direction:column; align-items:stretch !important; gap:16px !important; }
        .st-key-blueprint_approval .blueprint-approval-copy:has(.blueprint-approval-progress) { left:0 !important; }
        div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) [data-testid="stElementContainer"]:has(.st-key-blueprint_editor), div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) [data-testid="stElementContainer"]:has(.st-key-blueprint_context) { flex:0 0 auto; }
        .st-key-blueprint_approval [data-testid="column"], .st-key-blueprint_approval [data-testid="column"] > [data-testid="stVerticalBlock"] { width:100% !important; height:auto !important; min-height:0; flex:0 0 100% !important; align-items:stretch; }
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
    studio_locked = accepted_sections < total_sections

    with st.container(key="blueprint_topbar"):
        header_copy_column, header_progress_column, header_action_column = st.columns(
            [1.35, 2.05, 1.2],
            gap="medium",
        )

        with header_copy_column:
            st.html("""
              <div class="blueprint-page-head">
                <div class="blueprint-eyebrow">STORY DEVELOPMENT · STEP TWO</div>
                <div class="blueprint-heading">Shape the story blueprint</div>
                <p class="blueprint-map-copy">Select a section to edit its draft, revisit its original concept, or ask AI to refine it.</p>
              </div>
            """)

        with header_progress_column:
            st.html(f"""
              <div class="blueprint-top-progress">
                <div class="blueprint-approval-status">
                  <span><strong>{accepted_sections}</strong> of {total_sections} sections approved</span>
                  <span class="blueprint-approval-ready">{sections_in_review} ready for review</span>
                </div>
                <div class="blueprint-approval-progress" role="progressbar" aria-label="Approved story sections" aria-valuemin="0" aria-valuemax="{total_sections}" aria-valuenow="{accepted_sections}">
                  <div class="blueprint-approval-progress-fill" style="width:{progress_percentage:.1f}%"></div>
                </div>
              </div>
            """)

        with header_action_column:
            with st.container(key="blueprint_studio_action"):
                if studio_locked:
                    st.html(
                        """
                        <div class="blueprint-locked-action" aria-disabled="true">
                            <span>CONTINUE TO STUDIO</span>
                            <span class="blueprint-locked-lock" aria-label="Locked"></span>
                        </div>
                        """
                    )
                else:
                    st.button(
                        "CONTINUE TO STUDIO  →",
                        key="blueprint_go_studio",
                        use_container_width=True,
                        on_click=navigate_to,
                        args=("studio",),
                    )

    groups = [
        ("seed", "✦", "THE SPARK", "The heart of the idea", ("title", "synopsis", "genre")),
        ("world", "◎", "THE WORLD", "Where it all unfolds", ("world", "main_characters", "atmosphere")),
        ("arc", "↗", "THE STORY ARC", "What drives the tale", ("main_conflict", "plot_outline", "story_direction")),
    ]
    group_columns = st.columns(3, gap="small")
    for group_column, (group_key, group_number, group_title, group_note, section_names) in zip(group_columns, groups):
        with group_column:
            with st.container(key=f"blueprint_group_{group_key}"):
                st.html(f"""
                  <div class="blueprint-group-head">
                    <div class="blueprint-group-mark">{group_number}</div>
                    <div><div class="blueprint-group-title">{group_title}</div>
                    <div class="blueprint-group-note">{group_note}</div></div>
                  </div>
                """)
                for section_name in section_names:
                    current = getattr(blueprint, section_name)
                    index = list(BLUEPRINT_SECTIONS).index(section_name) + 1
                    if current.accepted:
                        state = "✓  ACCEPTED"
                        state_key = "accepted"
                    elif current.value:
                        state = "↻  READY FOR REVIEW"
                        state_key = "review"
                    else:
                        state = "＋  NEEDS A FIRST DRAFT"
                        state_key = "draft"
                    excerpt = format_value(current.value) or format_value(current.source_value)
                    excerpt = " ".join(excerpt.split())
                    if len(excerpt) > 90:
                        excerpt = excerpt[:87].rsplit(" ", 1)[0] + "…"
                    if not excerpt:
                        excerpt = "A blank page, ready for your idea."
                    with st.container(key=f"blueprint_item_{section_name}"):
                        st.html(
                            f'<span class="blueprint-item-status-marker '
                            f'blueprint-item-status-marker--{state_key}" '
                            'aria-hidden="true"></span>'
                        )
                        st.button(
                            f"**{index:02d} {BLUEPRINT_SECTIONS[section_name]}**\n\n{state}\n\n{excerpt}",
                            key=f"nav_{section_name}",
                            use_container_width=True,
                            type="primary" if section_name == active_section else "secondary",
                            on_click=_select_blueprint_section,
                            args=(section_name,),
                        )

    editor_column, context_column = st.columns([2.03, 1], gap="small")
    with editor_column:
      with st.container(key="blueprint_editor"):
            if section.accepted:
                status_label = "ACCEPTED"
                editor_note = "This section has been approved."
            elif section.value:
                status_label = "READY FOR REVIEW"
                editor_note = "Review the draft, then save your edits or approve it."
            else:
                status_label = "NEEDS A FIRST DRAFT"
                editor_note = "Write your draft here, then save it before approval."

            st.html(f"""
              <div class="blueprint-section-meta">
                <div><div class="blueprint-panel-kicker">SECTION {section_number:02d} / {total_sections:02d}</div>
                <div class="blueprint-panel-title">{label}</div>
                <div class="blueprint-editor-note">{editor_note}</div></div>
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

            save_column, accept_column = st.columns([1, 1], gap="small")
            with save_column:
                if not has_changes:
                    st.html(
                        """
                        <div class="blueprint-locked-action" aria-disabled="true">
                            <span>SAVE DRAFT</span>
                        </div>
                        """
                    )
                elif st.button("SAVE DRAFT", key=f"save_{active_section}", use_container_width=True):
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
                can_accept = bool(section.value) and not has_changes and not section.accepted

                def accept_active_section():
                    # The callback can be invoked only for a section that is
                    # still eligible for approval in the current render.
                    if not can_accept:
                        return

                    try:
                        blueprint_service.accept_section(
                            project_id=project_id,
                            section_name=active_section,
                            user_id=user_id,
                        )
                        if accepted_sections + 1 >= total_sections:
                            st.session_state["blueprint_scroll_to_studio"] = True
                        st.session_state.pop("_blueprint_accept_error", None)
                    except Exception as error:
                        st.session_state["_blueprint_accept_error"] = (
                            f"Could not accept section: {error}"
                        )

                # Keep the accept widget's kind and DOM identity unchanged.
                # A CSS marker controls the locked appearance without switching
                # the Streamlit button from primary to secondary after approval.
                with st.container(key=f"blueprint_accept_action_{active_section}"):
                    accept_state = "ready" if can_accept else "locked"
                    st.html(
                        f'<span class="blueprint-accept-state-marker '
                        f'blueprint-accept-state-marker--{accept_state}" '
                        'aria-hidden="true"></span>'
                    )
                    st.button(
                        "ACCEPT THIS SECTION  →",
                        key=f"accept_{active_section}",
                        type="primary",
                        use_container_width=True,
                        on_click=accept_active_section,
                    )

            accept_error = st.session_state.pop("_blueprint_accept_error", None)
            if accept_error:
                st.error(accept_error)

            if has_changes:
                st.caption("Save this draft before accepting the section.")

    with context_column:
      with st.container(key="blueprint_context"):
        st.html("""
          <div class="blueprint-context-head">
            <div class="blueprint-context-title">✦ Refine your original concept with AI</div>
            <div class="blueprint-context-copy">The part of your original concept connected to this section.</div>
          </div>
        """)
        source_value = format_value(section.source_value)
        source_text = escape(source_value) if source_value else "No related notes were included in your original concept."
        st.html(
            f'<div class="blueprint-source" '
            'style="height:370px; min-height:370px; max-height:370px; '
            f'flex:0 0 370px;">{source_text}</div>'
        )
        with st.container(key="blueprint_refining_status"):
            refining_placeholder = st.empty()
        instruction = st.chat_input(
            "Tell your AI co-author what you'd like to change...",
            key=f"blueprint_improve_{active_section}",
        )

        if instruction is not None:
            if not instruction.strip():
                st.warning("Add a direction for your co-author first.")
            elif has_changes:
                st.warning("Save your draft before asking the co-author to refine it.")
            else:
                try:
                    with refining_placeholder.container():
                        st.html("""
                          <div class="blueprint-refining-status">
                            <div class="blueprint-refining-pill">
                              <span class="blueprint-refining-ring"></span>
                              <span>Refining…</span>
                            </div>
                          </div>
                        """)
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

    if accepted_sections == total_sections:
        approval_title = "Blueprint approved"
        approval_subtitle = (
            "Your story plan is complete."
        )
    elif sections_in_review > 0:
        approval_title = "Ready to move on?"
        approval_subtitle = "Accept every section in review at once."
    else:
        approval_title = "Approve finished sections"
        approval_subtitle = "Complete a draft to make it ready for approval."

    with st.container(key="blueprint_approval"):
        approval_summary_column, approval_progress_column, approval_action_column = st.columns(
            [1.0, 2.4, 1.35],
            gap="small",
        )

        with approval_summary_column:
            st.html(f"""
              <div class="blueprint-approval-copy">
                <div class="blueprint-approval-title">{approval_title}</div>
                <div class="blueprint-approval-subtitle">{approval_subtitle}</div>
              </div>
            """)

        with approval_progress_column:
            st.html(f"""
              <div class="blueprint-approval-copy">
                <div class="blueprint-approval-status">
                  <span><strong>{accepted_sections}</strong> of {total_sections} sections approved</span>
                  <span class="blueprint-approval-ready">{sections_in_review} ready for review</span>
                </div>
                <div class="blueprint-approval-progress" role="progressbar" aria-label="Approved story sections" aria-valuemin="0" aria-valuemax="{total_sections}" aria-valuenow="{accepted_sections}">
                  <div class="blueprint-approval-progress-fill" style="width:{progress_percentage:.1f}%"></div>
                </div>
              </div>
            """)

        with approval_action_column:
            if accepted_sections == total_sections:
                approval_button_label = "BLUEPRINT APPROVED  ✓"
                approval_button_disabled = True
            elif sections_in_review > 0:
                if sections_in_review == 1:
                    approval_button_label = "ACCEPT LAST SECTION  →"
                else:
                    approval_button_label = f"ACCEPT ALL {sections_in_review} SECTIONS  →"
                approval_button_disabled = False
            else:
                approval_button_label = "COMPLETE A DRAFT TO CONTINUE"
                approval_button_disabled = True

            if approval_button_disabled:
                st.html(
                    f"""
                    <div class="blueprint-locked-action blueprint-approval-inactive-action" aria-disabled="true">
                        <span>{escape(approval_button_label)}</span>
                    </div>
                    """
                )
            elif st.button(
                approval_button_label,
                key="blueprint_approve_all",
                use_container_width=True,
            ):
                try:
                    blueprint_service.accept_all(project_id=project_id, user_id=user_id)
                    if accepted_sections + sections_in_review >= total_sections:
                        st.session_state["blueprint_scroll_to_studio"] = True
                    st.rerun()
                except Exception as error:
                    st.error(f"Could not approve sections: {error}")

    scroll_request = st.session_state.pop("blueprint_scroll_to_editor", None)
    if scroll_request is not None:
        scroll_script = """
          <script>
            const scrollRequest = __SCROLL_REQUEST__;

            const revealBlueprintEditor = () => {
              try {
                const editor = window.parent.document.querySelector(
                  '.st-key-blueprint_editor'
                );

                if (editor) {
                  editor.dataset.scrollRequest = String(scrollRequest);
                  editor.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
              } catch (error) {
                const editor = document.querySelector('.st-key-blueprint_editor');

                if (editor) {
                  editor.dataset.scrollRequest = String(scrollRequest);
                  editor.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
              }
            };

            requestAnimationFrame(() => {
              requestAnimationFrame(revealBlueprintEditor);
            });
            setTimeout(revealBlueprintEditor, 220);
          </script>
        """.replace("__SCROLL_REQUEST__", str(scroll_request))
        try:
            st.html(scroll_script, unsafe_allow_javascript=True)
        except TypeError:
            components.html(scroll_script, height=0)

    scroll_to_studio = st.session_state.pop("blueprint_scroll_to_studio", False)
    if scroll_to_studio:
        studio_scroll_script = """
          <script>
            (() => {
              const appDocument = (() => {
                try { return window.parent.document; }
                catch (error) { return document; }
              })();
              const revealStudioButton = () => {
                const topbar = appDocument.querySelector('.st-key-blueprint_topbar');
                if (topbar) {
                  topbar.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
              };
              requestAnimationFrame(() => requestAnimationFrame(revealStudioButton));
              setTimeout(revealStudioButton, 250);
            })();
          </script>
        """
        try:
            st.html(studio_scroll_script, unsafe_allow_javascript=True)
        except TypeError:
            components.html(studio_scroll_script, height=0)

    source_size_script = """
      <script>
        (() => {
          const appDocument = (() => {
            try { return window.parent.document; }
            catch (error) { return document; }
          })();
          const syncSourceHeight = () => {
            const editor = appDocument.querySelector(
              '.st-key-blueprint_editor [data-testid="stTextArea"] textarea'
            );
            const source = appDocument.querySelector(
              '.st-key-blueprint_context .blueprint-source'
            ) || document.querySelector('.blueprint-source');
            if (!editor || !source) return;

            const height = `${editor.getBoundingClientRect().height}px`;
            const targets = [source, source.closest('[data-testid="stElementContainer"]')];
            targets.filter(Boolean).forEach((element) => {
              element.style.setProperty('height', height, 'important');
              element.style.setProperty('min-height', height, 'important');
              element.style.setProperty('max-height', height, 'important');
              element.style.setProperty('flex', `0 0 ${height}`, 'important');
            });

          };

          requestAnimationFrame(() => requestAnimationFrame(syncSourceHeight));
          setTimeout(syncSourceHeight, 120);
          setTimeout(syncSourceHeight, 420);
          if (window.__blueprintSourceHeightObserver) {
            window.__blueprintSourceHeightObserver.disconnect();
          }
          if (window.__blueprintSourceHeightSync) {
            window.removeEventListener('resize', window.__blueprintSourceHeightSync);
          }
          if (window.ResizeObserver) {
            const observedElements = appDocument.querySelectorAll(
              '.st-key-blueprint_editor [data-testid="stTextArea"] textarea'
            );
            if (observedElements.length) {
              window.__blueprintSourceHeightObserver = new ResizeObserver(syncSourceHeight);
              observedElements.forEach((element) => {
                window.__blueprintSourceHeightObserver.observe(element);
              });
            }
          }
          window.__blueprintSourceHeightSync = syncSourceHeight;
          window.addEventListener('resize', window.__blueprintSourceHeightSync, { passive:true });
        })();
      </script>
    """
    try:
        st.html(source_size_script, unsafe_allow_javascript=True)
    except TypeError:
        components.html(source_size_script, height=0)

    # Render the border helper after the page content so it cannot add space
    # between the workflow header and the Blueprint cards.
    if not studio_locked:
        with st.container(key="blueprint_button_border_helper"):
            components.html(
                build_gold_button_border_helper_html(
                    ".st-key-blueprint_studio_action button"
                ),
                height=1,
                scrolling=False,
            )

    _signal_blueprint_render_ready()


