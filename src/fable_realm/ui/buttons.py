"""Fable Realm — global button design system.

This module is the single source of truth for button appearance, interaction,
locked controls and animated edge reflections. Screen modules should register
selectors and choose one of the public variants; they should not define local
button colors, typography, fills, glows or hover/press behavior.
"""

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
    declarations = "\n".join(
        f"    {_TOKEN_CSS_NAMES[name]}: {value};"
        for name, value in BUTTON_TOKENS.items()
    )
    return f":root {{\n{declarations}\n}}"


# ============================================================
# CENTRAL CSS — ALL BUTTON VARIANTS
# ============================================================

BUTTON_STYLES = _build_token_css() + r"""

/* ------------------------------------------------------------
   SHARED ACTIVE BUTTON BASE
   ------------------------------------------------------------ */
.fable-button--gold,
.fable-button--gold-moving,
.fable-button--blueprint-red,
.fable-button--icon-info,
.fable-button--icon-delete {
    box-sizing: border-box !important;
    position: relative !important;
    isolation: isolate !important;
    min-height: var(--fable-button-min-height) !important;
    padding: 0 18px !important;
    border-radius: var(--fable-button-radius) !important;
    background: transparent !important;
    background-image: none !important;
    font-family: var(--fable-button-font-family) !important;
    font-size: var(--fable-button-font-size) !important;
    font-weight: var(--fable-button-font-weight) !important;
    letter-spacing: var(--fable-button-letter-spacing) !important;
    text-transform: uppercase !important;
    text-shadow: none !important;
    filter: none !important;
    opacity: 1 !important;
    cursor: pointer !important;
    overflow: visible !important;
    transition:
        color .22s ease,
        border-color .22s ease,
        box-shadow .22s ease,
        transform .22s ease !important;
}

/* ------------------------------------------------------------
   GOLD STANDARD — ordinary active buttons without moving light
   ------------------------------------------------------------ */
.fable-button--gold,
.fable-button--gold-moving {
    --fable-button-fill: var(--fable-button-gold-fill);
    --fable-button-hover-fill: var(--fable-button-gold-fill-hover);
    --fable-button-active-fill: var(--fable-button-gold-fill-active);
    border: 1px solid var(--fable-button-gold-border) !important;
    background: var(--fable-button-fill) !important;
    background-origin: border-box !important;
    background-clip: border-box !important;
    color: var(--fable-button-gold-text) !important;
    -webkit-text-fill-color: var(--fable-button-gold-text) !important;
    box-shadow: none !important;
}

.fable-button--gold::before,
.fable-button--gold-moving::before {
    content: "" !important;
    position: absolute !important;
    inset: 0 !important;
    z-index: 1 !important;
    border-radius: calc(var(--fable-button-radius) - 1px) !important;
    background: transparent !important;
    box-shadow: var(--fable-button-gold-inner-glow) !important;
    pointer-events: none !important;
    /* Fill changes in one stable layer: no cross-fade through a translucent mask. */
    transition: none !important;
}

.fable-button--gold:hover:not(:disabled),
.fable-button--gold-moving:hover:not(:disabled) {
    color: var(--fable-button-gold-text-hover) !important;
    -webkit-text-fill-color: var(--fable-button-gold-text-hover) !important;
    border-color: var(--fable-button-gold-border-hover) !important;
    transform: translateY(-2px) !important;
    background: var(--fable-button-hover-fill) !important;
    background-origin: border-box !important;
    background-clip: border-box !important;
    box-shadow: var(--fable-button-gold-hover-outer-glow) !important;
}

.fable-button--gold:hover:not(:disabled)::before,
.fable-button--gold-moving:hover:not(:disabled)::before {
    background: transparent !important;
    box-shadow: var(--fable-button-gold-hover-glow) !important;
}

.fable-button--gold:active:not(:disabled),
.fable-button--gold-moving:active:not(:disabled) {
    color: var(--fable-button-gold-text-hover) !important;
    -webkit-text-fill-color: var(--fable-button-gold-text-hover) !important;
    transform: translateY(0) !important;
    background: var(--fable-button-active-fill) !important;
    background-origin: border-box !important;
    background-clip: border-box !important;
    box-shadow: none !important;
}

.fable-button--gold:active:not(:disabled)::before,
.fable-button--gold-moving:active:not(:disabled)::before {
    background: transparent !important;
    box-shadow: var(--fable-button-gold-active-glow) !important;
}

.fable-button--gold:focus:not(:active):not(:hover),
.fable-button--gold:focus-visible:not(:active):not(:hover),
.fable-button--gold-moving:focus:not(:active):not(:hover),
.fable-button--gold-moving:focus-visible:not(:active):not(:hover) {
    outline: none !important;
    color: var(--fable-button-gold-text) !important;
    -webkit-text-fill-color: var(--fable-button-gold-text) !important;
    border-color: var(--fable-button-gold-border) !important;
    background: var(--fable-button-hover-fill) !important;
    background-origin: border-box !important;
    background-clip: border-box !important;
    box-shadow: none !important;
}

.fable-button--gold:focus:not(:active):not(:hover)::before,
.fable-button--gold:focus-visible:not(:active):not(:hover)::before,
.fable-button--gold-moving:focus:not(:active):not(:hover)::before,
.fable-button--gold-moving:focus-visible:not(:active):not(:hover)::before {
    box-shadow: var(--fable-button-gold-inner-glow) !important;
}

/* STREAMLIT PROCESSING / DISABLED STATE
   Streamlit can temporarily mark a clicked widget disabled while a rerun is
   being processed. The normal hover/active selectors intentionally exclude
   :disabled; keep the overlay opaque during that interval instead of falling
   back to the much more transparent base fill. */
.fable-button--gold:disabled,
.fable-button--gold-moving:disabled {
    color: var(--fable-button-gold-text) !important;
    -webkit-text-fill-color: var(--fable-button-gold-text) !important;
    border-color: var(--fable-button-gold-border) !important;
    background: var(--fable-button-hover-fill) !important;
    background-origin: border-box !important;
    background-clip: border-box !important;
    opacity: 1 !important;
    filter: none !important;
    box-shadow: var(--fable-button-gold-active-glow) !important;
}

.fable-button--gold:disabled::before,
.fable-button--gold-moving:disabled::before {
    background: transparent !important;
    box-shadow: var(--fable-button-gold-active-glow) !important;
}

.fable-button--blueprint-red:disabled {
    color: var(--fable-button-red-text) !important;
    -webkit-text-fill-color: var(--fable-button-red-text) !important;
    border-color: var(--fable-button-red-border) !important;
    background: var(--fable-button-red-fill-hover) !important;
    background-origin: border-box !important;
    background-clip: border-box !important;
    opacity: 1 !important;
    filter: none !important;
    box-shadow: var(--fable-button-red-active-glow) !important;
}

.fable-button--blueprint-red:disabled::before {
    background: transparent !important;
    box-shadow: var(--fable-button-red-active-glow) !important;
}

/* Keep Streamlit's inner label above the translucent fill and reflection. */
.fable-button--gold > div:first-child,
.fable-button--gold > div:first-child *,
.fable-button--gold-moving > div:first-child,
.fable-button--gold-moving > div:first-child *,
.fable-button--blueprint-red > div:first-child,
.fable-button--blueprint-red > div:first-child *,
.fable-button--icon-info > div:first-child,
.fable-button--icon-info > div:first-child *,
.fable-button--icon-delete > div:first-child,
.fable-button--icon-delete > div:first-child * {
    position: relative !important;
    z-index: 2 !important;
    background: transparent !important;
    color: inherit !important;
    -webkit-text-fill-color: currentColor !important;
    font-family: var(--fable-button-font-family) !important;
    font-size: var(--fable-button-font-size) !important;
    font-weight: var(--fable-button-font-weight) !important;
    letter-spacing: var(--fable-button-letter-spacing) !important;
}

.fable-button--gold [data-testid="stMarkdownContainer"],
.fable-button--gold [data-testid="stMarkdownContainer"] *,
.fable-button--gold-moving [data-testid="stMarkdownContainer"],
.fable-button--gold-moving [data-testid="stMarkdownContainer"] *,
.fable-button--blueprint-red [data-testid="stMarkdownContainer"],
.fable-button--blueprint-red [data-testid="stMarkdownContainer"] *,
.fable-button--icon-info [data-testid="stMarkdownContainer"],
.fable-button--icon-info [data-testid="stMarkdownContainer"] *,
.fable-button--icon-delete [data-testid="stMarkdownContainer"],
.fable-button--icon-delete [data-testid="stMarkdownContainer"] * {
    margin: 0 !important;
    color: inherit !important;
    -webkit-text-fill-color: currentColor !important;
    font-family: var(--fable-button-font-family) !important;
    font-size: var(--fable-button-font-size) !important;
    font-weight: var(--fable-button-font-weight) !important;
    letter-spacing: var(--fable-button-letter-spacing) !important;
    text-transform: uppercase !important;
}

/* Label wrapper for compact native-HTML controls inside isolated iframes. */
.fable-button__label {
    position: relative !important;
    z-index: 2 !important;
    color: inherit !important;
    -webkit-text-fill-color: currentColor !important;
    font: inherit !important;
    letter-spacing: inherit !important;
}

/* Streamlit wraps native button labels in a div. Keep icon glyphs at the
   shared icon size instead of letting the text-label rule shrink them. */
.fable-button--icon > div:first-child,
.fable-button--icon > div:first-child * {
    font-size: 22px !important;
    line-height: 1 !important;
    letter-spacing: 0 !important;
    text-transform: none !important;
}

/* ------------------------------------------------------------
   MOVING GOLD REFLECTION — optional animated edge-light add-on
   ------------------------------------------------------------ */
.fable-button--gold-moving > svg.fable-button-border-reflection {
    position: absolute !important;
    inset: 0 !important;
    z-index: 3 !important;
    display: block !important;
    width: 100% !important;
    height: 100% !important;
    overflow: visible !important;
    pointer-events: none !important;
}

/* ------------------------------------------------------------
   BLUEPRINT RED — dedicated red approval action
   ------------------------------------------------------------ */
.fable-button--blueprint-red {
    --fable-button-fill: var(--fable-button-red-fill);
    --fable-button-hover-fill: var(--fable-button-red-fill-hover);
    --fable-button-active-fill: var(--fable-button-red-fill-hover);
    border: 1px solid var(--fable-button-red-border) !important;
    background: var(--fable-button-fill) !important;
    background-origin: border-box !important;
    background-clip: border-box !important;
    color: var(--fable-button-red-text) !important;
    -webkit-text-fill-color: var(--fable-button-red-text) !important;
    box-shadow: var(--fable-button-red-inner-glow) !important;
}

.fable-button--blueprint-red::before {
    content: "" !important;
    position: absolute !important;
    inset: 0 !important;
    z-index: 1 !important;
    border-radius: calc(var(--fable-button-radius) - 1px) !important;
    background: transparent !important;
    pointer-events: none !important;
    transition: none !important;
}

.fable-button--blueprint-red:hover:not(:disabled) {
    color: var(--fable-button-red-text-hover) !important;
    -webkit-text-fill-color: var(--fable-button-red-text-hover) !important;
    border-color: var(--fable-button-red-border-hover) !important;
    transform: translateY(-2px) !important;
    background: var(--fable-button-hover-fill) !important;
    background-origin: border-box !important;
    background-clip: border-box !important;
    box-shadow: var(--fable-button-red-hover-outer-glow) !important;
}

.fable-button--blueprint-red:hover:not(:disabled)::before {
    background: transparent !important;
    box-shadow: var(--fable-button-red-hover-glow) !important;
}

.fable-button--blueprint-red:active:not(:disabled) {
    color: var(--fable-button-red-text-hover) !important;
    -webkit-text-fill-color: var(--fable-button-red-text-hover) !important;
    transform: translateY(0) !important;
    box-shadow: none !important;
}

.fable-button--blueprint-red:active:not(:disabled)::before {
    background: transparent !important;
    box-shadow: var(--fable-button-red-active-glow) !important;
}

.fable-button--blueprint-red:focus:not(:active):not(:hover),
.fable-button--blueprint-red:focus-visible:not(:active):not(:hover) {
    outline: none !important;
    color: var(--fable-button-red-text) !important;
    -webkit-text-fill-color: var(--fable-button-red-text) !important;
    border-color: var(--fable-button-red-border) !important;
    box-shadow: none !important;
}

.fable-button--blueprint-red:focus:not(:active):not(:hover)::before,
.fable-button--blueprint-red:focus-visible:not(:active):not(:hover)::before {
    box-shadow: var(--fable-button-red-inner-glow) !important;
}

.fable-button--blueprint-red > svg.fable-button-border-reflection {
    position: absolute !important;
    inset: 0 !important;
    z-index: 3 !important;
    display: block !important;
    width: 100% !important;
    height: 100% !important;
    overflow: visible !important;
    pointer-events: none !important;
}

/* ------------------------------------------------------------
   INACTIVE — muted, locked and non-navigating controls
   The gentle lift/press remains; no gold glow or moving reflection is used.
   ------------------------------------------------------------ */
.fable-button--inactive {
    box-sizing: border-box !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    gap: 8px !important;
    min-height: var(--fable-button-min-height) !important;
    padding: 13px !important;
    border: 1px solid var(--fable-button-inactive-border) !important;
    border-radius: var(--fable-button-radius) !important;
    background: var(--fable-button-inactive-fill) !important;
    background-image: none !important;
    color: var(--fable-button-inactive-text) !important;
    -webkit-text-fill-color: var(--fable-button-inactive-text) !important;
    font-family: var(--fable-button-font-family) !important;
    font-size: var(--fable-button-font-size) !important;
    font-weight: var(--fable-button-font-weight) !important;
    letter-spacing: var(--fable-button-letter-spacing) !important;
    line-height: 1.15 !important;
    text-align: center !important;
    text-transform: uppercase !important;
    text-shadow: none !important;
    box-shadow: none !important;
    filter: none !important;
    opacity: 1 !important;
    cursor: default !important;
    user-select: none !important;
    pointer-events: auto !important;
    transition: transform .22s ease !important;
}

.fable-button--inactive:hover {
    color: var(--fable-button-inactive-text) !important;
    -webkit-text-fill-color: var(--fable-button-inactive-text) !important;
    border-color: var(--fable-button-inactive-border) !important;
    background: var(--fable-button-inactive-fill) !important;
    transform: translateY(-2px) !important;
    box-shadow: none !important;
}

.fable-button--inactive:active {
    color: var(--fable-button-inactive-text) !important;
    -webkit-text-fill-color: var(--fable-button-inactive-text) !important;
    transform: translateY(0) !important;
}

.fable-button--inactive span {
    margin: 0 !important;
    color: var(--fable-button-inactive-text) !important;
    -webkit-text-fill-color: var(--fable-button-inactive-text) !important;
    font-family: var(--fable-button-font-family) !important;
    font-size: var(--fable-button-font-size) !important;
    font-weight: var(--fable-button-font-weight) !important;
    line-height: 16px !important;
    letter-spacing: var(--fable-button-letter-spacing) !important;
}

.fable-button--inactive > svg.fable-button-border-reflection {
    display: none !important;
}


/* ------------------------------------------------------------
   BLUEPRINT RED INACTIVE — same geometry as inactive, red palette
   No moving reflection or active glow is used while unavailable.
   ------------------------------------------------------------ */
.fable-button--blueprint-red-inactive {
    box-sizing: border-box !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    gap: 8px !important;
    min-height: var(--fable-button-min-height) !important;
    padding: 13px !important;
    border: 1px solid var(--fable-button-red-inactive-border) !important;
    border-radius: var(--fable-button-radius) !important;
    background: var(--fable-button-red-inactive-fill) !important;
    background-image: none !important;
    color: var(--fable-button-red-inactive-text) !important;
    -webkit-text-fill-color: var(--fable-button-red-inactive-text) !important;
    font-family: var(--fable-button-font-family) !important;
    font-size: var(--fable-button-font-size) !important;
    font-weight: var(--fable-button-font-weight) !important;
    letter-spacing: var(--fable-button-letter-spacing) !important;
    line-height: 1.15 !important;
    text-align: center !important;
    text-transform: uppercase !important;
    text-shadow: none !important;
    box-shadow: none !important;
    filter: none !important;
    opacity: 1 !important;
    cursor: default !important;
    user-select: none !important;
    pointer-events: auto !important;
    transition: transform .22s ease !important;
}

.fable-button--blueprint-red-inactive:hover {
    color: var(--fable-button-red-inactive-text) !important;
    -webkit-text-fill-color: var(--fable-button-red-inactive-text) !important;
    border-color: var(--fable-button-red-inactive-border) !important;
    background: var(--fable-button-red-inactive-fill) !important;
    transform: translateY(-2px) !important;
    box-shadow: none !important;
}

.fable-button--blueprint-red-inactive:active {
    color: var(--fable-button-red-inactive-text) !important;
    -webkit-text-fill-color: var(--fable-button-red-inactive-text) !important;
    transform: translateY(0) !important;
}

.fable-button--blueprint-red-inactive span {
    margin: 0 !important;
    color: var(--fable-button-red-inactive-text) !important;
    -webkit-text-fill-color: var(--fable-button-red-inactive-text) !important;
    font-family: var(--fable-button-font-family) !important;
    font-size: var(--fable-button-font-size) !important;
    font-weight: var(--fable-button-font-weight) !important;
    line-height: 16px !important;
    letter-spacing: var(--fable-button-letter-spacing) !important;
}

.fable-button--blueprint-red-inactive > svg.fable-button-border-reflection {
    display: none !important;
}

/* ------------------------------------------------------------
   SHARED LOCK ICON — one drawn padlock for every inactive control
   ------------------------------------------------------------ */
.fable-button__lock {
    position: relative !important;
    display: inline-block !important;
    width: 14px !important;
    height: 16px !important;
    flex: 0 0 14px !important;
    color: var(--fable-button-inactive-text) !important;
}

.fable-button__lock::before {
    content: "" !important;
    position: absolute !important;
    top: 0 !important;
    left: 3px !important;
    width: 8px !important;
    height: 9px !important;
    box-sizing: border-box !important;
    border: 1.5px solid currentColor !important;
    border-bottom: 0 !important;
    border-radius: 6px 6px 0 0 !important;
}

.fable-button__lock::after {
    content: "" !important;
    position: absolute !important;
    left: 1px !important;
    bottom: 0 !important;
    width: 12px !important;
    height: 9px !important;
    box-sizing: border-box !important;
    border: 1.5px solid currentColor !important;
    border-radius: 2px !important;
}

/* ------------------------------------------------------------
   OPTIONAL COMPACT SIZE — small top navigation controls
   ------------------------------------------------------------ */
.fable-button--compact {
    min-height: 42px !important;
    height: 42px !important;
    padding: 0 8px !important;
    font-size: 11px !important;
    letter-spacing: 1px !important;
}

@media (max-width: 850px) {
    .fable-button--compact {
        min-height: 38px !important;
        height: 38px !important;
        padding: 6px 8px !important;
        font-size: 9px !important;
        letter-spacing: .4px !important;
    }
}

@media (max-width: 520px) {
    .fable-button--compact {
        padding: 5px 4px !important;
        font-size: 8px !important;
        letter-spacing: 0 !important;
    }
}

/* ICON MODIFIER — square utility-button geometry for navigation controls. */
.fable-button--icon {
    display: inline-grid !important;
    place-items: center !important;
    width: 42px !important;
    min-width: 42px !important;
    height: 42px !important;
    min-height: 42px !important;
    padding: 0 !important;
    font-size: 22px !important;
    line-height: 1 !important;
    letter-spacing: 0 !important;
}

/* Small structure controls use cream outlines and glyphs on a dark face,
   with shared hover/press feedback and no moving edge reflection. */
.fable-button--icon-info,
.fable-button--icon-delete {
    appearance: none !important;
    -webkit-appearance: none !important;
    display: inline-grid !important;
    place-items: center !important;
    box-sizing: border-box !important;
    width: 20px !important;
    min-width: 20px !important;
    max-width: 20px !important;
    height: 20px !important;
    min-height: 20px !important;
    max-height: 20px !important;
    margin: 0 !important;
    padding: 0 !important;
    border-radius: 4px !important;
    background-image: none !important;
    font: 700 10px/1 Arial, sans-serif !important;
    letter-spacing: 0 !important;
    text-align: center !important;
    text-transform: none !important;
    text-shadow: none !important;
    filter: none !important;
    opacity: 1 !important;
    cursor: pointer !important;
    transition:
        color .22s ease,
        border-color .22s ease,
        background .22s ease,
        box-shadow .22s ease,
        transform .22s ease !important;
}

.fable-button--icon-info,
.fable-button--icon-delete {
    border: 1.5px solid transparent !important;
    background: transparent !important;
    color: #F1E6D2 !important;
    -webkit-text-fill-color: #F1E6D2 !important;
    box-shadow: none !important;
}

.fable-button--icon-info::before,
.fable-button--icon-delete::before {
    content: "" !important;
    position: absolute !important;
    inset: 0 !important;
    z-index: 1 !important;
    border-radius: 4px !important;
    background: transparent !important;
    pointer-events: none !important;
    transition: none !important;
}

.fable-button--icon-info:hover:not(:disabled):not([aria-disabled="true"]):not([data-disabled="true"]) {
    border-color: #F1E6D2 !important;
    color: #FFF8EA !important;
    -webkit-text-fill-color: #FFF8EA !important;
    background: #1828B0 !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 0 9px rgba(24,40,176,.34) !important;
}

.fable-button--icon-delete:hover:not(:disabled):not([aria-disabled="true"]):not([data-disabled="true"]) {
    border-color: #F1E6D2 !important;
    color: #FFF8EA !important;
    -webkit-text-fill-color: #FFF8EA !important;
    background: #B74340 !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 0 9px rgba(183,67,64,.28) !important;
}

.fable-button--icon-info:hover:not(:disabled):not([aria-disabled="true"]):not([data-disabled="true"])::before {
    box-shadow: inset 0 0 7px rgba(205,211,255,.16) !important;
}

.fable-button--icon-delete:hover:not(:disabled):not([aria-disabled="true"]):not([data-disabled="true"])::before {
    box-shadow: inset 0 0 7px rgba(255,230,220,.12) !important;
}

.fable-button--icon-info:active:not(:disabled),
.fable-button--icon-delete:active:not(:disabled) {
    transform: translateY(0) scale(.97) !important;
    box-shadow: none !important;
}

.fable-button--icon-info:active:not(:disabled)::before,
.fable-button--icon-delete:active:not(:disabled)::before {
    box-shadow: var(--fable-button-gold-active-glow) !important;
}

.fable-button--icon-info:focus,
.fable-button--icon-delete:focus,
.fable-button--icon-info:focus-visible,
.fable-button--icon-delete:focus-visible {
    outline: none !important;
}

.fable-button--icon-info:focus-visible,
.fable-button--icon-delete:focus-visible {
    border-color: #F1E6D2 !important;
}

.fable-button--icon-info:disabled,
.fable-button--icon-info[aria-disabled="true"],
.fable-button--icon-info[data-disabled="true"] {
    border-color: var(--fable-button-blue-inactive-border) !important;
    background: var(--fable-button-blue-inactive-fill) !important;
    color: var(--fable-button-blue-inactive-text) !important;
    -webkit-text-fill-color: var(--fable-button-blue-inactive-text) !important;
}

.fable-button--icon-delete:disabled,
.fable-button--icon-delete[aria-disabled="true"],
.fable-button--icon-delete[data-disabled="true"] {
    border-color: var(--fable-button-red-inactive-border) !important;
    background: var(--fable-button-red-inactive-fill) !important;
    color: var(--fable-button-red-inactive-text) !important;
    -webkit-text-fill-color: var(--fable-button-red-inactive-text) !important;
}

.fable-button--icon-info:disabled,
.fable-button--icon-info[aria-disabled="true"],
.fable-button--icon-info[data-disabled="true"],
.fable-button--icon-delete:disabled,
.fable-button--icon-delete[aria-disabled="true"],
.fable-button--icon-delete[data-disabled="true"] {
    box-shadow: none !important;
    cursor: not-allowed !important;
    transform: none !important;
}

.fable-button--icon-info:disabled::before,
.fable-button--icon-info[aria-disabled="true"]::before,
.fable-button--icon-info[data-disabled="true"]::before,
.fable-button--icon-delete:disabled::before,
.fable-button--icon-delete[aria-disabled="true"]::before,
.fable-button--icon-delete[data-disabled="true"]::before {
    box-shadow: none !important;
}

.fable-button--icon-info > div:first-child,
.fable-button--icon-info > div:first-child *,
.fable-button--icon-delete > div:first-child,
.fable-button--icon-delete > div:first-child * {
    position: relative !important;
    z-index: 2 !important;
    margin: 0 !important;
    color: inherit !important;
    -webkit-text-fill-color: currentColor !important;
    font: inherit !important;
    letter-spacing: 0 !important;
    text-transform: none !important;
}

.fable-button--icon-info > svg.fable-button-border-reflection,
.fable-button--icon-delete > svg.fable-button-border-reflection {
    position: absolute !important;
    inset: 0 !important;
    z-index: 3 !important;
    display: block !important;
    width: 100% !important;
    height: 100% !important;
    overflow: visible !important;
    pointer-events: none !important;
}

/* ------------------------------------------------------------
   ICON CLOSE — compact popup close control.
   This deliberately does NOT inherit the 42px utility-button size,
   the active gold CTA fill, or the moving-light effect.
   ------------------------------------------------------------ */
.fable-button--icon-close {
    appearance: none !important;
    -webkit-appearance: none !important;
    position: absolute !important;
    z-index: 5 !important;
    top: -4px !important;
    right: -5px !important;
    display: grid !important;
    place-items: center !important;
    box-sizing: border-box !important;
    width: 28px !important;
    min-width: 28px !important;
    max-width: 28px !important;
    height: 28px !important;
    min-height: 28px !important;
    max-height: 28px !important;
    margin: 0 !important;
    padding: 0 !important;
    border: 1px solid rgba(214,183,126,.38) !important;
    border-radius: 6px !important;
    color: #D6B77E !important;
    -webkit-text-fill-color: #D6B77E !important;
    background: rgba(8,10,15,.82) !important;
    background-image: none !important;
    font: 18px/1 Georgia, serif !important;
    letter-spacing: 0 !important;
    text-align: center !important;
    text-transform: none !important;
    text-shadow: none !important;
    box-shadow: none !important;
    filter: none !important;
    opacity: 1 !important;
    cursor: pointer !important;
    user-select: none !important;
    pointer-events: auto !important;
    transform: translateY(0) scale(1) !important;
    transition:
        color .2s ease,
        border-color .2s ease,
        background .2s ease,
        box-shadow .22s ease,
        transform .22s ease !important;
}

/* Match the shared button feedback: a small lift on hover and a pressed
   movement on click. Position and 28px geometry remain fixed. */
.fable-button--icon-close:hover:not(:disabled) {
    border-color: #D6B77E !important;
    color: #F1E6D2 !important;
    -webkit-text-fill-color: #F1E6D2 !important;
    background: rgba(8,10,15,.82) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 0 10px rgba(214,183,126,.16) !important;
}

.fable-button--icon-close:active:not(:disabled) {
    outline: none !important;
    border-color: #D6B77E !important;
    color: #F1E6D2 !important;
    -webkit-text-fill-color: #F1E6D2 !important;
    background: rgba(8,10,15,.82) !important;
    transform: translateY(0) scale(.98) !important;
    box-shadow: inset 0 0 7px rgba(214,183,126,.14) !important;
}

.fable-button--icon-close:focus,
.fable-button--icon-close:focus-visible {
    outline: none !important;
}

.fable-button--icon-close:focus:not(:hover):not(:active),
.fable-button--icon-close:focus-visible:not(:hover):not(:active) {
    border-color: rgba(214,183,126,.38) !important;
    color: #D6B77E !important;
    -webkit-text-fill-color: #D6B77E !important;
    background: rgba(8,10,15,.82) !important;
    transform: translateY(0) scale(1) !important;
    box-shadow: none !important;
}

/* ------------------------------------------------------------
   TILE — same gold interaction and edge-light animation as GOLD MOVING.
   The only intentional difference is the translucent map-panel surface.
   ------------------------------------------------------------ */
.fable-button--tile {
    appearance: none !important;
    -webkit-appearance: none !important;
    position: relative !important;
    isolation: isolate !important;
    box-sizing: border-box !important;
    border: 1px solid var(--fable-button-gold-border) !important;
    border-radius: 9px !important;
    background: linear-gradient(145deg, rgba(24,22,18,.70), rgba(8,11,17,.64)) !important;
    background-origin: border-box !important;
    background-clip: border-box !important;
    box-shadow: none !important;
    backdrop-filter: blur(3px) saturate(1.05) !important;
    -webkit-backdrop-filter: blur(3px) saturate(1.05) !important;
    text-transform: none !important;
    text-shadow: none !important;
    filter: none !important;
    opacity: 1 !important;
    cursor: pointer !important;
    overflow: visible !important;
    transition:
        color .22s ease,
        border-color .22s ease,
        box-shadow .22s ease,
        transform .22s ease !important;
}

.fable-button--tile::before {
    content: "" !important;
    position: absolute !important;
    inset: 0 !important;
    z-index: 1 !important;
    border-radius: 8px !important;
    background: transparent !important;
    box-shadow: var(--fable-button-gold-inner-glow) !important;
    pointer-events: none !important;
    transition: none !important;
}

/* The tile keeps its translucent surface while using the exact GOLD MOVING
   lift, gold border response and outer/inner hover glow. */
.fable-button--tile:hover:not(:disabled) {
    border-color: var(--fable-button-gold-border-hover) !important;
    transform: translateY(-2px) !important;
    background: linear-gradient(145deg, rgba(36,30,21,.74), rgba(8,11,17,.68)) !important;
    background-origin: border-box !important;
    background-clip: border-box !important;
    box-shadow: var(--fable-button-gold-hover-outer-glow) !important;
}

.fable-button--tile:hover:not(:disabled)::before {
    background: transparent !important;
    box-shadow: var(--fable-button-gold-hover-glow) !important;
}

.fable-button--tile:active:not(:disabled) {
    transform: translateY(0) !important;
    background: linear-gradient(145deg, rgba(24,22,18,.70), rgba(8,11,17,.64)) !important;
    background-origin: border-box !important;
    background-clip: border-box !important;
    box-shadow: none !important;
}

.fable-button--tile:active:not(:disabled)::before {
    background: transparent !important;
    box-shadow: var(--fable-button-gold-active-glow) !important;
}

.fable-button--tile:focus:not(:active):not(:hover),
.fable-button--tile:focus-visible:not(:active):not(:hover) {
    outline: none !important;
    border-color: var(--fable-button-gold-border) !important;
    background: linear-gradient(145deg, rgba(24,22,18,.70), rgba(8,11,17,.64)) !important;
    background-origin: border-box !important;
    background-clip: border-box !important;
    box-shadow: none !important;
}

.fable-button--tile:focus:not(:active):not(:hover)::before,
.fable-button--tile:focus-visible:not(:active):not(:hover)::before {
    box-shadow: var(--fable-button-gold-inner-glow) !important;
}

/* Selection remains independent of progress status. The selected tile
   uses the approved Blueprint treatment: a restrained 1.5px frame and a
   2px gold accent on the left. */
.fable-button--tile.fable-button--tile-active {
    border: 1.5px solid #D6B77E !important;
    border-color: #D6B77E !important;
    box-shadow:
        inset 2px 0 #D6B77E,
        0 0 0 1px rgba(214,183,126,.20),
        0 0 12px rgba(214,183,126,.09) !important;
}

/* Keep the selected accent while preserving the same GOLD MOVING hover. */
.fable-button--tile.fable-button--tile-active:hover:not(:disabled) {
    border: 1.5px solid var(--fable-button-gold-border-hover) !important;
    border-color: var(--fable-button-gold-border-hover) !important;
    transform: translateY(-2px) !important;
    background: linear-gradient(145deg, rgba(36,30,21,.74), rgba(8,11,17,.68)) !important;
    background-origin: border-box !important;
    background-clip: border-box !important;
    box-shadow:
        inset 2px 0 #D6B77E,
        var(--fable-button-gold-hover-outer-glow) !important;
}

/* The press state keeps the selected accent while using GOLD MOVING's press-in. */
.fable-button--tile.fable-button--tile-active:active:not(:disabled) {
    border: 1.5px solid #D6B77E !important;
    transform: translateY(0) !important;
    background: linear-gradient(145deg, rgba(24,22,18,.70), rgba(8,11,17,.64)) !important;
    background-origin: border-box !important;
    background-clip: border-box !important;
    box-shadow: inset 2px 0 #D6B77E !important;
}

/* A selected tile must retain its frame and left accent while it keeps focus. */
.fable-button--tile.fable-button--tile-active:focus:not(:active):not(:hover),
.fable-button--tile.fable-button--tile-active:focus-visible:not(:active):not(:hover) {
    outline: none !important;
    border: 1.5px solid #D6B77E !important;
    border-color: #D6B77E !important;
    box-shadow:
        inset 2px 0 #D6B77E,
        0 0 0 1px rgba(214,183,126,.20),
        0 0 12px rgba(214,183,126,.09) !important;
}

.fable-button--tile.fable-button--tile-inactive:not(:hover):not(:active):not(:focus):not(:focus-visible) {
    box-shadow: none !important;
}

/* The travelling reflection is the same SVG edge-light used by GOLD MOVING. */
.fable-button--gold-moving > svg.fable-button-border-reflection,
.fable-button--tile > svg.fable-button-border-reflection {
    position: absolute !important;
    inset: 0 !important;
    z-index: 3 !important;
    display: block !important;
    width: 100% !important;
    height: 100% !important;
    overflow: visible !important;
    pointer-events: none !important;
}

/* Progress lock is independent from selection. Locked stage tiles remain
   clickable and keep the same shared gold outline and hover/press behavior. */
.fable-button--tile[data-status="locked"] {
    border-color: var(--fable-button-gold-border) !important;
}


"""


