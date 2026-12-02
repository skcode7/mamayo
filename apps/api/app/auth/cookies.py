from __future__ import annotations

from fastapi import Request, Response

from ..config import Settings

COOKIE_NAME = "mamayo_session"


def cookie_secure(settings: Settings) -> bool:
    return settings.auth_cookie_secure or settings.app_base_url.startswith("https://")


def set_session_cookie(response: Response, token: str, settings: Settings) -> None:
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        max_age=settings.auth_session_days * 24 * 60 * 60,
        httponly=True,
        secure=cookie_secure(settings),
        samesite="lax",
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(COOKIE_NAME, path="/")


def token_from_request(request: Request) -> str | None:
    return request.cookies.get(COOKIE_NAME)
