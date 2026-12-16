"""Store the internal account associated with a verified Google identity."""

from contextlib import closing
from uuid import uuid4

from .database_connection import get_connection


class UserAccountRepository:
    def sign_in(self, subject, email, display_name):
        with closing(get_connection()) as connection, connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO user_accounts (id, google_subject, email, display_name)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (google_subject) DO UPDATE SET
                        email = EXCLUDED.email,
                        display_name = EXCLUDED.display_name,
                        last_login_at = CURRENT_TIMESTAMP
                    RETURNING id
                    """,
                    (str(uuid4()), subject, email, display_name),
                )
                return cursor.fetchone()[0]


# ============================================================
# MANUAL TESTS
# ============================================================
# In a test database, sign in twice with the same Google subject and changed
# email. The UUID stays the same. A different subject gets another UUID.