# ============================================================
# SHARED RUNTIME — CLASS ASSIGNMENT AND OPTIONAL MOVING REFLECTION
# ============================================================

BUTTON_RUNTIME_JS = r"""
(() => {
  try {
    const parentWindow = window.parent;
    const parentDocument = parentWindow.document;
    const targets = JSON.parse(document.body.dataset.buttonTargets || "[]");
    const sharedStyleId = document.body.dataset.buttonStyleId || "";
    const sharedStyles = document.body.dataset.buttonStyles || "";

    // Put the shared stylesheet in a stable node owned by the parent <head>.
    // The previous implementation reused any element with sharedStyleId. If
    // that element still lived inside Streamlit's rerendered <body>, it was
    // updated in place but never moved to the head, so the next rerun removed
    // it along with its Streamlit container.
    if (sharedStyleId && sharedStyles) {
      const styleHost = parentDocument.head || parentDocument.documentElement;
      const existingStyle = parentDocument.getElementById(sharedStyleId);
      const persistentStyleId = sharedStyleId + "--persistent";

      // Reuse the legacy ID only when it is already in <head>. Otherwise use
      // a separate permanent node, leaving React-owned body nodes untouched.
      let sharedStyle = (
        existingStyle && existingStyle.parentNode === styleHost
      ) ? existingStyle : parentDocument.getElementById(persistentStyleId);

      if (!sharedStyle) {
        sharedStyle = parentDocument.createElement("style");
        sharedStyle.id = persistentStyleId;
        sharedStyle.setAttribute("data-fable-button-system", "true");
        styleHost.appendChild(sharedStyle);
      }
      if (sharedStyle.textContent !== sharedStyles) {
        sharedStyle.textContent = sharedStyles;
      }

      // Neutralize the legacy body style after the head copy is ready. This
      // avoids two competing copies of the shared stylesheet during hot reload.
      if (existingStyle && existingStyle.parentNode !== styleHost) {
        existingStyle.disabled = true;
        existingStyle.textContent = "";
      }
    }

    if (!targets.length || !sharedStyleId) return;

    // A Streamlit rerun replaces this helper iframe. Reuse one active observer
    // per helper key so observers from previous iframe instances cannot keep
    // reattaching/refighting button state after their component is removed.
    const runtimeRegistry = parentWindow.__fableButtonRuntimeRegistry ||
      (parentWindow.__fableButtonRuntimeRegistry = new Map());
    const runtimeId = sharedStyleId;
    const previousCleanup = runtimeRegistry.get(runtimeId);
    if (typeof previousCleanup === "function") previousCleanup();

    const svgNS = "http://www.w3.org/2000/svg";
    const reducedMotion = parentWindow.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const attached = new Map();
    const variantClasses = Object.values({
      gold: "fable-button--gold",
      gold_moving: "fable-button--gold-moving",
      blueprint_red: "fable-button--blueprint-red",
      blueprint_red_inactive: "fable-button--blueprint-red-inactive",
      inactive: "fable-button--inactive",
      icon_close: "fable-button--icon-close",
      icon_info: "fable-button--icon-info",
      icon_delete: "fable-button--icon-delete",
      tile: "fable-button--tile"
    });

    const layers = [
      [252,2.50,"#F2C45E",.12,"1.50px"], [234,2.42,"#F3C664",.16,"1.35px"],
      [216,2.34,"#F4C96B",.21,"1.20px"], [198,2.26,"#F5CD73",.27,"1.05px"],
      [180,2.18,"#F6D17C",.34,".90px"], [162,2.10,"#F7D585",.42,".75px"],
      [144,2.02,"#F8D98F",.51,".60px"], [126,1.94,"#F9DD99",.60,".48px"],
      [108,1.86,"#FAE1A5",.69,".38px"], [90,1.78,"#FBE6B2",.78,".28px"],
      [72,1.68,"#FCEBC2",.88,".14px"], [54,1.55,"#FFF2D4",.96,"none"]
    ];
    const redPalette = [
      "#7F202B", "#8D2631", "#9B2D38", "#A9343F",
      "#B73B46", "#C4424D", "#D04A55", "#DC525D",
      "#E65A65", "#EF6570", "#F77982", "#FF9299"
    ];
    const bluePalette = [
      "#151C61", "#1A267E", "#202F9D", "#2638CC",
      "#3144D6", "#3C50DF", "#485DE8", "#5369EF",
      "#6573F0", "#7F8AF4", "#A1A9FA", "#C8CDFF"
    ];
    const variableNames = [
      "--fable-button-fill",
      "--fable-button-hover-fill",
      "--fable-button-active-fill"
    ];

    function effectiveVariant(button, config) {
      // A temporarily disabled button is still the same visual variant.
      // Processing/disabled appearance is handled by its :disabled CSS rules.
      // Only an explicit inactiveWhen condition represents a deliberate
      // locked/unavailable design state.
      if (config.inactiveWhen && parentDocument.querySelector(config.inactiveWhen)) {
        return "inactive";
      }
      return config.variant || "gold";
    }

    function buttonIsActive(button, config) {
      if (
        !button.isConnected ||
        button.disabled ||
        button.getAttribute("aria-disabled") === "true" ||
        button.getAttribute("data-disabled") === "true"
      ) return false;
      if (config.activeSelector && !parentDocument.querySelector(config.activeSelector)) return false;
      return true;
    }

    function setButtonVariables(button, config, variant) {
      const customFills = variant === "blueprint_red"
        ? [config.background || null, config.hoverBackground || null, config.activeBackground || null]
        : [config.background || null, config.hoverBackground || null, config.activeBackground || null];

      variableNames.forEach((name, index) => {
        const value = customFills[index];
        if (value) {
          if (button.style.getPropertyValue(name) !== value || button.style.getPropertyPriority(name) !== "important") {
            button.style.setProperty(name, value, "important");
          }
        } else if (button.style.getPropertyValue(name)) {
          button.style.removeProperty(name);
        }
      });
    }

    function stop(entry) {
      entry.animations.forEach(animation => animation.cancel());
      entry.animations = [];
    }

    function removeReflection(entry) {
      stop(entry);
      entry.resizeObserver?.disconnect();
      entry.svg?.remove();
      entry.svg = null;
      entry.paths = [];
      entry.width = 0;
      entry.height = 0;
    }

    function addReflection(entry) {
      if (entry.svg || !entry.button.isConnected) return;
      const button = entry.button;
      button.querySelectorAll(":scope > svg.fable-button-border-reflection").forEach(node => node.remove());

      const svg = parentDocument.createElementNS(svgNS, "svg");
      svg.setAttribute("class", "fable-button-border-reflection");
      svg.setAttribute("aria-hidden", "true");
      svg.setAttribute("focusable", "false");
      svg.setAttribute("preserveAspectRatio", "none");
      svg.style.cssText = "position:absolute;inset:0;display:block;width:100%;height:100%;overflow:visible;pointer-events:none;z-index:3;opacity:0";
      button.appendChild(svg);
      entry.svg = svg;
      entry.resizeObserver = new parentWindow.ResizeObserver(() => updateGeometry(entry));
      entry.resizeObserver.observe(button);
      updateGeometry(entry);
    }

    function updateGeometry(entry) {
      const button = entry.button;
      if (!entry.svg || !button.isConnected) return;
      const width = Math.round(button.clientWidth);
      const height = Math.round(button.clientHeight);
      if (width < 4 || height < 4 || (width === entry.width && height === entry.height)) return;

      entry.width = width;
      entry.height = height;
      stop(entry);
      entry.svg.replaceChildren();
      entry.paths = [];

      const style = parentWindow.getComputedStyle(button);
      const inset = 1.35;
      const radius = Math.max(1.5, Math.min((parseFloat(style.borderTopLeftRadius) || 7) - inset, height / 2 - inset));
      const left = inset, top = inset, right = width - inset, bottom = height - inset;
      const d = [
        `M ${left+radius} ${top}`, `H ${right-radius}`,
        `Q ${right} ${top} ${right} ${top+radius}`, `V ${bottom-radius}`,
        `Q ${right} ${bottom} ${right-radius} ${bottom}`, `H ${left+radius}`,
        `Q ${left} ${bottom} ${left} ${bottom-radius}`, `V ${top+radius}`,
        `Q ${left} ${top} ${left+radius} ${top}`, "Z"
      ].join(" ");

      const isRed = entry.variant === "blueprint_red" || entry.variant === "icon_delete";
      const isBlue = entry.variant === "icon_info";
      [0,500].forEach(phase => layers.forEach(([length, strokeWidth, goldColor, opacity, blur], index) => {
        const path = parentDocument.createElementNS(svgNS, "path");
        path.setAttribute("d", d);
        path.setAttribute("fill", "none");
        path.setAttribute("stroke", isRed ? redPalette[index] : (isBlue ? bluePalette[index] : goldColor));
        path.setAttribute("stroke-width", String(strokeWidth));
        path.setAttribute("stroke-opacity", String(opacity));
        path.setAttribute("stroke-linecap", "round");
        path.setAttribute("stroke-linejoin", "round");
        path.setAttribute("pathLength", "1000");
        path.setAttribute("stroke-dasharray", `${length} ${1000-length}`);
        if (blur !== "none") path.style.filter = `blur(${blur})`;
        entry.svg.appendChild(path);
        entry.paths.push({path, offset:phase-index*18});
      }));
      if (entry.active) start(entry);
    }

    function start(entry) {
      if (reducedMotion || entry.animations.length || !entry.active || !entry.svg) return;
      entry.paths.forEach(({path, offset}) => {
        entry.animations.push(path.animate(
          [{strokeDashoffset:String(offset)},{strokeDashoffset:String(offset-1000)}],
          {duration:5600,iterations:Infinity,easing:"linear"}
        ));
      });
    }

    function rememberInlineStyles(button) {
      return {
        position: button.style.getPropertyValue("position"),
        positionPriority: button.style.getPropertyPriority("position"),
        isolation: button.style.getPropertyValue("isolation"),
        isolationPriority: button.style.getPropertyPriority("isolation")
      };
    }

    function restoreInlineStyles(button, original) {
      if (!original) return;
      if (original.position) button.style.setProperty("position", original.position, original.positionPriority);
      else button.style.removeProperty("position");
      if (original.isolation) button.style.setProperty("isolation", original.isolation, original.isolationPriority);
      else button.style.removeProperty("isolation");
    }

    function syncEntry(button, config) {
      let entry = attached.get(button);
      if (!entry) {
        entry = {
          button,
          originalStyles: rememberInlineStyles(button),
          variant: null,
          svg: null,
          animations: [],
          paths: [],
          width: 0,
          height: 0,
          active: false,
          resizeObserver: null
        };
        attached.set(button, entry);
      }

      const variant = effectiveVariant(button, config);
      if (variant !== entry.variant) {
        variantClasses.forEach(name => button.classList.remove(name));
        button.classList.add("fable-button");
        button.classList.add(`fable-button--${variant.replaceAll("_", "-")}`);
        entry.variant = variant;
      }

      button.classList.toggle("fable-button--compact", Boolean(config.compact));
      button.classList.toggle("fable-button--icon", Boolean(config.icon));

      // Tile selection is independent of hover/focus and of progress state.
      // Screens can provide a selector that identifies the selected tile's
      // surrounding Streamlit wrapper; the shared runtime then keeps the
      // selected modifier on the actual button across rerenders.
      if (variant === "tile" && config.selectedWhen) {
        const selected = Boolean(parentDocument.querySelector(config.selectedWhen));
        button.classList.toggle("fable-button--tile-active", selected);
        button.classList.toggle("fable-button--tile-inactive", !selected);
      }

      setButtonVariables(button, config, variant);
      // Popup close controls are anchored to their own panel corner. Do not
      // force them into the normal relative-positioned CTA layer; their
      // dedicated CSS variant owns absolute placement and compact geometry.
      if (variant === "icon_close") {
        button.style.removeProperty("position");
        button.style.removeProperty("isolation");
      } else {
        if (button.style.getPropertyValue("position") !== "relative" || button.style.getPropertyPriority("position") !== "important") {
          button.style.setProperty("position", "relative", "important");
        }
        if (button.style.getPropertyValue("isolation") !== "isolate" || button.style.getPropertyPriority("isolation") !== "important") {
          button.style.setProperty("isolation", "isolate", "important");
        }
      }

      const wantsReflection = Boolean(config.movingLight) &&
        variant !== "inactive" && variant !== "blueprint_red_inactive";
      if (wantsReflection) addReflection(entry);
      else if (entry.svg) removeReflection(entry);

      entry.active = wantsReflection && buttonIsActive(button, config);
      if (entry.svg) {
        const opacity = entry.active ? "1" : "0";
        if (entry.svg.style.opacity !== opacity) entry.svg.style.opacity = opacity;
        if (entry.active) start(entry);
        else stop(entry);
      }
    }

    let disposed = false;

    function attachAll() {
      if (disposed) return;
      const seen = new Set();
      targets.forEach(config => {
        parentDocument.querySelectorAll(config.selector).forEach(button => {
          seen.add(button);
          syncEntry(button, config);
        });
      });

      attached.forEach((entry, button) => {
        if (!button.isConnected || !seen.has(button)) {
          removeReflection(entry);
          variantClasses.forEach(name => button.classList.remove(name));
          button.classList.remove("fable-button", "fable-button--compact", "fable-button--icon");
          variableNames.forEach(name => button.style.removeProperty(name));
          restoreInlineStyles(button, entry.originalStyles);
          attached.delete(button);
        }
      });
    }

    // Apply button classes and their mask before the browser paints the
    // newly-rendered Streamlit controls.
    const observer = new parentWindow.MutationObserver(attachAll);

    function cleanup() {
      if (disposed) return;
      disposed = true;
      observer.disconnect();

      const ownsRuntime = runtimeRegistry.get(runtimeId) === cleanup;
      attached.forEach((entry, button) => {
        removeReflection(entry);

        // A replaced helper may be cleaned after its successor has started.
        // In that case it may stop its own animation, but must not strip the
        // successor's classes or inline setup from the same live button.
        if (ownsRuntime) {
          variantClasses.forEach(name => button.classList.remove(name));
          button.classList.remove("fable-button", "fable-button--compact", "fable-button--icon");
          variableNames.forEach(name => button.style.removeProperty(name));
          restoreInlineStyles(button, entry.originalStyles);
        }
      });
      attached.clear();

      if (ownsRuntime) {
        runtimeRegistry.delete(runtimeId);
      }

      // Remove both listeners; this cleanup can be invoked by the successor
      // runtime, the iframe's pagehide, or the parent page's beforeunload.
      window.removeEventListener("pagehide", cleanup);
      parentWindow.removeEventListener("beforeunload", cleanup);
    }

    runtimeRegistry.set(runtimeId, cleanup);
    observer.observe(parentDocument.documentElement, {
      childList:true,
      subtree:true,
      attributes:true,
      attributeFilter:["class","style","disabled","aria-disabled","data-disabled","kind"]
    });
    attachAll();

    // parentWindow.beforeunload alone is insufficient: Streamlit replaces
    // components.html iframes during reruns without unloading the parent tab.
    window.addEventListener("pagehide", cleanup, {once:true});
    parentWindow.addEventListener("beforeunload", cleanup, {once:true});

  } catch (error) {
    console.warn("Fable Realm button system could not initialize:", error);
  }
})();
"""


