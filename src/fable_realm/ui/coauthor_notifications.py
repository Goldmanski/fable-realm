"""Display notifications and maintain the monitoring feed in TARS DEV."""

from datetime import datetime, timezone

import streamlit as st

from ..application.coauthor_monitoring import LEVELS, limit_notices, update_notices
from ..infrastructure import eidos_analytics_reader as analytics
from ..infrastructure import eidos_monitoring_repository as ledger
from ..infrastructure import eidos_reader as workspace


def collect_notices(root, now, *, is_authorized):
    if not is_authorized():
        return []
    notices = []
    try:
        records, _ = workspace.execution_history(root, workspace.local_storage(root))
        notices.extend(update_notices(records, now))
    except workspace.READ_ERRORS:
        pass
    if analytics.analytics_reader is not None and is_authorized():
        try:
            notices.extend(limit_notices(analytics.read_limit_observations(root), now))
        except analytics.READ_ERRORS:
            pass
    return notices


def show_new_notices(user_id, *, is_authorized):
    if not is_authorized() or workspace.ENGINE_VERSION is None:
        return
    try:
        root = workspace.workspace_root(workspace.WORKSPACE)
        notices = collect_notices(root, datetime.now(timezone.utc), is_authorized=is_authorized)
        if not is_authorized():
            return
        # Claim before rendering so concurrent tabs cannot both send the same toast.
        claimed = ledger.claim_notices(root, user_id, notices)
    except analytics.READ_ERRORS:
        return
    icons = {"ADVISORY": "🔔", "WARNING": "⚠️", "CRITICAL": "🚨"}
    for notice in sorted(claimed, key=lambda item: (LEVELS[item.severity], item.observed_at)):
        if not is_authorized():
            break
        st.toast(f"TARS · {notice.severity} · {notice.message}", icon=icons.get(notice.severity))


def render_monitoring(user_id):
    st.caption("Local EIDOS journals and imported Codex limits · UTC")
    if workspace.ENGINE_VERSION is None:
        st.info("TARS Monitoring is unavailable in this installation.")
        return
    try:
        root = workspace.workspace_root(workspace.WORKSPACE)
        records = ledger.recent_notices(root, user_id)
    except analytics.READ_ERRORS:
        st.warning("The local monitoring history is unavailable.")
        return
    if not records:
        st.info("No monitoring alerts have been recorded for this workspace.")
        return

    levels = {value: key for key, value in LEVELS.items()}
    st.dataframe(
        [{"Severity": levels.get(level, "Unknown"), "Observed UTC": observed, "Message": message}
         for level, observed, message in records],
        hide_index=True,
    )
