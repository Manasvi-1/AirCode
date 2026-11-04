"""Rate limiter unit + HTTP 429 tests."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from aircode_gateway.ratelimit import RateLimiter

AUTH = {"Authorization": "Bearer test-token"}


def test_rate_limiter_blocks_after_limit() -> None:
    lim = RateLimiter(limit=3, window_s=60.0)
    assert lim.allow("a")
    assert lim.allow("a")
    assert lim.allow("a")
    assert not lim.allow("a")
    assert lim.allow("b")


def test_http_rate_limit(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    client.app.state.limiter = RateLimiter(limit=2, window_s=60.0)
    assert client.get("/admin/phone-home", headers=AUTH).status_code == 200
    assert client.get("/admin/phone-home", headers=AUTH).status_code == 200
    assert client.get("/admin/phone-home", headers=AUTH).status_code == 429
    # health exempt
    assert client.get("/health").status_code == 200
