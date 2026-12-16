"""Fable Realm — global button design system.

This module is the single source of truth for button appearance, interaction,
locked controls and animated edge reflections. Screen modules should register
selectors and choose one of the public variants; they should not define local
button colors, typography, fills, glows or hover/press behavior.
"""

from ._assets import ASSET_FOLDER, read_ui_asset

from base64 import b64encode
from html import escape
import json
import re

import streamlit as st
import streamlit.components.v1 as components


# ============================================================
# PUBLIC BUTTON VARIANTS AND CSS CLASSES
# ============================================================

BUTTON_GOLD = "gold"
BUTTON_GOLD_MOVING = "gold_moving"
BUTTON_BLUEPRINT_RED = "blueprint_red"
BUTTON_BLUEPRINT_RED_INACTIVE = "blueprint_red_inactive"
BUTTON_INACTIVE = "inactive"
BUTTON_ICON_CLOSE = "icon_close"
BUTTON_ICON_INFO = "icon_info"
BUTTON_ICON_DELETE = "icon_delete"
BUTTON_TILE = "tile"
BUTTON_TILE_ACTIVE_CLASS = "fable-button--tile-active"
BUTTON_TILE_INACTIVE_CLASS = "fable-button--tile-inactive"

BUTTON_CLASSES = {
    BUTTON_GOLD: "fable-button--gold",
    BUTTON_GOLD_MOVING: "fable-button--gold-moving",
    BUTTON_BLUEPRINT_RED: "fable-button--blueprint-red",
    BUTTON_BLUEPRINT_RED_INACTIVE: "fable-button--blueprint-red-inactive",
    BUTTON_INACTIVE: "fable-button--inactive",
    BUTTON_ICON_CLOSE: "fable-button--icon-close",
    BUTTON_ICON_INFO: "fable-button--icon-info",
    BUTTON_ICON_DELETE: "fable-button--icon-delete",
    BUTTON_TILE: "fable-button--tile",
}

BUTTON_INACTIVE_CLASS = BUTTON_CLASSES[BUTTON_INACTIVE]
BUTTON_VARIANTS = set(BUTTON_CLASSES)


# ============================================================
# GLOBAL DESIGN TOKENS
# Change the values here — all screen styles are generated from these tokens.
# ============================================================

BUTTON_TOKENS = {
    # Shared typography and geometry.
    "font_family": '"Source Sans Pro", sans-serif',
    "font_size": "14px",
    "font_weight": "600",
    "letter_spacing": "1px",
    "border_radius": "7px",
    "min_height": "52px",

    # Standard gold button: solid app-black fill with gold interaction glow.
    "gold_text": "#D6B77E",
    "gold_text_hover": "#F0D39A",
    "gold_border": "rgba(214,183,126,.42)",
    "gold_border_hover": "#D6B77E",
    # Use the exact same opaque black fill in normal, hover and active states.
        "gold_fill": "#080b11",
        "gold_fill_hover": "#080b11",
    # Press feedback comes from transform and inner glow, not a fill change.
        "gold_fill_active": "#080b11",
    "gold_inner_glow": "inset 0 0 12px rgba(214,183,126,.035)",
    "gold_hover_glow": (
        "inset 0 0 24px rgba(214,183,126,.20), "
        "inset 0 1px rgba(255,244,218,.12)"
    ),
    "gold_hover_outer_glow": (
        "0 0 16px rgba(214,183,126,.18), "
        "0 0 28px rgba(193,143,65,.12)"
    ),
    "gold_active_glow": (
        "inset 0 0 12px rgba(214,183,126,.10), "
        "inset 0 1px rgba(255,244,218,.08)"
    ),

    # Dedicated Blueprint red action.
    "red_text": "#D85A5E",
    "red_text_hover": "#F05A62",
    "red_border": "rgba(216,90,94,.58)",
    "red_border_hover": "#F05A62",
    "red_fill": "#0D1118",
    "red_fill_hover": "#0D1118",
    "red_inner_glow": "none",
    # The red CTA highlights only its border and outer halo; keep its face dark.
    "red_hover_glow": "none",
    "red_hover_outer_glow": (
        "0 0 16px rgba(216,90,94,.22), "
        "0 0 28px rgba(180,55,65,.14)"
    ),
    "red_active_glow": "none",

    # Compact info action: use the AI CO-AUTHOR center blue on the border only.
    "blue_text": "#2638CC",
    "blue_text_hover": "#6573F0",
    "blue_border": "#1828B0",
    "blue_border_hover": "#5264E8",
    "blue_fill": "#0D1020",
    "blue_fill_hover": "#151A35",
    "blue_inner_glow": "inset 0 0 8px rgba(38,56,204,.08)",
    "blue_hover_glow": "inset 0 0 11px rgba(38,56,204,.20), inset 0 1px rgba(205,211,255,.12)",
    "blue_hover_outer_glow": "0 0 10px rgba(38,56,204,.22), 0 0 18px rgba(38,56,204,.14)",
    "blue_active_glow": "inset 0 0 8px rgba(38,56,204,.16)",
    "blue_inactive_text": "#7279B5",
    "blue_inactive_border": "rgba(94,103,179,.38)",
    "blue_inactive_fill": "#0D1020",

    # Inactive / locked controls.
    "inactive_text": "#8E8A83",
    "inactive_border": "rgba(142,138,131,.38)",
    "inactive_fill": "#080b11",

    # Muted red counterpart for the dedicated Blueprint approval action.
    "red_inactive_text": "#B76670",
    "red_inactive_border": "rgba(183,102,112,.48)",
    "red_inactive_fill": "#0D1118",
}

