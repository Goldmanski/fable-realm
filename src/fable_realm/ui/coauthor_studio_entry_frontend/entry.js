"use strict";

const byId = (id) => document.getElementById(id);
const controls = [
  ["CHAPTERS", "Chapters, including the prologue", "chapters"],
  ["SCENES", "Scenes per chapter", "scenes"],
  ["DIALOGUE", "Dialogue lines per multi-character scene", "dialogue"],
];
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
const pause = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const pad = (value) => String(value).padStart(2, "0");
let args, values, committed, inputs, bags, storageKey, timer, replyWriter, openingWriter;
let dragging = false;
let leaving = false;
let initial = false;
let closeBIOS;
let entryPresentation;
const terminal = window.fableStudioTerminal = {};
let entering = true;
let skipIntro;
let biosRequest = null;

function send(type, payload = {}) {
  window.parent.postMessage({ isStreamlitMessage: true, type, ...payload }, "*");
}

function draw(pool) {
  const lines = studioReactions[pool];
  const bag = bags[pool] ??= { pending: [], last: null };
  if (!bag.pending.length) {
    bag.pending = Array.from(lines.keys());
    for (let i = bag.pending.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [bag.pending[i], bag.pending[j]] = [bag.pending[j], bag.pending[i]];
    }
    if (bag.pending[0] === bag.last) bag.pending.push(bag.pending.shift());
  }
  bag.last = bag.pending.shift();
  try { sessionStorage.setItem(storageKey, JSON.stringify(bags)); } catch {}
  return lines[bag.last];
}

function writeReply(text) {
  byId("idle-cursor").hidden = true;
  replyWriter?.finish();
  const reply = byId("reply");
  reply.removeAttribute("data-typewriter-complete");
  reply.textContent = text;
  replyWriter = terminal.write(reply);
  replyWriter.done.then(() => {
    if (reply.textContent.startsWith(text)) byId("announcement").textContent = text;
  });
  return replyWriter.done;
}

function loadLevel([chapters, scenes, lines]) {
  const count = chapters * scenes;
  const weight = count * (1 + lines / 24);
  if (weight >= 24) return "EXTREME";
  if (weight >= 12) return "HIGH";
  if (weight <= 4) return "LOW";
  return "STANDARD";
}

function update() {
  inputs.forEach((input, index) => {
    input.value = values[index];
    paintSlider(input);
    byId(`value-${index}`).textContent = pad(values[index]);
  });
  const [chapters, scenes, dialogue] = values;
  byId("story-structure").textContent = `${pad(chapters)} CHAPTERS × ${pad(scenes)} SCENES`;
  byId("total-scenes").textContent = `${pad(chapters * scenes)} SCENES`;
  byId("dialogue-target").textContent = `${pad(dialogue)} LINES / ELIGIBLE SCENE`;
  const level = loadLevel(values);
  byId("level").textContent = level;
  const segments = byId("load-segments");
  const litCount = ["LOW", "STANDARD", "HIGH", "EXTREME"].indexOf(level) + 1;
  Array.from(segments.children).forEach((segment, index) => {
    segment.classList.toggle("lit", index < litCount);
  });
  segments.classList.toggle("extreme", level === "EXTREME");
  byId("advisory").hidden = level !== "HIGH" && level !== "EXTREME";
}

function react(pool) {
  const [chapters, scenes, lines] = values;
  if (pool === "high" || pool === "extreme") {
    if (args.humor < 35 || (args.honesty >= 90 && args.humor < 65)) {
      writeReply(draw(args.honesty >= 70 ? "heavyDirect" : "heavyGentle"));
      return;
    }
  } else if (args.humor < 35) {
    writeReply(`Cooper, I've set your opening to ${chapters} chapters, ${scenes} scenes per chapter and ${lines} dialogue lines per eligible scene.`);
    return;
  }
  writeReply(draw(pool));
}

