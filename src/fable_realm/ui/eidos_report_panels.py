"""Classic reports drawn on a single scrollable canvas per tab."""
from .eidos_text import tr
from ..infrastructure.eidos_model_advice import MIN_BUILD_TASKS, MIN_RATE_GAP
import tkinter as tk
from tkinter import ttk

from .eidos_classic_theme import auto_scrollbar
from .eidos_classic_theme import BACKGROUND, PANEL, TEXT, MUTED, SIGNAL, HIGHLIGHT, EDGE


HEADER = "#223142"
LINE = "#35475A"
GOOD = SIGNAL
BAD = "#FFA7A7"


def number(value):
    return "N/A" if value is None else f"{value:,}"


def painted_text(canvas, x, y, width, text, color, size=10, bold=False):
    item = canvas.create_text(x, y, text=str(text), fill=color, anchor="nw",
                              font=("Segoe UI", size, "bold" if bold else "normal"),
                              width=max(1, width))
    box = canvas.bbox(item)
    return box[3] if box else y


def rectangle(canvas, left, top, right, bottom, fill, outline):
    item = canvas.create_rectangle(left, top, right - 1, bottom - 1,
                                   fill=fill, outline=outline)
    canvas.tag_lower(item)


class Card:
    def __init__(self, canvas, x, y, width, title):
        self.canvas = canvas
        self.x = x
        self.top = y
        self.width = width
        self.left = x + 15
        self.inner = max(1, width - 30)
        self.y = y + 12
        self.text(title, color=HIGHLIGHT, size=13, bold=True, gap=9)

    def text(self, value, *, color=TEXT, size=11, bold=False, gap=4):
        self.y = painted_text(self.canvas, self.left, self.y, self.inner,
                              value, color, size, bold) + gap

    def note(self, value, color=MUTED):
        self.text(value, color=color, size=10, gap=6)

    def metrics(self, items):
        gap = 4
        tile_width = (self.inner - gap * (len(items) - 1)) // len(items)
        top = self.y
        height = top
        for column, (caption, value, color) in enumerate(items):
            left = self.left + column * (tile_width + gap)
            right = self.left + self.inner if column == len(items) - 1 else left + tile_width
            bottom = painted_text(self.canvas, left + 9, top + 7, right - left - 18, caption, MUTED)
            bottom = painted_text(self.canvas, left + 9, bottom + 2, right - left - 18,
                                  number(value) if not isinstance(value, str) else value,
                                  color, size=20, bold=True)
            height = max(height, bottom + 7)
        for column in range(len(items)):
            left = self.left + column * (tile_width + gap)
            right = self.left + self.inner if column == len(items) - 1 else left + tile_width
            rectangle(self.canvas, left, top, right, height, HEADER, LINE)
        self.y = height + 10

    def table(self, headers, rows, *, weights=None, colors=None):
        weights = weights or [1] * len(headers)
        total = sum(weights)
        edges = [self.left + round(self.inner * sum(weights[:i]) / total)
                 for i in range(len(weights) + 1)]
        for row_index, row in enumerate([headers, *rows]):
            background = HEADER if row_index == 0 else PANEL
            top = self.y
            bottom = top
            for column, value in enumerate(row):
                color = MUTED if row_index == 0 else (colors or {}).get(column, TEXT)
                bottom = max(bottom, painted_text(
                    self.canvas, edges[column] + 7, top + 5, edges[column + 1] - edges[column] - 14,
                    value, color, bold=row_index == 0))
            self.y = bottom + 5
            for column in range(len(headers)):
                rectangle(self.canvas, edges[column], top, edges[column + 1], self.y,
                          background, LINE)
        self.y += 8

    def close(self, bottom=None):
        bottom = max(self.y + 9, bottom or 0)
        rectangle(self.canvas, self.x, self.top, self.x + self.width, bottom, PANEL, EDGE)
        return bottom + 10


