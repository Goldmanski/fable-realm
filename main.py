import streamlit as st
import streamlit.components.v1 as components

from src.fable_realm.bootstrap import create_services

from src.fable_realm.ui.home import render_home
from src.fable_realm.ui.journey import render_journey
from src.fable_realm.ui.concept import render_concept
from src.fable_realm.ui.blueprint import render_blueprint
from src.fable_realm.ui.navigation import navigate_to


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

/* GLOBAL BUTTON ANIMATION */

div[data-testid="stButton"] button {
    transition:
        transform 0.22s ease,
        box-shadow 0.22s ease,
        border-color 0.22s ease,
        filter 0.22s ease !important;
}

div[data-testid="stButton"] button:hover {
    transform: translateY(-2px);
    filter: brightness(1.12);
    border-color: #D6B77E !important;
    box-shadow: 0 0 14px rgba(214,183,126,0.25);
}

div[data-testid="stButton"] button:active {
    transform: translateY(0) scale(0.98);
}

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

.st-key-app_refresh_button button {
    width: 42px;
    height: 42px;
    min-height: 42px;

    background: rgba(18, 20, 26, 0.85) !important;
    color: #D6B77E !important;

    border: 1px solid rgba(184, 154, 98, 0.4) !important;
    border-radius: 8px !important;

    font-size: 22px !important;
    padding: 0 !important;
}

.st-key-app_refresh_button button:hover {
    background: rgba(184, 154, 98, 0.2) !important;
    border-color: #D6B77E !important;

    transform: translateY(-2px) !important;
    filter: brightness(1.12);
    box-shadow: 0 0 14px rgba(214,183,126,0.25);
}

/* The hover lift returns to the shared pressed position while clicking. */
.st-key-app_refresh_button button:active:not(:disabled) {
    transform: translateY(0) scale(0.98) !important;
    filter: none !important;
    box-shadow: none !important;
}