function queueReaction() {
  clearTimeout(timer);
  if (dragging || leaving) return;
  timer = setTimeout(() => {
    const changed = values.findIndex((value, index) => value !== committed[index]);
    if (changed === -1) return;
    const previousLevel = loadLevel(committed);
    const level = loadLevel(values);
    let pool = controls[changed][2] + (values[changed] > committed[changed] ? "Up" : "Down");
    if (level !== previousLevel && ["HIGH", "EXTREME"].includes(level)) pool = level.toLowerCase();
    else if (changed === 2 && values[2] === 0) pool = "silent";
    else if (values[0] === 1 && values[1] === 1 && values[2] === 0) pool = "minimal";
    committed = values.slice();
    react(pool);
  }, 400);
}

function addSlider([name, description], index) {
  const group = document.createElement("div");
  group.className = "slider";
  const title = document.createElement("div");
  title.className = "slider-title";
  const label = document.createElement("label");
  const id = `opening-${index}`;
  label.htmlFor = id;
  label.textContent = name;
  const output = document.createElement("output");
  output.id = `value-${index}`;
  output.setAttribute("for", id);
  const input = document.createElement("input");
  input.id = id;
  input.type = "range";
  input.name = name.toLowerCase();
  input.setAttribute("data-tars-binary-meter", "");
  [input.min, input.max] = args.limits[index];
  const help = document.createElement("small");
  help.id = `help-${index}`;
  help.textContent = description;
  const range = document.createElement("small");
  range.id = `range-${index}`;
  range.textContent = `RANGE ${pad(input.min)}–${pad(input.max)}`;
  input.setAttribute("aria-describedby", `${help.id} ${range.id}`);
  const detail = document.createElement("div");
  detail.className = "slider-detail";
  detail.setAttribute("data-tars-copy", "");
  detail.append(help, range);
  const track = document.createElement("span");
  track.className = "bios-track";
  track.append("[", input, "]");
  title.append(label, track, output);
  group.append(title, detail);
  byId("sliders").append(group);
  input.addEventListener("pointerdown", () => { dragging = true; clearTimeout(timer); });
  input.addEventListener("input", () => {
    values[index] = Number(input.value);
    update();
    queueReaction();
  });
  return input;
}

function sendAction(action, extra = {}) {
  send("streamlit:setComponentValue", {
    value: { token: args.token, values, action, ...extra },
    dataType: "json",
  });
}

function parentLoadingCover() {
  // The cover survives iframe replacement until Python has rendered Studio.
  const doc = window.parent.document;
  const cover = doc.createElement("div");
  cover.id = "fable-studio-launch-cover";
  cover.dataset.launchToken = args.token;
  cover.setAttribute("role", "status");
  cover.setAttribute("aria-label", "Creating your story");
  cover.style.cssText = "position:fixed;inset:0;z-index:2147483647;background:#080b11;display:grid;place-items:center";
  const spinner = doc.createElement("span");
  spinner.style.cssText = "width:29px;height:29px;box-sizing:border-box;border:2px solid #554735;border-top-color:#d6b77e;border-radius:50%";
  cover.append(spinner);
  (doc.fullscreenElement || doc.body).append(cover);
  spinner.animate([{ transform: "rotate(0turn)" }, { transform: "rotate(1turn)" }],
    { duration: reduced.matches ? 2000 : 850, iterations: Infinity });
  const observer = new window.parent.MutationObserver(() => {
    if (!cover.isConnected || doc.querySelector('[data-testid="stException"]')) {
      observer.disconnect();
      cover.remove();
    }
  });
  observer.observe(doc.body, { childList: true, subtree: true });
}

