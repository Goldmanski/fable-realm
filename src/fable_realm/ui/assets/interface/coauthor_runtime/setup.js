// BIOS shares the terminal grid. Keep both original panels mounted so that
// the draft, selection, scroll and review state survive a settings change.
function openSetup(toggle) {
  const panel = appDocument.querySelector(".fable-coauthor-bubble");
  const grid = panel?.closest('[class*="st-key-fable-coauthor-workspace-"]');
  const readState = () => appDocument.querySelector("[data-bios-sequence]")?.dataset;
  const initial = readState();
  if (!grid || !initial) return;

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
  const hidden = [];
  for (const child of grid.children) {
    if (child.contains(panel) || child.querySelector("textarea")) {
      hidden.push(child);
      child.inert = true;
    }
  }
  grid.append(template.content);
  toggle.setAttribute("aria-expanded", "true");
  let saving = false;
  let reset = false;
  const help = {
    humor: "HUMOR // Adjust how often I use dry humor. At zero, I stay serious.",
    honesty: "HONESTY // Adjust how directly I give feedback. Accuracy stays the same."
  };

  function close(event) {
    if (saving && event !== "rerun") return;
    screen.remove();
    command.remove();
    for (const child of hidden) child.inert = false;
    toggle.setAttribute("aria-expanded", "false");
    appDocument.getElementById("tars-binary-transition")?.remove();
    appWindow.__tarsSnapshot = previous;
    if (event !== "rerun" && conversation) {
      conversation.focus({preventScroll:true});
      conversation.setSelectionRange(...selection);
    }
  }
  screen.closeSetup = close;

  // Decode only the digits that changed. Keep the range and its accessible
  // value current even when the user drags faster than the animation.
  function display(control, value) {
    control.value = value;
    control.style.setProperty("--fill", control.value + "%");
    control.setAttribute("aria-valuetext", Number(control.value) + "%");
    const out = control.closest("label").querySelector("output");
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
    const row = control.closest("label");
    const describe = () => { if (!saving) note.textContent = help[control.name]; };
    row.onmouseenter = describe;
    control.onfocus = describe;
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
    note.textContent = "> Default settings loaded. Apply to save.";
  }

  function setBusy(busy) {
    saving = busy;
    input.disabled = busy;
    for (const item of screen.querySelectorAll("input,button")) item.disabled = busy;
  }

  // Only Apply submits the isolated Streamlit form. Wait for its own reply
  // before returning to the preserved conversation.
  function apply() {
    const form = appDocument.querySelector(".st-key-coauthor_bios_bridge");
    const bridge = form?.querySelector("input");
    const button = form?.querySelector('button[kind*="FormSubmit"], [data-testid="stFormSubmitButton"] button');
    if (!bridge || !button) {
      note.textContent = "> Settings unavailable. Please try again.";
      return;
    }
    const sequence = readState().biosSequence;
    const payload = JSON.stringify({humor:Number(controls[0].value), honesty:Number(controls[1].value), reset});
    setBusy(true);
    note.textContent = "> Saving settings...";
    const setter = Object.getOwnPropertyDescriptor(appWindow.HTMLInputElement.prototype, "value").set;
    setter.call(bridge, payload);
    bridge.dispatchEvent(new appWindow.Event("input", {bubbles:true}));
    appWindow.requestAnimationFrame(() => button.click());
    let attempts = 0;
    const timer = appWindow.setInterval(() => {
      const state = readState();
      if (screen.isConnected && ++attempts < 150 && (!state || state.biosSequence === sequence)) return;
      appWindow.clearInterval(timer);
      if (!screen.isConnected) return;
      if (!state || state.biosSequence === sequence || state.reply.startsWith("Save failed")) {
        setBusy(false);
        note.textContent = "> Save not confirmed. Check settings and try again.";
        return;
      }
      note.textContent = "> " + state.reply;
      note.scrollIntoView({block:"nearest"});
      appWindow.setTimeout(() => { setBusy(false); close(); }, 2300);
    }, 70);
  }

  function interpret(text) {
    const line = text.trim().toLowerCase().replace(/^tars[,\s]+/, "").replace(/[.!?]+$/, "");
    if (/^restore (your )?default settings$/.test(line)) return restore();
    const query = line.match(/^(?:what's|what is|show) (?:your )?(humor|honesty)(?: setting)?$/);
    if (query) {
      const value = screen.querySelector('[name="'+query[1]+'"]').value;
      note.textContent = "> " + query[1].toUpperCase() + " // " + value + "%";
      return;
    }
    const change = line.match(/^(set|increase|decrease) (?:your )?(humor|honesty) (to|by) (\d{1,3})\s*%?$/);
    if (!change || (change[1] === "set") !== (change[3] === "to")) {
      note.textContent = "> Try “Set humor to 60%” or “Increase your honesty by 10%”.";
      return;
    }
    const control = screen.querySelector('[name="'+change[2]+'"]');
    const amount = Number(change[4]);
    let value = amount;
    if (change[1] === "increase") value = Number(control.value) + amount;
    if (change[1] === "decrease") value = Number(control.value) - amount;
    reset = false;
    display(control, value);
    note.textContent = "> " + change[2].toUpperCase() + " // " + control.value + "% · Apply to save.";
  }

  input.onkeydown = event => {
    if (event.key !== "Enter" || event.isComposing) return;
    event.preventDefault();
    interpret(input.value);
    input.value = "";
  };
  screen.querySelector('[data-action="apply"]').onclick = apply;
  screen.querySelector('[data-action="reset"]').onclick = restore;
  screen.querySelector('[data-action="discard"]').onclick = close;
  note.textContent = "> Adjust a slider or enter a command below. Apply to save.";
  input.focus({preventScroll:true});
  transition(screen);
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
  if (toggle && !screen) openSetup(toggle);
  else if (screen && event.target.closest(".tars-breadcrumbs")) {
    if (screen.querySelector("button:disabled")) event.stopImmediatePropagation();
    screen.closeSetup();
  }
}, options);
appDocument.addEventListener("keydown", event => {
  const screen = appDocument.querySelector(".bios-screen");
  if (!screen || event.key !== "Escape") return;
  event.preventDefault();
  event.stopImmediatePropagation();
  screen.closeSetup();
}, options);