_TOKEN_CSS_NAMES = {
    "font_family": "--fable-button-font-family",
    "font_size": "--fable-button-font-size",
    "font_weight": "--fable-button-font-weight",
    "letter_spacing": "--fable-button-letter-spacing",
    "border_radius": "--fable-button-radius",
    "min_height": "--fable-button-min-height",
    "gold_text": "--fable-button-gold-text",
    "gold_text_hover": "--fable-button-gold-text-hover",
    "gold_border": "--fable-button-gold-border",
    "gold_border_hover": "--fable-button-gold-border-hover",
    "gold_fill": "--fable-button-gold-fill",
    "gold_fill_hover": "--fable-button-gold-fill-hover",
    "gold_fill_active": "--fable-button-gold-fill-active",
    "gold_inner_glow": "--fable-button-gold-inner-glow",
    "gold_hover_glow": "--fable-button-gold-hover-glow",
    "gold_hover_outer_glow": "--fable-button-gold-hover-outer-glow",
    "gold_active_glow": "--fable-button-gold-active-glow",
    "red_text": "--fable-button-red-text",
    "red_text_hover": "--fable-button-red-text-hover",
    "red_border": "--fable-button-red-border",
    "red_border_hover": "--fable-button-red-border-hover",
    "red_fill": "--fable-button-red-fill",
    "red_fill_hover": "--fable-button-red-fill-hover",
    "red_inner_glow": "--fable-button-red-inner-glow",
    "red_hover_glow": "--fable-button-red-hover-glow",
    "red_hover_outer_glow": "--fable-button-red-hover-outer-glow",
    "red_active_glow": "--fable-button-red-active-glow",
    "blue_text": "--fable-button-blue-text",
    "blue_text_hover": "--fable-button-blue-text-hover",
    "blue_border": "--fable-button-blue-border",
    "blue_border_hover": "--fable-button-blue-border-hover",
    "blue_fill": "--fable-button-blue-fill",
    "blue_fill_hover": "--fable-button-blue-fill-hover",
    "blue_inner_glow": "--fable-button-blue-inner-glow",
    "blue_hover_glow": "--fable-button-blue-hover-glow",
    "blue_hover_outer_glow": "--fable-button-blue-hover-outer-glow",
    "blue_active_glow": "--fable-button-blue-active-glow",
    "blue_inactive_text": "--fable-button-blue-inactive-text",
    "blue_inactive_border": "--fable-button-blue-inactive-border",
    "blue_inactive_fill": "--fable-button-blue-inactive-fill",
    "inactive_text": "--fable-button-inactive-text",
    "inactive_border": "--fable-button-inactive-border",
    "inactive_fill": "--fable-button-inactive-fill",
    "red_inactive_text": "--fable-button-red-inactive-text",
    "red_inactive_border": "--fable-button-red-inactive-border",
    "red_inactive_fill": "--fable-button-red-inactive-fill",
}


