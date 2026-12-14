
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
