import ssl
import unittest
from unittest import mock

from fyrvakt.database import _Connection, connection_parameters


class ConnectionParametersTest(unittest.TestCase):
    def test_translates_complete_url(self):
        parameters = connection_parameters("postgresql://fyrvakt:p%40ss@db.example:6543/fyrvakt")

        self.assertEqual(parameters["user"], "fyrvakt")
        self.assertEqual(parameters["password"], "p@ss")
        self.assertEqual(parameters["host"], "db.example")
        self.assertEqual(parameters["port"], 6543)
        self.assertEqual(parameters["database"], "fyrvakt")
        self.assertIsNone(parameters["ssl_context"])

    def test_reads_password_from_environment_when_url_has_none(self):
        with mock.patch.dict("os.environ", {"PGPASSWORD": "from-secret"}):
            parameters = connection_parameters("postgresql://fyrvakt@fyrvakt-db-rw:5432/fyrvakt")

        self.assertEqual(parameters["password"], "from-secret")
        self.assertEqual(parameters["port"], 5432)

    def test_maps_sslmode_to_ssl_context(self):
        base_url = "postgresql://fyrvakt@db/fyrvakt?sslmode="

        self.assertIs(connection_parameters(base_url + "disable")["ssl_context"], False)
        self.assertIsNone(connection_parameters(base_url + "prefer")["ssl_context"])
        unverified = connection_parameters(base_url + "require")["ssl_context"]
        self.assertEqual(unverified.verify_mode, ssl.CERT_NONE)
        verified = connection_parameters(base_url + "verify-full")["ssl_context"]
        self.assertEqual(verified.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(verified.check_hostname)

    def test_rejects_urls_it_cannot_honor(self):
        rejected_urls = [
            "mysql://fyrvakt@db/fyrvakt",
            "postgresql://db/fyrvakt",
            "postgresql://fyrvakt@db/fyrvakt?connect_timeout=5",
            "postgresql://fyrvakt@db/fyrvakt?sslmode=verify-ca",
            "postgresql://fyrvakt@db/fyrvakt?sslmode=require&sslrootcert=/ca.crt",
        ]
        for url in rejected_urls:
            with self.subTest(url=url), self.assertRaises(ValueError):
                connection_parameters(url)


class ConnectionTest(unittest.TestCase):
    def test_returns_rows_as_dictionaries(self):
        cursor = mock.Mock(description=[("id",), ("username",)])
        cursor.fetchone.return_value = [1, "admin"]
        cursor.fetchall.return_value = [[1, "admin"], [2, "viewer"]]
        connection = _Connection(cursor)

        self.assertEqual(connection.execute("SELECT").fetchone(), {"id": 1, "username": "admin"})
        self.assertEqual(
            connection.execute("SELECT").fetchall(),
            [{"id": 1, "username": "admin"}, {"id": 2, "username": "viewer"}],
        )
        cursor.fetchone.return_value = None
        self.assertIsNone(connection.execute("SELECT").fetchone())


if __name__ == "__main__":
    unittest.main()
