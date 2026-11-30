from html import escape

import streamlit as st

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
      .blueprint-page-head { display:flex; justify-content:space-between; align-items:flex-end; gap:24px; margin:0 0 20px; }
      .blueprint-eyebrow { color:#C99A52; font:700 10px Arial,sans-serif; letter-spacing:2px; text-transform:uppercase; }
      .blueprint-heading { margin-top:7px; color:#F1E6D2; font:28px Georgia,serif; }
      .blueprint-summary { min-width:300px; display:flex; justify-content:flex-end; gap:25px; color:#C9B99E; font:12px Georgia,serif; }
      .blueprint-summary strong { display:block; color:#D6B77E; font:22px Georgia,serif; text-align:right; }
      .blueprint-progress { height:3px; margin:0 0 23px; overflow:hidden; border-radius:3px; background:rgba(224,214,196,.12); }
      .blueprint-progress-fill { height:100%; background:linear-gradient(90deg,#A7834A,#D6B77E); }
      .blueprint-map-copy { max-width:600px; margin:8px 0 0; color:rgba(224,214,196,.55); font:13px/1.55 Georgia,serif; }
      .blueprint-map-grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px; margin-bottom:20px; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_group_seed) { align-items:stretch; }
      div[data-testid="stHorizontalBlock"]:has(.st-key-blueprint_group_seed) > div[data-testid="column"] { display:flex; align-items:stretch; }
      .st-key-blueprint_group_seed, .st-key-blueprint_group_world, .st-key-blueprint_group_arc { min-width:0; width:100%; height:100%; box-sizing:border-box; display:flex; flex-direction:column; padding:16px; border:1px solid rgba(184,154,98,.24); border-radius:12px; background:linear-gradient(145deg,rgba(21,26,34,.96),rgba(11,15,22,.98)); }
      .blueprint-group-head { display:flex; align-items:center; gap:11px; padding-bottom:12px; margin-bottom:11px; border-bottom:1px solid rgba(184,154,98,.18); }
      .blueprint-group-mark { width:34px; height:34px; display:grid; place-items:center; flex:0 0 34px; border:1px solid rgba(214,183,126,.38); border-radius:50%; color:#D6B77E; font:13px Georgia,serif; box-shadow:0 0 18px rgba(214,183,126,.08); }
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
      .blueprint-workbench { display:grid; grid-template-columns:minmax(0,1.75fr) minmax(260px,.8fr); gap:16px; align-items:start; }
      .st-key-blueprint_editor, .st-key-blueprint_context { min-width:0; padding:22px; border:1px solid rgba(184,154,98,.28); border-radius:13px; background:linear-gradient(145deg,#111720,#0c1118); }
      .st-key-blueprint_editor { position:relative; overflow:hidden; }
      .st-key-blueprint_editor::before { content:""; position:absolute; top:0; left:0; width:100%; height:2px; background:linear-gradient(90deg,#D6B77E,rgba(214,183,126,0)); }
      .st-key-blueprint_context { background:linear-gradient(160deg,rgba(25,27,31,.96),rgba(12,16,23,.98)); }
      .st-key-blueprint_context [data-testid="stTextInput"] input { border:1px solid rgba(184,154,98,.24); background:#0b1017; color:#E0D6C4; }
      .st-key-blueprint_editor [data-testid="stTextArea"] textarea { min-height:280px; border:1px solid rgba(184,154,98,.22); border-radius:9px; background:#0b1017; color:#E0D6C4; font:15px/1.65 Georgia,serif; }
      .st-key-blueprint_editor [data-testid="stTextArea"] textarea:focus { border-color:rgba(214,183,126,.62); box-shadow:0 0 0 1px rgba(214,183,126,.12); }
      .blueprint-source { margin:16px 0 20px; padding:15px 17px; border-left:2px solid rgba(214,183,126,.62); border-radius:0 8px 8px 0; background:rgba(214,183,126,.055); color:#CFC3B0; font:14px/1.6 Georgia,serif; }
      .blueprint-section-meta { display:flex; justify-content:space-between; align-items:center; gap:20px; padding-bottom:16px; border-bottom:1px solid rgba(184,154,98,.18); }
      .blueprint-panel-kicker { color:#C99A52; font:700 9px Arial,sans-serif; letter-spacing:1.8px; text-transform:uppercase; }
      .blueprint-panel-title { margin-top:6px; color:#F1E6D2; font:25px Georgia,serif; }
      .blueprint-status-chip { padding:7px 11px; border:1px solid rgba(214,183,126,.3); border-radius:999px; color:#D6B77E; font:700 9px Arial,sans-serif; letter-spacing:1.2px; text-transform:uppercase; white-space:nowrap; }
      .blueprint-editor-label { margin:20px 0 8px; color:#C99A52; font:700 9px Arial,sans-serif; letter-spacing:1.8px; text-transform:uppercase; }
      .blueprint-ai-box { margin-top:2px; padding:0 0 13px; border-bottom:1px solid rgba(184,154,98,.18); }
      .blueprint-ai-title { color:#E8D7B9; font:18px Georgia,serif; }
      .blueprint-ai-copy { margin-top:5px; color:rgba(224,214,196,.52); font:12px/1.5 Georgia,serif; }
      .st-key-blueprint_approval { display:flex; justify-content:space-between; align-items:center; gap:22px; margin-top:20px; padding:16px 20px; border:1px solid rgba(184,154,98,.24); border-radius:10px; background:rgba(16,21,29,.8); }
      @media(max-width:980px) {
        .blueprint-map-grid { grid-template-columns:1fr; gap:10px; }
        .st-key-blueprint_group_seed, .st-key-blueprint_group_world, .st-key-blueprint_group_arc { padding:15px; }
        .blueprint-workbench { grid-template-columns:1fr; }
        .blueprint-map-intro { align-items:flex-start; flex-direction:column; }
        .blueprint-page-head { align-items:flex-start; flex-direction:column; }
        .blueprint-summary { min-width:0; justify-content:flex-start; }
        .blueprint-summary strong { text-align:left; }
      }
      @media(max-width:600px) {
        .blueprint-stage-flow { margin-bottom:22px; }
        .blueprint-stage-direction { margin-left:16%; margin-right:16%; }
        .blueprint-stage-list { gap:5px; }
        .blueprint-stage { min-height:58px; }
        .blueprint-stage-name { font-size:10px; }
        .blueprint-stage-state { font-size:7px; letter-spacing:.6px; }
        .st-key-blueprint_editor, .st-key-blueprint_context { padding:16px; }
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
        ("seed", "01", "THE SPARK", "The heart of the idea", ("title", "synopsis", "genre")),
        ("world", "02", "THE WORLD", "Where it all unfolds", ("world", "main_characters", "atmosphere")),
        ("arc", "03", "THE STORY ARC", "What drives the tale", ("main_conflict", "plot_outline", "story_direction")),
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

    st.html('<div class="blueprint-eyebrow" style="margin:28px 0 12px">IN THE WORKSHOP · SHAPE ONE PIECE AT A TIME</div>')
    editor_column, context_column = st.columns([1.8, 0.82], gap="large")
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
                <div class="blueprint-panel-title">{label}</div></div>
                <div class="blueprint-status-chip">{status_label}</div>
              </div>
            """)

            st.html('<div class="blueprint-editor-label">YOUR WORKING DRAFT · EDIT FREELY</div>')
            current_value = st.text_area(
                "Edit your proposal",
                value=format_value(section.value),
                height=260,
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

    with context_column:
      with st.container(key="blueprint_context"):
        st.html('<div class="blueprint-panel-kicker">A THREAD FROM YOUR CONCEPT</div>')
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
            <div class="blueprint-ai-title">✦ Invite your co-author in</div>
            <div class="blueprint-ai-copy">Ask for a new angle, a richer detail, or a complete rethink of this piece.</div>
          </div>
        """)
        instruction = st.text_input(
            "AI instruction",
            placeholder="Try: make the setting more mysterious…",
            key=f"ai_instruction_{active_section}",
            label_visibility="collapsed",
        )
        improve_clicked = st.button("REFINE THIS PIECE  →", key=f"improve_{active_section}", use_container_width=True)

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

    with st.container(key="blueprint_approval"):
        st.html(f"""
          <div><div class="blueprint-panel-kicker">WHEN THE PIECES FEEL RIGHT</div>
          <div style="color:#E8D7B9;font:18px Georgia,serif;margin-top:5px">Bring the whole blueprint together</div>
          <div style="color:rgba(224,214,196,.55);font:12px Georgia,serif;margin-top:4px">{accepted_sections} of {total_sections} sections accepted</div></div>
        """)
        if st.button(
            "ACCEPT ALL COMPLETED SECTIONS  →",
            use_container_width=False,
            disabled=accepted_sections == total_sections,
        ):
            try:
                blueprint_service.accept_all(project_id=project_id, user_id=user_id)
                st.rerun()
            except Exception as error:
                st.error(f"Could not accept sections: {error}")
