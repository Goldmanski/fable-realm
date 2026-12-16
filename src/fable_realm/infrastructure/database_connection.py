
# ============================================================
# IMPORTS
# ============================================================

import psycopg2
# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection(database=None):
    if database is None:
        # Standalone repository exercises use the same local configuration as main.
        from ..runtime_settings import database_settings
        database = database_settings()

    return psycopg2.connect(
        dbname=database["database"],
        user=database["username"],
        password=database["password"],
        host=database["host"],
        port=database["port"],
        sslmode=database["sslmode"],
        connect_timeout=8,
    )


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    import streamlit as st
    from unittest.mock import patch

    # --------------------------------------------------------
    # TEST PASS CONNECTION SETTINGS
    # --------------------------------------------------------

    database = {
        "database": "test", "username": "reader", "password": "example",
        "host": "localhost", "port": 5432, "sslmode": "require",
    }
    with patch.object(st, "secrets", {"database": database}), patch.object(psycopg2, "connect") as connect:
        connection = get_connection()
        assert connection is connect.return_value
        connect.assert_called_once_with(
            dbname="test", user="reader", password="example",
            host="localhost", port=5432, sslmode="require", connect_timeout=8,
        )

    print("PASS CONNECTION SETTINGS PASSED")

    print("\n--- ALL TESTS PASSED ---")
