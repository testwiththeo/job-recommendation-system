from fastapi import Depends, HTTPException, Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.security import decode_access_token, is_token_blacklisted

bearer_scheme = HTTPBearer()


class TokenPayload:
    def __init__(self, user_id: int, role: str, raw_token: str):
        self.user_id = user_id
        self.role = role
        self.raw_token = raw_token


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
) -> TokenPayload:
    token = credentials.credentials

    if is_token_blacklisted(token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has been invalidated. Please log in again.",
        )

    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
        )

    return TokenPayload(
        user_id=int(payload["sub"]),
        role=payload.get("role", "alumni"),
        raw_token=token,
    )


def require_admin(
    current_user: TokenPayload = Depends(get_current_user),
) -> TokenPayload:
    if current_user.role != "admin_bkk":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin BKK access required.",
        )
    return current_user
