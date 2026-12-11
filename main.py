import streamlit as st
import streamlit.components.v1 as components

from src.fable_realm.bootstrap import create_services

from src.fable_realm.ui.home import render_home
from src.fable_realm.ui.journey import render_journey
from src.fable_realm.ui.concept import render_concept
from src.fable_realm.ui.blueprint import render_blueprint
from src.fable_realm.ui.studio import render_studio
from src.fable_realm.ui.ai_coauthor import gold_frame_corner_css
from src.fable_realm.ui.buttons import (
    BUTTON_GOLD,
    BUTTON_GOLD_MOVING,
    BUTTON_BLUEPRINT_RED,
    BUTTON_BLUEPRINT_RED_INACTIVE,
    BUTTON_INACTIVE,
    BUTTON_TILE,
    BUTTON_STYLES,
    render_button_system,
)


st.set_page_config(
    page_title="Fable Realm",
    page_icon="📖",
    layout="wide",
)


# GLOBAL UI STYLING

st.html("""
<style>

/* HIDE NATIVE STREAMLIT TOOLBAR */

header[data-testid="stHeader"] {
    display: none !important;
}

[data-testid="stToolbar"] {
    display: none !important;
}

#MainMenu {
    display: none !important;
}

footer {
    display: none !important;
}

/* GENERAL APP BACKGROUND */
:root {
    --fable-workflow-content-gap: 16px;
    --fable-workspace-content-offset: calc(124px + var(--fable-workflow-content-gap));
}


html,
body {
    overflow-anchor: none !important;
    scrollbar-gutter: stable !important;
}

[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"] {
    overflow-anchor: none !important;
}

/* The actual page scroll container must reserve its scrollbar gutter. */
[data-testid="stMain"] {
    scrollbar-gutter: stable !important;
}

/* Keep style-only st.html blocks out of Streamlit's vertical layout flow. */
[data-testid="stElementContainer"]:has(.stHtml > style:only-child) {
    display: none !important;
}

/* Hide a measurement panel left in the browser document by the temporary probe. */
#fable-journey-scroll-probe {
    display: none !important;
}

[data-testid="stAppViewContainer"] {
    background: #080b11;
}

/* Button visual states are owned by src.fable_realm.ui.buttons. */

/* GLOBAL TAB ANIMATION */

.stTabs [data-baseweb="tab"] {
    transition:
        transform 0.22s ease,
        color 0.22s ease,
        background 0.22s ease,
        box-shadow 0.22s ease;

    border-radius: 6px;
}

.stTabs [data-baseweb="tab"]:hover {
    transform: translateY(-2px);
    color: #E4BE7C !important;
    background: rgba(214,183,126,0.08);
}

.stTabs [data-baseweb="tab"][aria-selected="true"] {
    color: #E4BE7C !important;
}

/* COMMON TOOLTIP STYLE */

.st-key-app_refresh_button::after,
.st-key-app_fullscreen_control::after {
    position: fixed;

    /* SAME POSITION FOR BOTH TOOLTIPS */
    top: 70px;
    right: 69px;
    left: auto;

    width: max-content;
    max-width: min(220px, calc(100vw - 24px));
    box-sizing: border-box;

    padding: 8px 12px;

    background: rgba(30, 32, 40, 0.98);
    color: #F2EEE6;

    border: 1px solid rgba(184,154,98,0.35);
    border-radius: 8px;

    font-family: sans-serif;
    font-size: 13px;
    font-weight: 500;
    line-height: 1.2;

    text-align: center;
    white-space: normal;

    box-shadow: 0 6px 20px rgba(0,0,0,0.35);

    opacity: 0;
    visibility: hidden;
    pointer-events: none;

    transform: translate(50%, -4px);

    transition:
        opacity 0.2s ease,
        transform 0.2s ease,
        visibility 0.2s ease;

    z-index: 1000002;
}

/* REFRESH TOOLTIP */

.st-key-app_refresh_button::after {
    content: "Refresh application";
}

/* FULLSCREEN TOOLTIP */

.st-key-app_fullscreen_control::after {
    content: attr(data-tooltip);
}

/* SHOW TOOLTIPS */

.st-key-app_refresh_button:hover::after,
.st-key-app_fullscreen_control:hover::after {
    opacity: 1;
    visibility: visible;
    transform: translate(50%, 0);
}

/* REFRESH BUTTON */

.st-key-app_refresh_button {
    position: fixed;
    top: 30px;
    right: 20px;
    z-index: 1000001;
    width: 48px;
}



/* FULLSCREEN BUTTON */

.st-key-app_fullscreen_control {
    position: fixed !important;
    top: 28px !important;
    right: 70px !important;
    z-index: 1000001 !important;

    width: 48px !important;
    height: 48px !important;

    overflow: visible !important;
}

.st-key-app_fullscreen_control iframe {
    border: none !important;
}


/* BLUEPRINT WORKSPACE STYLES — loaded before the first page transition. */
      body.fable-blueprint-transition [data-testid="stMainBlockContainer"],
      body.fable-blueprint-transition .block-container,
      body:has(.st-key-blueprint_workspace_top) [data-testid="stMainBlockContainer"],
      body:has(.st-key-blueprint_workspace_top) .block-container {
          padding-top:0 !important;
          padding-bottom:0 !important;
      }
      .st-key-blueprint_workspace_top { position:fixed !important; z-index:1000000 !important; top:0 !important; left:0 !important; right:0 !important; width:100vw !important; height:190px !important; min-height:190px !important; max-height:190px !important; padding:28px clamp(24px,4vw,64px) 14px !important; box-sizing:border-box !important; overflow:visible !important; background:#080b11 !important; }
      .st-key-blueprint_workspace_top > [data-testid="stVerticalBlock"] { gap:0 !important; overflow:visible !important; }
      .st-key-blueprint_workspace_top [data-testid="stElementContainer"] { overflow:visible !important; }
      .st-key-blueprint_workspace_top .app-navigation-spacer { height:40px !important; }
      .st-key-blueprint_topbar { scroll-margin-top:205px !important; }
      /* Shared workflow progress styles are owned by workflow_progress.py. */
      /* Share the exact first-content offset used by Concept and Studio. */
      .st-key-blueprint_topbar { position:relative; width:100%; min-height:0; box-sizing:border-box; margin:var(--fable-workspace-content-offset, 140px) 0 0 !important; padding:22px 28px; overflow:hidden; border:1px solid rgba(184,154,98,.36); border-radius:13px; background:linear-gradient(110deg,rgba(214,183,126,.085) 0%,rgba(214,183,126,.035) 34%,transparent 68%),#0c1118; box-shadow:inset 0 0 38px rgba(214,183,126,.025); }
      .st-key-blueprint_topbar::before { content:""; position:absolute; top:0; left:0; width:12px; height:12px; box-sizing:border-box; border-top:2px solid rgba(214,183,126,.76); border-left:2px solid rgba(214,183,126,.76); border-radius:12px 0 0 0; pointer-events:none; }
      .st-key-blueprint_topbar::after { content:""; position:absolute; top:0; right:0; left:0; height:2px; background:linear-gradient(90deg,rgba(214,183,126,.76) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%); pointer-events:none; }
      .st-key-blueprint_topbar > [data-testid="stVerticalBlock"] { gap:0 !important; }
      .st-key-blueprint_topbar [data-testid="stHorizontalBlock"] { display:flex !important; align-items:center !important; gap:16px !important; width:100%; }
      .st-key-blueprint_topbar [data-testid="column"] { display:flex; flex-direction:column; justify-content:center !important; min-width:0; align-self:stretch; }
      .st-key-blueprint_topbar [data-testid="column"]:nth-child(1) { flex:1 1 0% !important; }
      .st-key-blueprint_topbar [data-testid="column"]:nth-child(2) { flex:2.4 1 0% !important; }
      .st-key-blueprint_topbar [data-testid="column"]:nth-child(3) { flex:1.35 1 0% !important; }
      .st-key-blueprint_topbar [data-testid="column"]:has(.blueprint-page-head) { justify-content:flex-start !important; }
      .blueprint-page-head { scroll-margin-top:230px; display:block; margin:-6px 0 0 -9px; }
      .blueprint-top-progress { width:100%; min-width:0; }
      .st-key-blueprint_topbar .blueprint-approval-copy:has(.blueprint-approval-progress) { position:relative !important; left:-24px !important; }
      .blueprint-eyebrow { color:#D6B77E; font:700 9px Arial,sans-serif; letter-spacing:1.5px; text-transform:uppercase; }
      .blueprint-heading { margin-top:7px; color:#F1E6D2; font:28px Georgia,serif; }
      .blueprint-summary { min-width:300px; display:flex; justify-content:flex-end; gap:25px; color:rgba(224,214,196,.68); font:12px/1.45 Georgia,serif; }
      .blueprint-summary strong { display:block; color:#D6B77E; font:22px Georgia,serif; text-align:right; }
      .blueprint-progress { height:3px; margin:0 0 23px; overflow:hidden; border-radius:3px; background:rgba(224,214,196,.12); }
      .blueprint-progress-fill { height:100%; background:linear-gradient(90deg,#A7834A,#D6B77E); }
      .st-key-blueprint_studio_action, .st-key-blueprint_studio_action [data-testid="stButton"] { width:100%; }
      /* Keep nonvisual Blueprint scripts out of the page's vertical flow. */
      [data-testid="stElementContainer"]:has(.st-key-blueprint_render_ready_helper),
      [data-testid="stElementContainer"]:has(.st-key-blueprint_source_height_helper),
      [data-testid="stElementContainer"]:has(.st-key-blueprint_coauthor_height_helper),
      [data-testid="stElementContainer"]:has(.st-key-blueprint_scroll_helper),
      [data-testid="stElementContainer"]:has(.st-key-blueprint_studio_scroll_helper),
      [data-testid="stElementContainer"]:has(.st-key-blueprint_overview_scroll_helper) { position:fixed !important; top:0 !important; left:0 !important; width:1px !important; height:1px !important; min-width:1px !important; min-height:0 !important; max-width:1px !important; max-height:1px !important; margin:0 !important; padding:0 !important; overflow:hidden !important; opacity:0 !important; pointer-events:none !important; z-index:-1 !important; }
      .st-key-blueprint_render_ready_helper,
      .st-key-blueprint_source_height_helper,
      .st-key-blueprint_coauthor_height_helper,
      .st-key-blueprint_scroll_helper,
      .st-key-blueprint_studio_scroll_helper,
      .st-key-blueprint_overview_scroll_helper { position:fixed !important; top:0 !important; left:0 !important; width:1px !important; height:1px !important; min-width:1px !important; min-height:0 !important; max-width:1px !important; max-height:1px !important; margin:0 !important; padding:0 !important; overflow:hidden !important; opacity:0 !important; pointer-events:none !important; z-index:-1 !important; }
      .st-key-blueprint_render_ready_helper iframe,
      .st-key-blueprint_source_height_helper iframe,
      .st-key-blueprint_coauthor_height_helper iframe,
      .st-key-blueprint_scroll_helper iframe,
      .st-key-blueprint_studio_scroll_helper iframe,
      .st-key-blueprint_overview_scroll_helper iframe { display:block !important; width:1px !important; height:1px !important; border:0 !important; }
      .st-key-blueprint_overview_action,
      .st-key-blueprint_overview_action [data-testid="stButton"] { width:100% !important; }
      @media (min-width:981px) {
        /* Match the fixed desktop navigation button width. Target the actual
           action row as a three-track grid. The former column selector did
           not override Streamlit's proportional first column. */
        .st-key-blueprint_editor div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_overview_action) {
          display:grid !important;
          grid-template-columns:120px minmax(0,1fr) minmax(0,1fr) !important;
          align-items:center !important;
          gap:16px !important;
        }
        .st-key-blueprint_editor div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_overview_action) > div {
          box-sizing:border-box !important;
          flex:none !important;
          width:auto !important;
          min-width:0 !important;
          max-width:none !important;
        }
        .st-key-blueprint_overview_action,
        .st-key-blueprint_overview_action [data-testid="stButton"],
        .st-key-blueprint_overview_action [data-testid="stButton"] button {
          box-sizing:border-box !important;
          width:100% !important;
          min-width:0 !important;
          max-width:none !important;
        }
        .st-key-blueprint_overview_action [data-testid="stButton"] button {
          height:52px !important;
          min-height:52px !important;
          max-height:52px !important;
          padding-top:0 !important;
          padding-bottom:0 !important;
          white-space:nowrap !important;
        }
        .st-key-blueprint_save_action [data-testid="stButton"] button, [class*="st-key-blueprint_accept_action_"] [data-testid="stButton"] button, .blueprint-locked-action { height:52px !important; min-height:52px !important; max-height:52px !important; box-sizing:border-box !important; }
      }
      .st-key-blueprint_studio_action [data-testid="stButton"] button { width:100% !important; white-space:nowrap !important; }
      .blueprint-locked-action { box-sizing:border-box; width:100%; margin:0; }
      .blueprint-map-copy { max-width:700px; margin:8px 0 0; color:rgba(224,214,196,.68); font:12px/1.45 Georgia,serif; }
      .blueprint-map-grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:16px; margin-bottom:16px; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_group_seed) { align-items:stretch; gap:16px !important; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_group_seed) > div[data-testid="column"] { display:flex; align-items:stretch; }
      .st-key-blueprint_group_seed > [data-testid="stVerticalBlock"], .st-key-blueprint_group_world > [data-testid="stVerticalBlock"], .st-key-blueprint_group_arc > [data-testid="stVerticalBlock"] { gap:16px !important; }
      .st-key-blueprint_group_seed, .st-key-blueprint_group_world, .st-key-blueprint_group_arc { position:relative; min-width:0; width:100%; height:100%; box-sizing:border-box; display:flex; flex-direction:column; padding:16px; border:1px solid rgba(184,154,98,.24); border-radius:12px; background:#0c1118; }
      .blueprint-group-head { position:relative; display:flex; align-items:center; gap:11px; padding:14px 16px 13px; margin:-16px -16px 0; border:0; border-bottom:0; border-radius:11px 11px 0 0; overflow:hidden; background:none; }
      .blueprint-group-head::before { content:""; position:absolute; top:0; left:0; width:12px; height:12px; box-sizing:border-box; border-top:2px solid rgba(214,183,126,.76); border-left:2px solid rgba(214,183,126,.76); border-radius:11px 0 0 0; }
      .blueprint-group-head::after { content:""; position:absolute; top:0; right:0; left:0; height:2px; background:linear-gradient(90deg,rgba(214,183,126,.9) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%); }
      .blueprint-group-mark { width:34px; height:34px; display:grid; place-items:center; flex:0 0 34px; border:1px solid rgba(214,183,126,.46); border-radius:50%; color:#D6B77E; background:rgba(214,183,126,.045); font:17px/1 Georgia,serif; box-shadow:none; }
      .blueprint-group-title { margin-top:0; color:#F1E6D2; font:19px Georgia,serif; }
      .blueprint-group-note { margin-top:4px; color:rgba(224,214,196,.68); font:12px/1.45 Georgia,serif; }
      [class*="st-key-blueprint_item_title"], [class*="st-key-blueprint_item_synopsis"], [class*="st-key-blueprint_item_genre"], [class*="st-key-blueprint_item_world"], [class*="st-key-blueprint_item_main_characters"], [class*="st-key-blueprint_item_atmosphere"], [class*="st-key-blueprint_item_main_conflict"], [class*="st-key-blueprint_item_plot_outline"], [class*="st-key-blueprint_item_story_direction"] { height:var(--blueprint-overview-item-height,158px); margin:0; }
      [class*="st-key-blueprint_item_title"] [data-testid="stButton"], [class*="st-key-blueprint_item_synopsis"] [data-testid="stButton"], [class*="st-key-blueprint_item_genre"] [data-testid="stButton"], [class*="st-key-blueprint_item_world"] [data-testid="stButton"], [class*="st-key-blueprint_item_main_characters"] [data-testid="stButton"], [class*="st-key-blueprint_item_atmosphere"] [data-testid="stButton"], [class*="st-key-blueprint_item_main_conflict"] [data-testid="stButton"], [class*="st-key-blueprint_item_plot_outline"] [data-testid="stButton"], [class*="st-key-blueprint_item_story_direction"] [data-testid="stButton"] { height:100%; margin:0; }
      [class*="st-key-blueprint_item_title"] [data-testid="stButton"] button, [class*="st-key-blueprint_item_synopsis"] [data-testid="stButton"] button, [class*="st-key-blueprint_item_genre"] [data-testid="stButton"] button, [class*="st-key-blueprint_item_world"] [data-testid="stButton"] button, [class*="st-key-blueprint_item_main_characters"] [data-testid="stButton"] button, [class*="st-key-blueprint_item_atmosphere"] [data-testid="stButton"] button, [class*="st-key-blueprint_item_main_conflict"] [data-testid="stButton"] button, [class*="st-key-blueprint_item_plot_outline"] [data-testid="stButton"] button, [class*="st-key-blueprint_item_story_direction"] [data-testid="stButton"] button { display:block; width:100%; height:var(--blueprint-overview-item-height,158px); min-height:var(--blueprint-overview-item-height,158px); padding:14px 13px; color:#D8C9AE; text-align:left; white-space:pre-wrap; }
      /* Blueprint surface hierarchy: near-black page, navy group panels,
         and a clearly lighter navy surface for the nine inner section tiles.
         Scope these fills to Blueprint so Concept's map tiles keep their
         approved translucent surface from buttons.py. */
      :is(.st-key-blueprint_item_title, .st-key-blueprint_item_synopsis, .st-key-blueprint_item_genre, .st-key-blueprint_item_world, .st-key-blueprint_item_main_characters, .st-key-blueprint_item_atmosphere, .st-key-blueprint_item_main_conflict, .st-key-blueprint_item_plot_outline, .st-key-blueprint_item_story_direction) [data-testid="stButton"] button {
          background: #151B25 !important;
          background-image: none !important;
      }
      :is(.st-key-blueprint_item_title, .st-key-blueprint_item_synopsis, .st-key-blueprint_item_genre, .st-key-blueprint_item_world, .st-key-blueprint_item_main_characters, .st-key-blueprint_item_atmosphere, .st-key-blueprint_item_main_conflict, .st-key-blueprint_item_plot_outline, .st-key-blueprint_item_story_direction) [data-testid="stButton"] button:hover:not(:disabled) {
          background: linear-gradient(145deg, #202A38, #18212D) !important;
          background-image: linear-gradient(145deg, #202A38, #18212D) !important;
      }
      :is(.st-key-blueprint_item_title, .st-key-blueprint_item_synopsis, .st-key-blueprint_item_genre, .st-key-blueprint_item_world, .st-key-blueprint_item_main_characters, .st-key-blueprint_item_atmosphere, .st-key-blueprint_item_main_conflict, .st-key-blueprint_item_plot_outline, .st-key-blueprint_item_story_direction) [data-testid="stButton"] button:active:not(:disabled),
      :is(.st-key-blueprint_item_title, .st-key-blueprint_item_synopsis, .st-key-blueprint_item_genre, .st-key-blueprint_item_world, .st-key-blueprint_item_main_characters, .st-key-blueprint_item_atmosphere, .st-key-blueprint_item_main_conflict, .st-key-blueprint_item_plot_outline, .st-key-blueprint_item_story_direction) [data-testid="stButton"] button:focus:not(:active):not(:hover),
      :is(.st-key-blueprint_item_title, .st-key-blueprint_item_synopsis, .st-key-blueprint_item_genre, .st-key-blueprint_item_world, .st-key-blueprint_item_main_characters, .st-key-blueprint_item_atmosphere, .st-key-blueprint_item_main_conflict, .st-key-blueprint_item_plot_outline, .st-key-blueprint_item_story_direction) [data-testid="stButton"] button:focus-visible:not(:active):not(:hover) {
          background: #151B25 !important;
          background-image: none !important;
      }
      [class*="st-key-blueprint_item_title"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"], [class*="st-key-blueprint_item_synopsis"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"], [class*="st-key-blueprint_item_genre"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"], [class*="st-key-blueprint_item_world"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"], [class*="st-key-blueprint_item_main_characters"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"], [class*="st-key-blueprint_item_atmosphere"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"], [class*="st-key-blueprint_item_main_conflict"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"], [class*="st-key-blueprint_item_plot_outline"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"], [class*="st-key-blueprint_item_story_direction"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"] { width:100%; height:100%; display:flex; flex-direction:column; align-items:flex-start; text-align:left; }
      [class*="st-key-blueprint_item_title"] [data-testid="stButton"] button p, [class*="st-key-blueprint_item_synopsis"] [data-testid="stButton"] button p, [class*="st-key-blueprint_item_genre"] [data-testid="stButton"] button p, [class*="st-key-blueprint_item_world"] [data-testid="stButton"] button p, [class*="st-key-blueprint_item_main_characters"] [data-testid="stButton"] button p, [class*="st-key-blueprint_item_atmosphere"] [data-testid="stButton"] button p, [class*="st-key-blueprint_item_main_conflict"] [data-testid="stButton"] button p, [class*="st-key-blueprint_item_plot_outline"] [data-testid="stButton"] button p, [class*="st-key-blueprint_item_story_direction"] [data-testid="stButton"] button p { margin:0; text-align:left; }
      [class*="st-key-blueprint_item_title"] [data-testid="stButton"] button p:first-child, [class*="st-key-blueprint_item_synopsis"] [data-testid="stButton"] button p:first-child, [class*="st-key-blueprint_item_genre"] [data-testid="stButton"] button p:first-child, [class*="st-key-blueprint_item_world"] [data-testid="stButton"] button p:first-child, [class*="st-key-blueprint_item_main_characters"] [data-testid="stButton"] button p:first-child, [class*="st-key-blueprint_item_atmosphere"] [data-testid="stButton"] button p:first-child, [class*="st-key-blueprint_item_main_conflict"] [data-testid="stButton"] button p:first-child, [class*="st-key-blueprint_item_plot_outline"] [data-testid="stButton"] button p:first-child, [class*="st-key-blueprint_item_story_direction"] [data-testid="stButton"] button p:first-child { margin-bottom:12px; color:#E9D9BD; font:600 16px Georgia,serif; }
      [class*="st-key-blueprint_item_title"] [data-testid="stButton"] button p:nth-child(2), [class*="st-key-blueprint_item_synopsis"] [data-testid="stButton"] button p:nth-child(2), [class*="st-key-blueprint_item_genre"] [data-testid="stButton"] button p:nth-child(2), [class*="st-key-blueprint_item_world"] [data-testid="stButton"] button p:nth-child(2), [class*="st-key-blueprint_item_main_characters"] [data-testid="stButton"] button p:nth-child(2), [class*="st-key-blueprint_item_atmosphere"] [data-testid="stButton"] button p:nth-child(2), [class*="st-key-blueprint_item_main_conflict"] [data-testid="stButton"] button p:nth-child(2), [class*="st-key-blueprint_item_plot_outline"] [data-testid="stButton"] button p:nth-child(2), [class*="st-key-blueprint_item_story_direction"] [data-testid="stButton"] button p:nth-child(2) { color:#D6B77E; font:700 8px Arial,sans-serif; letter-spacing:1.15px; }
      [class*="st-key-blueprint_item_"] [data-testid="stElementContainer"]:has(.blueprint-item-status-marker) { display:none !important; }
      /* Match the exact status glyphs used in the Concept sidebar:
         the green check mark and the gold circular review arrow. */
      [class*="st-key-blueprint_item_"]:has(.blueprint-item-status-marker--accepted) [data-testid="stButton"] button p:nth-child(2)::before {
          content:"✓"; display:inline-flex; align-items:center; justify-content:center;
          width:10px; height:10px; margin-right:5px; vertical-align:-1px;
          color:#59B96D; font:700 10px/1 Arial,sans-serif; text-align:center;
      }
      [class*="st-key-blueprint_item_"]:has(.blueprint-item-status-marker--review) [data-testid="stButton"] button p:nth-child(2)::before {
          content:""; display:inline-block; width:9px; height:9px;
          margin-right:5px; vertical-align:-1px; background-repeat:no-repeat;
          background-position:center; background-size:contain;
          background-image:url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%20viewBox%3D%220%200%2012%2012%22%3E%3Cpath%20d%3D%22M9.6%204.1A4.1%204.1%200%201%200%2010%207%22%20fill%3D%22none%22%20stroke%3D%22%23E5C98F%22%20stroke-width%3D%221.45%22%20stroke-linecap%3D%22round%22%20stroke-linejoin%3D%22round%22%2F%3E%3Cpath%20d%3D%22M9.6%201.5v2.8H6.8%22%20fill%3D%22none%22%20stroke%3D%22%23E5C98F%22%20stroke-width%3D%221.45%22%20stroke-linecap%3D%22round%22%20stroke-linejoin%3D%22round%22%2F%3E%3C%2Fsvg%3E");
      }
      [class*="st-key-blueprint_item_"]:has(.blueprint-item-status-marker--draft) [data-testid="stButton"] button p:nth-child(2)::first-letter { color:#E47777; }
      [class*="st-key-blueprint_item_title"] [data-testid="stButton"] button p:last-child, [class*="st-key-blueprint_item_synopsis"] [data-testid="stButton"] button p:last-child, [class*="st-key-blueprint_item_genre"] [data-testid="stButton"] button p:last-child, [class*="st-key-blueprint_item_world"] [data-testid="stButton"] button p:last-child, [class*="st-key-blueprint_item_main_characters"] [data-testid="stButton"] button p:last-child, [class*="st-key-blueprint_item_atmosphere"] [data-testid="stButton"] button p:last-child, [class*="st-key-blueprint_item_main_conflict"] [data-testid="stButton"] button p:last-child, [class*="st-key-blueprint_item_plot_outline"] [data-testid="stButton"] button p:last-child, [class*="st-key-blueprint_item_story_direction"] [data-testid="stButton"] button p:last-child { margin-top:auto; color:rgba(224,214,196,.68); font:12px/1.45 Georgia,serif; }
      .blueprint-workbench { display:grid; grid-template-columns:minmax(0,2.07fr) minmax(260px,1fr); gap:14px; align-items:stretch; }
      .st-key-blueprint_editor, .st-key-blueprint_context { position:relative; min-width:0; padding:22px; border:1px solid rgba(184,154,98,.28); border-radius:13px; background:#0c1118; }
      .st-key-blueprint_editor { position:relative; display:flex; flex-direction:column; height:100% !important; min-height:540px !important; max-height:none !important; box-sizing:border-box; overflow:visible !important; scroll-margin-top:clamp(225px,26vh,280px); }
      .st-key-blueprint_editor > [data-testid="stVerticalBlock"] { display:flex; flex:1 1 auto; flex-direction:column; height:100% !important; min-height:540px !important; overflow:visible !important; }
      .st-key-blueprint_editor::before { content:none; }
      .st-key-blueprint_editor > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has([data-testid="stTextArea"]) { display:flex; flex:1 1 0% !important; flex-direction:column; min-height:0 !important; }
      .st-key-blueprint_editor > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has([data-testid="stHorizontalBlock"]:has(button, .blueprint-locked-action)) { display:flex; flex:1 1 0% !important; flex-direction:column; justify-content:center; min-height:0; margin-top:0 !important; }
      .st-key-blueprint_editor [data-testid="stTextArea"] { display:flex; flex:1 1 0% !important; flex-direction:column; height:100% !important; min-height:0 !important; }
      .st-key-blueprint_editor [data-testid="stTextArea"] [data-baseweb="textarea"] { display:flex; flex:1 1 0% !important; height:100% !important; min-height:0 !important; overflow:hidden; border:0 !important; border-radius:8px !important; outline:0 !important; box-shadow:none !important; background:transparent !important; }
      .st-key-blueprint_editor [data-testid="stTextArea"] [data-baseweb="textarea"]:focus-within { border:0 !important; outline:0 !important; box-shadow:none !important; }
      .st-key-blueprint_editor [data-testid="stHorizontalBlock"]:has(button, .blueprint-locked-action) { flex:0 0 auto !important; margin-top:0 !important; transform:translateY(11px) !important; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) { align-items:stretch !important; gap:16px !important; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"] { display:flex; align-items:stretch; align-self:stretch; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"] > [data-testid="stVerticalBlock"] { height:100%; min-height:100%; display:flex; flex:1 1 auto; flex-direction:column; align-items:stretch; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) [data-testid="stElementContainer"]:has(.st-key-blueprint_editor), div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) [data-testid="stElementContainer"]:has(.st-key-blueprint_context) { display:flex; flex:1 1 auto; flex-direction:column; align-self:stretch; }
      .st-key-blueprint_editor { flex:1 1 auto; align-self:stretch; }
      .st-key-blueprint_context { position:relative; min-width:0; width:100%; height:100% !important; min-height:540px; max-height:none; flex:1 1 auto; align-self:stretch; box-sizing:border-box; overflow:hidden !important; background:#0c1118; }
      /* Fix ONLY the right AI Co-Author panel. The left editor keeps its original natural/minimum height. */
      .st-key-blueprint_context {
          height:620px !important;
          min-height:620px !important;
          max-height:620px !important;
          flex:0 0 620px !important;
          box-sizing:border-box !important;
          overflow:hidden !important;
      }
      .st-key-blueprint_context > [data-testid="stVerticalBlock"] {
          display:flex !important;
          height:100% !important;
          min-height:0 !important;
          max-height:100% !important;
          box-sizing:border-box !important;
          overflow:hidden !important;
      }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"]:has(.st-key-blueprint_context) {
          align-self:flex-start !important;
          height:620px !important;
          min-height:620px !important;
          max-height:620px !important;
          flex:0 0 auto !important;
      }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"]:has(.st-key-blueprint_context) > [data-testid="stVerticalBlock"] {
          height:620px !important;
          min-height:620px !important;
          max-height:620px !important;
          flex:0 0 620px !important;
      }
      /* Do not let the right panel's fixed height stretch the left editor. */
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"]:has(.st-key-blueprint_editor) {
          align-self:flex-start !important;
          height:auto !important;
          min-height:0 !important;
      }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"]:has(.st-key-blueprint_editor) > [data-testid="stVerticalBlock"] {
          height:auto !important;
          min-height:0 !important;
          flex:0 0 auto !important;
      }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) [data-testid="stElementContainer"]:has(.st-key-blueprint_editor) {
          height:auto !important;
          min-height:540px !important;
          max-height:none !important;
          flex:0 0 auto !important;
          align-self:flex-start !important;
      }
      .st-key-blueprint_editor {
          height:auto !important;
          min-height:540px !important;
          max-height:none !important;
          flex:0 0 auto !important;
          align-self:flex-start !important;
          overflow:visible !important;
      }
      .st-key-blueprint_editor > [data-testid="stVerticalBlock"] {
          height:auto !important;
          min-height:540px !important;
          max-height:none !important;
          overflow:visible !important;
      }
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
      /* The Blueprint action buttons use buttons.py. Keep only the chat-input
         submit styling here; the four workflow actions have no local skin. */
      .st-key-blueprint_context [data-testid="stButton"] button { min-height:50px; border:1px solid rgba(184,154,98,.4) !important; border-radius:8px !important; background:rgba(18,20,26,.85) !important; color:#D6B77E !important; font-size:13px !important; font-weight:700 !important; letter-spacing:.5px !important; box-shadow:none !important; transition:transform .22s ease,box-shadow .22s ease,border-color .22s ease,filter .22s ease,background .22s ease !important; }
      .st-key-blueprint_context [data-testid="stButton"] button:hover:not(:disabled) { background:rgba(184,154,98,.2) !important; border-color:#D6B77E !important; transform:translateY(-2px) !important; filter:brightness(1.12); box-shadow:0 0 14px rgba(214,183,126,.25) !important; }
      .st-key-blueprint_context [data-testid="stButton"] button:active:not(:disabled) { transform:translateY(0) scale(.98) !important; }
      .st-key-blueprint_context [data-testid="stButton"] button:focus, .st-key-blueprint_context [data-testid="stButton"] button:focus-visible { outline:none !important; border-color:rgba(214,183,126,.72) !important; box-shadow:none !important; color:#D6B77E !important; }
      .st-key-blueprint_editor [data-testid="stElementContainer"]:has(.blueprint-accept-state-marker) { display:none !important; }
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
      .blueprint-panel-kicker { color:#D6B77E; font:700 9px Arial,sans-serif; letter-spacing:1.8px; text-transform:uppercase; }
      .blueprint-panel-title { margin-top:6px; color:#F1E6D2; font:25px Georgia,serif; }
      .blueprint-editor-note { margin-top:5px; color:rgba(224,214,196,.68); font:12px/1.45 Georgia,serif; letter-spacing:normal; text-transform:none; }
      .blueprint-status-chip { display:inline-flex; align-items:center; gap:5px; padding:7px 11px; border:1px solid rgba(214,183,126,.3); border-radius:999px; color:#D6B77E; font:700 9px Arial,sans-serif; letter-spacing:1.2px; text-transform:uppercase; white-space:nowrap; }
      .blueprint-status-check { display:inline-flex; flex:0 0 9px; width:9px; height:9px; align-items:center; justify-content:center; color:#59B96D; font:700 10px/1 Arial,sans-serif; }
      .blueprint-status-loop { display:inline-block; flex:0 0 9px; width:9px; height:9px; background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 12 12'%3E%3Cpath d='M9.6 4.1A4.1 4.1 0 1 0 10 7' fill='none' stroke='%23D6B77E' stroke-width='1.45' stroke-linecap='round' stroke-linejoin='round'/%3E%3Cpath d='M9.6 1.5v2.8H6.8' fill='none' stroke='%23D6B77E' stroke-width='1.45' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E"); background-position:center; background-repeat:no-repeat; background-size:contain; }
      .blueprint-ai-box { position:relative; margin:0; padding:0; border:0; background:none; box-shadow:none; }
      .blueprint-ai-copy { margin:0; color:rgba(224,214,196,.68); font:12px/1.45 Georgia,serif; }
      .st-key-blueprint_approval { position:relative; width:100%; min-height:0; box-sizing:border-box; margin:0; padding:22px 28px; overflow:hidden; border:1px solid rgba(184,154,98,.3); border-radius:13px; background:#0c1118; box-shadow:none; }
      .st-key-blueprint_approval { background:#0c1118; }
      .st-key-blueprint_approval::before { content:""; position:absolute; top:0; left:0; width:12px; height:12px; box-sizing:border-box; border-top:2px solid rgba(214,183,126,.76); border-left:2px solid rgba(214,183,126,.76); border-radius:12px 0 0 0; }
      .st-key-blueprint_approval::after { content:""; position:absolute; top:0; right:0; left:0; height:2px; background:linear-gradient(90deg,rgba(214,183,126,.76) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%); }
      .st-key-blueprint_approval > [data-testid="stVerticalBlock"] { width:100%; min-height:0; display:flex; flex-direction:column; justify-content:center; }
      .st-key-blueprint_approval [data-testid="stHorizontalBlock"] { display:flex !important; align-items:center !important; gap:16px !important; width:100%; }
      .st-key-blueprint_approval [data-testid="column"] { min-width:0; display:flex; flex-direction:column; justify-content:center !important; align-self:stretch; }
      .st-key-blueprint_approval [data-testid="column"]:nth-child(1) { flex:1 1 0% !important; }
      .st-key-blueprint_approval [data-testid="column"]:nth-child(2) { flex:2.4 1 0% !important; }
      .st-key-blueprint_approval .blueprint-approval-copy:has(.blueprint-approval-progress) { position:relative !important; left:-24px !important; }
      .st-key-blueprint_approval [data-testid="column"]:nth-child(3) { flex:1.35 1 0% !important; }
      .st-key-blueprint_approval [data-testid="column"] > [data-testid="stVerticalBlock"] { width:100%; height:100% !important; min-height:0; display:flex; flex:1 1 auto; flex-direction:column; justify-content:center !important; }
      .blueprint-approval-copy { min-width:0; height:100%; display:flex; flex-direction:column; justify-content:center; padding-left:3px; text-align:left; }
      .st-key-blueprint_approval .blueprint-approval-title,
      .st-key-blueprint_approval .blueprint-approval-subtitle { position:relative !important; left:-12px !important; }
      .blueprint-approval-title { margin-top:0; color:#F1E6D2; font:22px Georgia,serif; }
      .blueprint-approval-status { display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:8px 16px; color:#D6B77E; font:13px Georgia,serif; }
      .blueprint-approval-status strong { color:inherit; font:inherit; font-weight:inherit; }
      .blueprint-approval-ready { margin-right:24px; color:rgba(224,214,196,.68); font:inherit; white-space:nowrap; }
      .blueprint-approval-subtitle { margin-top:5px; max-width:none; color:rgba(224,214,196,.68); font:12px/1.45 Georgia,serif; white-space:nowrap; }
      .blueprint-approval-progress { width:calc(100% - 24px); height:5px; margin:10px 24px 0 0; transform:none; overflow:hidden; border-radius:999px; background:rgba(224,214,196,.13); box-shadow:inset 0 1px 2px rgba(0,0,0,.32); }
      .blueprint-approval-progress-fill { height:100%; border-radius:inherit; background:linear-gradient(90deg,#A7834A,#D6B77E); box-shadow:0 0 10px rgba(214,183,126,.35); transition:width .35s ease; }
      .st-key-blueprint_approval [data-testid="column"]:last-child [data-testid="stVerticalBlock"] { align-items:stretch; }
      .st-key-blueprint_approval [data-testid="stElementContainer"]:has([data-testid="stButton"], .blueprint-approval-inactive-action) { width:100%; }
      .st-key-blueprint_approval [data-testid="stButton"] { display:flex; justify-content:flex-end; }
      .st-key-blueprint_approval [data-testid="stButton"] button { width:100% !important; max-width:100% !important; min-width:0 !important; white-space:nowrap !important; overflow-wrap:normal; word-break:keep-all; }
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
      .st-key-blueprint_editor [data-testid="stHorizontalBlock"]:has(button, .blueprint-locked-action) { margin-top:0 !important; transform:none !important; }
        .st-key-blueprint_editor > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has([data-testid="stHorizontalBlock"]:has(button, .blueprint-locked-action)) { flex:0 0 auto !important; justify-content:flex-start; margin-top:0 !important; }
        .st-key-blueprint_editor div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_overview_action) { flex-direction:column; align-items:stretch !important; gap:10px !important; }
        .st-key-blueprint_editor div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_overview_action) > [data-testid="column"] { width:100% !important; flex:0 0 100% !important; }
        div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"] > [data-testid="stVerticalBlock"] { height:auto; min-height:0; }
        .st-key-blueprint_context { height:auto !important; min-height:420px !important; max-height:none !important; flex:0 0 auto !important; }
        div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"]:has(.st-key-blueprint_context) { height:auto !important; min-height:420px !important; max-height:none !important; flex:0 0 auto !important; }
        div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"]:has(.st-key-blueprint_context) > [data-testid="stVerticalBlock"] { height:auto !important; min-height:420px !important; max-height:none !important; flex:0 0 auto !important; }
        .st-key-blueprint_context [data-testid="stChatInput"] { top:0 !important; transform:none !important; }
        .st-key-blueprint_context [data-testid="stElementContainer"]:has(.st-key-blueprint_source), .st-key-blueprint_context [data-testid="stElementContainer"]:has(.blueprint-source) { flex:0 0 220px !important; height:220px !important; min-height:220px !important; max-height:220px !important; }
        .blueprint-source, .st-key-blueprint_source { flex:0 0 220px !important; height:220px !important; min-height:220px !important; max-height:220px !important; }
        .blueprint-map-intro { align-items:flex-start; flex-direction:column; }
        div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_studio_action) { flex-direction:column; align-items:stretch !important; gap:18px !important; }
        div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_studio_action) > [data-testid="column"] { width:100% !important; flex:0 0 100% !important; }
        .st-key-blueprint_topbar { margin:var(--fable-workspace-content-offset, 140px) 0 0 !important; }
        .st-key-blueprint_studio_action [data-testid="stButton"] button { width:100% !important; }
        .blueprint-summary { min-width:0; justify-content:flex-start; }
        .blueprint-summary strong { text-align:left; }
        .st-key-blueprint_approval > [data-testid="stVerticalBlock"] { min-height:0; }
        .st-key-blueprint_approval [data-testid="stHorizontalBlock"] { flex-direction:column; align-items:stretch !important; gap:16px !important; }
        .st-key-blueprint_approval .blueprint-approval-copy:has(.blueprint-approval-progress) { left:0 !important; }
        .st-key-blueprint_topbar .blueprint-approval-copy:has(.blueprint-approval-progress) { left:0 !important; }
        div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) [data-testid="stElementContainer"]:has(.st-key-blueprint_editor), div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) [data-testid="stElementContainer"]:has(.st-key-blueprint_context) { flex:0 0 auto; }
        .st-key-blueprint_approval [data-testid="column"], .st-key-blueprint_approval [data-testid="column"] > [data-testid="stVerticalBlock"] { width:100% !important; height:auto !important; min-height:0; flex:0 0 100% !important; align-items:stretch; }
        .st-key-blueprint_approval [data-testid="column"]:last-child [data-testid="stVerticalBlock"] { align-items:stretch; }
        .st-key-blueprint_approval { height:auto; min-height:0; max-height:none; padding:18px 20px 18px 24px; }
        .st-key-blueprint_approval [data-testid="stElementContainer"]:has([data-testid="stButton"]) { width:100% !important; }
        .st-key-blueprint_approval [data-testid="stButton"], .st-key-blueprint_approval [data-testid="stButton"] button { width:100% !important; max-width:none !important; }
      }
      @media(max-width:600px) {
        .st-key-blueprint_editor, .st-key-blueprint_context { padding:16px; }
        .blueprint-section-meta { margin:-16px -16px 0; padding:16px 16px 14px 20px; }
        .blueprint-context-head { margin:-16px -16px 0; padding:16px 16px 14px 20px; }
        .st-key-blueprint_approval { padding:16px 18px 16px 22px; }
      }

      /* Keep Blueprint's full page on the same workspace grid as Studio and
         Concept: one centered content width, consistent side gutters, 16px
         column gaps, and a deliberate bottom breathing space. The navigation
         and progress rail remain fixed while the content below it scrolls. */
      @media screen and (min-width:981px) {
        body:has(.st-key-blueprint_workspace_top) {
          --blueprint-overview-item-height:clamp(112px,calc(25vh - 95px),140px);
          /* Leave the same visible progress-to-panel gap as Studio while
             keeping the approval card near the viewport's bottom edge. */
          --blueprint-workbench-height:clamp(380px,58vh,660px);
        }
        /* In a browser window, leave enough room for the editor header,
           full text field, and action row so the row cannot spill into the
           following Ready to move on card. Fullscreen keeps the tighter fit. */
        html:not(.fable-app-fullscreen) body:has(.st-key-blueprint_workspace_top) {
          --blueprint-workbench-height:clamp(500px,58vh,620px);
        }
        /* Keep the complete overview visible on entry; leave the editor below
           the fold until the user scrolls or selects a section tile. */
        body:has(.st-key-blueprint_workspace_top) div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_group_seed) {
          margin-bottom:32px !important;
        }
        html:not(.fable-app-fullscreen) body:has(.st-key-blueprint_workspace_top) [data-testid="stMain"] {
          height:auto !important;
          min-height:100vh !important;
          max-height:none !important;
          padding-bottom:0 !important;
          margin-bottom:0 !important;
          overflow-x:hidden !important;
          overflow-y:auto !important;
          overscroll-behavior-y:auto !important;
        }
        html:not(.fable-app-fullscreen) body:has(.st-key-blueprint_workspace_top) [data-testid="stAppViewContainer"] {
          height:auto !important;
          min-height:100vh !important;
          max-height:none !important;
          padding-bottom:0 !important;
          margin-bottom:0 !important;
          overflow:visible !important;
        }
        html:not(.fable-app-fullscreen) body:has(.st-key-blueprint_workspace_top) [data-testid="stMainBlockContainer"],
        html:not(.fable-app-fullscreen) body:has(.st-key-blueprint_workspace_top) .block-container {
          box-sizing:border-box !important;
          width:100% !important;
          max-width:1780px !important;
          min-height:100vh !important;
          height:auto !important;
          max-height:none !important;
          padding:0 clamp(18px,2.4vw,42px) 8px !important;
          margin:0 auto !important;
          overflow:visible !important;
        }
        html:not(.fable-app-fullscreen) body:has(.st-key-blueprint_workspace_top) [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {
          padding-bottom:0 !important;
          margin-bottom:0 !important;
        }

        html.fable-app-fullscreen body:has(.st-key-blueprint_workspace_top) [data-testid="stMain"] {
          height:100vh !important;
          min-height:100vh !important;
          max-height:100vh !important;
          padding-bottom:0 !important;
          margin-bottom:0 !important;
          overflow-x:hidden !important;
          overflow-y:auto !important;
          overscroll-behavior-y:auto !important;
        }
        html.fable-app-fullscreen body:has(.st-key-blueprint_workspace_top) [data-testid="stAppViewContainer"] {
          height:100vh !important;
          min-height:100vh !important;
          max-height:100vh !important;
          padding-bottom:0 !important;
          margin-bottom:0 !important;
          overflow:hidden !important;
        }
        html.fable-app-fullscreen body:has(.st-key-blueprint_workspace_top) [data-testid="stMainBlockContainer"],
        html.fable-app-fullscreen body:has(.st-key-blueprint_workspace_top) .block-container {
          box-sizing:border-box !important;
          width:min(calc(100vw - 64px),1840px) !important;
          max-width:none !important;
          min-height:100vh !important;
          height:auto !important;
          max-height:none !important;
          padding:0 clamp(12px,.9vw,18px) 14px !important;
          margin:0 auto !important;
          overflow:visible !important;
        }
        html.fable-app-fullscreen body:has(.st-key-blueprint_workspace_top) [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {
          padding-bottom:0 !important;
          margin-bottom:0 !important;
        }

        body:has(.st-key-blueprint_workspace_top) div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_group_seed),
        body:has(.st-key-blueprint_workspace_top) div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) {
          width:100% !important;
          max-width:100% !important;
          align-items:stretch !important;
          gap:16px !important;
        }
        body:has(.st-key-blueprint_workspace_top) .st-key-blueprint_topbar,
        body:has(.st-key-blueprint_workspace_top) .st-key-blueprint_approval {
          width:100% !important;
          max-width:100% !important;
          box-sizing:border-box !important;
        }
        /* Remove the trailing Streamlit spacing after the final approval card;
           this keeps its visible bottom gutter in line with Studio. */
        body:has(.st-key-blueprint_workspace_top) .st-key-blueprint_approval {
          margin-bottom:-27px !important;
        }

        /* Fit the editing row and the approval bar beneath the fixed header.
           The Co-Author frame is synchronized to the editor's measured height
           by blueprint.py, so both panels stay aligned as the viewport changes. */
        body:has(.st-key-blueprint_workspace_top) .st-key-blueprint_editor,
        body:has(.st-key-blueprint_workspace_top) .st-key-blueprint_context {
          height:var(--blueprint-workbench-height) !important;
          min-height:var(--blueprint-workbench-height) !important;
          max-height:var(--blueprint-workbench-height) !important;
          flex:0 0 var(--blueprint-workbench-height) !important;
          box-sizing:border-box !important;
        }
        body:has(.st-key-blueprint_workspace_top) .st-key-blueprint_editor > [data-testid="stVerticalBlock"],
        body:has(.st-key-blueprint_workspace_top) .st-key-blueprint_context > [data-testid="stVerticalBlock"] {
          height:100% !important;
          min-height:0 !important;
          max-height:100% !important;
        }
        body:has(.st-key-blueprint_workspace_top) div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"]:has(.st-key-blueprint_editor),
        body:has(.st-key-blueprint_workspace_top) div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"]:has(.st-key-blueprint_context) {
          height:var(--blueprint-workbench-height) !important;
          min-height:var(--blueprint-workbench-height) !important;
          max-height:var(--blueprint-workbench-height) !important;
        }
        body:has(.st-key-blueprint_workspace_top) div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"]:has(.st-key-blueprint_editor) > [data-testid="stVerticalBlock"],
        body:has(.st-key-blueprint_workspace_top) div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) > div[data-testid="column"]:has(.st-key-blueprint_context) > [data-testid="stVerticalBlock"] {
          height:var(--blueprint-workbench-height) !important;
          min-height:var(--blueprint-workbench-height) !important;
          max-height:var(--blueprint-workbench-height) !important;
        }
        body:has(.st-key-blueprint_workspace_top) div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_context) [data-testid="stElementContainer"]:has(.st-key-blueprint_editor) {
          height:var(--blueprint-workbench-height) !important;
          min-height:var(--blueprint-workbench-height) !important;
          max-height:var(--blueprint-workbench-height) !important;
          flex:0 0 var(--blueprint-workbench-height) !important;
        }
        body:has(.st-key-blueprint_workspace_top) .st-key-blueprint_editor [data-testid="stTextArea"] textarea {
          min-height:280px !important;
        }
        /* Match the editor field and action spacing to fullscreen while
           keeping the overall workbench sized for the browser viewport. */
        html:not(.fable-app-fullscreen) body:has(.st-key-blueprint_workspace_top) .st-key-blueprint_editor > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has([data-testid="stTextArea"]) {
          flex:0 0 280px !important;
          min-height:280px !important;
        }
        html:not(.fable-app-fullscreen) body:has(.st-key-blueprint_workspace_top) .st-key-blueprint_editor [data-testid="stTextArea"] {
          box-sizing:border-box !important;
          flex:0 0 280px !important;
          height:280px !important;
          min-height:280px !important;
          max-height:280px !important;
        }
        html:not(.fable-app-fullscreen) body:has(.st-key-blueprint_workspace_top) .st-key-blueprint_editor [data-testid="stTextArea"] textarea {
          box-sizing:border-box !important;
          height:280px !important;
          min-height:280px !important;
          max-height:280px !important;
        }
        html:not(.fable-app-fullscreen) body:has(.st-key-blueprint_workspace_top) .st-key-blueprint_editor [data-testid="stHorizontalBlock"]:has(.st-key-blueprint_overview_action) {
          transform:translateY(11px) !important;
        }
      }



/* Geometry shared by the Concept, Blueprint and Studio workspaces. */
:root {
    --fable-stage-content-top: 230px;
    --fable-stage-side-gap: clamp(16px, 2.93vw, 45px);
    --fable-stage-bottom-gap: 21px;
    --fable-stage-width: min(calc(100vw - 2 * var(--fable-stage-side-gap)), 1840px);
}

.st-key-concept_workspace_top,
.st-key-blueprint_workspace_top,
.st-key-studio_workspace_top {
    position: fixed !important;
    inset: 0 0 auto !important;
    z-index: 1000000 !important;
    width: 100vw !important;
    height: 190px !important;
    min-height: 190px !important;
    max-height: 190px !important;
    padding: 28px clamp(24px, 4vw, 64px) 14px !important;
    box-sizing: border-box !important;
    background: #080b11;
}

/* Remove only the wrappers that directly own a floating control or header.
   Keep the content wrapper in flow during Streamlit page transitions. */
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlockBorderWrapper"]:has(
    > :is(.st-key-app_layout_preload, .st-key-app_fullscreen_control, .st-key-app_refresh_button_system,
          .st-key-blueprint_workspace_top, .st-key-studio_workspace_top),
    > div > :is(.st-key-app_layout_preload, .st-key-app_fullscreen_control, .st-key-app_refresh_button_system,
                .st-key-blueprint_workspace_top, .st-key-studio_workspace_top)
) {
    position: absolute !important;
    inset: 0 0 auto;
    height: 0;
    overflow: visible;
}

.st-key-app_layout_preload,
.st-key-app_refresh_button_system {
    position: fixed !important;
    inset: 0 auto auto 0;
    width: 1px;
    height: 0;
    overflow: hidden;
}

body:has(:is(.st-key-blueprint_workspace_top, .st-key-studio_workspace_top, .st-key-concept_workspace_top)) [data-testid="stMain"] {
    scrollbar-gutter: stable both-edges !important;
}

html:has(:is(.st-key-blueprint_workspace_top, .st-key-studio_workspace_top, .st-key-concept_workspace_top)),
body:has(:is(.st-key-blueprint_workspace_top, .st-key-studio_workspace_top, .st-key-concept_workspace_top)) {
    scrollbar-gutter: auto !important;
}

html:root body:has(.st-key-blueprint_overview) [data-testid="stMainBlockContainer"][data-testid],
html:root body:has(.st-key-studio_workspace) [data-testid="stMainBlockContainer"][data-testid] {
    box-sizing: border-box !important;
    width: var(--fable-stage-width) !important;
    max-width: none !important;
    margin-inline: auto !important;
    padding: var(--fable-stage-content-top) 0 var(--fable-stage-bottom-gap) !important;
}

body:has(.st-key-blueprint_overview) .st-key-blueprint_topbar,
body:has(.st-key-studio_workspace) .st-key-studio_workspace {
    margin-top: 0 !important;
}

body:has(.st-key-studio_workspace) .st-key-studio_workspace {
    max-width: none !important;
}

.st-key-blueprint_overview {
    --blueprint-overview-item-height: 112px;
    width: 100%;
    min-width: 0;
}

.st-key-blueprint_overview .st-key-blueprint_topbar {
    flex-shrink: 0;
}

body:has(.st-key-blueprint_overview) .st-key-blueprint_approval {
    margin-bottom: 0 !important;
}

html:root body:has(.st-key-blueprint_overview) [data-testid="stMainBlockContainer"][data-testid] {
    padding-bottom: 0 !important;
}

.st-key-blueprint_approval {
    scroll-margin-bottom: var(--fable-stage-bottom-gap);
}

[data-testid="stVerticalBlockBorderWrapper"]:has(> div > .st-key-blueprint_approval) {
    padding-bottom: var(--fable-stage-bottom-gap);
}

/* Scope Concept's layout-only siblings to its active page. */
body:has(.st-key-concept_workspace_top):not(.fable-blueprint-transition):not(:has(.st-key-blueprint_workspace_top, .st-key-studio_workspace_top))
    [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] >
    :has(~ [data-testid="stVerticalBlockBorderWrapper"] > div > .st-key-concept_workspace):not(.st-key-app_refresh_button),
body:has(.st-key-concept_workspace_top):not(.fable-blueprint-transition):not(:has(.st-key-blueprint_workspace_top, .st-key-studio_workspace_top))
    [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlockBorderWrapper"]:has(> div > .st-key-concept_workspace)
    ~ :is([data-testid="stElementContainer"], [data-testid="stVerticalBlockBorderWrapper"]) {
    position: absolute !important;
}

.st-key-concept_workspace[data-testid] > [data-testid="stVerticalBlock"] {
    gap: 0 !important;
}

html:not(.fable-app-fullscreen) body:has(.st-key-concept_workspace_top) .st-key-concept_workspace {
    width: var(--fable-stage-width) !important;
    margin-inline: auto !important;
    padding-inline: 0 !important;
}

@media (max-width: 980px) {
    body:has(.st-key-concept_workspace_top) .st-key-concept_workspace[data-testid] {
        width: var(--fable-stage-width) !important;
        margin-inline: auto !important;
        padding-inline: 0 !important;
    }
}

/* Blueprint's layout scripts follow the approval card and render no UI. */
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlockBorderWrapper"]:has(
    > div > :is(.st-key-blueprint_coauthor_height_helper, .st-key-blueprint_render_ready_helper,
                .st-key-blueprint_overview_scroll_helper, .st-key-blueprint_scroll_helper,
                .st-key-blueprint_studio_scroll_helper, .st-key-blueprint_view_scroll_helper, .st-key-blueprint_page_scroll_reset)
),
body:has(.st-key-blueprint_overview) [data-testid="stMainBlockContainer"]
    [data-testid="stVerticalBlockBorderWrapper"]:has(> div > .st-key-blueprint_edit_view)
    ~ [data-testid="stElementContainer"]:has(iframe[height="0"]) {
    position: absolute !important;
}

/* Both Blueprint sections start at the shared stage inset when scrolled into view. */
body:has(.st-key-blueprint_edit_view) [data-testid="stMain"] {
    scroll-padding-top: var(--fable-stage-content-top);
}

.st-key-blueprint_overview,
.st-key-blueprint_edit_view {
    scroll-snap-align: start;
}

.st-key-blueprint_edit_view {
    box-sizing: border-box;
    width: 100%;
    min-width: 0;
    padding-bottom: var(--fable-stage-bottom-gap);
}

/* The root already adds 16px. Use 48px in total so the last preview card
   clears the area below the fixed header when the editor is aligned. */
.st-key-blueprint_edit_view {
    margin-top: 32px;
}

.st-key-blueprint_edit_view [data-testid="stVerticalBlockBorderWrapper"]:has(> div > .st-key-blueprint_approval) {
    padding-bottom: 0;
}

@media (min-width: 1281px) and (min-height: 800px) {
    body:has(.st-key-blueprint_edit_view) [data-testid="stMain"] {
        scroll-snap-type: y proximity;
    }

    .st-key-blueprint_edit_view {
        --blueprint-approval-min-height: 98px;
        --blueprint-workbench-height: calc(
            100dvh - var(--fable-stage-content-top) - var(--fable-stage-bottom-gap)
            - var(--blueprint-approval-min-height) - 16px
        );
    }

    .st-key-blueprint_edit_view .st-key-blueprint_approval {
        min-height: var(--blueprint-approval-min-height);
    }
}

/* The overview fills the first viewport. The section editor stays below it. */
@media (min-width: 981px) {
    .st-key-blueprint_overview {
        min-height: calc(100dvh - var(--fable-stage-content-top) - var(--fable-stage-bottom-gap));
    }

    .st-key-blueprint_overview[data-testid="stVerticalBlock"] {
        display: flex;
        flex-direction: column;
    }

    body:has(.st-key-blueprint_overview) .st-key-blueprint_overview [data-testid="stHorizontalBlock"]:has(.st-key-blueprint_group_seed) {
        flex: 1 0 auto;
        margin-bottom: 0 !important;
    }

    .st-key-blueprint_overview [data-testid="stHorizontalBlock"]:has(.st-key-blueprint_group_seed)
        > :is([data-testid="stColumn"], [data-testid="column"]) {
        display: grid !important;
        grid-template-columns: minmax(0, 1fr);
        grid-template-rows: minmax(0, 1fr);
        min-width: 0;
        align-items: stretch !important;
    }

    .st-key-blueprint_overview :is([data-testid="stColumn"], [data-testid="column"]) :is(
        [data-testid="stVerticalBlock"]:has(> [data-testid="stVerticalBlockBorderWrapper"] > div > [class*="st-key-blueprint_group_"]),
        div:has(> [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] > div > [class*="st-key-blueprint_group_"]),
        div:has(> [class*="st-key-blueprint_group_"]),
        [data-testid="stVerticalBlockBorderWrapper"]:has(> div > [class*="st-key-blueprint_group_"])
    ) {
        width: 100%;
        height: 100%;
    }

    :is(.st-key-blueprint_group_seed, .st-key-blueprint_group_world, .st-key-blueprint_group_arc),
    :is(.st-key-blueprint_group_seed, .st-key-blueprint_group_world, .st-key-blueprint_group_arc) > [data-testid="stVerticalBlock"] {
        height: 100%;
    }

    :is(.st-key-blueprint_group_seed, .st-key-blueprint_group_world, .st-key-blueprint_group_arc)
        [data-testid="stVerticalBlockBorderWrapper"]:has([class*="st-key-blueprint_item_"]) {
        flex: 1 0 var(--blueprint-overview-item-height);
    }

    .st-key-blueprint_overview [data-testid="stVerticalBlockBorderWrapper"]:has(> div > [class*="st-key-blueprint_item_"]) > div,
    .st-key-blueprint_overview [class*="st-key-blueprint_item_"],
    .st-key-blueprint_overview [class*="st-key-blueprint_item_"] [data-testid="stElementContainer"]:has(button),
    .st-key-blueprint_overview [class*="st-key-blueprint_item_"] [data-testid="stButton"],
    .st-key-blueprint_overview [class*="st-key-blueprint_item_"] [data-testid="stButton"] button {
        height: 100%;
    }
}

/* Journey's Coming Soon card remains clickable for its explanatory popup. */
.journey-coming-soon,
.journey-coming-soon * {
    cursor: pointer !important;
}

</style>
""")

