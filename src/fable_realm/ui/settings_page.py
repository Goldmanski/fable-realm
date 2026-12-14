# ============================================================
# IMPORTS
# ============================================================

from ._assets import read_ui_asset
import streamlit as st

from src.fable_realm.ui.navigation import render_navigation


def _return_to_main_menu():
    st.session_state.pop("home_subpage", None)


# ============================================================
# RENDER SETTINGS
# ============================================================

def render_settings():
    styles = read_ui_asset("settings_page.html")
    st.html(styles)

    render_navigation("home", hero=True)

    with st.container(key="settings_content"):
        st.button(
            "←  MAIN MENU",
            key="settings_back",
            on_click=_return_to_main_menu,
        )

        st.html(
            """
            <div class="settings-eyebrow">PERSONALIZE YOUR EXPERIENCE</div>
            <h1 class="settings-heading">Options</h1>
            <p class="settings-subtitle">Make Fable Realm feel like your own creative space.</p>

            <div class="settings-grid">
                <section class="settings-card">
                    <div class="settings-card-head">
                        <div class="settings-card-title"><span class="settings-card-icon">♫</span>Audio</div>
                        <span class="settings-status">COMING SOON</span>
                    </div>
                    <div class="setting-row"><span>Master Volume</span><div class="setting-track"><div class="setting-track-fill" style="width:78%"></div></div><span class="setting-value">78%</span></div>
                    <div class="setting-row"><span>Music</span><div class="setting-track"><div class="setting-track-fill" style="width:65%"></div></div><span class="setting-value">65%</span></div>
                    <div class="setting-row"><span>Sound Effects</span><div class="setting-track"><div class="setting-track-fill" style="width:82%"></div></div><span class="setting-value">82%</span></div>
                    <div class="setting-row"><span>AI Voice</span><div class="setting-track"><div class="setting-track-fill" style="width:75%"></div></div><span class="setting-value">75%</span></div>
                    <div class="setting-divider"></div>
                    <div class="setting-row"><span>Mute All Sounds</span><span></span><span class="setting-switch"></span></div>
                    <div class="setting-note">Visual preview only. Audio controls will be connected when sound features are introduced.</div>
                </section>

                <section class="settings-card">
                    <div class="settings-card-head">
                        <div class="settings-card-title"><span class="settings-card-icon">文</span>Language</div>
                        <span class="settings-status">COMING SOON</span>
                    </div>
                    <div class="setting-choice"><span>Interface Language</span><span class="setting-choice-value">English　⌄</span></div>
                    <div class="setting-divider"></div>
                    <div class="setting-choice"><span>Story Generation Language</span><span class="setting-choice-value">Choose per project　⌄</span></div>
                    <div class="setting-divider"></div>
                    <div class="setting-choice"><span>Voice Language</span><span class="setting-choice-value">Follow story language　⌄</span></div>
                    <div class="setting-note">Language preferences will be available for the interface, story generation and narration.</div>
                </section>

                <section class="settings-card">
                    <div class="settings-card-head">
                        <div class="settings-card-title"><span class="settings-card-icon">♙</span>Account</div>
                        <span class="settings-status">COMING SOON</span>
                    </div>
                    <div class="setting-choice"><span>Profile Information</span><span class="setting-choice-value">Manage　→</span></div>
                    <div class="setting-divider"></div>
                    <div class="setting-choice"><span>Password &amp; Security</span><span class="setting-choice-value">Manage　→</span></div>
                    <div class="setting-divider"></div>
                    <div class="setting-choice"><span>Privacy &amp; Preferences</span><span class="setting-choice-value">Manage　→</span></div>
                    <div class="setting-note">Account settings will be connected to user profiles and authentication.</div>
                </section>

                <section class="settings-card">
                    <div class="settings-card-head">
                        <div class="settings-card-title"><span class="settings-card-icon">✧</span>Tokens &amp; Subscription</div>
                        <span class="settings-status">COMING SOON</span>
                    </div>
                    <div class="setting-choice"><span>Token Balance</span><span class="setting-choice-value">— tokens</span></div>
                    <div class="setting-divider"></div>
                    <div class="setting-choice"><span>Purchase Tokens</span><span class="setting-choice-value">Explore Packs　→</span></div>
                    <div class="setting-divider"></div>
                    <div class="setting-choice"><span>Subscription Plan</span><span class="setting-choice-value">Manage Plan　→</span></div>
                    <div class="setting-note">Token balance, usage history, purchases and subscription management will appear here.</div>
                </section>
            </div>

            <div class="settings-footer">FABLE REALM · OPTIONS</div>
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

    session = {"home_subpage": "settings", "current_page": "home"}
    with patch.object(st, "session_state", session):
        _return_to_main_menu()
        assert session == {"current_page": "home"}
        _return_to_main_menu()
        assert session == {"current_page": "home"}

    print("RETURN TO MENU PASSED")

    print("\n--- ALL TESTS PASSED ---")