async function depart(action) {
  if (leaving || entering || biosRequest) return;
  leaving = true;
  clearTimeout(timer);
  document.querySelectorAll("button, input").forEach((control) => { control.disabled = true; });
  openingWriter?.finish();
  if (action === "home" || action === "map") {
    sendAction(action);
    return;
  }
  if (action === "back") {
    await writeReply(args.humor === 0 ? "I’ll take you back to Blueprint, Cooper." : draw("back"));
    sendAction(action);
    return;
  }
  await writeReply("Crossing the event horizon. See you on the other side, COOP.");
  await pause(3000);
  byId("console").classList.add("departing");
  if (!reduced.matches) await pause(650);
  byId("console").hidden = true;
  byId("loading").hidden = false;
  parentLoadingCover();
  sendAction(action);
}

window.addEventListener("pointerup", () => {
  if (!dragging) return;
  dragging = false;
  queueReaction();
});
window.addEventListener("pointercancel", () => {
  dragging = false;
  queueReaction();
});
function paintSlider(input) {
  const fraction = (Number(input.value) - Number(input.min)) / (Number(input.max) - Number(input.min));
  input.style.setProperty("--fill", `${100 * fraction}%`);
}

function biosState(result = {}) {
  return {
    humor: args.humor,
    honesty: args.honesty,
    defaultHumor: args.bios_defaults[0],
    defaultHonesty: args.bios_defaults[1],
    reply: result.reply || "",
    commandResult: JSON.stringify(result.command || {}),
  };
}

function submitBIOS(preference) {
  return new Promise((resolve, reject) => {
    const id = crypto.randomUUID();
    const timeout = setTimeout(() => {
      biosRequest = null;
      reject(new Error("BIOS response timed out"));
    }, 35000);
    biosRequest = {id, timeout, resolve};
    sendAction("bios", {request_id: id, preference});
  });
}

const biosCommands = new Map([
  ["return", ["back", "go back", "previous screen", "wróć", "wroc", "cofnij", "poprzedni ekran"]],
  ["back", ["back to blueprint", "return to blueprint", "go back to blueprint", "wróć do planu", "wroc do planu", "wróć do blueprintu"]],
  ["launch", ["let's begin", "let's start", "begin", "start", "start studio", "initialize studio", "zaczynajmy", "zacznijmy", "uruchom studio"]],
  ["help", ["help", "command list", "pomoc", "co mogę zrobić", "co moge zrobic"]],
].flatMap(([action, phrases]) => phrases.map(phrase => [phrase, action])));

function biosCommand(message) {
  const phrase = message.toLowerCase().replace(/’/g, "'").trim()
    .replace(/^tars[,:]?\s+/, "").replace(/^please\s+/, "")
    .replace(/[.!?]+$/, "").replace(/,?\s+please$/, "").replace(/\s+/g, " ");
  return biosCommands.get(phrase);
}

function launchPrompt() {
  const [chapters, scenes, lines] = values;
  return [
    "COOP, we're cleared for departure.",
    `${pad(chapters)} CHAPTERS · ${pad(chapters * scenes)} SCENES · ${pad(lines)} DIALOGUE LINES / ELIGIBLE SCENE`,
    "GENERATION LOAD · " + loadLevel(values),
    "Ready to cross the event horizon?",
  ].join("\n\n");
}

function mountBIOS() {
  const bios = byId("bios");
  const entry = byId("entry");
  const toggle = byId("bios-tab");
  byId("entry-tab").addEventListener("click", () => closeBIOS?.("return"));
  toggle.addEventListener("click", () => {
    if (closeBIOS) return;
    clearTimeout(timer);
    committed = values.slice();
    openingWriter?.finish();
    replyWriter?.finish();
    closeBIOS = terminal.openSetup(toggle, {
      panel: entry,
      grid: byId("console"),
      readState: biosState,
      command: biosCommand,
      launchPrompt,
      depart,
      mount(content) {
        byId("bios-panel").append(content.querySelector(".bios-screen"));
        const command = content.querySelector(".bios-command");
        const hint = command.querySelector("small");
        hint.removeAttribute("data-tars-copy");
        hint.textContent = "TYPE HELP FOR COMMANDS · PRESS ENTER TO SEND";
        byId("bios-input").append(command);
      },
      setNavigation(open) {
        entry.hidden = open;
        bios.hidden = !open;
        byId("entry-tab").setAttribute("aria-pressed", String(!open));
        toggle.setAttribute("aria-expanded", String(open));
        if (!open) closeBIOS = null;
      },
      submit: submitBIOS,
      reveal() {
        entryPresentation = presentInitialization();
      },
    });
  });
}

