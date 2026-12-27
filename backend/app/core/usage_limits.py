from collections import Counter, deque
from threading import Lock
from time import monotonic


class RollingQuota:

    def __init__(
        self,
        per_user,
        global_limit,
        window=3600,
        clock=monotonic
    ):

        self.per_user = per_user
        self.global_limit = global_limit
        self.window = window
        self.clock = clock

        self.events = deque()
        self.user_counts = Counter()
        self.lock = Lock()

    def allow(self, user_id):

        if not user_id:
            return False

        with self.lock:

            now = self.clock()

            # Remove expired requests
            while (
                self.events
                and now - self.events[0][0] >= self.window
            ):

                _, expired_user = self.events.popleft()

                self.user_counts[expired_user] -= 1

                if self.user_counts[expired_user] == 0:
                    del self.user_counts[expired_user]

            # Enforce shared quota
            if len(self.events) >= self.global_limit:
                return False

            # Enforce individual quota
            if self.user_counts.get(user_id, 0) >= self.per_user:
                return False

            # Record accepted request
            self.events.append((now, user_id))

            self.user_counts[user_id] += 1

            return True


repository_quota = RollingQuota(
    per_user=5,
    global_limit=20
)

ai_request_quota = RollingQuota(
    per_user=5,
    global_limit=20
)