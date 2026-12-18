import unittest

from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app


class TestIntelligentAPI(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)

        self.payload = {
            "file_path": "sample.py",
            "test_source": "def test_payment(): payment()",
            "base": "HEAD~1",
            "target": "HEAD"
        }

        self.url = "/api/v1/intelligent-report"

    # Test 1: Successful API response
    def test_success(self):
        with patch.dict(
            "os.environ",
            {"CODETRACE_REPO_PATH": "/demo"}
        ):
            with patch(
                "app.api.intelligent.ChangeDetector"
            ) as mock_engine:

                mock_engine.return_value.generate_intelligent_report.return_value = {
                    "modified": ["payment"]
                }

                response = self.client.post(
                    self.url, json=self.payload
                )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "success")

    # Test 2: Missing request fields
    def test_missing_fields(self):
        response = self.client.post(self.url, json={})
        self.assertEqual(response.status_code, 422)

    # Test 3: Repository not configured
    def test_missing_repository(self):
        with patch.dict(
            "os.environ",
            {"CODETRACE_REPO_PATH": ""}
        ):
            response = self.client.post(
                self.url, json=self.payload
            )

        self.assertEqual(response.status_code, 503)

    # Test 4: Invalid file extension
    def test_invalid_extension(self):
        self.payload["file_path"] = "sample.txt"

        with patch.dict(
            "os.environ",
            {"CODETRACE_REPO_PATH": "/demo"}
        ):
            response = self.client.post(
                self.url, json=self.payload
            )

        self.assertEqual(response.status_code, 400)

    # Test 5: Path traversal protection
    def test_path_traversal(self):
        self.payload["file_path"] = "../sample.py"

        with patch.dict(
            "os.environ",
            {"CODETRACE_REPO_PATH": "/demo"}
        ):
            response = self.client.post(
                self.url, json=self.payload
            )

        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()