import os
import requests

from pathlib import Path
from dotenv import load_dotenv
from fastapi import HTTPException, Request

from app.core.security import PUBLIC_MODE


# Load backend environment variables
load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def require_authenticated_user(request: Request):

    # Preserve local analysis without mandatory login
    if not PUBLIC_MODE:
        return None

    authorization = request.headers.get("Authorization", "")

    scheme, _, token = authorization.partition(" ")

    # Reject missing or malformed credentials
    if scheme.lower() != "bearer" or not token.strip():
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )

    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_PUBLISHABLE_KEY")

    # Fail securely if configuration is missing
    if not supabase_url or not supabase_key:
        raise HTTPException(
            status_code=503,
            detail="Authentication service not configured"
        )

    try:

        # Verify access token through Supabase
        response = requests.get(
            f"{supabase_url.rstrip('/')}/auth/v1/user",
            headers={
                "apikey": supabase_key,
                "Authorization": f"Bearer {token.strip()}"
            },
            timeout=10
        )

    except requests.RequestException:
        raise HTTPException(
            status_code=503,
            detail="Authentication service unavailable"
        )

    if response.status_code in (401, 403):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired session",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=503,
            detail="Authentication verification failed"
        )

    try:
        user = response.json()
    except ValueError:
        raise HTTPException(
            status_code=503,
            detail="Invalid authentication response"
        )

    if not isinstance(user, dict) or not user.get("id"):
        raise HTTPException(
            status_code=401,
            detail="Invalid user"
        )

    return user