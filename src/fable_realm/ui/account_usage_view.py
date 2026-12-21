"""Present recorded monthly model usage for the signed-in account."""

import logging

import streamlit as st

from .account_session import is_current_account


def recorded_sum(rows, index):
    values = [row[index] for row in rows if row[index] is not None]
    return sum(values) if values else None


@st.dialog("AI usage", width="large")
def show_account_usage(usage, user_id):
    if not is_current_account(user_id):
        st.info("Sign in to view your AI usage.")
        return
    with st.container(key="account_ai_usage_content"):
        render_usage_content(usage, user_id)


def render_usage_content(usage, user_id):
    try:
        month, rows = usage.current_month(user_id)
    except Exception:
        logging.getLogger(__name__).exception("Account AI usage could not be read.")
        st.error("Could not load AI usage. Please try again.")
        return

    st.subheader(month.strftime("%B %Y") + " · UTC")
    if not rows:
        st.info("No AI usage has been recorded for this account this month.")
        return

    for label, index in (("Input tokens", 2), ("Output tokens", 3), ("Total tokens", 5)):
        total = recorded_sum(rows, index)
        value = f"{total:,}" if total is not None else "Unavailable"
        st.text(f"{label}: {value}")
    incomplete = sum(row[6] for row in rows)
    if incomplete:
        st.info(f"{incomplete:,} recorded requests have incomplete token counts.")
    illustration_total = sum(row[4] for row in rows)
    st.text(f"Illustration requests: {illustration_total:,}")
    st.divider()

    table = []
    for operation, model, input_tokens, output_tokens, image_calls, total_tokens, incomplete_calls in rows:
        table.append({
            "Activity": operation.replace("_", " ").capitalize(),
            "Model": model,
            "Input tokens": input_tokens,
            "Output tokens": output_tokens,
            "Total tokens": total_tokens,
            "Incomplete records": incomplete_calls,
            "Illustration requests": image_calls,
        })
    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
        column_config={
            "Activity": st.column_config.Column(width=240),
            "Model": st.column_config.Column(width=156),
            "Input tokens": st.column_config.Column(width=100),
            "Output tokens": st.column_config.Column(width=105),
            "Total tokens": st.column_config.Column(width=100),
            "Incomplete records": st.column_config.Column(width=134),
            "Illustration requests": st.column_config.Column(width=145),
        },
    )
    st.caption("Recorded usage from the model provider. Totals sum available counts and may omit requests with missing usage data.")


# ============================================================
# MANUAL TESTS
# ============================================================
# Open ACCOUNT → AI USAGE and TARS → ANALYTICS for the same account.
# Check two signed-in accounts and verify the current account owns every read.
