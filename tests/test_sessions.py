import os
import unittest
from datetime import datetime, timedelta, timezone

from fyrvakt.database import PostgresStore

DATABASE_URL = os.getenv("FYRVAKT_TEST_DATABASE_URL")


@unittest.skipUnless(DATABASE_URL, "FYRVAKT_TEST_DATABASE_URL is not set")
class SessionCleanupTest(unittest.TestCase):
    def setUp(self):
        import psycopg

        with psycopg.connect(DATABASE_URL) as connection:
            connection.execute("DROP SCHEMA IF EXISTS fyrvakt_test CASCADE")
            connection.execute("CREATE SCHEMA fyrvakt_test")

        self.store = PostgresStore(
            psycopg.conninfo.make_conninfo(DATABASE_URL, options="-c search_path=fyrvakt_test")
        )
        self.store.initialize()
        self.store.bootstrap_admin("admin", "password-hash")
        self.user_id = self.store.user_by_username("admin")["id"]

    def test_new_session_purges_only_expired_sessions(self):
        # Insert directly, because create_session would purge the expired row itself.
        with self.store._connection() as connection:
            connection.execute(
                "INSERT INTO fyrvakt_sessions(token_hash, user_id, csrf_hash, expires_at) VALUES "
                "('active', %(user_id)s, 'csrf', now() + interval '1 hour'), "
                "('expired', %(user_id)s, 'csrf', now() - interval '1 hour')",
                {"user_id": self.user_id},
            )

        expires_at = datetime.now(timezone.utc) + timedelta(hours=1)
        self.store.create_session(self.user_id, "new", "csrf", expires_at)

        with self.store._connection() as connection:
            sessions = connection.execute("SELECT token_hash FROM fyrvakt_sessions").fetchall()
        self.assertCountEqual(
            [session["token_hash"] for session in sessions], ["active", "new"]
        )


if __name__ == "__main__":
    unittest.main()