async function presentInitialization({firstOpen = false} = {}) {
  const abort = new AbortController();
  const screen = byId("console");
  const entry = byId("entry");
  const opening = byId("opening");
  const replyLine = entry.querySelector(".reply-line");
  const skip = new Promise((resolve) => {
    skipIntro = () => { abort.abort(); resolve(); };
  });
  entering = true;
  replyLine.style.visibility = "hidden";
  byId("reply").replaceChildren();
  byId("idle-cursor").hidden = true;
  if (firstOpen) {
    opening.textContent = draw(args.humor < 35 ? "entryDirect" : "entry");
  }
  screen.hidden = false;
  byId("entry-tools").hidden = false;
  screen.inert = true;
  document.body.focus({preventScroll: true});
  if (!reduced.matches) {
    opening.style.minHeight = opening.getBoundingClientRect().height + "px";
    opening.style.visibility = "hidden";
    await terminal.transition(entry, {reveal: true});
    if (!abort.signal.aborted) {
      openingWriter = terminal.write(opening);
      await Promise.race([openingWriter.done, skip]);
      openingWriter.finish();
      opening.querySelector(".fable-coauthor-cursor")?.remove();
    }
    opening.style.removeProperty("visibility");
    opening.style.removeProperty("min-height");
  }
  const idle = "Awaiting configuration input.";
  if (!reduced.matches && !abort.signal.aborted) {
    await Promise.race([pause(450), skip]);
  }
  replyLine.style.removeProperty("visibility");
  if (!abort.signal.aborted) {
    await Promise.race([writeReply(idle), skip]);
    replyWriter.finish();
    byId("reply").querySelector(".fable-coauthor-cursor")?.remove();
  } else {
    byId("reply").textContent = idle;
    byId("announcement").textContent = idle;
    byId("reply").setAttribute("data-typewriter-complete", "true");
  }
  byId("idle-cursor").hidden = false;
  screen.inert = false;
  entering = false;
  if (!firstOpen) byId("entry-tab").focus({preventScroll: true});
}

function mountApplicationControls() {
  const parentDocument = window.parent.document;
  const geometry = window.parent.getComputedStyle(parentDocument.documentElement);
  for (const property of ["--fable-stage-width", "--fable-stage-bottom-gap"]) {
    const value = geometry.getPropertyValue(property);
    if (value) document.documentElement.style.setProperty(property, value);
  }
  // The actual application navigation lives above the terminal iframe.
  // Route its clicks through the same BIOS and opening-draft flow.
  const navigationRoutes = new Map([
    [".st-key-app_nav_home", "home"],
    [".st-key-app_nav_world_map", "map"],
    [".st-key-app_nav_back", "back"],
  ]);
  const useNavigation = async event => {
    const button = event.target.closest?.(".st-key-app_navigation button");
    if (!button) return;
    for (const [selector, destination] of navigationRoutes) {
      if (!button.closest(selector)) continue;
      event.preventDefault();
      event.stopImmediatePropagation();
      if (closeBIOS) {
        closeBIOS(destination);
        return;
      }
      if (entering) {
        skipIntro?.();
        await entryPresentation;
      }
      depart(destination);
      return;
    }
  };
  parentDocument.addEventListener("click", useNavigation, true);
  window.addEventListener("pagehide", () => {
    parentDocument.removeEventListener("click", useNavigation, true);
  }, {once: true});
  const fullscreen = byId("fullscreen");
  const updateFullscreen = () => {
    const active = Boolean(parentDocument.fullscreenElement);
    const label = active ? "Exit full screen" : "Enter full screen";
    fullscreen.setAttribute("aria-label", label);
    fullscreen.title = label;
    fullscreen.firstElementChild.textContent = active ? "×" : "⛶";
  };
  parentDocument.addEventListener("fullscreenchange", updateFullscreen);
  window.addEventListener("pagehide", () => {
    parentDocument.removeEventListener("fullscreenchange", updateFullscreen);
  }, {once: true});
  fullscreen.addEventListener("click", async () => {
    try {
      if (parentDocument.fullscreenElement) await parentDocument.exitFullscreen();
      else await parentDocument.documentElement.requestFullscreen();
    } catch {
      fullscreen.title = "Fullscreen unavailable. Use F11.";
    }
  });
  const refresh = byId("refresh");
  refresh.title = "Refresh application";
  refresh.addEventListener("click", () => {
    if (leaving || biosRequest) return;
    leaving = true;
    refresh.disabled = true;
    sendAction("refresh");
  });
  updateFullscreen();
}

