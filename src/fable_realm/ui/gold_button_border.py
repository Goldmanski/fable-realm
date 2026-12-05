"""Shared animated gold reflections for active Fable Realm buttons."""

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

    function makeEntry(button, config) {
      button.querySelectorAll(":scope > svg.fable-button-border-reflection").forEach(node => node.remove());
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
      return { button, svg, animations: [], resizeObserver: null, width: 0, height: 0, active: false, palette };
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
      }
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
      attached.forEach(entry => { stop(entry); entry.resizeObserver?.disconnect(); entry.svg.remove(); });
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
