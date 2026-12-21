"""Show read-only local EIDOS measurements in TARS DEV."""

from datetime import datetime, timezone

import streamlit as st

from ..infrastructure import eidos_analytics_reader as reader
from ..infrastructure import eidos_reader as workspace


def display(value):
    return "N/A" if value is None else str(value)


def render_eidos_analytics():
    st.caption("Local SQLite · Read only · UTC")
    if workspace.ENGINE_VERSION is None or reader.analytics_reader is None:
        st.info("EIDOS analytics is unavailable in this installation.")
        return
    try:
        root = workspace.workspace_root(workspace.WORKSPACE)
    except workspace.READ_ERRORS:
        st.warning("The EIDOS workspace is unavailable.")
        return

    start, end = st.columns(2)
    lower = start.date_input("From (inclusive)", value=None, key="tars_eidos_analytics_from")
    upper = end.date_input("Until (exclusive)", value=None, key="tars_eidos_analytics_until")
    if lower is not None and upper is not None and lower >= upper:
        st.warning("The start date must precede the end date.")
        return

    try:
        snapshot = reader.read_analytics(
            root,
            lower.isoformat() if lower is not None else None,
            upper.isoformat() if upper is not None else None,
        )
    except reader.READ_ERRORS:
        st.warning("The local analytics database is unreadable or has an unsupported schema.")
        return
    if snapshot is None:
        st.info("No local EIDOS analytics database was found. Data appears after importing Codex metadata or recording an EIDOS delivery.")
        return

    render_deliveries(snapshot)
    render_tokens(snapshot.tokens)
    render_limits(snapshot.limits)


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
