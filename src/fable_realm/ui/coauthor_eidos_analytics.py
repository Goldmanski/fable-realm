"""Show read-only local EIDOS measurements in TARS DEV."""

from datetime import date, datetime, timedelta, timezone

import streamlit as st

from ..infrastructure import eidos_analytics_reader as reader
from ..infrastructure import eidos_history_dashboard as dashboard
from ..infrastructure import eidos_reader as workspace


def display(value):
    return "N/A" if value is None else str(value)


PERIODS = {"Today": 1, "3 days": 3, "7 days": 7, "30 days": 30, "Custom": None}


def period_controls(today):
    period = st.radio("Period", tuple(PERIODS), index=2, horizontal=True, key="tars_eidos_analytics_period")
    days = PERIODS[period]
    if days is not None:
        return today - timedelta(days=days - 1), today
    left, right = st.columns(2)
    start = left.date_input("From", value=today - timedelta(days=6), key="tars_eidos_history_from")
    end = right.date_input("Through", value=today, key="tars_eidos_history_through")
    return start, end


def render_eidos_analytics():
    st.caption("Local SQLite · Read only · Local calendar days")
    if workspace.ENGINE_VERSION is None or reader.analytics_reader is None:
        st.info("EIDOS analytics is unavailable in this installation.")
        return
    try:
        root = workspace.workspace_root(workspace.WORKSPACE)
    except workspace.READ_ERRORS:
        st.warning("The EIDOS workspace is unavailable.")
        return

    start, end = period_controls(date.today())
    if start > end or end == date.max:
        st.warning("Choose a valid date range.")
        return
    st.caption(f"{start.isoformat()} through {end.isoformat()} · Both dates included")

    try:
        snapshot = dashboard.read_dashboard(root, start, end)
    except reader.READ_ERRORS:
        st.warning("The local analytics database is unreadable or has an unsupported schema.")
        return
    if snapshot is None:
        st.info("No local EIDOS analytics database was found. Data appears after importing Codex metadata or recording an EIDOS delivery.")
        return

    if snapshot.unverified_codex:
        st.info(f"{snapshot.unverified_codex:,} same-name legacy Codex sessions were excluded. "
                "Reimport the original JSONL to verify their workspace.")
    render_coverage(snapshot)
    render_estimates(snapshot)
    render_tokens(snapshot.tokens)
    render_reported_usage(snapshot.reported)
    with st.expander("Delivery byte measurements"):
        render_deliveries(snapshot)
    with st.expander("Latest imported Codex limits"):
        render_limits(snapshot.limits)


def render_coverage(snapshot):
    st.subheader("Records and coverage")
    samples = sum(row[1] for row in snapshot.tokens)
    samples_with_total = sum(row[2] for row in snapshot.tokens)
    delivered = sum(row[2] for row in snapshot.deliveries or [])
    estimated = sum(row[2] for row in snapshot.estimates or [])
    columns = st.columns(2)
    columns[0].metric("Database rows", f"{sum(row[1] for row in snapshot.records):,}")
    columns[1].metric("Project rows in period", f"{sum(row[2] for row in snapshot.records):,}")
    st.caption(f"Codex totals available for {samples_with_total:,} of {samples:,} samples.")
    if snapshot.deliveries is not None:
        st.caption(f"Token estimates available for {estimated:,} of {delivered:,} deliveries.")
    with st.expander("Records by table"):
        st.dataframe([
            {"Table": label, "All database rows": total, "Project rows in period": selected}
            for label, total, selected in snapshot.records
        ], hide_index=True)


