"""Present recorded monthly model usage for the signed-in account."""

import logging

import streamlit as st


@st.dialog("AI usage")
def show_account_usage(usage, user_id):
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

    input_total = sum(row[2] or 0 for row in rows)
    output_total = sum(row[3] or 0 for row in rows)
    illustration_total = sum(row[4] or 0 for row in rows)
    st.text(f"Input tokens: {input_total:,}")
    st.text(f"Output tokens: {output_total:,}")
    st.text(f"Total tokens: {input_total + output_total:,}")
    st.text(f"Illustration requests: {illustration_total:,}")
    st.divider()

    table = []
    for operation, model, input_tokens, output_tokens, image_calls in rows:
        table.append({
            "Activity": operation.replace("_", " ").capitalize(),
            "Model": model,
            "Input tokens": input_tokens,
            "Output tokens": output_tokens,
            "Illustration requests": image_calls,
        })
    st.dataframe(table, hide_index=True, use_container_width=True)
    st.caption("Recorded usage from the model provider. Totals can omit requests with missing usage data.")


# ============================================================
# MANUAL TESTS
# ============================================================
# Open ACCOUNT → AI USAGE with and without records for the current UTC month.
