"""Shared animated button reflections and optional pseudo-element gradient fills."""

from html import escape
import json
import re

import streamlit as st
import streamlit.components.v1 as components


GOLD_BUTTON_BORDER_RUNTIME_JS = r"""
(() => {
  try {
    const parentWindow = window.parent;
    const parentDocument = parentWindow.document;
    const targets = JSON.parse(document.body.dataset.buttonTargets || "[]");
    if (!targets.length) return;

    const svgNS = "http://www.w3.org/2000/svg";
    const reducedMotion = parentWindow.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const attached = new Map();

    const layers = [
      [252,2.50,"#F2C45E",.12,"1.50px"], [234,2.42,"#F3C664",.16,"1.35px"],
      [216,2.34,"#F4C96B",.21,"1.20px"], [198,2.26,"#F5CD73",.27,"1.05px"],
      [180,2.18,"#F6D17C",.34,".90px"], [162,2.10,"#F7D585",.42,".75px"],
      [144,2.02,"#F8D98F",.51,".60px"], [126,1.94,"#F9DD99",.60,".48px"],
      [108,1.86,"#FAE1A5",.69,".38px"], [90,1.78,"#FBE6B2",.78,".28px"],
      [72,1.68,"#FCEBC2",.88,".14px"], [54,1.55,"#FFF2D4",.96,"none"]
    ];

    function isActive(button, config) {
      if (!button.isConnected || button.disabled) return false;
      return !config.activeSelector || Boolean(parentDocument.querySelector(config.activeSelector));
    }

    function normalizeStyleValue(property, value) {
      const probe = parentDocument.createElement("span");
      probe.style.setProperty(property, value);
      return probe.style.getPropertyValue(property);
    }

    function setImportantStyle(element, property, value) {
      if (!value) return;
      const normalizedValue = normalizeStyleValue(property, value);
      if (
        element.style.getPropertyValue(property) !== normalizedValue ||
        element.style.getPropertyPriority(property) !== "important"
      ) {
        element.style.setProperty(property, normalizedValue, "important");
      }
    }

    function ensureGradientFillStyles(selector) {
      // Remove the pre-synchronization stylesheet left by earlier helper
      // versions. It could keep an older hover transition active after a
      // Streamlit rerun, even when this helper had already been updated.
      parentDocument.getElementById("fable-button-gradient-fill-runtime")?.remove();
      parentDocument.getElementById("fable-button-gradient-fill-runtime-v2")?.remove();

      const styleId = "fable-button-gradient-fill-runtime-v3";
      let style = parentDocument.getElementById(styleId);
      if (!style) {
        style = parentDocument.createElement("style");
        style.id = styleId;
        style.dataset.rules = "{}";
        parentDocument.head.appendChild(style);
      }

      // Keep only current rules created by this version. Never carry forward
      // legacy CSS text: stale declarations can reintroduce the two-step hover.
      let ruleMap = {};
      try {
        ruleMap = JSON.parse(style.dataset.rules || "{}");
      } catch (error) {
        ruleMap = {};
      }

      ruleMap[selector] = `
        /* One persistent fill surface in every state. The real button stays
           transparent; this prevents a second background from cross-fading
           against the translucent mask when the pointer first enters. */
        ${selector} {
          background: transparent !important;
          background-image: none !important;
          box-shadow: none !important;
          /* Only lift and label/border changes animate. The outer glow is
             switched in the same frame as the inset fill, not faded in later. */
          transition:
            color .22s ease,
            border-color .22s ease,
            transform .22s ease !important;
        }

        ${selector}::before {
          content: "" !important;
          position: absolute !important;
          inset: 1px !important;
          border-radius: 6px !important;
          background: var(--fable-button-fill, transparent) !important;
          box-shadow: inset 0 0 12px rgba(214,183,126,.035) !important;
          z-index: 1 !important;
          pointer-events: none !important;
          /* Fill and inner light must switch together. Transitioning them
             separately created the brief translucent-mask frame. */
          transition: none !important;
        }

        /* Hover changes the fill on that SAME ::before layer. The button's
           surface does not fade in separately, so there is no intermediate
           translucent-mask frame. Outer aura remains on the button. */
        ${selector}:hover:not(:disabled) {
          background: transparent !important;
          background-image: none !important;
          box-shadow:
            0 0 16px rgba(214,183,126,.18),
            0 0 28px rgba(193,143,65,.12) !important;
        }

        ${selector}:hover:not(:disabled)::before {
          background: var(--fable-button-hover-fill, var(--fable-button-fill, transparent)) !important;
          box-shadow:
            inset 0 0 24px rgba(214,183,126,.20),
            inset 0 1px rgba(255,244,218,.12) !important;
        }

        ${selector}:focus-visible:not(:hover):not(:active):not(:disabled) {
          background: transparent !important;
          box-shadow: none !important;
        }

        ${selector}:focus-visible:not(:hover):not(:active):not(:disabled)::before {
          box-shadow: inset 0 0 12px rgba(214,183,126,.035) !important;
        }

        ${selector}:active:not(:disabled) {
          background: transparent !important;
          background-image: none !important;
          box-shadow: none !important;
        }

        ${selector}:active:not(:disabled)::before {
          background: var(--fable-button-active-fill, var(--fable-button-fill, transparent)) !important;
          box-shadow:
            inset 0 0 12px rgba(214,183,126,.10),
            inset 0 1px rgba(255,244,218,.08) !important;
        }

        ${selector} > div:first-child {
          position: relative !important;
          z-index: 2 !important;
          background: transparent !important;
        }

        ${selector} > svg.fable-button-border-reflection {
          z-index: 3 !important;
        }
      `;

      style.dataset.rules = JSON.stringify(ruleMap);
      style.textContent = Object.values(ruleMap).join("\n");
    }

    function syncButtonBackground(entry) {
      const config = entry.config || {};
      if (!config.background) return;

      // Store all three visual states up front. CSS :hover and :active select
      // the matching fill synchronously, avoiding a JS pointer-event race.
      setImportantStyle(entry.button, "--fable-button-fill", config.background);
      const hoverFill = config.hoverBackground || config.background;
      setImportantStyle(
        entry.button,
        "--fable-button-hover-fill",
        hoverFill
      );
      setImportantStyle(
        entry.button,
        "--fable-button-active-fill",
        config.activeBackground || hoverFill
      );
      // Keep the real button transparent in every state. The same ::before
      // surface handles normal, hover and active fills, so there is no second
      // background layer to cross-fade or reveal underneath it.
      entry.button.style.removeProperty("background");
      entry.button.style.removeProperty("background-image");
    }

    function restoreButtonBackground(entry) {
      const original = entry.originalBackground;
      if (!original || !entry.button.isConnected) return;

      [
        "background",
        "background-image",
        "--fable-button-fill",
        "--fable-button-hover-fill",
        "--fable-button-active-fill"
      ].forEach((property) => {
        const saved = original[property];
        if (saved.value) {
          entry.button.style.setProperty(property, saved.value, saved.priority);
        } else {
          entry.button.style.removeProperty(property);
        }
      });

      if (!original.hadGradientFillClass) {
        entry.button.classList.remove("fable-button-gradient-fill");
      }
    }

    function makeEntry(button, config) {
      button.querySelectorAll(":scope > svg.fable-button-border-reflection").forEach(node => node.remove());
      const hadGradientFillClass = button.classList.contains("fable-button-gradient-fill");
      if (config.background) {
        ensureGradientFillStyles(config.selector);
      }
      button.style.position = "relative";
      button.style.isolation = "isolate";
      const svg = parentDocument.createElementNS(svgNS, "svg");
      svg.setAttribute("class", "fable-button-border-reflection");
      svg.setAttribute("aria-hidden", "true");
      svg.setAttribute("focusable", "false");
      svg.setAttribute("preserveAspectRatio", "none");
      svg.style.cssText = "position:absolute;inset:0;display:block;width:100%;height:100%;overflow:visible;pointer-events:none;z-index:2;opacity:0";
      button.appendChild(svg);
      const redPalette = [
        "#7F202B", "#8D2631", "#9B2D38", "#A9343F",
        "#B73B46", "#C4424D", "#D04A55", "#DC525D",
        "#E65A65", "#EF6570", "#F77982", "#FF9299"
      ];
      const useCustomColor = Boolean(config.color);
      const palette = useCustomColor ? redPalette : null;

      const entry = {
        button,
        svg,
        config,
        animations: [],
        resizeObserver: null,
        width: 0,
        height: 0,
        active: false,
        palette,
        originalBackground: {
          background: {
            value: button.style.getPropertyValue("background"),
            priority: button.style.getPropertyPriority("background")
          },
          "background-image": {
            value: button.style.getPropertyValue("background-image"),
            priority: button.style.getPropertyPriority("background-image")
          },
          "--fable-button-fill": {
            value: button.style.getPropertyValue("--fable-button-fill"),
            priority: button.style.getPropertyPriority("--fable-button-fill")
          },
          "--fable-button-hover-fill": {
            value: button.style.getPropertyValue("--fable-button-hover-fill"),
            priority: button.style.getPropertyPriority("--fable-button-hover-fill")
          },
          "--fable-button-active-fill": {
            value: button.style.getPropertyValue("--fable-button-active-fill"),
            priority: button.style.getPropertyPriority("--fable-button-active-fill")
          },
          hadGradientFillClass
        }
      };

      if (config.background) {
        // Install every fill value before marking the button as managed.
        // CSS then applies one complete hover state without a setup-frame flash.
        syncButtonBackground(entry);
        button.classList.add("fable-button-gradient-fill");
      }

      return entry;
    }

    function stop(entry) {
      entry.animations.forEach(animation => animation.cancel());
      entry.animations = [];
    }

    function updateGeometry(entry) {
      const button = entry.button;
      if (!button.isConnected) return;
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
      const d = [`M ${left+radius} ${top}`,`H ${right-radius}`,`Q ${right} ${top} ${right} ${top+radius}`,`V ${bottom-radius}`,`Q ${right} ${bottom} ${right-radius} ${bottom}`,`H ${left+radius}`,`Q ${left} ${bottom} ${left} ${bottom-radius}`,`V ${top+radius}`,`Q ${left} ${top} ${left+radius} ${top}`,"Z"].join(" ");

      [0,500].forEach(phase => layers.forEach(([length, strokeWidth, goldColor, opacity, blur], index) => {
        const color = entry.palette ? entry.palette[index] : goldColor;
        const path = parentDocument.createElementNS(svgNS, "path");
        path.setAttribute("d", d);
        path.setAttribute("fill", "none");
        path.setAttribute("stroke", color);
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
      if (reducedMotion || entry.animations.length || !entry.active) return;
      entry.paths.forEach(({path, offset}) => {
        entry.animations.push(path.animate(
          [{strokeDashoffset:String(offset)},{strokeDashoffset:String(offset-1000)}],
          {duration:5600,iterations:Infinity,easing:"linear"}
        ));
      });
    }

    function syncEntry(button, config) {
      let entry = attached.get(button);
      if (!entry) {
        entry = makeEntry(button, config);
        attached.set(button, entry);
        entry.paths = [];
        entry.resizeObserver = new parentWindow.ResizeObserver(() => updateGeometry(entry));
        entry.resizeObserver.observe(button);
      } else if (entry.config !== config) {
        entry.config = config;
      }
      // Reassert configured fill if Streamlit has rewritten the button's
      // inline style during a rerender. setImportantStyle is idempotent, so
      // this does not create a MutationObserver loop.
      syncButtonBackground(entry);
      const active = isActive(button, config);
      entry.active = active;
      entry.svg.style.opacity = active ? "1" : "0";
      if (entry.width === 0 || entry.height === 0) updateGeometry(entry);
      if (active) start(entry);
      else stop(entry);
    }

    function attachAll() {
      const seen = new Set();
      targets.forEach(config => {
        parentDocument.querySelectorAll(config.selector).forEach(button => {
          seen.add(button);
          syncEntry(button, config);
        });
      });
      attached.forEach((entry, button) => {
        if (!button.isConnected || !seen.has(button)) {
          stop(entry);
          entry.resizeObserver?.disconnect();
          restoreButtonBackground(entry);
          entry.svg.remove();
          attached.delete(button);
        }
      });
    }

    const observer = new parentWindow.MutationObserver(() => parentWindow.requestAnimationFrame(attachAll));
    observer.observe(parentDocument.documentElement, {
      childList:true, subtree:true, attributes:true,
      attributeFilter:["class","style","disabled"]
    });
    attachAll();
    parentWindow.addEventListener("beforeunload", () => {
      observer.disconnect();
      attached.forEach(entry => {
        stop(entry);
        entry.resizeObserver?.disconnect();
        restoreButtonBackground(entry);
        entry.svg.remove();
      });
      attached.clear();
    }, {once:true});
  } catch (error) {
    console.warn("Gold button reflections could not be attached:", error);
  }
})();
"""


