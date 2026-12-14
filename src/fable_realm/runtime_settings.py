"""Read the Streamlit configuration only when a connection is requested."""
import streamlit as st


# ============================================================
# DATABASE SETTINGS
# ============================================================

def database_settings():
    return st.secrets["database"]


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    from unittest.mock import patch

    with patch.object(st, "secrets", {"database": {"host": "example"}}):
        settings = database_settings()
        print("Test configuration loaded:", settings["host"])
        assert settings["host"] == "example"
