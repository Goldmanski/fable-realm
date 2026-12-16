"""Plan or transfer selected local development projects to an existing account."""

import argparse
from contextlib import closing

from .database_connection import get_connection


LEGACY_OWNER = "local_dev_user"


def transfer_projects(connection, account_id, project_ids, apply=False):
    with connection, connection.cursor() as cursor:
        cursor.execute("SELECT id FROM user_accounts WHERE id = %s FOR KEY SHARE", (account_id,))
        if cursor.fetchone() is None:
            raise ValueError("The destination account does not exist.")

        cursor.execute(
            """
            SELECT id, title, story_id FROM story_projects
            WHERE user_id = %s AND id = ANY(%s)
            ORDER BY id FOR UPDATE
            """,
            (LEGACY_OWNER, project_ids),
        )
        projects = cursor.fetchall()
        if len(projects) != len(set(project_ids)):
            raise ValueError("Some selected projects are missing or owned by another user.")

        if apply:
            # Stories, plans and illustrations retain their original project/story IDs.
            cursor.execute(
                "UPDATE story_projects SET user_id = %s WHERE user_id = %s AND id = ANY(%s)",
                (account_id, LEGACY_OWNER, project_ids),
            )
            if cursor.rowcount != len(projects):
                raise ValueError("Project ownership changed during the transfer.")
        return projects


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--account-id", required=True, help="Existing Fable Realm account UUID")
    parser.add_argument("--apply", action="store_true", help="Commit the ownership transfer")
    parser.add_argument("project_ids", nargs="+", help="Selected legacy project IDs")
    args = parser.parse_args()
    with closing(get_connection()) as connection:
        projects = transfer_projects(connection, args.account_id, args.project_ids, args.apply)

    for project_id, title, story_id in projects:
        print(project_id, "|", title, "|", "saved story" if story_id else "plan")
    print("Transfer committed." if args.apply else "Preview only.")


# ============================================================
# MANUAL TESTS
# ============================================================
# On a test database, preview an owned project, then apply. Confirm that the
# account sees the same story ID. A mixed selection with a foreign project
# must roll back the whole transfer.

if __name__ == "__main__":
    main()
