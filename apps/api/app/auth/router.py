from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, Response

from ..time import as_utc
from .cookies import clear_session_cookie, set_session_cookie, token_from_request
from .deps import get_auth_service
from .schemas import (
    AuthMessage,
    AuthSessionRead,
    AuthSetupRequest,
    AuthStatusRead,
    AuthVerifyRequest,
)
from .service import (
    AuthService,
    InvalidCodeError,
    InvalidEmailError,
    ProviderUnavailableError,
    RateLimitedError,
    SetupClosedError,
    SetupForbiddenError,
    SetupRequiredError,
)

router = APIRouter(prefix="/auth", tags=["auth"])


def _ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def _map_error(exc: Exception) -> HTTPException:
    if isinstance(exc, SetupRequiredError):
        return HTTPException(status_code=409, detail=str(exc))
    if isinstance(exc, SetupClosedError):
        return HTTPException(status_code=409, detail=str(exc))
    if isinstance(exc, SetupForbiddenError):
        return HTTPException(status_code=403, detail=str(exc))
    if isinstance(exc, InvalidEmailError):
        return HTTPException(status_code=422, detail=str(exc))
    if isinstance(exc, InvalidCodeError):
        return HTTPException(status_code=401, detail=str(exc))
    if isinstance(exc, RateLimitedError):
        return HTTPException(status_code=429, detail=str(exc))
    if isinstance(exc, ProviderUnavailableError):
        return HTTPException(status_code=503, detail=str(exc))
    return HTTPException(status_code=500, detail="Fallo de autenticación.")


@router.get("/status", response_model=AuthStatusRead)
def auth_status(
    request: Request,
    service: AuthService = Depends(get_auth_service),
) -> AuthStatusRead:
    return AuthStatusRead(**service.status(token_from_request(request)))


@router.post("/setup", response_model=AuthMessage, status_code=202)
async def auth_setup(
    payload: AuthSetupRequest,
    request: Request,
    service: AuthService = Depends(get_auth_service),
) -> AuthMessage:
    try:
        await service.setup(payload.email, payload.setup_token, _ip(request))
    except Exception as exc:  # noqa: BLE001
        raise _map_error(exc) from exc
    return AuthMessage(message="Código enviado.")


@router.post("/request-code", response_model=AuthMessage, status_code=202)
async def auth_request_code(
    request: Request,
    service: AuthService = Depends(get_auth_service),
) -> AuthMessage:
    try:
        await service.request_code(_ip(request))
    except Exception as exc:  # noqa: BLE001
        raise _map_error(exc) from exc
    return AuthMessage(message="Código enviado.")


@router.post("/verify", response_model=AuthSessionRead)
async def auth_verify(
    payload: AuthVerifyRequest,
    request: Request,
    response: Response,
    service: AuthService = Depends(get_auth_service),
) -> AuthSessionRead:
    try:
        token, row = await service.verify(
            payload.code,
            _ip(request),
            request.headers.get("user-agent"),
        )
    except Exception as exc:  # noqa: BLE001
        raise _map_error(exc) from exc
    set_session_cookie(response, token, service.settings)
    return AuthSessionRead(authenticated=True, expires_at=as_utc(row.expires_at))


@router.get("/session", response_model=AuthSessionRead)
def auth_session(
    request: Request,
    service: AuthService = Depends(get_auth_service),
) -> AuthSessionRead:
    row = service.current_session(token_from_request(request))
    if row is None:
        raise HTTPException(status_code=401, detail="Sesión requerida.")
    return AuthSessionRead(authenticated=True, expires_at=row.expires_at)


@router.post("/logout", status_code=204)
def auth_logout(
    request: Request,
    service: AuthService = Depends(get_auth_service),
) -> Response:
    service.logout(token_from_request(request))
    response = Response(status_code=204)
    clear_session_cookie(response)
    return response
