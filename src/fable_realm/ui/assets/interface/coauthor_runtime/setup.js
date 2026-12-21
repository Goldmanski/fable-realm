// BIOS shares the terminal grid. Keep both original panels mounted so that
// the draft, selection, scroll and review state survive a settings change.
function openSetup(toggle, host = null) {
  const panel = host?.panel || appDocument.querySelector(".fable-coauthor-bubble");
  const grid = host?.grid || panel?.closest('[class*="st-key-fable-coauthor-workspace-"]');
  const readState = host?.readState || (() => appDocument.querySelector("[data-bios-sequence]")?.dataset);
  const initial = readState();
  const navigation = toggle.closest(".tars-breadcrumbs");
  if (!grid || !initial || !navigation) return;
  let activeNavigation = navigation;
  const openedFrom = navigation.querySelector("[data-bios-current-tab]")?.dataset.biosCurrentTab;
  function setNavigation(nav, open) {
    const setup = nav?.querySelector(".bios-toggle");
    const currentTab = nav?.querySelector("[data-bios-current-tab]");
    if (host) { host.setNavigation(open); return; }
    if (currentTab) currentTab.disabled = !open && !currentTab.hasAttribute("data-rr-tab");
    const previousTab = nav?.querySelector(".is-active");
    if (previousTab) {
      if (open) previousTab.removeAttribute("aria-current");
      else previousTab.setAttribute("aria-current", "page");
    }
    if (!setup) return;
    setup.setAttribute("aria-expanded", String(open));
    if (open) {
      setup.setAttribute("aria-current", "page");
    } else {
      setup.removeAttribute("aria-current");
    }
  }

  const template = appDocument.createElement("template");
  template.innerHTML = __SETUP_MARKUP__;
  const screen = template.content.querySelector(".bios-screen");
  const command = template.content.querySelector(".bios-command");
  const input = command.querySelector("input");
  const note = screen.querySelector(".bios-note");
  const controls = screen.querySelectorAll("input");
  const previous = appWindow.__tarsSnapshot;
  const conversation = grid.querySelector("textarea");
  const selection = [conversation?.selectionStart, conversation?.selectionEnd];
  const hidden = new Map();
  for (const child of grid.children) {
    if (child.contains(panel) || child.querySelector("textarea")) {
      hidden.set(child, child.inert);
      child.inert = true;
    }
  }
  if (host) host.mount(template.content);
  else grid.append(template.content);
  setNavigation(activeNavigation, true);
  let saving = false;
  let closed = false;
  let reset = false;
  let priorRequest = "";
  let choices = [];
  const actions = screen.querySelector(".bios-actions");
  const decisions = appDocument.createElement("nav");
  decisions.className = "bios-actions";
  decisions.setAttribute("aria-label", "Navigation decision");
  decisions.hidden = true;
  actions.after(decisions);
  const help = {
    humor: "HUMOR // Adjust how often I use dry humor. At zero, I stay serious.",
    honesty: "HONESTY // Adjust how directly I give feedback. Accuracy stays the same."
  };

  function close(reason) {
    if (closed) return true;
    if (saving && reason !== "rerun") return false;
    closed = true;
    navigationObserver.disconnect();
    appWindow.__tarsEndCopy?.();
    stopNote();
    screen.remove();
    command.remove();
    for (const [child, wasInert] of hidden) child.inert = wasInert;
    setNavigation(activeNavigation, false);
    appWindow.__tarsEndTransition?.();
    appWindow.__tarsSnapshot = previous;
    if (reason === "return" && host) host.reveal();
    if (reason === "return" && !host) {
      if (openedFrom === "home" &&
          grid.matches('[class*="st-key-fable-coauthor-workspace-concept"]')) {
        replayHomeReply(panel);
      }
      transition(panel, {reveal: true});
    }
    if (reason !== "rerun" && conversation) {
      conversation.focus({preventScroll:true});
      conversation.setSelectionRange(...selection);
    }
    return true;
  }
  screen.closeSetup = close;

  // Streamlit can refresh the header while the settings form is still open.
  // Reapply attributes to the live controls without moving any rendered nodes.
  const navigationObserver = new appWindow.MutationObserver(() => {
    if (!screen.isConnected) {
      close("rerun");
      return;
    }
    const currentNavigation = appDocument.querySelector(".tars-breadcrumbs");
    if (currentNavigation === activeNavigation &&
        currentNavigation?.querySelector('.bios-toggle[aria-expanded="true"]')) return;
    activeNavigation = currentNavigation;
    setNavigation(activeNavigation, true);
  });
  if (!host) navigationObserver.observe(appDocument.body, {subtree:true, childList:true});

  function stopNote() {
    const target = note.firstElementChild;
    if (!target) return;
    const state = states.get(target.id);
    if (state) appWindow.clearTimeout(state.timerId);
    states.delete(target.id);
  }

  function showNote(text, {animate = true, onEntry = false, restart = false} = {}) {
    if (!restart && note.dataset.fullText === text) return;
    stopNote();
    note.dataset.fullText = text;
    if (!animate) {
      note.textContent = text;
      return;
    }
    const target = appDocument.createElement("div");
    appWindow.__biosNoteSequence = (appWindow.__biosNoteSequence || 0) + 1;
    target.id = "tars-bios-note-" + appWindow.__biosNoteSequence;
    target.className = "coop-collection-response fable-coauthor-animated";
    target.dataset.typewriter = "true";
    target.textContent = text;
    note.replaceChildren(target);
    if (!onEntry) startTarget(target);
  }

  // Decode only the digits that changed. Keep the range and its accessible
  // value current even when the user drags faster than the animation.
  function display(control, value) {
    control.value = value;
    control.style.setProperty("--fill", control.value + "%");
    control.setAttribute("aria-valuetext", Number(control.value) + "%");
    const out = control.closest(".bios-row").querySelector("output");
    const digits = control.value.padStart(3,"0") + "%";
    const old = out.dataset.digits;
    out.dataset.digits = digits;
    appWindow.clearInterval(out.timer);
    if (!old || old === digits || appWindow.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      out.textContent = digits;
      return;
    }
    let frames = 4;
    function decode() {
      if (!frames-- || !out.isConnected) {
        appWindow.clearInterval(out.timer);
        out.textContent = digits;
        return;
      }
      out.textContent = Array.from(digits, (digit,i) =>
        old[i] === digit ? digit : Math.round(Math.random())).join("");
    }
    decode();
    out.timer = appWindow.setInterval(decode, 40);
  }

  for (const control of controls) {
    display(control, initial[control.name]);
    function describe(restart = false) {
      if (!saving && !choices.length) showNote(help[control.name], {restart});
    }
    control.onmouseenter = () => describe(true);
    control.onfocus = () => { if (control.matches(":focus-visible") && !control.matches(":hover")) describe(true); };
    control.oninput = () => {
      reset = false;
      display(control, control.value);
      describe();
    };
    function point(event, step) {
      const box = control.getBoundingClientRect();
      const position = (event.clientX - box.left) / box.width;
      control.value = Math.round(position * 100 / step) * step;
      control.oninput();
    }
    control.onpointerdown = event => {
      if (event.button !== 0 || saving) return;
      event.preventDefault();
      control.focus({preventScroll:true});
      control.setPointerCapture(event.pointerId);
      point(event, 5);
    };
    control.onpointermove = event => {
      if (control.hasPointerCapture(event.pointerId) && !saving) point(event, 1);
    };
  }

  function restore() {
    reset = true;
    display(controls[0], initial.defaultHumor);
    display(controls[1], initial.defaultHonesty);
    showNote("> Default settings loaded. Apply to save.");
  }

  function setBusy(busy) {
    saving = busy;
    input.disabled = busy;
    for (const item of screen.querySelectorAll("input,button")) item.disabled = busy;
    for (const control of controls) control.disabled = busy || choices.length > 0;
  }

  function submitSettings(payload, progress, onResult, onTimeout) {
    if (host) {
      setBusy(true);
      showNote(progress, {animate:false});
      host.submit(payload).then(state => {
        if (closed) return;
        setBusy(false);
        onResult(state);
      }, () => {
        if (closed) return;
        setBusy(false);
        showNote(onTimeout);
      });
      return;
    }
    const form = appDocument.querySelector(".st-key-coauthor_bios_bridge");
    const bridge = form?.querySelector("input");
    const button = form?.querySelector('button[kind*="FormSubmit"], [data-testid="stFormSubmitButton"] button');
    const before = readState();
    if (!bridge || !button || !before) {
      showNote("> Settings unavailable. Please try again.");
      return;
    }
    const sequence = before.biosSequence;
    const requestId = Math.random().toString(36).slice(2);
    payload.request_id = requestId;
    setBusy(true);
    showNote(progress, {animate:false});
    const setter = Object.getOwnPropertyDescriptor(appWindow.HTMLInputElement.prototype, "value").set;
    setter.call(bridge, JSON.stringify(payload));
    bridge.dispatchEvent(new appWindow.Event("input", {bubbles:true}));
    appWindow.requestAnimationFrame(() => button.click());
    let attempts = 0;
    const timer = appWindow.setInterval(() => {
      const state = readState();
      const received = state && state.biosSequence !== sequence && state.biosRequestId === requestId;
      if (screen.isConnected && ++attempts < 500 && !received) return;
      appWindow.clearInterval(timer);
      if (!screen.isConnected) return;
      setBusy(false);
      if (!received) {
        showNote(onTimeout);
        return;
      }
      onResult(state);
    }, 70);
  }

  function previewValues() {
    return {humor:Number(controls[0].value), honesty:Number(controls[1].value)};
  }

  function apply(afterSave) {
    submitSettings({...previewValues(), reset}, "> Saving settings...", state => {
      if (state.reply.startsWith("Save failed")) {
        showNote("> " + state.reply);
        return;
      }
      reset = false;
      if (typeof afterSave === "function") {
        afterSave();
        return;
      }
      const saved = "HUMOR " + state.humor + "% · HONESTY " + state.honesty + "%";
      showNote("> " + saved + " · SAVED. " + state.reply);
      note.scrollIntoView({block:"nearest"});
    }, "> Save not confirmed. Check settings and try again.");
  }

  function discard() {
    const saved = readState();
    if (!saved) return;
    reset = false;
    for (const control of controls) display(control, saved[control.name]);
    showNote("> Unsaved changes discarded.");
  }

  function forwardStory(message) {
    if (host) {
      input.value = message;
      showNote("> Try a personality command or type HELP. Story chat opens in Studio.");
      return;
    }
    const submit = coauthorFormSubmit(conversation);
    if (!conversation || !submit || submit.disabled || conversation.value.trim()) {
      input.value = message;
      input.focus({preventScroll:true});
      const hint = conversation?.value.trim()
        ? "> The story chat has an unsent draft. Send or clear that draft first."
        : "> Story chat is unavailable. Try again when it is ready.";
      showNote(hint);
      return;
    }
    const concept = grid.classList.contains("st-key-fable-coauthor-workspace-concept");
    if (close("navigate")) {
      submitCoauthorText(conversation, submit, concept ? "@tars:story:" + message : message);
    }
  }

  // The host supplies destinations. BIOS owns the pending settings decision.
  function showChoices(text, options) {
    choices = options;
    for (const control of controls) control.disabled = true;
    decisions.replaceChildren();
    options.forEach(([label, run], index) => {
      const button = appDocument.createElement("button");
      button.type = "button";
      button.textContent = "[0" + (index + 1) + "] " + label;
      button.onclick = run;
      decisions.append(button);
    });
    actions.hidden = true;
    decisions.hidden = false;
    showNote(text);
  }

  function clearChoices() {
    choices = [];
    for (const control of controls) control.disabled = false;
    decisions.hidden = true;
    actions.hidden = false;
  }

  function navigate(action) {
    if (saving || closed) return;
    if (action === "help") {
      clearChoices();
      showNote([
        '> Adjust personality with "Set humor to 60%" or "Be more honest".',
        '  Use "Save settings" to apply changes or "Restore defaults" to reset the sliders.',
        '  Use "Go back" for Studio Initialization or "Back to Blueprint" for Blueprint.',
        '  Use "Initialize Studio" to review and confirm the launch.',
      ].join("\n"));
      return;
    }
    function continueTo(destination) {
      clearChoices();
      if (destination === "return") close("return");
      else if (close("navigate")) host.depart(destination);
    }
    function proceed() {
      if (action !== "launch") {
        continueTo(action);
        return;
      }
      showChoices(host.launchPrompt(), [
        ["Initialize Studio", () => continueTo("launch")],
        ["Review configuration", () => continueTo("return")],
      ]);
    }
    const saved = readState();
    const draft = previewValues();
    if (draft.humor !== Number(saved.humor) || draft.honesty !== Number(saved.honesty)) {
      showChoices("COOP, you've made a few adjustments to my personality. Should I keep them for the journey?", [
        ["Save & continue", () => apply(proceed)],
        ["Discard & continue", () => { discard(); proceed(); }],
        ["Cancel", () => { clearChoices(); showNote("> Still in BIOS Setup. Your draft is here."); }],
      ]);
    } else {
      proceed();
    }
  }

  function interpret(text) {
    const message = text.trim();
    if (!message || saving) return;
    const action = host?.command?.(message);
    if (action) return navigate(action);
    if (choices.length) {
      const option = /^\[?0?([1-3])\]?$/.exec(message);
      if (option) choices[Number(option[1]) - 1]?.[1]();
      else if (/^(cancel|anuluj)$/i.test(message)) {
        clearChoices();
        showNote("> Still in BIOS Setup. Your draft is here.");
      }
      return;
    }
    const payload = {
      kind:"command", message, draft:previewValues(),
      previous_reply:(note.dataset.fullText || "").slice(0,180),
      prior_request:priorRequest
    };
    submitSettings(payload, "> Checking settings...", state => {
      const result = JSON.parse(state.commandResult || "{}");
      priorRequest = result.clarify ? message : "";
      if (result.action === "confirm") return apply();
      if (result.action === "defaults") return restore();
      if (result.action === "cancel") return discard();
      if (result.action === "story") return forwardStory(message);
      if (result.field) {
        const control = Array.from(controls).find(item => item.name === result.field);
        if (control) {
          reset = false;
          display(control, result.value);
        }
      }
      showNote("> " + (result.reply || "Settings unavailable. Please try again."));
      input.focus({preventScroll:true});
    }, "> Couldn't interpret the request. Please try again.");
  }

  input.onkeydown = event => {
    if (event.key !== "Enter" || event.isComposing || saving) return;
    event.preventDefault();
    const message = input.value;
    input.value = "";
    interpret(message);
  };
  screen.querySelector('[data-action="apply"]').onclick = apply;
  screen.querySelector('[data-action="reset"]').onclick = restore;
  screen.querySelector('[data-action="discard"]').onclick = discard;
  showNote("> Adjust a slider or enter a command below. Apply to save.", {onEntry:true});
  command.addEventListener("click", event => {
    if (event.target !== input) input.focus({preventScroll:true});
  });
  input.focus({preventScroll:true});
  transition(screen);
  if (host?.command) return reason => {
    if (["return", "back", "home", "map"].includes(reason)) navigate(reason);
    else close(reason);
  };
  return close;
}

