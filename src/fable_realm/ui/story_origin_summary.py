"""Review the original plan without invoking any generation or editing calls."""
import streamlit as st
from .navigation import render_navigation, navigate_to
from ..domain.story_origin import BLUEPRINT_FIELDS, CONCEPT_FIELDS


# ============================================================
# ORIGINAL CREATIVE DECISIONS
# ============================================================

def render_origin(services, project_id, user_id, stage):
    render_navigation("summary", back_page="intro")
    with st.container(key="original_plan_summary"):
        st.caption("ORIGINAL PLAN · READ ONLY")
    st.title("Your original " + stage.title())
    try:
        origin = services["story_origin_service"].read(project_id, user_id)
    except Exception:
        st.error("Could not load the original plan. Your story is unchanged.")
        return
    if origin.created_at is None:
        st.info("This project predates snapshots. Only surviving Concept information is available.")
    else:
        st.caption(origin.created_at.strftime("Captured on %d %B %Y"))
    if stage == "concept":
        fields, values, other = CONCEPT_FIELDS, origin.concept, "blueprint"
    else:
        fields, values, other = BLUEPRINT_FIELDS, origin.blueprint, "concept"
    if not values:
        st.info("This part of the original plan is unavailable.")
    for field in fields:
        if field in values:
            with st.expander(field.replace("_", " ").title(), expanded=True):
                value = values[field]
                if isinstance(value, list):
                    for item in value:
                        st.text(str(item))
                else:
                    st.text(str(value or "—"))
    left, right = st.columns(2)
    # Navigate before the next render so the previous page's buttons are cleared.
    left.button("View " + other.title(), on_click=navigate_to, args=(other + "_summary",))
    right.button("Return to Studio", type="primary", on_click=navigate_to, args=("studio",))


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Open Map in Studio. Compare both summaries with the accepted plan.
#    Scroll through the text. Back opens Map and Return to Studio opens the story.
# 2. Check that a legacy project never generates a replacement Blueprint.
