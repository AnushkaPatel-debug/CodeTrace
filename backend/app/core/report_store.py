import json

from threading import Lock
from time import monotonic
from uuid import uuid4


class ReportTooLarge(ValueError):
    pass


class ReportStoreFull(RuntimeError):
    pass


class ReportStore:

    def __init__(
        self,
        ttl=1200,
        max_entries=32,
        max_report_bytes=4 * 1024 * 1024,
        max_total_bytes=32 * 1024 * 1024,
        clock=monotonic
    ):

        self.ttl = ttl
        self.max_entries = max_entries
        self.max_report_bytes = max_report_bytes
        self.max_total_bytes = max_total_bytes
        self.clock = clock

        self.reports = {}
        self.total_bytes = 0
        self.lock = Lock()

    def _remove_expired(self):

        now = self.clock()

        expired = [
            report_id
            for report_id, entry in self.reports.items()
            if now >= entry["expires_at"]
        ]

        for report_id in expired:

            entry = self.reports.pop(report_id)

            self.total_bytes -= len(entry["payload"])

    def put(self, user_id, report):

        if not user_id:
            raise ValueError("Authenticated user required.")

        payload = json.dumps(
            report,
            separators=(",", ":"),
            allow_nan=False
        ).encode("utf-8")

        if len(payload) > self.max_report_bytes:
            raise ReportTooLarge(
                "Report exceeds storage limit."
            )

        with self.lock:

            self._remove_expired()

            if (
                len(self.reports) >= self.max_entries
                or self.total_bytes + len(payload)
                > self.max_total_bytes
            ):
                raise ReportStoreFull(
                    "Report storage is busy. Try again later."
                )

            report_id = str(uuid4())

            self.reports[report_id] = {
                "user_id": user_id,
                "payload": payload,
                "expires_at": self.clock() + self.ttl
            }

            self.total_bytes += len(payload)

            return report_id

    def get(self, user_id, report_id):

        if not user_id:
            return None

        with self.lock:

            self._remove_expired()

            entry = self.reports.get(str(report_id))

            if (
                not entry
                or entry["user_id"] != user_id
            ):
                return None

            payload = entry["payload"]

        return json.loads(payload)


report_store = ReportStore()