st.html(
    "<style>"
    + gold_frame_corner_css((".st-key-blueprint_topbar",), inner_radius=12)
    + gold_frame_corner_css(
        (
            ".st-key-blueprint_group_seed",
            ".st-key-blueprint_group_world",
            ".st-key-blueprint_group_arc",
        ),
        inner_radius=11,
    )
    + gold_frame_corner_css(
        (
            ".st-key-blueprint_editor",
            ".st-key-blueprint_context",
            ".st-key-blueprint_approval",
        ),
        inner_radius=12,
    )
    + ".blueprint-group-head::before, .blueprint-group-head::after, "
    + ".blueprint-section-meta::before, .blueprint-section-meta::after, "
    + ".blueprint-context-head::before, .blueprint-context-head::after "
    + "{ content:none !important; }"
    + "</style>"
)


# PRELOAD BLUEPRINT LAYOUT RULES BEFORE THE FIRST CONCEPT -> BLUEPRINT RERUN.
# The handler is installed while Concept is visible and injects structural CSS
# on pointerdown, before Streamlit starts replacing the current page.
BLUEPRINT_LAYOUT_PRELOAD_HTML = r"""
<!DOCTYPE html>
<html>
<body>
<script>
(() => {
    const appDocument = window.parent.document;
    const buttonSelector = (
        ".st-key-concept_workspace " +
        ".st-key-concept_blueprint_action button"
    );
    const styleId = "fable-blueprint-layout-preload";
    const layoutCss = `
      body.fable-blueprint-transition [data-testid="stMainBlockContainer"],
      body.fable-blueprint-transition .block-container,
      body:has(.st-key-blueprint_workspace_top) [data-testid="stMainBlockContainer"],
      body:has(.st-key-blueprint_workspace_top) .block-container {
          padding-top: 0 !important;
          padding-bottom: 0 !important;
      }

      /*
       * Streamlit reuses the first page-level vertical block when switching
       * from Concept to Blueprint. Keep the outgoing Concept root at the
       * incoming Blueprint header geometry while the transition overlay is
       * active, so removing Concept's page-local CSS cannot move that node
       * before its class changes to st-key-blueprint_workspace_top.
       */
      body.fable-blueprint-transition .st-key-concept_workspace {
          position: fixed !important;
          z-index: 1000000 !important;
          top: 0 !important;
          left: 0 !important;
          right: 0 !important;
          width: 100vw !important;
          height: 190px !important;
          min-height: 190px !important;
          max-height: 190px !important;
          padding: 28px clamp(24px, 4vw, 64px) 14px !important;
          box-sizing: border-box !important;
          overflow: visible !important;
          background: #080b11 !important;
      }

      body.fable-blueprint-transition .st-key-concept_workspace > [data-testid="stVerticalBlock"] {
          gap: 0 !important;
          overflow: visible !important;
      }

      body.fable-blueprint-transition .st-key-concept_workspace [data-testid="stElementContainer"] {
          overflow: visible !important;
      }

      .st-key-blueprint_workspace_top {
          position: fixed !important;
          z-index: 1000000 !important;
          top: 0 !important;
          left: 0 !important;
          right: 0 !important;
          width: 100vw !important;
          height: 190px !important;
          min-height: 190px !important;
          max-height: 190px !important;
          padding: 28px clamp(24px, 4vw, 64px) 14px !important;
          box-sizing: border-box !important;
          overflow: visible !important;
          background: #080b11 !important;
      }

      .st-key-blueprint_workspace_top > [data-testid="stVerticalBlock"] {
          gap: 0 !important;
          overflow: visible !important;
      }

      .st-key-blueprint_workspace_top [data-testid="stElementContainer"] {
          overflow: visible !important;
      }

      .st-key-blueprint_workspace_top .app-navigation-spacer {
          height: 40px !important;
      }

      .st-key-blueprint_topbar {
          margin-top: var(--fable-workspace-content-offset, 140px) !important;
          scroll-margin-top: 205px !important;
      }
    `;

    const preloadBlueprintLayout = (event) => {
        if (event.type === "keydown" && !["Enter", " "].includes(event.key)) {
            return;
        }

        const button = event.target?.closest?.(buttonSelector);
        if (!button || button.disabled) return;

        let style = appDocument.getElementById(styleId);
        if (!style) {
            style = appDocument.createElement("style");
            style.id = styleId;
            appDocument.head.appendChild(style);
        }

        style.textContent = layoutCss;
        appDocument.documentElement.dataset.blueprintLayoutPreloaded = "true";

    };

    const acceptButtonSelector = (
        ".st-key-blueprint_editor " +
        "[class*=\"st-key-blueprint_accept_action_\"] button"
    );
    const acceptAllButtonSelector = ".st-key-blueprint_approve_all button";
    const sectionTileButtonSelector = "[class*=\"st-key-blueprint_item_\"] button";
    const transitionOverlayId = "fable-blueprint-transition-overlay";
    const transitionStyleId = "fable-blueprint-transition-style";
    const firstInteractionFlag = "blueprintFirstInteractionOverlayUsed";

    // Keep this flag for the lifetime of the current browser document.
    // Streamlit reruns and returning to Blueprint must not re-arm the overlay.
    if (appDocument.documentElement.dataset[firstInteractionFlag] === undefined) {
        appDocument.documentElement.dataset[firstInteractionFlag] = "false";
    }

    const ensureTransitionStyle = () => {
        let style = appDocument.getElementById(transitionStyleId);
        if (!style) {
            style = appDocument.createElement("style");
            style.id = transitionStyleId;
            appDocument.head.appendChild(style);
        }

        // Refresh the persistent style node after Streamlit hot reloads so
        // new fallback rules are not skipped because an older node exists.
        style.textContent = `
          #${transitionOverlayId} {
            position: fixed;
            inset: 0;
            z-index: 1000002;
            display: flex;
            align-items: center;
            justify-content: center;
            box-sizing: border-box;
            background: #080b11;
            pointer-events: auto;
          }
          #${transitionOverlayId} {
            animation: fable-blueprint-overlay-fail-safe 6s linear forwards;
          }
          @keyframes fable-blueprint-overlay-fail-safe {
            0%, 99% {
              opacity: 1;
              visibility: visible;
              pointer-events: auto;
            }
            100% {
              opacity: 0;
              visibility: hidden;
              pointer-events: none;
            }
          }
          #${transitionOverlayId} .blueprint-transition-pill {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 9px;
            box-sizing: border-box;
            width: max-content;
            max-width: calc(100vw - 32px);
            padding: 8px 14px;
            border: 1px solid rgba(214,183,126,.4);
            border-radius: 999px;
            background: rgba(12,16,23,.96);
            box-shadow: 0 4px 15px rgba(0,0,0,.2);
            color: #E0D6C4;
          }
          #${transitionOverlayId} .blueprint-transition-ring {
            box-sizing: content-box;
            flex: 0 0 14px;
            width: 14px;
            height: 14px;
            border: 2px solid rgba(214,183,126,.25);
            border-top-color: #D6B77E;
            border-right-color: #D6B77E;
            border-radius: 50%;
            animation: fable-blueprint-transition-spin .8s linear infinite;
          }
          #${transitionOverlayId} .blueprint-transition-label {
            color: #F1E6D2;
            font: 12px/18px Georgia, serif;
            white-space: nowrap;
          }
          @keyframes fable-blueprint-transition-spin {
            to { transform: rotate(360deg); }
          }
          body.fable-blueprint-transition .st-key-app_nav_home,
          body.fable-blueprint-transition .st-key-app_nav_back {
            display: none !important;
          }
          body.fable-blueprint-transition [data-testid=\"stSpinner\"] {
            display: none !important;
          }
        `;
    };

    const beginBlueprintUpdateTransition = (event) => {
        const button = event.target?.closest?.("button");
        if (!button || button.disabled) return;

        const singleAcceptAction = button.matches(acceptButtonSelector);
        const acceptAllAction = button.matches(acceptAllButtonSelector);
        const sectionTileAction = button.matches(sectionTileButtonSelector);

        if (!singleAcceptAction && !acceptAllAction && !sectionTileAction) {
            return;
        }

        if (singleAcceptAction) {
            const action = button.closest(
                '[class*="st-key-blueprint_accept_action_"]'
            );
            if (action?.querySelector(".blueprint-accept-state-marker--locked")) {
                return;
            }
        }

        // The transition overlay is needed only for the first interactive
        // Blueprint update in this browser session. Later clicks must run
        // normally, without another blocking overlay.
        if (appDocument.documentElement.dataset[firstInteractionFlag] === "true") {
            return;
        }

        // The overlay itself prevents duplicate actions while the first rerun starts.
        if (appDocument.getElementById(transitionOverlayId)) return;

        appDocument.documentElement.dataset[firstInteractionFlag] = "true";

        ensureTransitionStyle();

        const overlay = appDocument.createElement("div");
        overlay.id = transitionOverlayId;
        overlay.setAttribute("role", "status");
        overlay.setAttribute("aria-live", "polite");

        const label = acceptAllAction
            ? "Approving your Story Blueprint..."
            : sectionTileAction
                ? "Opening Blueprint section..."
                : "Updating your Story Blueprint...";

        overlay.innerHTML = `
          <div class="blueprint-transition-pill">
            <span class="blueprint-transition-ring" aria-hidden="true"></span>
            <span class="blueprint-transition-label">${label}</span>
          </div>
        `;

        // The overlay blocks the page by itself. Do not set the global
        // transition class here: it also hides navigation and changes the
        // main layout, and would remain if this iframe is replaced mid-rerun.
        appDocument.body.appendChild(overlay);

        // Release the one-time overlay from this persistent parent-document
        // handler. Do not depend on a components.html iframe being recreated
        // by Streamlit during the rerun.
        // Observe from documentElement, not stMainBlockContainer. A full
        // Streamlit rerun (especially ACCEPT ALL, which calls st.rerun()) can
        // replace the entire main block; an observer attached to the old node
        // would then stop receiving the mutations that signal completion.
        const observerRoot = appDocument.documentElement;
        const startedAt = appWindow.performance.now();
        let mutationSeen = false;
        let mutationObserver = null;
        let previousSignature = null;
        let stableSince = null;
        let monitorTimer = null;

        const requiredLayoutSelectors = [
            ".st-key-blueprint_workspace_top",
            ".st-key-blueprint_topbar",
            ".st-key-blueprint_group_seed",
            ".st-key-blueprint_group_world",
            ".st-key-blueprint_group_arc",
            ".st-key-blueprint_item_title",
            ".st-key-blueprint_item_synopsis",
            ".st-key-blueprint_item_genre",
            ".st-key-blueprint_item_world",
            ".st-key-blueprint_item_main_characters",
            ".st-key-blueprint_item_atmosphere",
            ".st-key-blueprint_item_main_conflict",
            ".st-key-blueprint_item_plot_outline",
            ".st-key-blueprint_item_story_direction",
            ".st-key-blueprint_editor",
            ".st-key-blueprint_context",
            ".st-key-blueprint_context .blueprint-source",
            ".st-key-blueprint_editor textarea",
            ".st-key-blueprint_approval"
        ];

        const removeUpdateOverlay = () => {
            if (monitorTimer !== null) {
                appWindow.clearTimeout(monitorTimer);
                monitorTimer = null;
            }
            if (mutationObserver) {
                mutationObserver.disconnect();
                mutationObserver = null;
            }
            const currentOverlay = appDocument.getElementById(
                transitionOverlayId
            );
            if (currentOverlay) currentOverlay.remove();
            appDocument.body.classList.remove("fable-blueprint-transition");
        };

        const getStableLayoutSignature = () => {
            const elements = requiredLayoutSelectors.map((selector) =>
                appDocument.querySelector(selector)
            );
            if (elements.some((element) => !element)) return null;

            const measurements = elements.map((element) => {
                const rect = element.getBoundingClientRect();
                if (rect.width <= 0 || rect.height <= 0) return null;
                return [
                    rect.top,
                    rect.left,
                    rect.width,
                    rect.height,
                    element.scrollHeight
                ].map((value) => Math.round(value * 10) / 10);
            });

            if (measurements.some((measurement) => measurement === null)) {
                return null;
            }

            const main = appDocument.querySelector('[data-testid="stMain"]');
            measurements.push([
                main ? main.scrollTop : null,
                main ? main.scrollHeight : null,
                main ? main.clientHeight : null
            ]);
            return JSON.stringify(measurements);
        };

        if (observerRoot && appWindow.MutationObserver) {
            mutationObserver = new appWindow.MutationObserver((records) => {
                // Ignore changes belonging only to the overlay itself. All
                // application changes, including replacement of stMainBlock,
                // are observed from the persistent document root.
                const hasApplicationMutation = records.some((record) => {
                    if (record.target === appDocument.body &&
                        record.type === "attributes" &&
                        record.attributeName === "class") {
                        return false;
                    }
                    if (record.target === overlay || overlay.contains(record.target)) {
                        return false;
                    }
                    const changedNodes = [
                        ...Array.from(record.addedNodes || []),
                        ...Array.from(record.removedNodes || [])
                    ];
                    if (changedNodes.length && changedNodes.every((node) =>
                        node === overlay || (node.nodeType === 1 && node.contains?.(overlay))
                    )) {
                        return false;
                    }
                    return true;
                });
                if (hasApplicationMutation) mutationSeen = true;
            });
            mutationObserver.observe(observerRoot, {
                childList: true,
                subtree: true,
                attributes: true,
                characterData: true
            });
        }

        const monitorUpdateCompletion = () => {
            const now = appWindow.performance.now();
            const elapsed = now - startedAt;

            // Hard safety release: an update must never leave the app covered
            // indefinitely if Streamlit fails to emit a DOM mutation.
            if (elapsed >= 10000) {
                console.warn(
                    "[FABLE_BLUEPRINT_TRANSITION] Releasing overlay after 10-second safety timeout."
                );
                removeUpdateOverlay();
                return;
            }

            if (mutationSeen) {
                const signature = getStableLayoutSignature();

                if (signature === null) {
                    previousSignature = null;
                    stableSince = null;
                } else if (signature === previousSignature) {
                    if (stableSince === null) stableSince = now;
                    if (now - stableSince >= 500 && elapsed >= 650) {
                        removeUpdateOverlay();
                        return;
                    }
                } else {
                    previousSignature = signature;
                    stableSince = now;
                }
            }

            monitorTimer = appWindow.setTimeout(
                monitorUpdateCompletion,
                80
            );
        };

        monitorTimer = appWindow.setTimeout(monitorUpdateCompletion, 80);
    };

    const previousHandler = appDocument.__fableBlueprintLayoutPreloadHandler;
    if (previousHandler) {
        ["pointerdown", "click", "keydown"].forEach((eventName) => {
            appDocument.removeEventListener(eventName, previousHandler, true);
        });
    }

    const previousUpdateHandler = appDocument.__fableBlueprintUpdateTransitionHandler;
    if (previousUpdateHandler) {
        appDocument.removeEventListener("click", previousUpdateHandler, true);
    }

    // Remove the previous one-action handler when the app hot-reloads.
    const previousAcceptHandler = appDocument.__fableBlueprintFirstAcceptHandler;
    if (previousAcceptHandler) {
        appDocument.removeEventListener("click", previousAcceptHandler, true);
    }

    appDocument.__fableBlueprintLayoutPreloadHandler = preloadBlueprintLayout;
    appDocument.__fableBlueprintUpdateTransitionHandler = beginBlueprintUpdateTransition;
    appDocument.addEventListener("pointerdown", preloadBlueprintLayout, true);
    appDocument.addEventListener("click", preloadBlueprintLayout, true);
    appDocument.addEventListener("keydown", preloadBlueprintLayout, true);
    appDocument.addEventListener("click", beginBlueprintUpdateTransition, true);
})();
</script>
</body>
</html>
"""

