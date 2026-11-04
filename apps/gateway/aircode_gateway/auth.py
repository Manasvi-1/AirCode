"""Simple bearer-token auth for Desk → Gateway (v1 local seats)."""

from __future__ import annotations

from fastapi import Header, HTTPException, status

from aircode_gateway.config import get_settings


async def require_token(
    authorization: str | None = Header(default=None),
) -> str:
    expected = get_settings().api_token
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="missing bearer token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = authorization.removeprefix("Bearer ").strip()
    if token != expected:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return token