window.addEventListener("pointerdown", () => {
  if (entering) skipIntro?.();
});
window.addEventListener("keydown", (event) => {
  if (entering && (event.key === " " || event.key === "Escape" || event.key === "Enter")) {
    event.preventDefault();
    skipIntro?.();
    return;
  }
  if (entering || leaving || !byId("bios").hidden || event.target.matches("input, button") ||
      event.repeat || event.altKey || event.ctrlKey || event.metaKey) return;
  if (event.key === " ") {
    event.preventDefault();
    replyWriter?.finish();
  } else if (event.key === "1") {
    depart("back");
  } else if (event.key === "2") {
    byId("defaults").click();
  } else if (event.key === "3") {
    depart("launch");
  }
});

window.addEventListener("message", (event) => {
  if (event.source !== window.parent || event.data?.type !== "streamlit:render") return;
  args = event.data.args;
  document.querySelector("[data-tars-dev]").hidden = args.developer_tools !== true;
  const developerStatus = byId("developer-session-status");
  const developerMessage = args.developer_message ? "◈ " + args.developer_message : "";
  if (developerStatus.textContent !== developerMessage) {
    developerStatus.textContent = developerMessage;
  }
  developerStatus.hidden = !developerMessage;
  if (initial) {
    const result = args.bios_result;
    if (biosRequest && result?.request_id === biosRequest.id) {
      const request = biosRequest;
      biosRequest = null;
      clearTimeout(request.timeout);
      request.resolve(biosState(result));
    }
    return;
  }
  initial = true;
  const styles = document.createElement("style");
  styles.textContent = args.terminal_styles + "\n" + args.button_styles;
  document.head.prepend(styles);
  const runtime = document.createElement("script");
  runtime.textContent = args.terminal_runtime;
  document.head.append(runtime);
  storageKey = "fable-studio-reactions-v2:" + args.scope;
  try { bags = JSON.parse(sessionStorage.getItem(storageKey)) || {}; } catch { bags = {}; }
  values = args.values.slice();
  committed = values.slice();
  const profile = args.profile.toUpperCase();
  byId("agent").textContent = profile;
  byId("profile").textContent = "ACTIVE PROFILE · " + profile;
  inputs = controls.map(addSlider);
  mountBIOS();
  mountApplicationControls();
  update();
  byId("defaults").addEventListener("click", () => {
    clearTimeout(timer);
    values = args.defaults.slice();
    committed = values.slice();
    update();
    react("defaults");
  });
  byId("back").addEventListener("click", () => depart("back"));
  byId("launch").addEventListener("click", () => depart("launch"));
  if (args.failure) {
    byId("failure").textContent = args.failure;
    byId("failure").hidden = false;
  }
  send("streamlit:setFrameHeight", { height: window.innerHeight });
  requestAnimationFrame(() => window.parent.document.getElementById("fable-studio-launch-cover")?.remove());
  entryPresentation = presentInitialization({firstOpen: true});
});
send("streamlit:componentReady", { apiVersion: 1 });