def _build_token_css():
    lines = []
    for name, value in BUTTON_TOKENS.items():
        css_name = _TOKEN_CSS_NAMES[name]
        lines.append(f"    {css_name}: {value};")

    declarations = "\n".join(lines)
    return f":root {{\n{declarations}\n}}"


# ============================================================
# CENTRAL CSS — ALL BUTTON VARIANTS
# ============================================================

_BUTTON_FONT_PATH = ASSET_FOLDER / "buttons" / "source-sans-pro-semibold.woff2"
_BUTTON_FONT_DATA = b64encode(_BUTTON_FONT_PATH.read_bytes()).decode("ascii")
BUTTON_FONT_STYLES = (
    '<style>@font-face{font-family:"Source Sans Pro";font-style:normal;'
    'font-weight:600;font-display:swap;'
    f'src:url("data:font/woff2;base64,{_BUTTON_FONT_DATA}") format("woff2");'
    '}</style>'
)

BUTTON_STYLES = _build_token_css() + read_ui_asset("buttons/button_styles.css")


# ============================================================
# SHARED RUNTIME — CLASS ASSIGNMENT AND OPTIONAL MOVING REFLECTION
# ============================================================

BUTTON_RUNTIME_JS = read_ui_asset("buttons/button_runtime.js")


# ============================================================
# PUBLIC API — REGISTER SCREEN BUTTONS WITH GLOBAL STYLES
# ============================================================


def button_class(variant):
    """Return the public CSS class for a static HTML button element."""
    if variant not in BUTTON_CLASSES:
        raise ValueError(f"Unsupported button variant: {variant!r}.")
    return BUTTON_CLASSES[variant]


# ============================================================
# BUILD BUTTON SYSTEM HTML
# ============================================================

def build_button_system_html(targets, button_styles="", style_id=""):
    """Build the hidden runtime iframe and install persistent parent-page styles."""
    safe_targets = json.dumps(targets, ensure_ascii=True)
    safe_styles = escape(button_styles, quote=True)
    safe_style_id = escape(style_id, quote=True)
    return (
        "<!doctype html><html><head><meta charset='utf-8'></head>"
        "<body data-button-targets='" + escape(safe_targets, quote=True) + "' "
        "data-button-style-id='" + safe_style_id + "' "
        "data-button-styles='" + safe_styles + "' "
        "style='margin:0;overflow:hidden;'>"
        "<script>" + BUTTON_RUNTIME_JS + "</script>"
        "</body></html>"
    )


def _build_scoped_button_styles(targets):
    """Bind the shared CSS to registered Streamlit selectors before JS runs.

    Runtime classes remain useful for the reflection helper and state changes,
    but visual styling must not wait for MutationObserver to add those classes.
    The wrapper selectors already exist in Streamlit's rendered markup, so the
    background mask, font and interaction states are applied directly.
    """
    aliases = {}
    for variant in BUTTON_VARIANTS:
        aliases[variant] = []
    compact_selectors = []
    icon_selectors = []

    for target in targets:
        selector = target["selector"]
        variant = target["variant"]
        aliases[variant].append(selector)

        if target.get("compact"):
            compact_selectors.append(selector)
        if target.get("icon"):
            icon_selectors.append(selector)

    scoped_css = BUTTON_STYLES

    # Apply the same alias rule to variants and modifiers. :where keeps specificity low.
    groups = []
    for variant, class_name in BUTTON_CLASSES.items():
        groups.append((class_name, aliases.get(variant, [])))
    groups.append(("fable-button--compact", compact_selectors))
    groups.append(("fable-button--icon", icon_selectors))

    for class_name, selectors in groups:
        if selectors:
            scoped_selectors = []
            for selector in selectors:
                scoped_selectors.append(":where(" + selector + ")")
            alias = ":is(." + class_name + ", " + ", ".join(scoped_selectors) + ")"
            pattern = re.compile(r"\." + re.escape(class_name) + r"(?![-\w])")
            scoped_css = pattern.sub(lambda _match: alias, scoped_css)

    scoped_css += _mask_styles(targets)
    scoped_css += _disabled_icon_styles(targets)
    scoped_css += _inactive_styles(targets)
    return scoped_css


