import base64
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch


SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from limesurvey_client import LimeSurveyClient, LimeSurveyError  # noqa: E402
import limesurvey  # noqa: E402


class LimeSurveyClientTests(unittest.TestCase):
    @patch("limesurvey_client.urllib_request.urlopen")
    def test_call_sends_json_rpc_payload_and_timeout(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = json.dumps({"result": [1, 2]}).encode()
        mock_urlopen.return_value.__enter__.return_value = response

        client = LimeSurveyClient("https://survey.example/rpc", timeout=12)
        result = client.call("list_surveys", "session-key")

        self.assertEqual(result, [1, 2])
        request = mock_urlopen.call_args.args[0]
        payload = json.loads(request.data.decode())
        self.assertEqual(payload["method"], "list_surveys")
        self.assertEqual(payload["params"], ["session-key"])
        self.assertEqual(mock_urlopen.call_args.kwargs["timeout"], 12)

    @patch("limesurvey_client.urllib_request.urlopen")
    def test_call_raises_for_json_rpc_error(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = json.dumps(
            {"error": {"code": -1, "message": "failure"}}
        ).encode()
        mock_urlopen.return_value.__enter__.return_value = response

        with self.assertRaises(LimeSurveyError):
            LimeSurveyClient("https://survey.example/rpc").call("bad_method")

    def test_text_and_binary_base64_decoding(self):
        client = LimeSurveyClient("https://survey.example/rpc")
        encoded_text = base64.b64encode("olá".encode()).decode()
        encoded_binary = base64.b64encode(b"\x00\xff").decode()

        self.assertEqual(client.decode_base64(encoded_text), "olá")
        self.assertEqual(client.decode_base64_bytes(encoded_binary), b"\x00\xff")
        with self.assertRaises(LimeSurveyError):
            client.decode_base64(encoded_binary)

    def test_invalid_base64_raises_domain_error(self):
        client = LimeSurveyClient("https://survey.example/rpc")
        with self.assertRaises(LimeSurveyError):
            client.decode_base64_bytes("not base64")

    @patch("limesurvey_client.urllib_request.urlopen")
    def test_rejects_plain_http_and_invalid_urls(self, mock_urlopen):
        for url in (
            "http://survey.example/rpc",
            "HTTP://survey.example/rpc",
            "file:///etc/passwd",
            "survey.example/rpc",
            "https://",
            "",
        ):
            with self.subTest(url=url):
                with self.assertRaises(LimeSurveyError) as ctx:
                    LimeSurveyClient(url)
                self.assertIn("https://", str(ctx.exception))
        mock_urlopen.assert_not_called()

    def test_accepts_https_and_local_http(self):
        for url in (
            "https://survey.example/rpc",
            "HTTPS://survey.example/rpc",
            "http://localhost/index.php/admin/remotecontrol",
            "http://127.0.0.1:8080/rpc",
            "http://[::1]:8080/rpc",
        ):
            with self.subTest(url=url):
                self.assertEqual(LimeSurveyClient(url).url, url)

    @patch("limesurvey.LimeSurveySession")
    @patch("limesurvey.get_config")
    def test_binary_export_writes_bytes(self, mock_config, mock_session):
        mock_config.return_value = {
            "url": "https://survey.example/rpc",
            "username": "user",
            "password": "password",
        }
        client = MagicMock()
        client.session_key = "session-key"
        client.call.return_value = "encoded"
        client.decode_base64_bytes.return_value = b"%PDF-test"
        mock_session.return_value.__enter__.return_value = client

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "report.pdf"
            args = SimpleNamespace(
                survey_id=123,
                format="pdf",
                language=None,
                completion_status="all",
                heading_type="code",
                response_type="short",
                output=str(output),
            )
            limesurvey.cmd_export_responses(args)
            self.assertEqual(output.read_bytes(), b"%PDF-test")

    @patch("limesurvey.LimeSurveySession")
    @patch("limesurvey.get_config")
    def test_binary_export_requires_output_path(self, mock_config, mock_session):
        mock_config.return_value = {
            "url": "https://survey.example/rpc",
            "username": "user",
            "password": "password",
        }
        client = MagicMock()
        client.session_key = "session-key"
        client.call.return_value = "encoded"
        mock_session.return_value.__enter__.return_value = client
        args = SimpleNamespace(
            survey_id=123,
            format="xls",
            language=None,
            completion_status="all",
            heading_type="code",
            response_type="short",
            output=None,
        )

        with self.assertRaises(LimeSurveyError):
            limesurvey.cmd_export_responses(args)


if __name__ == "__main__":
    unittest.main()
