import os
import unittest

from contextlib import contextmanager
from unittest.mock import patch
from uuid import uuid4

from fastapi import Request, HTTPException
from fastapi.testclient import TestClient

from app.main import app
from app.core.auth import require_authenticated_user
from app.core.usage_limits import RollingQuota
from app.core.report_store import (
    ReportStore,
    ReportTooLarge,
    ReportStoreFull
)

import app.api.repository as repository_api


class TestUsageQuota(unittest.TestCase):

    def setUp(self):

        self.now = [0]

        self.quota = RollingQuota(
            per_user=2,
            global_limit=3,
            window=60,
            clock=lambda: self.now[0]
        )

    def test_individual_limit(self):

        self.assertTrue(self.quota.allow("user1"))
        self.assertTrue(self.quota.allow("user1"))
        self.assertFalse(self.quota.allow("user1"))

    def test_global_limit(self):

        self.quota.allow("user1")
        self.quota.allow("user1")
        self.quota.allow("user2")

        self.assertFalse(self.quota.allow("user3"))

    def test_expiration(self):

        self.quota.allow("user1")
        self.quota.allow("user1")

        self.now[0] = 61

        self.assertTrue(self.quota.allow("user1"))

    def test_missing_user(self):

        self.assertFalse(self.quota.allow(None))


class TestReportStore(unittest.TestCase):

    def setUp(self):

        self.now = [0]

        self.store = ReportStore(
            ttl=60,
            max_entries=1,
            max_report_bytes=1024,
            clock=lambda: self.now[0]
        )

        self.report = {"risk_score": 29.03}

        self.report_id = self.store.put(
            "user1",
            self.report
        )

    def test_owner_access(self):

        self.assertEqual(
            self.store.get("user1", self.report_id),
            self.report
        )

    def test_cross_user_access(self):

        self.assertIsNone(
            self.store.get("user2", self.report_id)
        )

    def test_report_integrity(self):

        result = self.store.get(
            "user1",
            self.report_id
        )

        result["risk_score"] = 100

        self.assertEqual(
            self.store.get(
                "user1",
                self.report_id
            )["risk_score"],
            29.03
        )

    def test_expiration(self):

        self.now[0] = 61

        self.assertIsNone(
            self.store.get("user1", self.report_id)
        )

    def test_capacity(self):

        with self.assertRaises(ReportStoreFull):

            self.store.put(
                "user2",
                {"risk_score": 40}
            )

    def test_oversized_report(self):

        with self.assertRaises(ReportTooLarge):

            self.store.put(
                "user1",
                {"content": "x" * 2000}
            )


class TestPublicRepositoryAPI(unittest.TestCase):

    def setUp(self):

        self.owner = str(uuid4())
        self.other_user = str(uuid4())

        self.store = ReportStore()

        self.client = TestClient(app)

        def mock_auth(request: Request):

            user_id = request.headers.get("X-Test-User")

            if not user_id:

                raise HTTPException(
                    status_code=401,
                    detail="Authentication required."
                )

            request.state.user_id = user_id

            return {"id": user_id}

        previous_overrides = dict(app.dependency_overrides)

        app.dependency_overrides[
            require_authenticated_user
        ] = mock_auth

        def restore_overrides():

            app.dependency_overrides.clear()
            app.dependency_overrides.update(previous_overrides)

        self.addCleanup(restore_overrides)

        patches = [
            patch.object(
                repository_api,
                "PUBLIC_MODE",
                True
            ),
            patch.object(
                repository_api,
                "report_store",
                self.store
            ),
            patch.object(
                repository_api,
                "repository_quota",
                RollingQuota(5, 20)
            ),
            patch.object(
                repository_api,
                "ai_request_quota",
                RollingQuota(5, 20)
            ),
            patch.dict(
                os.environ,
                {
                    "ENABLE_PUBLIC_REPOSITORY_ANALYSIS": "true"
                }
            )
        ]

        for item in patches:

            item.start()
            self.addCleanup(item.stop)

    def test_authentication_required(self):

        response = self.client.post(
            "/api/v1/repository-report",
            json={
                "repository_url": "pallets/itsdangerous"
            }
        )

        self.assertEqual(response.status_code, 401)

    def test_public_analysis_disabled(self):

        with patch.dict(
            os.environ,
            {
                "ENABLE_PUBLIC_REPOSITORY_ANALYSIS": "false"
            }
        ):

            response = self.client.post(
                "/api/v1/repository-report",
                headers={"X-Test-User": self.owner},
                json={
                    "repository_url": "pallets/itsdangerous"
                }
            )

        self.assertEqual(response.status_code, 503)

    def test_repository_report_storage(self):

        @contextmanager
        def mock_repository(*args):

            yield {
                "repo_path": "/unused",
                "base_commit": "base",
                "target_commit": "target",
                "repository_url": (
                    "https://github.com/pallets/itsdangerous"
                )
            }

        with (
            patch.object(
                repository_api,
                "fetched_repository",
                mock_repository
            ),
            patch.object(
                repository_api,
                "RepositoryAnalyzer"
            ),
            patch.object(
                repository_api,
                "RepositoryReport"
            ) as engine
        ):

            engine.return_value.generate_report.return_value = {
                "risk_score": 29.03
            }

            response = self.client.post(
                "/api/v1/repository-report",
                headers={"X-Test-User": self.owner},
                json={
                    "repository_url": "pallets/itsdangerous"
                }
            )

        self.assertEqual(response.status_code, 200)

        report = response.json()["report"]

        stored = self.store.get(
            self.owner,
            report["report_id"]
        )

        self.assertEqual(stored["risk_score"], 29.03)

    def test_ai_report_ownership(self):

        report_id = self.store.put(
            self.owner,
            {"risk_score": 29.03}
        )

        response = self.client.post(
            "/api/v1/repository-ai-explanation",
            headers={"X-Test-User": self.other_user},
            json={"report_id": report_id}
        )

        self.assertEqual(response.status_code, 404)

    def test_ai_uses_server_report(self):

        report = {"risk_score": 29.03}

        report_id = self.store.put(
            self.owner,
            report
        )

        with patch.object(
            repository_api,
            "AIExplainer"
        ) as ai:

            ai.return_value.generate_explanation.return_value = {
                "status": "success"
            }

            response = self.client.post(
                "/api/v1/repository-ai-explanation",
                headers={"X-Test-User": self.owner},
                json={"report_id": report_id}
            )

            self.assertEqual(response.status_code, 200)

            ai.return_value.generate_explanation.assert_called_once_with(
                report
            )

    def test_forged_report_rejected(self):

        response = self.client.post(
            "/api/v1/repository-ai-explanation",
            headers={"X-Test-User": self.owner},
            json={
                "report_id": str(uuid4()),
                "report": {"risk_score": 0}
            }
        )

        self.assertEqual(response.status_code, 422)

    def test_unknown_report(self):

        response = self.client.post(
            "/api/v1/repository-ai-explanation",
            headers={"X-Test-User": self.owner},
            json={"report_id": str(uuid4())}
        )

        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":

    unittest.main()