import sqlite3
import unittest
from datetime import datetime, timedelta, timezone

from fyrvakt.database import PostgresStore


class SQLiteConnection:
    """Runs the store's session statements without a PostgreSQL server."""

    def __init__(self, database):
        self.database = database

    def __enter__(self):
        return self

    def __exit__(self, *error):
        self.database.commit()

    def execute(self, statement, parameters=()):
        values = [
            value.isoformat() if isinstance(value, datetime) else value for value in parameters
        ]
        return self.database.execute(
            statement.replace("%s", "?").replace("now()", "current_time_iso()"), values
        )


class SessionCleanupTest(unittest.TestCase):
    def test_new_session_purges_only_expired_sessions(self):
        now = datetime.now(timezone.utc)
        database = sqlite3.connect(":memory:")
        self.addCleanup(database.close)
        database.create_function("current_time_iso", 0, now.isoformat)
        database.execute(
            "CREATE TABLE fyrvakt_sessions(token_hash, user_id, csrf_hash, expires_at)"
        )
        store = PostgresStore("postgresql://fyrvakt@db/fyrvakt")
        store._connection = lambda: SQLiteConnection(database)

        store.create_session(1, "active", "csrf", now + timedelta(hours=1))
        store.create_session(1, "expired", "csrf", now - timedelta(seconds=1))
        store.create_session(2, "new", "csrf", now + timedelta(hours=12))

        remaining = database.execute("SELECT token_hash FROM fyrvakt_sessions ORDER BY token_hash")
        self.assertEqual([row[0] for row in remaining], ["active", "new"])


if __name__ == "__main__":
    unittest.main()
