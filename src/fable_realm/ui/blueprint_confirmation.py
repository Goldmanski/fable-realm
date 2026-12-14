"""Request consent before generating a first story."""
import streamlit as st
from .navigation import navigate_to
from ..domain.story_settings import OpeningRequirements
from ._assets import read_ui_asset


# ============================================================
# FIRST STUDIO ENTRY
# ============================================================


@st.dialog("Your story is ready to begin", width="large")
def confirm_studio(project_id):
    styles = read_ui_asset("studio_layout/entry_dialog.css")
    st.html("<style>" + styles + "</style>")
    st.write("Once your story is successfully created, Concept and Blueprint will become read-only.")
    st.markdown("You can revisit your original Concept and Blueprint at any time through the **Navigation Map**.")
    st.write("All further changes to your story will take place in the Writing Studio with your AI Co-Author.")
    st.caption("If generation fails, you can still edit your plan and try again.")
    previous = st.session_state.get(f"studio_opening_requirements_{project_id}")
    if previous is None:
        previous = OpeningRequirements()
    with st.expander("Opening length (optional)"):
        st.caption("Higher minimums can increase generation time and illustration costs.")
        chapters = st.number_input("Minimum chapters including the prologue", min_value=1, value=previous.chapters, step=1)
        scenes = st.number_input("Minimum scenes per chapter", min_value=1, value=previous.scenes_per_chapter, step=1)
        lines = st.number_input("Minimum dialogue lines per multi-character scene", min_value=0, value=previous.dialogue_lines, step=1)
    back, enter = st.columns(2)
    if back.button("Go back", key="studio_entry_back"):
        navigate_to("blueprint")
        st.rerun()
    if enter.button("Enter Writing Studio", type="primary", key="studio_entry_confirm"):
        st.session_state[f"studio_opening_requirements_{project_id}"] = OpeningRequirements(chapters, scenes, lines)
        st.session_state["studio_confirmed_project"] = str(project_id)
        st.rerun()


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Open Studio from the map before creation. Check the Navigation Map notice and gold buttons.
#    Cancel and check the editable plan.
# 2. Confirm once. After a successful save, reopening Studio skips this dialog.