def build_gold_button_border_helper_html(selector):
    """Build one hidden helper that can animate one or many buttons."""
    if isinstance(selector, str):
        targets = [{"selector": selector}]
    else:
        targets = selector
    safe_targets = json.dumps(targets, ensure_ascii=True).replace("'", "&#39;")
    return (
        "<!doctype html><html><head><meta charset='utf-8'></head>"
        "<body data-button-targets='" + escape(safe_targets, quote=True) + "' style='margin:0;overflow:hidden;'>"
        "<script>" + GOLD_BUTTON_BORDER_RUNTIME_JS + "</script>"
        "</body></html>"
    )


def render_gold_button_border(selector: str, helper_key: str) -> None:
    """Attach the shared animated border to explicitly selected buttons."""
    if not selector.strip():
        raise ValueError("A button selector is required.")
    if not re.fullmatch(r"[a-z][a-z0-9_]*", helper_key):
        raise ValueError("helper_key must contain lowercase letters, digits and underscores.")
    st.html(f"""
    <style>
    .st-key-{helper_key} {{ position:fixed!important;top:0!important;left:0!important;width:1px!important;height:1px!important;min-width:1px!important;min-height:1px!important;max-width:1px!important;max-height:1px!important;margin:0!important;padding:0!important;overflow:hidden!important;opacity:0!important;pointer-events:none!important;z-index:-1!important; }}
    .st-key-{helper_key} iframe {{ display:block!important;width:1px!important;height:1px!important;border:0!important; }}
    </style>
    """)
    with st.container(key=helper_key):
        components.html(build_gold_button_border_helper_html(selector), height=1, scrolling=False)