def _mask_styles(targets):
    scoped_css = ""
    # State/background overrides use the full screen selector specificity.
    # The :where() aliases above intentionally keep geometry low-specificity,
    # but that also made :focus/:disabled fill rules weaker than Streamlit's
    # native button-state selectors. These appended rules only control visual
    # fill/masking; they do not touch width, height, padding or layout.
    mask_overrides = []
    for target in targets:
        selector = target["selector"]
        variant = target["variant"]

        if variant in (BUTTON_GOLD, BUTTON_GOLD_MOVING, BUTTON_BLUEPRINT_RED):
            fill = "var(--fable-button-fill)"
            hover_fill = "var(--fable-button-hover-fill)"
            active_fill = "var(--fable-button-active-fill)"
        elif variant == BUTTON_ICON_INFO:
            fill = "transparent"
            hover_fill = "#1828B0"
            active_fill = "#1828B0"
        elif variant == BUTTON_ICON_DELETE:
            fill = "transparent"
            hover_fill = "#B74340"
            active_fill = "#B74340"
        else:
            # Continue moves to the next button when this variant has no fill override.
            continue

        visual_states = ",\n".join((
            selector,
            f"{selector}:hover",
            f"{selector}:focus",
            f"{selector}:focus-visible",
            f"{selector}:active",
            f"{selector}:disabled",
            f'{selector}[aria-disabled="true"]',
            f'{selector}[data-disabled="true"]',
        ))
        mask_overrides.append(f"""
{visual_states} {{
    background: {fill} !important;
    background-origin: border-box !important;
    background-clip: border-box !important;
    opacity: 1 !important;
    filter: none !important;
}}
{selector}:hover:not(:disabled),
{selector}:focus:not(:active):not(:hover),
{selector}:focus-visible:not(:active):not(:hover) {{
    background: {hover_fill} !important;
    background-origin: border-box !important;
    background-clip: border-box !important;
}}
{selector}:active:not(:disabled),
{selector}:disabled,
{selector}[aria-disabled="true"],
{selector}[data-disabled="true"] {{
    background: {active_fill} !important;
    background-origin: border-box !important;
    background-clip: border-box !important;
    opacity: 1 !important;
    filter: none !important;
}}
""")

    if mask_overrides:
        scoped_css += "\n/* HIGH-SPECIFICITY MASK PROTECTION — visual states only */\n"
        scoped_css += "\n".join(mask_overrides)

    return scoped_css


