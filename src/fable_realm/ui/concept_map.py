"""Build the document for the interactive Concept stage map."""

from html import escape
import json
from uuid import uuid4

from ._assets import read_ui_asset
from .buttons import (
    BUTTON_RUNTIME_JS,
    BUTTON_STYLES,
    BUTTON_TILE,
    BUTTON_TILE_ACTIVE_CLASS,
    BUTTON_TILE_INACTIVE_CLASS,
    button_class,
)


# ============================================================
# BUILD INTRO MAP
# ============================================================

def build_intro_map(intro_stage_states, default_intro_stage):
    map_css = read_ui_asset("concept_intro/map_base.css")
    map_css += read_ui_asset("concept_intro/map_markers.css")

    map_svg = read_ui_asset("concept_intro/map_artwork.svg")
    # Keep the animated flame in the same SVG viewBox coordinate system
    # as the candle artwork. This prevents vertical drift when
    # background-size: cover / preserveAspectRatio: slice crops the map
    # in a wide, non-fullscreen browser window.
    candle_flame_svg = r"""
                    <foreignObject
                        id="concept-map-candle-flame"
                        x="249"
                        y="95"
                        width="42"
                        height="115"
                        overflow="visible"
                    >
                        <div xmlns="http://www.w3.org/1999/xhtml" class="candle-flame" aria-hidden="true">
                            <div class="candle-flame__glow"></div>
                            <div class="candle-flame__shape candle-flame__outer"></div>
                            <div class="candle-flame__shape candle-flame__middle"></div>
                            <div class="candle-flame__shape candle-flame__inner"></div>
                            <div class="candle-flame__core"></div>
                        </div>
                    </foreignObject>
            """
    map_svg = map_svg.replace("</svg>", candle_flame_svg + "\n</svg>", 1)
    stage_tiles = (
        ("get-started", "⚑", "GET STARTED"),
        ("concept", "✧", "CONCEPT"),
        ("blueprint", "⊙", "BLUEPRINT"),
        ("studio", "✒", "STUDIO"),
        ("final-story", "▤", "FINAL STORY"),
    )

    status_icon_svg = {
        "completed": (
            '<span class="concept-process-status-check" '
            'aria-hidden="true">✓</span>'
        ),
        "available": (
            '<svg viewBox="0 0 12 12" aria-hidden="true" focusable="false">'
            '<path d="M9.6 4.1A4.1 4.1 0 1 0 10 7" />'
            '<path d="M9.6 1.5v2.8H6.8" /></svg>'
        ),
        "locked": (
            '<svg viewBox="0 0 12 12" aria-hidden="true" focusable="false">'
            '<path d="M3.3 5V3.7a2.7 2.7 0 0 1 5.4 0V5" />'
            '<rect x="2.1" y="5" width="7.8" height="5.6" rx="1" />'
            '</svg>'
        ),
    }

    tile_items = []
    for index, (stage_key, stage_icon, stage_label) in enumerate(stage_tiles):
        stage_status = intro_stage_states.get(stage_key, "locked")
        if stage_key == default_intro_stage:
            selected_flag = "true"
            selected_class = ' selected active'
        else:
            selected_flag = 'false'
            selected_class = ''
        status_icon = status_icon_svg.get(stage_status, "")
        status_label = stage_status.replace("-", " ")
        # A saved plan is still accessible. Keep its completed status clickable.
        if intro_stage_states.get("read_only"):
            if stage_key in ("concept", "blueprint"):
                status_icon = status_icon_svg["locked"]
                status_label = "read only"
            elif stage_key == "studio":
                status_label = "continue writing"
        # Map stages use the shared tile variant: same gold edge
        # reflection, hover lift and press feedback as GOLD MOVING.
        stage_button_class = button_class(BUTTON_TILE)
        if stage_key == default_intro_stage:
            tile_selection_class = BUTTON_TILE_ACTIVE_CLASS
        else:
            tile_selection_class = BUTTON_TILE_INACTIVE_CLASS
        tile_items.append(
            f"""
                    <button type="button"
                        class="concept-process-card {stage_status}{selected_class} {stage_button_class} {tile_selection_class}"
                        data-step="{stage_key}"
                        data-status="{stage_status}"
                        data-selected="{selected_flag}"
                        aria-label="Open {stage_label.title()} information · {status_label}"
                        aria-pressed="{selected_flag}">
                        <span class="concept-process-icon">{stage_icon}</span>
                        <span class="concept-process-title">{stage_label}</span>
                        <span class="concept-process-status">
                            <span class="concept-process-status-icon" aria-hidden="true">{status_icon}</span>
                            <span class="concept-process-status-label">{status_label}</span>
                        </span>
                    </button>
                    """
        )
        if index < len(stage_tiles) - 1:
            tile_items.append(
                '<span class="concept-process-arrow" aria-hidden="true"><span class="concept-process-arrow-glyph">➜</span></span>'
            )

    cards_html = (
        '<div class="concept-process-area">'
        '<div class="concept-process-steps" aria-label="Story stages">'
        + "".join(tile_items)
        + "</div></div>"
    )

    stage_information = (
        (
            "get-started",
            "Get Started",
            "Begin your creative journey. Create a story project and start shaping your world.",
        ),
        (
            "concept",
            "Concept",
            "Develop your story idea and discover its world through conversation.",
        ),
        (
            "blueprint",
            "Blueprint",
            "Shape your ideas into a structured story plan, refine the details and approve the direction.",
        ),
        (
            "studio",
            "Studio",
            "Bring the story to life with chapters, scenes, illustrations and creative editing tools.",
        ),
        (
            "final-story",
            "Final Story",
            "Your finished story will be collected here, ready to revisit and share.",
        ),
    )

    status_labels = {
        "completed": "COMPLETED · YOU CAN RETURN TO THIS STAGE",
        "available": "AVAILABLE",
        "locked": "LOCKED · COMPLETE PREVIOUS STAGES FIRST",
    }

    intro_stage_info = {}
    for stage_key, stage_title, stage_description in stage_information:
        stage_status = intro_stage_states.get(stage_key, "locked")
        status_text = status_labels[stage_status]
        if intro_stage_states.get("read_only") and stage_key in ("concept", "blueprint"):
            status_text = "COMPLETED · READ ONLY"
            stage_description = "Review the original " + stage_title + ". Continue editing in Studio."
        if intro_stage_states.get("read_only") and stage_key == "studio":
            status_text = "CONTINUE WRITING"
            stage_description = "Return to your story and continue writing with your AI Co-Author."
        intro_stage_info[stage_key] = {
            "title": stage_title,
            "description": stage_description,
            "statusClass": stage_status,
            "status": status_text,
        }
    intro_stage_info_json = json.dumps(
        intro_stage_info,
        ensure_ascii=False,
    ).replace("</", "<\\/")
    default_intro_stage_json = json.dumps(default_intro_stage)

    # The map and its stage navigation must share one iframe lifecycle.
    # This prevents Streamlit from dropping the external st.html tile row
    # when returning from the Concept workspace to the intro map.
    map_css += read_ui_asset("concept_intro/map_stages.css")

    map_button_targets = [
        {
            "selector": ".concept-process-card",
            "variant": BUTTON_TILE,
            "moving_light": True,
        },
    ]
    map_button_targets_json = escape(
        json.dumps(map_button_targets, ensure_ascii=True),
        quote=True,
    )

    # Scope the shared runtime to this iframe. Its stylesheet and
    # controls remain the same; only its document/window target changes.
    map_button_runtime = BUTTON_RUNTIME_JS.replace(
        "const parentWindow = window.parent;",
        "const parentWindow = window;",
        1,
    ).replace(
        "const parentDocument = parentWindow.document;",
        "const parentDocument = document;",
        1,
    )
    if map_button_runtime == BUTTON_RUNTIME_JS:
        raise RuntimeError("Could not scope the global button runtime to the map iframe.")

    map_button_css = read_ui_asset("concept_intro/map_buttons.css")

    # Give every fresh return to the intro map a distinct iframe document.
    # Streamlit can otherwise reuse the previous iframe and retain its old
    # JavaScript selection (for example GET STARTED) and open panel state.
    intro_map_render_token = uuid4().hex
    map_document = (
        "<!DOCTYPE html><html><head><meta charset='utf-8'><style>"
        "html,body{width:100%;height:100%;margin:0;overflow:hidden;background:transparent;}"
        "svg{position:fixed;inset:0;display:block;width:100vw;height:100vh;overflow:visible;pointer-events:none;}"
        + map_css
        + BUTTON_STYLES
        + map_button_css
        + "</style></head><body class='intro-initial' data-intro-map-render='"
        + intro_map_render_token
        + "' data-button-targets='"
        + map_button_targets_json
        + "'>"
        + map_svg
        + cards_html
        + "<script>" + map_button_runtime + "</script>"
        + read_ui_asset("concept_intro/stage_selection.html")
    ).replace("__INTRO_STAGE_INFO_JSON__", intro_stage_info_json, 1)
    map_document = map_document.replace(
        "__INTRO_DEFAULT_STAGE__",
        default_intro_stage_json,
        1,
    )

    original_plan = bool(intro_stage_states.get("read_only"))
    return map_document.replace("__ORIGINAL_PLAN__", json.dumps(original_plan), 1)


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Select each stage. The selected marker and available actions should agree.
# 2. Check that Final Story remains locked.
# 3. After creation, both original plans show read-only locks and Studio offers Continue writing.