with st.container(key="app_layout_preload"):
    components.html(
        BLUEPRINT_LAYOUT_PRELOAD_HTML,
        width=1,
        height=0,
        scrolling=False,
    )


# FULLSCREEN BUTTON

FULLSCREEN_HTML = """
<!DOCTYPE html>
<html>
<head>

<style>

html, body {
    margin: 0;
    padding: 0;
    background: transparent;
    overflow: hidden;
}

body {
    box-sizing: border-box;
    padding-top: 2px;
}

/* Shared Fable button styles are injected into this iframe. */

</style>

</head>

<body>

<button id="fullscreen_button" class="fable-button fable-button--gold fable-button--icon" aria-label="Enter full screen">
    <span class="fable-button__label">⛶</span>
</button>

<script>

const parentDocument = window.parent.document;
const button = document.getElementById("fullscreen_button");

const fullscreenControl = parentDocument.querySelector(
    ".st-key-app_fullscreen_control"
);


function updateButton() {

    const fullscreenActive = Boolean(
        parentDocument.fullscreenElement
    );

    parentDocument.documentElement.classList.toggle(
        "fable-app-fullscreen",
        fullscreenActive
    );

    if (fullscreenActive) {

        button.querySelector(".fable-button__label").textContent = "×";
        button.setAttribute("aria-label", "Exit full screen");

        fullscreenControl.dataset.tooltip = "Exit full screen";

    } else {

        button.querySelector(".fable-button__label").textContent = "⛶";
        button.setAttribute("aria-label", "Enter full screen");

        fullscreenControl.dataset.tooltip = "Enter full screen";

    }

}


button.addEventListener("click", async function () {

    try {

        if (parentDocument.fullscreenElement) {

            await parentDocument.exitFullscreen();

        } else {

            await parentDocument.documentElement.requestFullscreen();

        }

    } catch (error) {

        fullscreenControl.dataset.tooltip = (
            "Fullscreen unavailable. Use F11."
        );

    }

});


parentDocument.addEventListener(
    "fullscreenchange",
    updateButton
);

updateButton();

</script>

</body>
</html>
"""

