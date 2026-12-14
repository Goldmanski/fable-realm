# ============================================================
# IMPORTS
# ============================================================

import streamlit as st

from src.fable_realm.ui.navigation import render_navigation


def _return_to_main_menu():
    st.session_state.pop("home_subpage", None)


# ============================================================
# RENDER ABOUT
# ============================================================

def render_about():
    st.html(
        """
        <style>
        [data-testid="stMainBlockContainer"], .block-container {
            max-width: none !important;
            width: 100% !important;
            padding: 0 !important;
            margin: 0 !important;
        }
        [data-testid="stAppViewContainer"] { background: #080b11 !important; }
        [data-testid="stMain"] { overflow-y: auto !important; }
        .st-key-about_content {
            width: min(1050px, calc(100vw - 64px)) !important;
            margin: 135px auto 35px !important;
        }
        .st-key-about_content > [data-testid="stVerticalBlock"] { gap: 20px !important; }
        .st-key-about_back button {
            width: auto !important;
            min-height: 36px !important;
            padding: 7px 13px !important;
            background: rgba(8,10,15,.42) !important;
            color: #D6B77E !important;
            border: 1px solid rgba(184,154,98,.42) !important;
            border-radius: 6px !important;
            font-size: 10px !important;
            font-weight: 600 !important;
            letter-spacing: 1px !important;
        }
        .about-eyebrow { color:#D6B77E; font:700 10px Arial,sans-serif; letter-spacing:2px; }
        .about-heading { margin:8px 0 0; color:#F1E6D2; font:40px Georgia,serif; }
        .about-subtitle { margin:8px 0 0; color:rgba(224,214,196,.68); font:14px/1.55 Georgia,serif; }
        .about-grid { display:grid; grid-template-columns:1fr 1fr; gap:18px; margin-top:10px; }
        .about-card { position:relative; box-sizing:border-box; min-height:230px; padding:25px; border:1px solid rgba(184,154,98,.3); border-radius:10px; background:linear-gradient(180deg,rgba(214,183,126,.72),rgba(214,183,126,.08)) left top / 2px 100% no-repeat,linear-gradient(120deg,rgba(214,183,126,.06),transparent 60%),#0c1118; }
        .about-card-label { color:#D6B77E; font:700 9px Arial,sans-serif; letter-spacing:2px; }
        .about-card-title { margin:12px 0 10px; color:#F1E6D2; font:25px Georgia,serif; }
        .about-card-copy { color:rgba(224,214,196,.68); font:13px/1.7 Georgia,serif; }
        .about-coming { display:inline-block; margin-top:22px; padding:5px 9px; color:rgba(214,183,126,.8); border:1px solid rgba(184,154,98,.3); border-radius:20px; font:700 8px Arial,sans-serif; letter-spacing:1px; }
        @media(max-width:700px) { .st-key-about_content{width:calc(100vw - 32px)!important;margin-top:100px!important}.about-grid{grid-template-columns:1fr}.about-heading{font-size:32px} }
        </style>
        """
    )

    render_navigation("home", hero=True)

    with st.container(key="about_content"):
        st.button("←  MAIN MENU", key="about_back", on_click=_return_to_main_menu)
        st.html(
            """
            <div class="about-eyebrow">A LITTLE ABOUT US</div>
            <h1 class="about-heading">The Story Behind Fable Realm</h1>
            <p class="about-subtitle">Every creative world has a beginning. This is where the story behind the storyteller and the project will live.</p>
            <div class="about-grid">
                <section class="about-card">
                    <div class="about-card-label">THE CREATOR</div>
                    <div class="about-card-title">The Person Behind the Stories</div>
                    <div class="about-card-copy">A personal introduction, the inspirations behind Fable Realm and the journey that led to its creation will appear here.</div>
                    <span class="about-coming">STORY TO BE ADDED</span>
                </section>
                <section class="about-card">
                    <div class="about-card-label">THE PROJECT</div>
                    <div class="about-card-title">An Entire Realm of Possibilities</div>
                    <div class="about-card-copy">The vision, creative philosophy and development journey of Fable Realm will be presented here as the project grows.</div>
                    <span class="about-coming">PROJECT STORY TO BE ADDED</span>
                </section>
            </div>
            """
        )


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    from unittest.mock import patch

    # --------------------------------------------------------
    # TEST RETURN TO MENU
    # --------------------------------------------------------

    session = {"home_subpage": "about", "current_page": "home"}
    with patch.object(st, "session_state", session):
        _return_to_main_menu()
        assert session == {"current_page": "home"}
        _return_to_main_menu()
        assert session == {"current_page": "home"}

    print("RETURN TO MENU PASSED")

    print("\n--- ALL TESTS PASSED ---")
