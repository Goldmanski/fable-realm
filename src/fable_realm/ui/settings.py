import streamlit as st

from src.fable_realm.ui.navigation import render_navigation


def _return_to_main_menu():
    st.session_state.pop("home_subpage", None)


def render_settings():
    st.html(
        """
        <style>
        [data-testid="stMainBlockContainer"], .block-container {
            max-width: none !important;
            width: 100% !important;
            padding: 0 !important;
            margin: 0 !important;
        }
        [data-testid="stAppViewContainer"] {
            background: #080b11 !important;
            overflow: hidden;
        }
        [data-testid="stMain"] { overflow-y: auto !important; }
        .st-key-settings_content {
            width: min(1160px, calc(100vw - 64px)) !important;
            margin: 108px auto 28px !important;
        }
        .st-key-settings_content > [data-testid="stVerticalBlock"] {
            gap: 17px !important;
        }
        .st-key-settings_back button {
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
        .st-key-settings_back button:hover {
            background: rgba(184,154,98,.14) !important;
            border-color: #D6B77E !important;
            transform: translateY(-2px) !important;
        }
        .st-key-settings_back button:active:not(:disabled) {
            transform: translateY(0) scale(.98) !important;
        }
        .settings-heading {
            margin: 0;
            color: #F1E6D2;
            font: 38px/1.1 Georgia,serif;
            letter-spacing: .5px;
        }
        .settings-subtitle {
            margin: 8px 0 0;
            color: rgba(224,214,196,.68);
            font: 14px/1.5 Georgia,serif;
        }
        .settings-eyebrow {
            color: #D6B77E;
            font: 700 10px Arial,sans-serif;
            letter-spacing: 2px;
        }
        .settings-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 16px;
        }
        .settings-card {
            position: relative;
            min-width: 0;
            box-sizing: border-box;
            padding: 19px 21px 17px;
            border: 1px solid rgba(184,154,98,.28);
            border-radius: 10px;
            background: linear-gradient(180deg,rgba(214,183,126,.82) 0%,rgba(214,183,126,.42) 36%,rgba(214,183,126,.12) 100%) left top / 2px 100% no-repeat,
                        linear-gradient(115deg,rgba(214,183,126,.055),transparent 58%), #0c1118;
            box-shadow: inset 0 0 28px rgba(214,183,126,.018);
        }
        .settings-card::before {
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 1px;
            background: linear-gradient(90deg,rgba(214,183,126,.7),rgba(214,183,126,.08));
        }
        .settings-card-head {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            margin-bottom: 15px;
        }
        .settings-card-title {
            color: #F1E6D2;
            font: 20px Georgia,serif;
        }
        .settings-card-icon {
            margin-right: 8px;
            color: #D6B77E;
            font-size: 16px;
        }
        .settings-status {
            flex: 0 0 auto;
            color: rgba(214,183,126,.82);
            border: 1px solid rgba(184,154,98,.32);
            border-radius: 20px;
            padding: 4px 8px;
            font: 700 8px Arial,sans-serif;
            letter-spacing: 1px;
        }
        .setting-row {
            display: grid;
            grid-template-columns: minmax(120px,1fr) minmax(95px,1.1fr) 42px;
            gap: 12px;
            align-items: center;
            min-height: 31px;
            color: rgba(224,214,196,.82);
            font: 12px Arial,sans-serif;
        }
        .setting-value {
            color: rgba(214,183,126,.78);
            font: 10px Arial,sans-serif;
            text-align: right;
        }
        .setting-track {
            height: 4px;
            overflow: hidden;
            border-radius: 5px;
            background: rgba(224,214,196,.13);
        }
        .setting-track-fill {
            height: 100%;
            border-radius: 5px;
            background: linear-gradient(90deg,#A7834A,#D6B77E);
        }
        .setting-switch {
            justify-self: end;
            width: 29px;
            height: 15px;
            box-sizing: border-box;
            border: 1px solid rgba(224,214,196,.28);
            border-radius: 20px;
            background: rgba(224,214,196,.08);
            position: relative;
        }
        .setting-switch::after {
            content: "";
            position: absolute;
            top: 2px;
            left: 2px;
            width: 9px;
            height: 9px;
            border-radius: 50%;
            background: #8E8A83;
        }
        .setting-divider {
            height: 1px;
            margin: 7px 0 9px;
            background: rgba(214,183,126,.13);
        }
        .setting-choice {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            min-height: 39px;
            color: rgba(224,214,196,.82);
            font: 12px Arial,sans-serif;
        }
        .setting-choice-value {
            color: #D6B77E;
            font: 12px Georgia,serif;
            text-align: right;
        }
        .setting-note {
            margin-top: 9px;
            color: rgba(224,214,196,.42);
            font: 10px/1.45 Arial,sans-serif;
        }
        .settings-footer {
            margin-top: 1px;
            color: rgba(224,214,196,.35);
            font: 9px Arial,sans-serif;
            letter-spacing: 1.5px;
            text-align: center;
        }
        @media (max-width: 760px) {
            .st-key-settings_content { width: calc(100vw - 32px) !important; margin-top: 96px !important; }
            .settings-grid { grid-template-columns: 1fr; }
            .settings-heading { font-size: 32px; }
            [data-testid="stMain"] { overflow-y: auto !important; }
        }
        </style>
        """
    )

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