FULLSCREEN_HTML = FULLSCREEN_HTML.replace(
    "<style>",
    "<style>\n" + BUTTON_STYLES,
    1,
)




with st.container(key="app_fullscreen_control"):

    components.html(
        FULLSCREEN_HTML,
        width=48,
        height=48,
        scrolling=False,
    )


# REFRESH BUTTON

st.button(
    "↻",
    key="app_refresh_button",
)

BLUEPRINT_TILE_KEYS = (
    "title",
    "synopsis",
    "genre",
    "world",
    "main_characters",
    "atmosphere",
    "main_conflict",
    "plot_outline",
    "story_direction",
)

blueprint_tile_targets = [
    {
        "selector": (
            f".st-key-blueprint_item_{section_name} "
            '[data-testid="stButton"] button'
        ),
        "variant": BUTTON_TILE,
        "moving_light": False,
        "selected_when": (
            f'.st-key-blueprint_item_{section_name}:has('
            'button[kind="primary"])'
        ),
    }
    for section_name in BLUEPRINT_TILE_KEYS
]

# The Blueprint workflow actions share the global button system.
# The final approval action keeps its dedicated red active/inactive palette.
blueprint_action_targets = [
    {
        "selector": ".st-key-blueprint_studio_action [data-testid='stButton'] button",
        "variant": BUTTON_GOLD_MOVING,
    },
    {
        "selector": ".st-key-blueprint_studio_action .blueprint-locked-action",
        "variant": BUTTON_INACTIVE,
        "moving_light": False,
    },
    {
        "selector": ".st-key-blueprint_save_action [data-testid='stButton'] button",
        "variant": BUTTON_GOLD_MOVING,
    },
    {
        "selector": ".st-key-blueprint_save_action .blueprint-locked-action",
        "variant": BUTTON_INACTIVE,
        "moving_light": False,
    },
    {
        "selector": ".st-key-blueprint_overview_action [data-testid='stButton'] button",
        "variant": BUTTON_GOLD,
        "moving_light": False,
    },
    {
        "selector": ".st-key-blueprint_editor [class*='st-key-blueprint_accept_action_'] [data-testid='stButton'] button",
        "variant": BUTTON_GOLD_MOVING,
        "inactive_when": (
            ".st-key-blueprint_editor [class*='st-key-blueprint_accept_action_'] "
            ".blueprint-accept-state-marker--locked"
        ),
        "active_selector": (
            ".st-key-blueprint_editor [class*='st-key-blueprint_accept_action_'] "
            ".blueprint-accept-state-marker--ready"
        ),
        "inactive_style_selector": (
            ".st-key-blueprint_editor "
            "[class*='st-key-blueprint_accept_action_']:has("
            ".blueprint-accept-state-marker--locked) "
            "[data-testid='stButton'] button"
        ),
    },
    {
        "selector": ".st-key-blueprint_approve_all [data-testid='stButton'] button",
        "variant": BUTTON_BLUEPRINT_RED,
        "moving_light": True,
    },
    {
        "selector": ".st-key-blueprint_approval .blueprint-approval-inactive-action",
        "variant": BUTTON_BLUEPRINT_RED_INACTIVE,
        "moving_light": False,
    },
]