def _disabled_icon_styles(targets):
    scoped_css = ""
    # Native Streamlit disabled styling must not erase the blue/red icon
    # palettes. Keep them muted and stop their lift/reflection while disabled.
    icon_disabled_overrides = []
    for target in targets:
        selector = target["selector"]
        variant = target["variant"]
        if variant in (BUTTON_ICON_INFO, BUTTON_ICON_DELETE):
            inactive_text = "#9A927F"
            inactive_border = "transparent"
            inactive_fill = "transparent"
        else:
            # Continue skips the remaining styles for non-icon buttons.
            continue

        disabled_states = [
            f"{selector}:disabled",
            f'{selector}[aria-disabled="true"]',
            f'{selector}[data-disabled="true"]',
        ]
        disabled_interactions = []
        for state in disabled_states:
            for interaction in ('hover', 'focus', 'focus-visible', 'active'):
                disabled_interactions.append(f'{state}:{interaction}')
        disabled_selectors = ",\n".join(disabled_states + disabled_interactions)
        pseudo = []
        reflections = []
        for state in disabled_states:
            pseudo.append(f"{state}::before")
            reflections.append(f"{state} > svg.fable-button-border-reflection")
        disabled_pseudo_selectors = ",\n".join(pseudo)
        disabled_reflections = ",\n".join(reflections)
        icon_disabled_overrides.append(f"""
{disabled_selectors} {{
    color: {inactive_text} !important;
    -webkit-text-fill-color: {inactive_text} !important;
    border-color: {inactive_border} !important;
    background: {inactive_fill} !important;
    background-image: none !important;
    box-shadow: none !important;
    filter: none !important;
    opacity: 1 !important;
    cursor: not-allowed !important;
    transform: none !important;
}}
{disabled_pseudo_selectors} {{
    background: transparent !important;
    box-shadow: none !important;
}}
{disabled_reflections} {{
    display: none !important;
    opacity: 0 !important;
}}
""")

    if icon_disabled_overrides:
        scoped_css += "\n/* MUTED ICON ACTIONS — preserve blue/red disabled colors */\n"
        scoped_css += "\n".join(icon_disabled_overrides)

    return scoped_css


def _inactive_styles(targets):
    scoped_css = ""
    # Some Streamlit actions use a native disabled attribute after completion.
    # The normal gold :disabled rules intentionally preserve a bright processing
    # state, so screens can provide a marker-scoped inactive selector that wins
    # over both the gold disabled rules and the high-specificity fill masks.
    inactive_state_overrides = []
    for target in targets:
        inactive_selector = target.get("inactiveStyleSelector")
        if not inactive_selector:
            # Continue starts the next iteration when there is no inactive selector.
            continue

        inactive_states = ",\n".join((
            inactive_selector,
            f"{inactive_selector}:hover",
            f"{inactive_selector}:focus",
            f"{inactive_selector}:focus-visible",
            f"{inactive_selector}:active",
            f"{inactive_selector}:disabled",
            f'{inactive_selector}[aria-disabled="true"]',
            f'{inactive_selector}[data-disabled="true"]',
        ))
        inactive_state_overrides.append(f"""
{inactive_states} {{
    color: var(--fable-button-inactive-text) !important;
    -webkit-text-fill-color: var(--fable-button-inactive-text) !important;
    border: 1px solid var(--fable-button-inactive-border) !important;
    background: var(--fable-button-inactive-fill) !important;
    background-image: none !important;
    background-origin: border-box !important;
    background-clip: border-box !important;
    box-shadow: none !important;
    filter: none !important;
    opacity: 1 !important;
    cursor: default !important;
}}
{inactive_selector}:hover {{
    color: var(--fable-button-inactive-text) !important;
    -webkit-text-fill-color: var(--fable-button-inactive-text) !important;
    border-color: var(--fable-button-inactive-border) !important;
    background: var(--fable-button-inactive-fill) !important;
    transform: translateY(-2px) !important;
    box-shadow: none !important;
}}
{inactive_selector}:active {{
    transform: translateY(0) !important;
    box-shadow: none !important;
}}
{inactive_selector}::before {{
    background: transparent !important;
    box-shadow: none !important;
}}
{inactive_selector} > svg.fable-button-border-reflection {{
    display: none !important;
    opacity: 0 !important;
}}
""")

    if inactive_state_overrides:
        scoped_css += "\n/* MARKER-SCOPED INACTIVE STATES — override disabled active CTAs */\n"
        scoped_css += "\n".join(inactive_state_overrides)

    return scoped_css



# ============================================================
# RENDER BUTTON SYSTEM
# ============================================================