def render_estimates(snapshot):
    st.subheader("Estimated delivery savings")
    if not snapshot.estimates:
        st.info("No comparable delivery token estimates for this period.")
        return
    st.caption("Tokenized archived EIDOS packages and simulated Python scripts. Kept separate from reported model usage.")
    rows = []
    for method, tokenizer, count, baseline, package in snapshot.estimates:
        saved = baseline - package
        rows.append({
            "Method": method, "Tokenizer": tokenizer, "Pairs": count,
            "Script tokens": baseline, "Package tokens": package, "Estimated tokens saved": saved,
            "Reduction": f"{saved / baseline:.2%}" if baseline else "N/A",
        })
    if len(rows) == 1:
        st.metric("Estimated tokens saved", f"{rows[0]['Estimated tokens saved']:,}")
    st.dataframe(rows, hide_index=True)


def render_reported_usage(reported):
    st.subheader("Reported EIDOS task usage")
    if reported is None:
        st.info("Task measurements are unavailable in this database schema.")
        return
    invocations, totals, input_tokens, output_tokens, total_tokens = reported
    st.caption(f"Reported totals available for {totals:,} of {invocations:,} task invocations in this period.")
    if input_tokens is None and output_tokens is None and total_tokens is None:
        st.info("No provider-reported token counts for these invocations.")
        return
    st.dataframe([{"Input": input_tokens, "Output": output_tokens, "Total": total_tokens}], hide_index=True)


def render_deliveries(snapshot):
    st.subheader("Delivery measurements")
    if snapshot.deliveries is None:
        st.info(f"Delivery measurements are unavailable in schema version {snapshot.schema_version}.")
        return
    if not snapshot.deliveries:
        st.info("No delivery measurements for this period.")
        return
    if not snapshot.delivery_history_available:
        st.warning("Local delivery history is unavailable. Rollback states are unknown.")

    rows = []
    for category, method, runs, baseline, packed, rolled_back, unknown in snapshot.deliveries:
        difference = baseline - packed
        rows.append({
            "Category": category,
            "Method": method,
            "Runs": runs,
            "Simulated script bytes": baseline,
            "JSON bytes": packed,
            "Bytes saved": difference,
            "Reduction": f"{100 * difference / baseline:.2f}%" if baseline else "N/A",
            "Rolled back": rolled_back,
            "Unknown state": unknown,
        })
    st.caption("Byte comparison against a simulated legacy update script. Totals include historical deliveries.")
    st.dataframe(rows, hide_index=True)


def render_tokens(samples):
    st.subheader("Codex tokens by model")
    if not samples:
        st.info("No imported token samples for this period.")
        return

    columns = (
        "Model", "Samples", "With total", "Input", "Cached input", "Output",
        "Reasoning output", "Total", "Gaps", "Resets", "Last sample UTC",
    )
    rows = [dict(zip(columns, map(display, sample))) for sample in samples]
    if not any(sample[2] for sample in samples):
        st.info("Samples exist, but none have a measured total.")
    st.caption("Sums use available counters. Cached input and reasoning are reported separately. N/A means unmeasured.")
    st.dataframe(rows, hide_index=True)


def reset_status(resets_at, now):
    if resets_at is not None:
        try:
            reset = datetime.fromisoformat(resets_at)
            if reset.tzinfo is not None:
                return "Reset time passed" if reset <= now else "Reset time ahead"
        except (ValueError, TypeError):
            pass
    return "Reset time unavailable"


def render_limits(observations):
    st.subheader("Observed Codex limits")
    st.caption("Latest imported observation per limit and slot, across all dates. This view is historical.")
    if not observations:
        st.info("No imported Codex limit observations.")
        return

    now = datetime.now(timezone.utc)
    rows = []
    for limit, slot, plan, window, used, captured, reset in observations:
        window_label = {300: "5 h", 10080: "Weekly"}.get(window)
        if window_label is None and window is not None:
            window_label = f"{window} min"
        rows.append({
            "Limit": display(limit),
            "Slot": slot,
            "Plan": display(plan),
            "Window": display(window_label),
            "Used when observed (%)": display(used),
            "Observed UTC": captured,
            "Reset UTC from sample": display(reset),
            "Reset status": reset_status(reset, now),
        })
    st.dataframe(rows, hide_index=True)
