"""Render the local EIDOS Engine dashboard inside the authorized DEV dialog."""

import streamlit as st

from ..infrastructure import eidos_reader as reader


def render_eidos_engine():
    if reader.ENGINE_VERSION is None:
        st.info("EIDOS Engine is unavailable in this installation.")
        return
    st.caption(f"Version {reader.ENGINE_VERSION} · Read only")
    try:
        root = reader.workspace_root(reader.WORKSPACE)
    except reader.READ_ERRORS:
        st.warning("The EIDOS workspace is unavailable.")
        return

    render_packages(root)
    render_history(root)


def render_packages(root):
    st.subheader("Packages")
    catalog, unavailable, total = reader.package_catalog(root)
    if unavailable:
        st.warning("Some package folders are unavailable.")
    if not catalog:
        st.info("No EIDOS packages found in the workspace or examples.")
        return
    if total > len(catalog):
        st.caption(f"Showing {len(catalog)} of {total} packages.")
    selected = st.selectbox("Package", tuple(catalog), index=None, key="tars_eidos_package")
    if selected not in catalog:
        return
    try:
        summary, rows = reader.package_check(root, catalog[selected])
    except reader.READ_ERRORS as error:
        # Keep parser errors usable without disclosing raw input or filesystem paths.
        if str(error) in ("Incompatible engine version.", "Unsupported package format."):
            st.warning(str(error))
        else:
            st.warning("Package validation failed. The package or a target is invalid or unavailable.")
        return
    st.caption(f"Format {summary['Format']} · Requires engine {summary['Minimum engine']}")
    st.text(f"{summary['Update']} — {summary['Status']}")
    st.dataframe(rows, hide_index=True)


def render_history(root):
    st.subheader("Update history")
    try:
        storage = reader.local_storage(root)
        records, skipped = reader.execution_history(root, storage)
    except reader.READ_ERRORS:
        st.warning("EIDOS history storage is unavailable.")
        return
    if skipped:
        st.warning(f"Unreadable or invalid journals: {skipped}")
    if not records:
        st.info("No EIDOS executions for this workspace.")
        return

    recent = records[:reader.HISTORY_LIMIT]
    if len(recent) < len(records):
        st.caption(f"Showing the {len(recent)} most recent of {len(records)} runs.")
    st.dataframe(recent, hide_index=True)
    run_ids = tuple(row["Run ID"] for row in recent)
    run_id = st.selectbox("Run details and backups", run_ids, index=None, key="tars_eidos_run")
    if run_id not in run_ids:
        return
    try:
        rows, archive = reader.execution_details(root, storage, run_id)
    except reader.READ_ERRORS:
        st.warning("The selected run or its target details are unavailable.")
        return
    st.caption(f"Archived package · {archive}")
    if any(row["Backup"] == "FAIL" for row in rows):
        st.warning("Some backups are missing, unreadable or fail checksum verification.")
    st.dataframe(rows, hide_index=True)
