import os
import json
import requests

from uuid import UUID
from urllib.parse import urlsplit

from fastapi import HTTPException, Request

from app.core.security import PUBLIC_MODE


def unauthorized(message):

    return HTTPException(
        status_code=401,
        detail=message,
        headers={"WWW-Authenticate": "Bearer"}
    )


def require_authenticated_user(request: Request):

    request.state.user_id = None

    # Allow local development without login
    if not PUBLIC_MODE:
        return None

    headers = request.headers.getlist("authorization")

    if len(headers) != 1:

        raise unauthorized("Authentication required.")

    parts = headers[0].split()

    if (
        len(parts) != 2
        or parts[0].lower() != "bearer"
        or len(parts[1]) > 8192
        or not parts[1].isascii()
    ):

        raise unauthorized("Invalid credentials.")

    token = parts[1]

    supabase_url = os.getenv("SUPABASE_URL", "").strip()
    supabase_key = os.getenv(
        "SUPABASE_PUBLISHABLE_KEY", ""
    ).strip()

    if not supabase_url or not supabase_key:

        raise HTTPException(
            status_code=503,
            detail="Authentication service not configured."
        )

    # Require a valid HTTPS authentication endpoint
    try:

        parsed = urlsplit(supabase_url)

        valid_url = (
            parsed.scheme == "https"
            and parsed.hostname
            and parsed.username is None
            and parsed.password is None
            and parsed.port in (None, 443)
            and parsed.path in ("", "/")
            and not parsed.query
            and not parsed.fragment
        )

    except ValueError:

        valid_url = False

    if not valid_url:

        raise HTTPException(
            status_code=503,
            detail="Invalid authentication configuration."
        )

    try:

        with requests.get(
            f"{supabase_url.rstrip('/')}/auth/v1/user",
            headers={
                "apikey": supabase_key,
                "Authorization": f"Bearer {token}"
            },
            timeout=(3, 7),
            allow_redirects=False,
            stream=True
        ) as response:

            if response.status_code in (401, 403):

                raise unauthorized(
                    "Invalid or expired session."
                )

            if response.status_code != 200:

                raise HTTPException(
                    status_code=503,
                    detail="Authentication verification failed."
                )

            body = bytearray()

            for chunk in response.iter_content(
                chunk_size=8192
            ):

                if len(body) + len(chunk) > 128 * 1024:

                    raise HTTPException(
                        status_code=503,
                        detail="Authentication response too large."
                    )

                body.extend(chunk)

            user = json.loads(body)

    except requests.RequestException:

        raise HTTPException(
            status_code=503,
            detail="Authentication service unavailable."
        )

    except ValueError:

        raise HTTPException(
            status_code=503,
            detail="Invalid authentication response."
        )

    if not isinstance(user, dict):

        raise unauthorized("Invalid user.")

    if user.get("is_anonymous") is True:

        raise HTTPException(
            status_code=403,
            detail="A registered account is required."
        )

    # Use only the identity verified by Supabase
    try:

        user_id = str(UUID(user.get("id", "")))

    except (ValueError, TypeError, AttributeError):

        raise unauthorized("Invalid user identity.")

    request.state.user_id = user_id

    return user