render_button_system(
    [
        {
            "selector": ".st-key-app_refresh_button button",
            "variant": BUTTON_GOLD,
            "icon": True,
            "moving_light": False,
        },
        *blueprint_tile_targets,
        *blueprint_action_targets,
    ],
    helper_key="app_refresh_button_system",
)


# APPLICATION CONFIGURATION

LOCAL_USER_ID = "local_dev_user"


@st.cache_resource
def get_services():
    return create_services()


services = get_services()


# NAVIGATION

if "current_page" not in st.session_state:
    st.session_state["current_page"] = "home"


current_page = st.session_state["current_page"]
previous_rendered_page = st.session_state.get("_fable_last_rendered_page")

if current_page == "home":
    render_home()

elif current_page == "journey":
    render_journey()

elif current_page == "concept":
    render_concept(
        services=services,
        user_id=LOCAL_USER_ID,
    )

elif current_page == "blueprint":
    scroll_reset_token = st.session_state.pop(
        "blueprint_scroll_reset_token",
        None,
    )
    reset_blueprint_scroll = (
        scroll_reset_token is not None
        or previous_rendered_page != "blueprint"
    )

    render_blueprint(
        services=services,
        user_id=LOCAL_USER_ID,
    )

    if reset_blueprint_scroll:
        reset_render_id = st.session_state.get(
            "_fable_blueprint_reset_render_id", 0
        ) + 1
        st.session_state["_fable_blueprint_reset_render_id"] = reset_render_id
        components.html(
            r"""
            <script>
            (() => {
              const appWindow = window.parent;
              const appDocument = appWindow.document;
              const resetRenderId = __RESET_RENDER_ID__;
              appDocument.documentElement.dataset.blueprintScrollReset =
                String(resetRenderId);

              const hasBlueprint = () =>
                appDocument.querySelector('.st-key-blueprint_topbar') !== null;

              const nodeLabel = (element) => {
                if (!element) return String(element);
                if (element === appDocument) return 'document';
                const tag = element.tagName
                  ? element.tagName.toLowerCase()
                  : 'node';
                const id = element.id ? '#' + element.id : '';
                const testId = element.getAttribute
                  ? element.getAttribute('data-testid')
                  : '';
                const classes = typeof element.className === 'string'
                  ? element.className.trim().split(/\s+/).slice(0, 3).join('.')
                  : '';
                return tag + id + (classes ? '.' + classes : '') +
                  (testId ? '[data-testid=' + testId + ']' : '');
              };

              const layoutState = () => {
                const topbar = appDocument.querySelector(
                  '.st-key-blueprint_topbar'
                );
                const fixedHeader = appDocument.querySelector(
                  '.st-key-blueprint_workspace_top'
                );
                const topbarRect = topbar
                  ? topbar.getBoundingClientRect()
                  : null;
                const fixedRect = fixedHeader
                  ? fixedHeader.getBoundingClientRect()
                  : null;
                const scrollChain = [];
                let node = topbar;

                while (node) {
                  if (
                    node.scrollHeight > node.clientHeight + 1 ||
                    node.scrollTop !== 0
                  ) {
                    scrollChain.push({
                      node: nodeLabel(node),
                      top: node.scrollTop,
                      clientHeight: node.clientHeight,
                      scrollHeight: node.scrollHeight,
                    });
                  }
                  node = node.parentElement;
                }

                return {
                  windowY: appWindow.scrollY,
                  documentTop: appDocument.scrollingElement
                    ? appDocument.scrollingElement.scrollTop
                    : null,
                  topbarTop: topbarRect ? Math.round(topbarRect.top) : null,
                  topbarBottom: topbarRect ? Math.round(topbarRect.bottom) : null,
                  fixedHeaderBottom: fixedRect
                    ? Math.round(fixedRect.bottom)
                    : null,
                  topbarCovered: Boolean(
                    topbarRect &&
                    fixedRect &&
                    topbarRect.top < fixedRect.bottom
                  ),
                  activeElement: nodeLabel(appDocument.activeElement),
                  scrollChain,
                };
              };

              const trace = (eventName, details = {}) => {
                if (!hasBlueprint()) return;

                const entry = {
                  at: new Date().toISOString(),
                  event: eventName,
                  details,
                  layout: layoutState(),
                };
                const log = appWindow.__fableScrollTraceLog || [];
                log.push(entry);
                if (log.length > 250) log.splice(0, log.length - 250);
                appWindow.__fableScrollTraceLog = log;
                console.warn('[FABLE_SCROLL_TRACE]', entry);
              };

              if (!appWindow.__fableScrollTraceInstalled) {
                appWindow.__fableScrollTraceInstalled = true;

                const elementPrototype = appWindow.Element.prototype;
                const originalScrollIntoView =
                  elementPrototype.scrollIntoView;
                if (typeof originalScrollIntoView === 'function') {
                  elementPrototype.scrollIntoView = function (...args) {
                    trace('Element.scrollIntoView', {
                      target: nodeLabel(this),
                      args,
                      stack: new Error().stack,
                    });
                    return originalScrollIntoView.apply(this, args);
                  };
                }

                const originalElementScrollTo = elementPrototype.scrollTo;
                if (typeof originalElementScrollTo === 'function') {
                  elementPrototype.scrollTo = function (...args) {
                    trace('Element.scrollTo', {
                      target: nodeLabel(this),
                      args,
                      stack: new Error().stack,
                    });
                    return originalElementScrollTo.apply(this, args);
                  };
                }

                const originalWindowScrollTo = appWindow.scrollTo;
                appWindow.scrollTo = function (...args) {
                  trace('window.scrollTo', {
                    args,
                    stack: new Error().stack,
                  });
                  return originalWindowScrollTo.apply(this, args);
                };

                let scrollTopOwner = elementPrototype;
                let scrollTopDescriptor;
                while (scrollTopOwner && !scrollTopDescriptor) {
                  scrollTopDescriptor = Object.getOwnPropertyDescriptor(
                    scrollTopOwner,
                    'scrollTop'
                  );
                  if (!scrollTopDescriptor) {
                    scrollTopOwner = Object.getPrototypeOf(scrollTopOwner);
                  }
                }

                if (
                  scrollTopOwner &&
                  scrollTopDescriptor &&
                  scrollTopDescriptor.configurable &&
                  scrollTopDescriptor.get &&
                  scrollTopDescriptor.set
                ) {
                  const nativeScrollTop = scrollTopDescriptor;
                  Object.defineProperty(scrollTopOwner, 'scrollTop', {
                    configurable: true,
                    enumerable: nativeScrollTop.enumerable,
                    get() {
                      return nativeScrollTop.get.call(this);
                    },
                    set(value) {
                      const before = nativeScrollTop.get.call(this);
                      if (before !== Number(value)) {
                        trace('scrollTop assignment', {
                          target: nodeLabel(this),
                          from: before,
                          to: Number(value),
                          stack: new Error().stack,
                        });
                      }
                      return nativeScrollTop.set.call(this, value);
                    },
                  });
                }

                let lastScrollLogAt = 0;
                appDocument.addEventListener('scroll', (event) => {
                  const now = Date.now();
                  if (now - lastScrollLogAt < 80) return;
                  lastScrollLogAt = now;
                  trace('scroll event', {
                    target: nodeLabel(event.target),
                    scrollTop: event.target
                      ? event.target.scrollTop
                      : null,
                  });
                }, true);

                appDocument.addEventListener('focusin', (event) => {
                  trace('focusin', {
                    target: nodeLabel(event.target),
                  });
                }, true);

                ['wheel', 'touchmove', 'pointerdown', 'keydown'].forEach(
                  (eventName) => {
                    appWindow.addEventListener(eventName, (event) => {
                      trace('user ' + eventName, {
                        target: nodeLabel(event.target),
                        key: event.key || null,
                      });
                    }, { passive: true, capture: true });
                  }
                );
              }

              trace('Blueprint entry', { resetRenderId });

              let attempts = 0;
              let userStartedScrolling = false;

              try {
                appWindow.history.scrollRestoration = 'manual';
              } catch (error) {}

              const resetBlueprintScroll = () => {
                const topbar = appDocument.querySelector(
                  '.st-key-blueprint_topbar'
                );
                const scrollTargets = new Set([
                  appDocument.scrollingElement,
                  appDocument.documentElement,
                  appDocument.body,
                  ...appDocument.querySelectorAll(
                    '[data-testid="stAppViewContainer"], ' +
                    '[data-testid="stMain"], ' +
                    '[data-testid="stMainBlockContainer"]'
                  ),
                ]);

                let ancestor = topbar;
                while (ancestor) {
                  scrollTargets.add(ancestor);
                  ancestor = ancestor.parentElement;
                }

                scrollTargets.forEach((element) => {
                  if (element && element.scrollTop !== 0) {
                    element.scrollTop = 0;
                  }
                });
                appWindow.scrollTo(0, 0);
              };

              const cancelOnUserScroll = (event) => {
                if (event.type === 'keydown' && ![
                  'ArrowDown', 'ArrowUp', 'PageDown', 'PageUp', 'Home', 'End', ' '
                ].includes(event.key)) {
                  return;
                }
                userStartedScrolling = true;
                removeScrollIntentListeners();
              };

              const removeScrollIntentListeners = () => {
                appWindow.removeEventListener('wheel', cancelOnUserScroll);
                appWindow.removeEventListener('touchmove', cancelOnUserScroll);
                appWindow.removeEventListener(
                  'pointerdown',
                  cancelOnUserScroll,
                  true
                );
                appWindow.removeEventListener('keydown', cancelOnUserScroll);
              };

              const revealBlueprintHeader = () => {
                if (userStartedScrolling) return;

                resetBlueprintScroll();

                attempts += 1;
                if (attempts < 50) {
                  appWindow.setTimeout(revealBlueprintHeader, 50);
                } else {
                  removeScrollIntentListeners();
                }
              };

              appWindow.addEventListener('wheel', cancelOnUserScroll, {
                passive: true,
              });
              appWindow.addEventListener('touchmove', cancelOnUserScroll, {
                passive: true,
              });
              appWindow.addEventListener('pointerdown', cancelOnUserScroll, {
                passive: true,
                capture: true,
              });
              appWindow.addEventListener('keydown', cancelOnUserScroll);

              appWindow.requestAnimationFrame(() => {
                appWindow.requestAnimationFrame(() => {
                  resetBlueprintScroll();
                  revealBlueprintHeader();
                });
              });
            })();
            </script>
            """.replace("__RESET_RENDER_ID__", str(reset_render_id)),
            height=0,
            scrolling=False,
        )

elif current_page == "studio":
    render_studio(
        services=services,
        user_id=LOCAL_USER_ID,
    )

st.session_state["_fable_last_rendered_page"] = current_page