def render_button_system(targets, helper_key):
    """Apply the global design system to explicitly selected Streamlit buttons.

    Each target accepts:
      selector: CSS selector for a Streamlit button element.
      variant: BUTTON_GOLD, BUTTON_GOLD_MOVING, BUTTON_BLUEPRINT_RED,
               BUTTON_BLUEPRINT_RED_INACTIVE, BUTTON_INACTIVE, BUTTON_ICON_CLOSE,
               BUTTON_ICON_INFO, BUTTON_ICON_DELETE
               or BUTTON_TILE.
      moving_light: optional bool; defaults to True for moving gold, Blueprint
                    red and tiles, and False for the static icon variants.
      inactive_when: optional selector; uses the inactive variant while present.
      inactive_style_selector: optional CSS selector for a state-specific inactive override.
      active_selector: optional selector that gates the moving SVG reflection.
      selected_when: optional selector that marks a BUTTON_TILE as selected.
      compact: optional bool for small top-navigation controls.
      icon: optional bool for square utility controls (for example refresh/fullscreen).
      background / hover_background / active_background: optional fill overrides.
    """
    if not isinstance(targets, (list, tuple)) or not targets:
        raise ValueError("targets must be a non-empty list of button registrations.")
    if not re.fullmatch(r"[a-z][a-z0-9_]*", helper_key):
        raise ValueError("helper_key must contain lowercase letters, digits and underscores.")

    safe_targets = []
    for target in targets:
        if not isinstance(target, dict):
            raise TypeError("Every button registration must be a dictionary.")
        selector = target.get("selector", "").strip()
        variant = target.get("variant", BUTTON_GOLD)
        if not selector:
            raise ValueError("Every button registration needs a non-empty selector.")
        if variant not in BUTTON_VARIANTS:
            raise ValueError(f"Unsupported button variant: {variant!r}.")

        safe_targets.append({
            "selector": selector,
            "variant": variant,
            "movingLight": bool(
                target.get(
                    "moving_light",
                    variant in (BUTTON_GOLD_MOVING, BUTTON_BLUEPRINT_RED, BUTTON_TILE),
                )
            ),
            "inactiveWhen": target.get("inactive_when"),
            "inactiveStyleSelector": target.get("inactive_style_selector"),
            "activeSelector": target.get("active_selector"),
            "selectedWhen": target.get("selected_when"),
            "compact": bool(target.get("compact", False)),
            "icon": bool(target.get("icon", False)),
            "background": target.get("background"),
            "hoverBackground": target.get("hover_background"),
            "activeBackground": target.get("active_background"),
        })

    style_id = f"fable-button-design-system-{helper_key}"
    scoped_button_styles = _build_scoped_button_styles(safe_targets)

    # Only the tiny helper-container placement rules remain in Streamlit's
    # rerendered body. The actual button stylesheet is moved into parent <head>
    # by the helper iframe and persists for the lifetime of the browser page.
    st.html(f"""
    <style>
    .st-key-{helper_key} {{
        position: fixed !important;
        top: 0 !important;
        left: 0 !important;
        width: 1px !important;
        height: 1px !important;
        min-width: 1px !important;
        min-height: 0 !important;
        max-width: 1px !important;
        max-height: 1px !important;
        margin: 0 !important;
        padding: 0 !important;
        overflow: hidden !important;
        opacity: 0 !important;
        pointer-events: none !important;
        z-index: -1 !important;
    }}
    .st-key-{helper_key} iframe {{
        display: block !important;
        width: 1px !important;
        height: 1px !important;
        border: 0 !important;
    }}
    </style>
    """)

    with st.container(key=helper_key):
        components.html(
            build_button_system_html(
                safe_targets,
                button_styles=scoped_button_styles,
                style_id=style_id,
            ),
            height=1,
            scrolling=False,
        )

# ============================================================
# BACKWARD-COMPATIBILITY BRIDGE — OLD SCREEN CALL SITES
# Remove this section after every screen has migrated to render_button_system.
# The old module name is intentionally NOT recreated: all behavior lives here.
# ============================================================


