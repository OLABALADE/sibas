from __future__ import annotations
from typing import Any

from models.user import get_user_by_username
from auth.hashing import verify_password

def login(username: str, password: str) -> dict[str, Any] | None:
    user = get_user_by_username(username)
    if user is None:
        return None
    
    # Case-insensitive password key lookup
    db_password = None
    for k, v in user.items():
        if k.lower() == "password":
            db_password = v
            break
            
    if db_password is None or not verify_password(password, db_password):
        return None
    return user