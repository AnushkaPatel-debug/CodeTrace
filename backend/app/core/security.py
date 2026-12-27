import os
from collections import deque
from threading import Lock
from time import monotonic

from slowapi import Limiter
from slowapi.util import get_remote_address


from pathlib import Path
from dotenv import load_dotenv

load_dotenv(
    Path(__file__).resolve().parents[2] / ".env",
    override=False
)


mode = os.getenv("PUBLIC_MODE", "false").strip().lower()

if mode not in ("true", "false"):

    raise RuntimeError("Invalid PUBLIC_MODE configuration.")

PUBLIC_MODE = mode == "true"


# Per-IP request rate limiting
limiter = Limiter(
    key_func=get_remote_address,
    enabled=PUBLIC_MODE,
    default_limits=["60/minute"]
)


# Shared public AI quota
PUBLIC_AI_MAX_CALLS = 20
PUBLIC_AI_WINDOW = 3600

public_ai_lock = Lock()
_ai_quota_lock = Lock()
_ai_call_times = deque()


def allow_ai_call():

    # Local mode has no quota restriction
    if not PUBLIC_MODE:
        return True

    with _ai_quota_lock:

        now = monotonic()

        # Remove attempts older than one hour
        while (
            _ai_call_times
            and now - _ai_call_times[0] >= PUBLIC_AI_WINDOW
        ):
            _ai_call_times.popleft()

        # Reject requests exceeding the shared quota
        if len(_ai_call_times) >= PUBLIC_AI_MAX_CALLS:
            return False

        # Record the attempt before calling Groq
        _ai_call_times.append(now)

        return True