class Page:
    def __init__(self, canvas, width):
        self.canvas = canvas
        self.width = max(1, width - 2)
        self.y = 8
        self.current = None

    def finish(self):
        if self.current is not None:
            self.y = self.current.close()
            self.current = None
        return self.y

    def section(self, title):
        self.finish()
        self.current = Card(self.canvas, 1, self.y, self.width, title)
        return self.current

    def providers(self, providers, render):
        self.finish()
        entries = list(providers.items())
        if self.width >= 780 and len(entries) == 2:
            gap = 5
            first_width = (self.width - gap) // 2
            cards = [
                Card(self.canvas, 1, self.y, first_width, entries[0][0]),
                Card(self.canvas, 1 + first_width + gap, self.y,
                     self.width - first_width - gap, entries[1][0]),
            ]
            for card, (_, data) in zip(cards, entries):
                render(card, data)
            bottom = max(card.y + 9 for card in cards)
            self.y = max(card.close(bottom) for card in cards)
        else:
            for title, data in entries:
                render(self.section(title), data)
            self.finish()


class ReportPanels(ttk.Frame):
    """One native canvas, no embedded window tree, no redraw on desktop movement."""
    def __init__(self, parent):
        super().__init__(parent)
        self.canvas = tk.Canvas(self, background=BACKGROUND, highlightthickness=0,
                                borderwidth=0, takefocus=True)
        scroll = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self._scroll = scroll
        self.canvas.pack(side="left", fill="both", expand=True)
        auto_scrollbar(self.canvas, scroll)
        self._width = 0
        self._pending = None
        self._renderer = None
        self._reset_scroll = False
        self.canvas.bind("<Configure>", self._size)
        self.canvas.bind("<MouseWheel>", self._wheel)
        self.canvas.bind("<Button-1>", lambda _: self.canvas.focus_set())
        self.canvas.bind("<Prior>", lambda _: self.canvas.yview_scroll(-1, "pages"))
        self.canvas.bind("<Next>", lambda _: self.canvas.yview_scroll(1, "pages"))
        self.canvas.bind("<Home>", lambda _: self.canvas.yview_moveto(0))
        self.canvas.bind("<End>", lambda _: self.canvas.yview_moveto(1))

    def _size(self, event):
        if event.width > 1 and event.width != self._width:
            self._width = event.width
            self._schedule()

    def _schedule(self):
        if self._pending is None:
            self._pending = self.after_idle(self._render)

    def _show(self, renderer):
        self._renderer = renderer
        self._reset_scroll = True
        self._schedule()

    def _render(self):
        self._pending = None
        if self._width <= 1 or self._renderer is None:
            return
        # Preserve the visible pixel offset on resize, including the exact top.
        position = 0 if self._reset_scroll else max(0, self.canvas.canvasy(0))
        self._reset_scroll = False
        self.canvas.delete("all")
        page = Page(self.canvas, self._width)
        self._renderer(page)
        self.canvas.configure(scrollregion=(0, 0, self._width, page.finish()))
        height = max(1, int(self.canvas.cget("scrollregion").split()[-1]))
        self.canvas.yview_moveto(position / height)

    def destroy(self):
        if self._pending is not None:
            self.after_cancel(self._pending)
            self._pending = None
        super().destroy()

    def _wheel(self, event):
        if event.delta:
            self.canvas.yview_scroll(-1 if event.delta > 0 else 1, "units")
        return "break"

    def message(self, title, lines):
        if hasattr(self, "_views"):
            self._data = None, "", False
            for button in self._views.values():
                button.configure(state="disabled")
            self._dates.configure(text="")
        def draw(page):
            body = page.section(title)
            for line in lines:
                body.note(line, TEXT)
        self._show(draw)

    def analytics(self, snapshot, workspace, first, last, *, include_codex):
        if not hasattr(self, "_views"):
            self._views = {}
            self._active = "Overview"
            bar = ttk.Frame(self)
            bar.pack(side="top", fill="x", before=self.canvas, pady=(0, 8))
            for name in ("Overview", "Savings", "Model usage", "Validation"):
                button = ttk.Button(bar, text=tr(name), command=lambda key=name: self._select(key))
                button.pack(side="left", padx=(0, 8))
                self._views[name] = button
            self._dates = ttk.Label(bar, style="Muted.TLabel")
            self._dates.pack(side="right")
        self._dates.configure(text=f"{first.isoformat()} – {last.isoformat()}")
        self._data = snapshot, workspace, include_codex
        self._select(self._active)

    def _select(self, name):
        self._active = name
        for key, button in self._views.items():
            button.configure(state="normal", style="NavSelected.TButton" if key == name else "Nav.TButton")
        self._show(lambda page: self._analytics(page, *self._data))

    def _analytics(self, page, snapshot, workspace, include_codex):
        if snapshot is None:
            page.section(tr("No local analytics database")).note(
                tr("Data appears after an import or a recorded EIDOS delivery."))
            return
        if self._active == "Overview":
            self._savings(page, snapshot, False)
            if include_codex and snapshot.tokens:
                self._models(page, snapshot.tokens)
            elif include_codex:
                page.section(tr("Reported Codex usage")).note(tr("No imported token samples for this period."))
            if include_codex and snapshot.unverified_codex:
                page.section(tr("Unverified Codex history")).note(
                    tr('{count:,} same-name legacy sessions excluded. Reimport original JSONL to verify the workspace.', count=snapshot.unverified_codex))
            if snapshot.providers:
                body = page.section(tr("Browser replies"))
                body.table((tr("Provider"), tr("Observed replies"), tr("Reported totals")),
                           [(name, number(data["reported"][0]),
                             f'{data["reported"][1]:,}/{data["reported"][0]:,}')
                            for name, data in snapshot.providers.items()], weights=[2, 1, 1])
                body.note(tr("Reported totals are measurement coverage, not delivery savings."))
            return
        if self._active == "Savings":
            self._savings(page, snapshot, True)
            return
        if self._active == "Model usage":
            self._usage(page, snapshot, include_codex)
            return
        if snapshot.providers is None:
            page.section(tr("Browser activity")).note(tr("Unavailable in this database schema."))
        else:
            page.providers(snapshot.providers, self._provider)

        coverage = page.section(tr("Records and coverage"))
        coverage.metrics([(tr("Workspace rows"), sum(row[1] for row in snapshot.records), TEXT),
                           (tr("In selected period"), sum(row[2] for row in snapshot.records), SIGNAL)])
        coverage.table((tr("Record type"), tr("In period"), tr("Workspace total")),
              [(name, number(chosen), number(total)) for name, total, chosen in snapshot.records],
              weights=[3, 1, 1])
        if include_codex:
            coverage.note(tr('{count:,} same-name legacy sessions excluded from project totals.', count=snapshot.unverified_codex))
        if snapshot.deliveries is not None:
            paired = sum(row[2] for row in snapshot.estimates or ())
            delivered = sum(row[2] for row in snapshot.deliveries)
            coverage.note(tr('Token estimates available for {paired:,} of {delivered:,} deliveries.', paired=paired, delivered=delivered))

    def _savings(self, page, snapshot, detailed):
        estimates = snapshot.estimates or []
        delivered = sum(row[2] for row in snapshot.deliveries or ())
        if not estimates:
            body = page.section(tr("Estimated delivery savings"))
            body.note(tr("No comparable token measurements for this period."))
            if snapshot.deliveries is not None:
                body.note(tr('Comparable estimates: 0 of {delivered:,}.', delivered=delivered))
        for method, tokenizer, count, baseline, package in estimates:
            delta = baseline - package
            color = SIGNAL if delta > 0 else BAD if delta < 0 else TEXT
            title = tr("Estimated delivery savings") if delta >= 0 else tr("Estimated delivery increase")
            body = page.section(title)
            if detailed or len(estimates) > 1:
                body.note(f"{method} · {tokenizer}")
            start = body.y
            ratio = f"{abs(delta) / baseline:.2%}" if baseline else "N/A"
            caption = tr("fewer tokens") if delta > 0 else tr("extra tokens") if delta < 0 else tr("token difference")
            split = body.inner >= 620
            width = int(body.inner * 0.39) if split else body.inner
            bottom = painted_text(body.canvas, body.left, start, width, ratio, color, 30, True)
            bottom = painted_text(body.canvas, body.left, bottom, width,
                                  f"{abs(delta):,} {caption}", TEXT, 12, True)
            x = body.left + width if split else body.left
            span = body.left + body.inner - x
            y = start if split else bottom + 10
            for label, amount, shade in ((tr("Reference script"), baseline, MUTED),
                                         (tr("EIDOS package"), package, color)):
                y = painted_text(body.canvas, x, y, span, f"{label}    {amount:,}", TEXT, 11, True) + 3
                body.canvas.create_rectangle(x, y, x + span, y + 10, fill=BACKGROUND, outline="")
                if amount:
                    length = round(span * amount / max(baseline, package))
                    body.canvas.create_rectangle(x, y, x + length, y + 10, fill=shade, outline="")
                y += 18
            body.y = max(y, bottom) + 4
            body.note(tr('{count:,} of {delivered:,} deliveries compared · Update formats only, not total AI usage.', count=count, delivered=delivered))
        if detailed:
            body = page.section(tr("How the estimate works"))
            body.note(tr("Each archived package is compared with a reference script for the same changes."))
            body.note(tr("Reduction = (reference tokens − package tokens) / reference tokens. "
                      "A zero reference has no percentage. Different methods are shown separately."))
            body.note(tr("Includes measured deliveries even if later rolled back. No model or billing attribution."))
            if snapshot.comparisons:
                body = page.section(tr("Individual delivery comparisons"))
                rows = []
                for update, at, method, tokenizer, script, package in snapshot.comparisons:
                    delta = script - package if script is not None and package is not None else None
                    ratio = f"{delta / script:.2%}" if delta is not None and script else "N/A"
                    rows.append((f"{update}\n{at[:10]} · UTC", f"{method}\n{tokenizer or 'N/A'}",
                                 number(script), number(package), number(delta), ratio))
                body.table((tr("Update"), tr("Method / tokenizer"), tr("Reference"), tr("Package"), tr("Difference"), tr("Reduction")),
                           rows, weights=[3, 3, 2, 2, 2, 2])
                missing = sum(row[4] is None for row in snapshot.comparisons)
                body.note(tr('{missing:,} deliveries without comparable estimates. Negative reduction means an increase.', missing=missing))
            if snapshot.deliveries:
                body = page.section(tr("Delivery history"))
                body.table((tr("Category"), tr("Method"), tr("Deliveries"), tr("Rolled back"), tr("Unknown state")),
                           [(r[0], r[1], number(r[2]), number(r[5]), number(r[6]))
                            for r in snapshot.deliveries], weights=[2, 3, 2, 2, 2])

    def _models(self, page, rows):
        body = page.section(tr("Reported Codex usage"))
        total = sum(row[7] or 0 for row in rows)
        ordered = sorted(rows, key=lambda row: row[7] if row[7] is not None else -1, reverse=True)
        for row in [None, *ordered]:
            if row is None:
                values = (tr("Model"), tr("Input"), tr("Output"), tr("Total tokens"), tr("Share"))
            else:
                share = row[7] / total if total and row[7] is not None else None
                values = (row[0] or tr("Unknown"), number(row[3]), number(row[5]), number(row[7]),
                          f"{share:.2%}" if share is not None else "N/A")
            top = body.y
            bottom = top
            edges = (0, 0.24, 0.43, 0.59, 0.79, 1)
            for i, value in enumerate(values):
                left = body.left + round(body.inner * edges[i])
                right = body.left + round(body.inner * edges[i + 1])
                bar = i == 4 and row is not None and share is not None and right - left >= 170
                item = body.canvas.create_text(
                    right - 6 if i else left + 6, top + 5, text=value, anchor="ne" if i else "nw",
                    width=max(1, (88 if bar else right - left - 12)), justify="right" if i else "left",
                    fill=MUTED if row is None else TEXT,
                    font=("Segoe UI", 10, "bold" if row is None or i == 3 else "normal"))
                bottom = max(bottom, body.canvas.bbox(item)[3] + 5)
                if bar:
                    length = right - left - 104
                    body.canvas.create_rectangle(left + 4, top + 10, left + 4 + length, top + 17,
                                                 fill=BACKGROUND, outline="")
                    if share > 0:
                        body.canvas.create_rectangle(left + 4, top + 10, left + 4 + length * share,
                                                     top + 17, fill=MUTED, outline="")
            if row is None:
                rectangle(body.canvas, body.left, top, body.left + body.inner, bottom, HEADER, HEADER)
            body.canvas.create_line(body.left, bottom, body.left + body.inner, bottom, fill=LINE)
            body.y = bottom + 1
        body.y += 6
        body.note(tr("Totals available for {measured:,} of {samples:,} samples. Share is based on reported totals only.", measured=sum(r[2] for r in rows), samples=sum(r[1] for r in rows)))
        body.note(tr("Only sessions with a verified workspace are included."))

    def _usage(self, page, snapshot, include_codex):
        codex = page.section(tr("Reported Codex usage by model") if include_codex else "Codex")
        if not include_codex:
            codex.note(tr("Legacy Codex imports are not attributed to external workspaces."))
        elif not snapshot.tokens:
            codex.note(tr("No imported token samples for this period."))
        else:
            for model, count, totals, tokens_in, cached, tokens_out, reasoning, total, gaps, resets, _ in snapshot.tokens:
                codex.text(model or tr("Unknown model"), bold=True, color=HIGHLIGHT, gap=6)
                codex.metrics([(tr("Total tokens"), total, SIGNAL), (tr("Input"), tokens_in, TEXT),
                                (tr("Output"), tokens_out, TEXT)])
                codex.table((tr("Cached input"), tr("Reasoning"), tr("Samples with total"), tr("Gaps / resets")),
                      [(number(cached), number(reasoning), f"{totals:,}/{count:,}", f"{gaps:,} / {resets:,}")])
        if include_codex and snapshot.tokens:
            codex.note(tr("Cached input and reasoning are reported separately, not added to totals."))
        if include_codex:
            codex.note(tr('{count:,} same-name legacy sessions excluded. Reimport original JSONL to verify the workspace.', count=snapshot.unverified_codex))
        if snapshot.providers is not None:
            for name, data in snapshot.providers.items():
                body = page.section(tr('{name} · Reported usage by model', name=name))
                if not data["usage"]:
                    body.note(tr("No observed replies for this period."))
                else:
                    body.table((tr("Model / mode"), tr("Input"), tr("Output"), tr("Total"), tr("Coverage")),
                               [(model or tr("Unknown"), number(tokens_in), number(tokens_out), number(total),
                                 f"{measured:,}/{count:,}")
                                for model, count, measured, tokens_in, tokens_out, total in data["usage"]],
                               weights=[3, 2, 2, 2, 2])
                    body.note(tr("Coverage = replies with reported total / observed replies. N/A = no measurement."))
        report = page.section(tr("Reported EIDOS task usage"))
        if snapshot.reported is None:
            report.note(tr("Unavailable in this database schema."))
        else:
            self._tokens(report, snapshot.reported)

    def _provider(self, body, data):
        events = data["events"]
        count = data["reported"][0]
        body.metrics([(tr("Tasks with events"), data["tasks"], SIGNAL), (tr("Observed replies"), count, TEXT)])
        body.table((tr("Model"), tr("Replies")),
              [(model or tr("Unknown"), number(amount)) for model, amount in data["models"]]
              or [(tr("No observed replies"), "—")], weights=[3, 1])
        body.table(("Validation", tr("Passed"), tr("Rejected"), tr("Unavailable")), [
            (name.title(), *(number(events.get(name + "_" + status, 0))
                             for status in ("passed", "rejected", "unavailable")))
            for name in ("preview", "build")], weights=[3, 2, 2, 3], colors={1: GOOD, 2: BAD})
        preview_tasks, build_tasks = data["validation"]
        body.table((tr("Validation coverage"), tr("Tasks with outcome"), tr("No outcome observed")),
                   [(tr("Preview"), number(preview_tasks), number(data["tasks"] - preview_tasks)),
                    (tr("Build"), number(build_tasks), number(data["tasks"] - build_tasks))],
                   weights=[3, 2, 2])
        body.note(tr("Validation counts above are events; coverage counts distinct tasks. No outcome is not a failure."))
        body.table((tr("Other observations"), tr("Count")),
                   [(tr("Invalid validation input"), number(events.get("validation_input_invalid", 0))),
                    (tr("Repair draft inserted"), number(events.get("repair_draft_inserted", 0))),
                    (tr("ZIP retry requested"), number(events.get("zip_retry_requested", 0)))], weights=[3, 1])
        body.table((tr("Additional contexts"), tr("Prepared"), tr("Attached")),
              [(tr("Context requests"), number(events.get("supplement_prepared", 0)),
                number(events.get("supplement_attached", 0)))], weights=[2, 1, 1])
        self._tokens(body, data["reported"])

    def _tokens(self, body, reported):
        count, totals, tokens_in, tokens_out, total = reported
        body.table((tr("Reported total"), tr("Input tokens"), tr("Output tokens")),
              [(number(total), number(tokens_in), number(tokens_out))])
        body.note(tr('Measured totals: {totals:,}/{count:,} observed replies. N/A = no reported measurement.', totals=totals, count=count))

    def model_advice(self, workspace, recommendation, sections, results, excluded, available):
        self._show(lambda page: self._model_advice(page, workspace, recommendation, sections, results, excluded, available))

    def _model_advice(self, page, workspace, recommendation, sections, results, excluded, available):
        model, reason = recommendation
        hero = page.section(tr("Suggested model"))
        hero.text(model, color=SIGNAL, size=28, bold=True)
        hero.note(tr(reason), TEXT)
        hero.note(tr("Advisory only. You choose the model in ChatGPT."))
        history = page.section(tr("ChatGPT history · last 30 local days"))
        history.note(tr('Workspace: {workspace}', workspace=workspace))
        if available:
            history.metrics([(tr("Eligible tasks"), sum(item["tasks"] for item in results.values()), SIGNAL),
                              (tr("Excluded tasks"), excluded, TEXT)])
        if not available:
            history.note(tr("History unavailable. No task analytics database or supported schema."))
        elif not results:
            history.note(tr("No eligible tasks. Use EIDOS normally to collect observations."))
        else:
            for name, item in sorted(results.items()):
                builds = item["build_tasks"]
                history.text(name, size=12, bold=True, color=HIGHLIGHT, gap=5)
                history.metrics([(tr("Tasks"), item["tasks"], TEXT),
                                  (tr("With build outcome"), builds, TEXT),
                                  (tr("Clean build rate"), f'{item["clean"] / builds:.0%}' if builds else "N/A", SIGNAL)])
                history.table((tr("Any build passed"), tr("Clean build"), tr("Replies")),
                      [(f'{item["passed"]}/{builds}' if builds else "N/A",
                        f'{item["clean"]}/{builds}' if builds else "N/A", number(item["replies"]))])
                history.table((tr("Extra ZIPs prepared"), tr("Rejections")),
                      [(number(item["supplements"]), number(item["rejections"]))])
        rules = page.section(tr("Recommendation criteria"))
        # Keep the existing recommendation policy and caveats from the model reader.
        rules.note(tr("Excluded tasks with missing, mixed or automatic model labels: {count}.", count=excluded), TEXT)
        rules.note(tr("Historical rule: at least {tasks} tasks with a build result per mode; {gap} percentage-point clean-build rate advantage for Thinking.",
                      tasks=MIN_BUILD_TASKS, gap=f"{MIN_RATE_GAP * 100:g}"), TEXT)
        for line in sections[1][1][2:]:
            rules.note(tr(line), TEXT)
