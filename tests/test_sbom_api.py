import http.client
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from unittest import mock
from urllib.error import URLError

from fyrvakt.app import State, handler


class SBOMPackagesAPITest(unittest.TestCase):
    def test_kubernetes_connection_errors_return_bad_gateway(self):
        state = State()
        state.security = {
            "reports": [{"report_type": "sbom", "namespace": "demo", "report_name": "demo-app"}]
        }
        api = mock.Mock()
        try:
            server = ThreadingHTTPServer(
                ("127.0.0.1", 0), handler(state, kubernetes_api_factory=lambda: api)
            )
        except PermissionError as error:
            raise unittest.SkipTest("local sandbox does not permit loopback sockets") from error
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        threading.Thread(target=server.serve_forever, daemon=True).start()

        for error in (
            URLError("connection refused"),
            TimeoutError("timed out"),
            http.client.IncompleteRead(b""),
        ):
            with self.subTest(error=error), self.assertLogs("fyrvakt", "ERROR"):
                api.get.side_effect = error
                connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=2)
                self.addCleanup(connection.close)
                connection.request(
                    "GET", "/api/v1/security/sbom-packages?namespace=demo&report=demo-app"
                )
                response = connection.getresponse()
                self.assertEqual(response.status, 502)
                self.assertIn("unable to read the SBOM report", json.loads(response.read())["error"])


if __name__ == "__main__":
    unittest.main()