def _legacy_button_targets(selector):
    """Translate registrations from gold_button_border.py to buttons.py.

    This bridge keeps restored GitHub screen modules runnable while their
    imports are moved to this module. New screen code should call
    render_button_system() with explicit variants instead.
    """
    if isinstance(selector, str):
        legacy_targets = [{"selector": selector}]
    elif isinstance(selector, (list, tuple)):
        legacy_targets = list(selector)
    else:
        raise TypeError("selector must be a CSS selector or a list of target dictionaries.")

    targets = []
    for legacy in legacy_targets:
        if not isinstance(legacy, dict):
            raise TypeError("Every legacy button target must be a dictionary.")

        css_selector = legacy.get("selector", "")
        if not isinstance(css_selector, str) or not css_selector.strip():
            raise ValueError("Every legacy button target needs a CSS selector.")

        # The former helper always attached the moving reflection. The legacy
        # activeSelector still gates its visibility (e.g. active map stage).
        # A custom color in the old helper selected its red reflection palette.
        if legacy.get('color'):
            variant = BUTTON_BLUEPRINT_RED
        else:
            variant = BUTTON_GOLD_MOVING
        targets.append({
            "selector": css_selector,
            "variant": variant,
            "movingLight": True,
            "activeSelector": legacy.get("activeSelector"),
            "compact": bool(legacy.get("compact", False)),
            "icon": bool(legacy.get("icon", False)),
            "background": legacy.get("background"),
            "hoverBackground": legacy.get("hoverBackground"),
            "activeBackground": legacy.get("activeBackground"),
        })

    return targets


# ============================================================
# BUILD GOLD BUTTON BORDER HELPER HTML
# ============================================================

def build_gold_button_border_helper_html(selector):
    """Compatibility wrapper for screens not yet migrated to the new API.

    The returned iframe installs the central BUTTON_STYLES and runs the new
    class/reflection runtime. This does not depend on gold_button_border.py.
    """
    targets = _legacy_button_targets(selector)
    safe_targets = json.dumps(targets, ensure_ascii=True).replace("'", "\\u0027")
    safe_styles = json.dumps(BUTTON_STYLES, ensure_ascii=True)
    return (
        "<!doctype html><html><head><meta charset='utf-8'></head>"
        "<body data-button-targets='" + escape(safe_targets, quote=True) + "' "
        "style='margin:0;overflow:hidden;'>"
        "<script>"
        "(() => {"
        "  try {"
        "    const doc = window.parent.document;"
        "    const id = 'fable-button-design-system-legacy-bridge';"
        "    let style = doc.getElementById(id);"
        "    if (!style) { style = doc.createElement('style'); style.id = id; doc.head.appendChild(style); }"
        "    style.textContent = " + safe_styles + ";"
        "  } catch (error) { console.warn('Fable button styles could not be installed:', error); }"
        "})();"
        "</script>"
        "<script>" + BUTTON_RUNTIME_JS + "</script>"
        "</body></html>"
    )


# ============================================================
# RENDER GOLD BUTTON BORDER
# ============================================================

def render_gold_button_border(selector: str, helper_key: str) -> None:
    """Compatibility wrapper for the old single-selector render helper."""
    render_button_system(
        [{"selector": selector, "variant": BUTTON_GOLD_MOVING}],
        helper_key,
    )


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    # --------------------------------------------------------
    # TEST BUTTON VARIANT
    # --------------------------------------------------------

    assert button_class(BUTTON_GOLD) == BUTTON_CLASSES[BUTTON_GOLD]
    try:
        button_class("unknown")
    except ValueError:
        pass
    else:
        raise AssertionError("Unknown button variant accepted.")

    print("BUTTON VARIANT PASSED")

    # --------------------------------------------------------
    # TEST ESCAPING BUTTON ATTRIBUTES
    # --------------------------------------------------------

    targets = [{"selector": "button[data-title='Ada']", "variant": BUTTON_GOLD}]
    markup = build_button_system_html(targets, style_id="Ada's <panel>")
    assert "Ada&#x27;s &lt;panel&gt;" in markup
    assert "button[data-title=&#x27;Ada&#x27;]" in markup

    print("ESCAPING BUTTON ATTRIBUTES PASSED")

    print("\n--- ALL TESTS PASSED ---")