.st-key-app_refresh_button button:focus,
.st-key-app_refresh_button button:focus-visible {
    outline: none !important;
    box-shadow: none !important;
    border-color: rgba(214, 183, 126, 0.72) !important;
    color: #D6B77E !important;
    background: rgba(18, 20, 26, 0.85) !important;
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
      /* Keep nonvisual Blueprint scripts out of the page's vertical flow. */
      [data-testid="stElementContainer"]:has(.st-key-blueprint_render_ready_helper),
      [data-testid="stElementContainer"]:has(.st-key-blueprint_source_height_helper) { position:fixed !important; top:0 !important; left:0 !important; width:1px !important; height:1px !important; min-width:1px !important; min-height:0 !important; max-width:1px !important; max-height:1px !important; margin:0 !important; padding:0 !important; overflow:hidden !important; opacity:0 !important; pointer-events:none !important; z-index:-1 !important; }
      .st-key-blueprint_render_ready_helper,
      .st-key-blueprint_source_height_helper { position:fixed !important; top:0 !important; left:0 !important; width:1px !important; height:1px !important; min-width:1px !important; min-height:0 !important; max-width:1px !important; max-height:1px !important; margin:0 !important; padding:0 !important; overflow:hidden !important; opacity:0 !important; pointer-events:none !important; z-index:-1 !important; }
      .st-key-blueprint_render_ready_helper iframe,
      .st-key-blueprint_source_height_helper iframe { display:block !important; width:1px !important; height:1px !important; border:0 !important; }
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
      /* Match the accepted button to the adjacent static SAVE DRAFT action. */
      .st-key-blueprint_editor [class*="st-key-blueprint_accept_action_"]:has(.blueprint-accept-state-marker--locked) {
          cursor:pointer !important;
      }
      .st-key-blueprint_editor [class*="st-key-blueprint_accept_action_"]:has(.blueprint-accept-state-marker--locked) [data-testid="stButton"] button {
          box-sizing:border-box !important;
          width:100% !important;
          min-height:52px !important;
          margin:0 !important;
          padding:13px !important;
          display:flex !important;
          align-items:center !important;
          justify-content:center !important;
          gap:8px !important;
          pointer-events:none !important;
          cursor:pointer !important;
          border:1px solid rgba(142,138,131,.38) !important;
          border-radius:7px !important;
          background:rgba(8,11,17,.54) !important;
          color:#8E8A83 !important;
          font:400 14px/16px Georgia,serif !important;
          text-align:center !important;
          box-shadow:none !important;
          transform:translateY(0) !important;
          filter:none !important;
          opacity:1 !important;
          outline:none !important;
          user-select:none !important;
          transition:transform .22s ease !important;
      }
      .st-key-blueprint_editor [class*="st-key-blueprint_accept_action_"]:has(.blueprint-accept-state-marker--locked) [data-testid="stButton"] button [data-testid="stMarkdownContainer"],
      .st-key-blueprint_editor [class*="st-key-blueprint_accept_action_"]:has(.blueprint-accept-state-marker--locked) [data-testid="stButton"] button [data-testid="stMarkdownContainer"] p {
          margin:0 !important;
          color:#8E8A83 !important;
          font:400 14px/16px Georgia,serif !important;
          text-align:center !important;
      }
      /* Same motion as .blueprint-locked-action: lift only, with no color change. */
      .st-key-blueprint_editor [class*="st-key-blueprint_accept_action_"]:has(.blueprint-accept-state-marker--locked):hover [data-testid="stButton"] button {
          transform:translateY(-2px) !important;
      }
      .st-key-blueprint_editor [class*="st-key-blueprint_accept_action_"]:has(.blueprint-accept-state-marker--locked):active [data-testid="stButton"] button {
          transform:translateY(0) scale(.98) !important;
      }
      .st-key-blueprint_editor [class*="st-key-blueprint_accept_action_"]:has(.blueprint-accept-state-marker--locked) [data-testid="stButton"] button:focus,
      .st-key-blueprint_editor [class*="st-key-blueprint_accept_action_"]:has(.blueprint-accept-state-marker--locked) [data-testid="stButton"] button:focus-visible {
          outline:none !important;
          box-shadow:none !important;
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


/* Use the normal hand cursor on the static button-like controls. */
.blueprint-locked-action,
.blueprint-locked-action *,
.journey-coming-soon,
.journey-coming-soon * {
    cursor: pointer !important;
}

</style>
""")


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
          margin-top: 190px !important;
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

button {
    display: block;
    box-sizing: border-box;
    width: 42px;
    height: 42px;

    background: rgba(18, 20, 26, 0.85);
    color: #D6B77E;

    border: 1px solid rgba(184, 154, 98, 0.4);
    border-radius: 8px;

    font-size: 23px;
    cursor: pointer;

    transition:
        transform 0.22s ease,
        box-shadow 0.22s ease,
        border-color 0.22s ease,
        filter 0.22s ease;
}

button:hover {
    background: rgba(184,154,98,0.2);
    border-color: #D6B77E;

    transform: translateY(-2px);
    filter: brightness(1.12);
    box-shadow: 0 0 14px rgba(214,183,126,0.25);
}

button:active {
    transform: translateY(0) scale(0.98);
}

button:focus,
button:focus-visible {
    outline: none;
    box-shadow: none;
    border-color: rgba(214, 183, 126, 0.72);
    color: #D6B77E;
    background: rgba(18, 20, 26, 0.85);
}

</style>

</head>

<body>

<button id="fullscreen_button"
        aria-label="Enter full screen">
    ⛶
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

    if (fullscreenActive) {

        button.textContent = "×";
        button.setAttribute("aria-label", "Exit full screen");

        fullscreenControl.dataset.tooltip = "Exit full screen";

    } else {

        button.textContent = "⛶";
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
    st.html("""
      <div style="max-width:760px; margin:15vh auto 0; padding:32px; text-align:center;">
        <div style="color:#E4BE7C; font:700 10px Arial,sans-serif; letter-spacing:2px;">STORY DEVELOPMENT · STEP THREE</div>
        <h1 style="margin:12px 0; color:#F1E6D2; font:32px Georgia,serif;">The Studio is coming soon</h1>
        <p style="color:rgba(224,214,196,.68); font:14px/1.5 Georgia,serif;">Your blueprint is complete. The Studio workspace will be available here.</p>
      </div>
    """)
    st.button(
        "← BACK TO BLUEPRINT",
        key="studio_back_to_blueprint",
        on_click=navigate_to,
        args=("blueprint",),
    )

st.session_state["_fable_last_rendered_page"] = current_page