// Only forward an open action. Account identity stays with the Streamlit session.
if (appDocument.fableTarsToolClick) {
  appDocument.removeEventListener("click", appDocument.fableTarsToolClick, true);
}
appDocument.fableTarsToolClick = event => {
  const button = event.target.closest?.("button[data-tars-analytics], button[data-tars-dev]");
  if (!button || button.hidden) return;
  event.preventDefault();
  event.stopImmediatePropagation();
  const hostDocument = embeddedTerminal ? window.parent.document : appDocument;
  const launcher = button.hasAttribute("data-tars-dev")
    ? ".st-key-tars_developer_launcher button"
    : ".st-key-tars_ai_usage_launcher button";
  hostDocument.querySelector(launcher)?.click();
};
appDocument.addEventListener("click", appDocument.fableTarsToolClick, true);

if (embeddedTerminal) {
  embeddedTerminal.openSetup = openSetup;
  return;
}

// A full Streamlit rerun replaces the runtime iframe. Keep one listener.
appDocument.querySelector(".bios-screen")?.closeSetup("rerun");
appWindow.__biosListeners?.abort();
const listeners = new appWindow.AbortController();
appWindow.__biosListeners = listeners;
const options = {capture:true, signal:listeners.signal};
appDocument.addEventListener("click", event => {
  const toggle = event.target.closest(".bios-toggle");
  const screen = appDocument.querySelector(".bios-screen");
  if (!screen) {
    if (toggle) openSetup(toggle);
    return;
  }
  const outlineTile = event.target.closest('button[data-tars-target^="outline-"][data-tars-key]');
  if (outlineTile && screen.closeSetup("navigate")) return;
  if (!outlineTile && !event.target.closest(".tars-breadcrumbs")) return;
  const destination = event.target.closest('button[data-rr-tab], button[data-tars-target][data-tars-key]');
  if (destination && screen.closeSetup("navigate")) return;
  event.preventDefault();
  event.stopImmediatePropagation();
  if (toggle || event.target.closest("button[data-bios-current-tab]")) screen.closeSetup("return");
}, options);