# ============================================================
# PUBLIC API — REGISTER SCREEN BUTTONS WITH GLOBAL STYLES
# ============================================================


def button_class(variant):
    """Return the public CSS class for a static HTML button element."""
    if variant not in BUTTON_CLASSES:
        raise ValueError(f"Unsupported button variant: {variant!r}.")
    return BUTTON_CLASSES[variant]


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
    aliases = {variant: [] for variant in BUTTON_VARIANTS}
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

    for variant, class_name in BUTTON_CLASSES.items():
        selectors = aliases.get(variant, [])
        if not selectors:
            continue

        # :where() keeps the screen wrapper selectors at zero specificity.
        # This lets existing screen-level responsive geometry (e.g. homepage
        # min-height/padding and navigation dimensions) continue to win, while
        # the shared stylesheet still applies before the runtime class exists.
        scoped_selectors = [":where(" + selector + ")" for selector in selectors]
        alias = ":is(." + class_name + ", " + ", ".join(scoped_selectors) + ")"
        pattern = re.compile(r"\." + re.escape(class_name) + r"(?![-\w])")
        scoped_css = pattern.sub(lambda _match, value=alias: value, scoped_css)

    for modifier, selectors in (
        ("fable-button--compact", compact_selectors),
        ("fable-button--icon", icon_selectors),
    ):
        if not selectors:
            continue

        scoped_selectors = [":where(" + selector + ")" for selector in selectors]
        alias = ":is(." + modifier + ", " + ", ".join(scoped_selectors) + ")"
        pattern = re.compile(r"\." + re.escape(modifier) + r"(?![-\w])")
        scoped_css = pattern.sub(lambda _match, value=alias: value, scoped_css)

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
            continue

        disabled_states = [
            f"{selector}:disabled",
            f'{selector}[aria-disabled="true"]',
            f'{selector}[data-disabled="true"]',
        ]
        disabled_interactions = [
            f"{state}:{interaction}"
            for state in disabled_states
            for interaction in ("hover", "focus", "focus-visible", "active")
        ]
        disabled_selectors = ",\n".join(disabled_states + disabled_interactions)
        disabled_pseudo_selectors = ",\n".join(
            f"{state}::before" for state in disabled_states
        )
        disabled_reflections = ",\n".join(
            f"{state} > svg.fable-button-border-reflection"
            for state in disabled_states
        )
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

    # Some Streamlit actions use a native disabled attribute after completion.
    # The normal gold :disabled rules intentionally preserve a bright processing
    # state, so screens can provide a marker-scoped inactive selector that wins
    # over both the gold disabled rules and the high-specificity fill masks.
    inactive_state_overrides = []
    for target in targets:
        inactive_selector = target.get("inactiveStyleSelector")
        if not inactive_selector:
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
        variant = BUTTON_BLUEPRINT_RED if legacy.get("color") else BUTTON_GOLD_MOVING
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


def render_gold_button_border(selector: str, helper_key: str) -> None:
    """Compatibility wrapper for the old single-selector render helper."""
    render_button_system(
        [{"selector": selector, "variant": BUTTON_GOLD_MOVING}],
        helper_key,
    )


