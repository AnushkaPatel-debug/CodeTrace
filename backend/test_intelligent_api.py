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

        # API endpoints
        self.url = "/api/v1/intelligent-report"
        self.static_url = "/api/v1/complete-report"
        self.ai_url = "/api/v1/ai-explanation"

        # Sample static analysis report
        self.report = {
            "added": [],
            "modified": ["payment"],
            "deleted": [],

            "summary": {
                "total_functions": 4,
                "total_changed": 1,
                "total_affected": 2
            },

            "affected_functions": [
                {
                    "function": "checkout",
                    "distance": 1
                },
                {
                    "function": "place_order",
                    "distance": 2
                }
            ],

            "risk_analysis": {
                "risk_score": 50.5,
                "risk_level": "MEDIUM"
            },

            "test_recommendations": {
                "recommended_tests": [
                    {
                        "test_name": "test_payment",
                        "priority": "CRITICAL"
                    }
                ]
            }
        }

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
                    self.url,
                    json=self.payload
                )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["status"], "success"
        )

    # Test 2: Missing request fields
    def test_missing_fields(self):

        response = self.client.post(
            self.url, json={}
        )

        self.assertEqual(response.status_code, 422)

    # Test 3: Repository not configured
    def test_missing_repository(self):

        with patch.dict(
            "os.environ",
            {"CODETRACE_REPO_PATH": ""}
        ):

            response = self.client.post(
                self.url,
                json=self.payload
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
                self.url,
                json=self.payload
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
                self.url,
                json=self.payload
            )

        self.assertEqual(response.status_code, 400)

    # Test 6: Successful static analysis
    def test_static_report_success(self):

        with patch.dict(
            "os.environ",
            {"CODETRACE_REPO_PATH": "/demo"}
        ):

            with patch(
                "app.api.intelligent.ChangeDetector"
            ) as mock_engine:

                mock_engine.return_value.generate_complete_report.return_value = self.report

                response = self.client.post(
                    self.static_url,
                    json=self.payload
                )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.json()["report"]["modified"],
            ["payment"]
        )

    # Test 7: Static endpoint does not invoke AI
    def test_static_report_without_ai(self):

        with patch.dict(
            "os.environ",
            {"CODETRACE_REPO_PATH": "/demo"}
        ):

            with patch(
                "app.api.intelligent.ChangeDetector"
            ) as mock_engine:

                engine = mock_engine.return_value

                engine.generate_complete_report.return_value = self.report

                response = self.client.post(
                    self.static_url,
                    json=self.payload
                )

                # Only static analysis should execute
                engine.generate_complete_report.assert_called_once()

                engine.generate_intelligent_report.assert_not_called()

        self.assertEqual(response.status_code, 200)

        self.assertNotIn(
            "ai_explanation",
            response.json()["report"]
        )

    # Test 8: Successful independent AI explanation
    def test_ai_explanation_success(self):

        with patch(
            "app.api.intelligent.AIExplainer"
        ) as mock_ai:

            mock_ai.return_value.generate_explanation.return_value = {
                "status": "success",
                "source": "llm",
                "cached": False,
                "explanation": "Payment function modified."
            }

            response = self.client.post(
                self.ai_url,
                json={"report": self.report}
            )

            mock_ai.return_value.generate_explanation.assert_called_once_with(
                self.report
            )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.json()["ai_explanation"]["source"],
            "llm"
        )

    # Test 9: Missing required report fields
    def test_ai_missing_report_fields(self):

        response = self.client.post(
            self.ai_url,
            json={
                "report": {
                    "modified": ["payment"]
                }
            }
        )

        self.assertEqual(response.status_code, 400)

    # Test 10: Empty report validation
    def test_ai_empty_report(self):

        response = self.client.post(
            self.ai_url,
            json={"report": {}}
        )

        self.assertEqual(response.status_code, 422)

    # Test 11: Invalid report structure
    def test_ai_invalid_report_structure(self):

        invalid_report = self.report.copy()

        invalid_report["affected_functions"] = None

        response = self.client.post(
            self.ai_url,
            json={"report": invalid_report}
        )

        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()