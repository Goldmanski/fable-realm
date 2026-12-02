"""Shared gold border reflection for Fable Realm transition buttons.

The runtime is reused by every screen. Each call targets one explicit button
and appends the SVG directly inside that button, without a page-wide overlay.
"""

from html import escape
import re

import streamlit as st
import streamlit.components.v1 as components


GOLD_BUTTON_BORDER_RUNTIME_JS = r"""
(() => {
    try {
        const parentWindow = window.parent;
        const parentDocument = parentWindow.document;
        const selector = document.body?.dataset?.buttonSelector;
        if (!selector) return;

        // Remove the obsolete document-wide SVG overlay used by an earlier
        // implementation. The current effect lives inside each real button.
        const legacyControllerKey = "__fableGoldButtonBorderController";
        const legacyController = parentWindow[legacyControllerKey];
        if (legacyController && typeof legacyController.destroy === "function") {
            legacyController.destroy();
        }
        try {
            delete parentWindow[legacyControllerKey];
        } catch (error) {
            parentWindow[legacyControllerKey] = null;
        }
        parentDocument.getElementById("fable-realm-gold-button-border-overlay")?.remove();
        parentDocument.querySelectorAll("[id^='fable-gold-border-']").forEach((node) => {
            node.remove();
        });

        const svgNamespace = "http://www.w3.org/2000/svg";
        const reducedMotion = parentWindow.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches;

        let currentButton = null;
        let borderSvg = null;
        let borderPaths = [];
        let borderAnimations = [];
        let resizeObserver = null;
        let lastWidth = 0;
        let lastHeight = 0;

        const stopBorderAnimations = () => {
            borderAnimations.forEach((animation) => animation.cancel());
            borderAnimations = [];
        };

        const removeCurrentBorder = () => {
            stopBorderAnimations();
            if (resizeObserver) {
                resizeObserver.disconnect();
                resizeObserver = null;
            }
            if (borderSvg) {
                borderSvg.remove();
                borderSvg = null;
            }
            borderPaths = [];
            currentButton = null;
            lastWidth = 0;
            lastHeight = 0;
        };

        const startBorderAnimation = () => {
            if (!borderPaths.length || !currentButton || currentButton.disabled || reducedMotion || borderAnimations.length) {
                return;
            }

            // Several aligned layers form one longer reflection with a soft
            // trailing falloff and a restrained bright center.
            borderAnimations = borderPaths.map(({ path, offset }) =>
                path.animate(
                    [
                        { strokeDashoffset: String(offset) },
                        { strokeDashoffset: String(offset - 1000) }
                    ],
                    {
                        duration: 5600,
                        iterations: Infinity,
                        easing: "linear"
                    }
                )
            );
        };

        const updateBorderGeometry = () => {
            if (!currentButton || !currentButton.isConnected || !borderSvg) return;

            const width = Math.round(currentButton.clientWidth);
            const height = Math.round(currentButton.clientHeight);
            if (width < 4 || height < 4 || (width === lastWidth && height === lastHeight)) {
                return;
            }
            lastWidth = width;
            lastHeight = height;

            stopBorderAnimations();
            borderSvg.replaceChildren();
            borderPaths = [];

            const computedStyle = parentWindow.getComputedStyle(currentButton);
            const borderRadius = Number.parseFloat(computedStyle.borderTopLeftRadius) || 7;
            // Keep the stroke centerline close to the button's real border.
            // A narrow stroke and matching corner radius prevent square-looking
            // clipping as the reflections travel through the rounded corners.
            const inset = 1.35;
            const left = inset;
            const top = inset;
            const right = width - inset;
            const bottom = height - inset;
            const radius = Math.max(1.5, Math.min(borderRadius - inset, height / 2 - inset));

            // A true rounded-rectangle path: the highlight follows all four
            // edges and corners instead of orbiting around its own tiny box.
            const pathData = [
                `M ${left + radius} ${top}`,
                `H ${right - radius}`,
                `Q ${right} ${top} ${right} ${top + radius}`,
                `V ${bottom - radius}`,
                `Q ${right} ${bottom} ${right - radius} ${bottom}`,
                `H ${left + radius}`,
                `Q ${left} ${bottom} ${left} ${bottom - radius}`,
                `V ${top + radius}`,
                `Q ${left} ${top} ${left + radius} ${top}`,
                "Z"
            ].join(" ");

            // A brighter champagne-gold trail, tapered from a soft tail to a
            // fine luminous head. All layers share the same leading endpoint;
            // small, even steps in length/opacity keep the gradient continuous.
            // Narrow strokes with rounded caps follow the button corners cleanly.
            const reflectionLayers = [
                { length: 252, width: 2.50, color: "#F2C45E", opacity: 0.12, offset: 0, filter: "blur(1.50px)" },
                { length: 234, width: 2.42, color: "#F3C664", opacity: 0.16, offset: -18, filter: "blur(1.35px)" },
                { length: 216, width: 2.34, color: "#F4C96B", opacity: 0.21, offset: -36, filter: "blur(1.20px)" },
                { length: 198, width: 2.26, color: "#F5CD73", opacity: 0.27, offset: -54, filter: "blur(1.05px)" },
                { length: 180, width: 2.18, color: "#F6D17C", opacity: 0.34, offset: -72, filter: "blur(0.90px)" },
                { length: 162, width: 2.10, color: "#F7D585", opacity: 0.42, offset: -90, filter: "blur(0.75px)" },
                { length: 144, width: 2.02, color: "#F8D98F", opacity: 0.51, offset: -108, filter: "blur(0.60px)" },
                { length: 126, width: 1.94, color: "#F9DD99", opacity: 0.60, offset: -126, filter: "blur(0.48px)" },
                { length: 108, width: 1.86, color: "#FAE1A5", opacity: 0.69, offset: -144, filter: "blur(0.38px)" },
                { length: 90, width: 1.78, color: "#FBE6B2", opacity: 0.78, offset: -162, filter: "blur(0.28px)" },
                { length: 72, width: 1.68, color: "#FCEBC2", opacity: 0.88, offset: -180, filter: "blur(0.14px)" },
                { length: 54, width: 1.55, color: "#FFF2D4", opacity: 0.96, offset: -198, filter: "none" }
            ];

            // Two identical reflections stay exactly opposite one another
            // around the rounded rectangle while travelling in the same
            // direction. A half-perimeter phase separates the two streaks.
            const reflectionPhases = [0, 500];
            reflectionPhases.forEach((phase) => {
                reflectionLayers.forEach((layer) => {
                    const path = parentDocument.createElementNS(svgNamespace, "path");
                    path.setAttribute("d", pathData);
                    path.setAttribute("fill", "none");
                    path.setAttribute("stroke", layer.color);
                    path.setAttribute("stroke-width", String(layer.width));
                    path.setAttribute("stroke-opacity", String(layer.opacity));
                    path.setAttribute("stroke-linecap", layer.linecap || "round");
                    path.setAttribute("stroke-linejoin", "round");
                    path.setAttribute("pathLength", "1000");
                    path.setAttribute(
                        "stroke-dasharray",
                        `${layer.length} ${1000 - layer.length}`
                    );
                    if (layer.filter !== "none") {
                        path.style.filter = layer.filter;
                    }
                    borderSvg.appendChild(path);
                    borderPaths.push({ path, offset: phase + layer.offset });
                });
            });

            startBorderAnimation();
        };

        const attachBorder = () => {
            const button = parentDocument.querySelector(selector);
            if (!button) {
                if (currentButton && !currentButton.isConnected) {
                    removeCurrentBorder();
                }
                return false;
            }

            if (button === currentButton && borderSvg?.isConnected) {
                if (button.disabled) {
                    borderSvg.style.opacity = "0.28";
                    stopBorderAnimations();
                } else {
                    borderSvg.style.opacity = "1";
                    startBorderAnimation();
                }
                return true;
            }

            removeCurrentBorder();
            currentButton = button;

            // Clear any SVG from a previous hot-reload on this exact button.
            button.querySelectorAll(":scope > svg.fable-button-border-reflection").forEach((node) => {
                node.remove();
            });

            button.style.position = "relative";
            button.style.isolation = "isolate";

            borderSvg = parentDocument.createElementNS(svgNamespace, "svg");
            borderSvg.setAttribute("class", "fable-button-border-reflection");
            borderSvg.setAttribute("aria-hidden", "true");
            borderSvg.setAttribute("focusable", "false");
            borderSvg.setAttribute("preserveAspectRatio", "none");
            borderSvg.style.cssText = [
                "position:absolute",
                "inset:0",
                "display:block",
                "width:100%",
                "height:100%",
                "overflow:visible",
                "pointer-events:none",
                "z-index:2"
            ].join(";");
            button.appendChild(borderSvg);

            resizeObserver = new parentWindow.ResizeObserver(updateBorderGeometry);
            resizeObserver.observe(button);
            updateBorderGeometry();
            borderSvg.style.opacity = button.disabled ? "0.28" : "1";
            return true;
        };

        const observer = new parentWindow.MutationObserver(() => {
            parentWindow.requestAnimationFrame(attachBorder);
        });
        observer.observe(parentDocument.documentElement, {
            childList: true,
            subtree: true,
            attributes: true,
            attributeFilter: ["class", "style", "disabled"]
        });

        attachBorder();
        parentWindow.addEventListener("beforeunload", () => {
            observer.disconnect();
            removeCurrentBorder();
        }, { once: true });
    } catch (error) {
        console.warn("Local gold button reflection could not be attached:", error);
    }
})();
"""


def build_gold_button_border_helper_html(selector: str) -> str:
    """Build a hidden same-origin helper for one explicitly scoped button."""
    safe_selector = escape(selector, quote=True)
    return (
        "<!doctype html><html><head><meta charset='utf-8'></head>"
        "<body data-button-selector='" + safe_selector + "' style='margin:0;overflow:hidden;'>"
        "<script>" + GOLD_BUTTON_BORDER_RUNTIME_JS + "</script>"
        "</body></html>"
    )



def render_gold_button_border(selector: str, helper_key: str) -> None:
    """Attach the shared animated SVG border to one explicitly selected button."""
    if not selector.strip():
        raise ValueError("A button selector is required.")
    if not re.fullmatch(r"[a-z][a-z0-9_]*", helper_key):
        raise ValueError("helper_key must contain lowercase letters, digits and underscores.")

    st.html(
        f"""
        <style>
        .st-key-{helper_key} {{
            position: fixed !important;
            top: 0 !important;
            left: 0 !important;
            width: 1px !important;
            height: 1px !important;
            min-width: 1px !important;
            min-height: 1px !important;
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
        """
    )

    with st.container(key=helper_key):
        components.html(
            build_gold_button_border_helper_html(selector),
            height=1,
            scrolling=False,
        )
