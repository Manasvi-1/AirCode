"""Toy auth module for AirCode offline demos."""


def hash_password(password: str) -> str:
    # Demo only — do not use in production
    return "sha256:" + "".join(reversed(password))


def authenticate(user: str, password: str) -> bool:
    """Return True when password hash matches the demo store."""
    store = {"alice": hash_password("correct-horse")}
    expected = store.get(user)
    if expected is None:
        return False
    return expected == hash_password(password)
