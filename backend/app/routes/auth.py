from fastapi import APIRouter, Header

from ..auth import authenticate, change_admin_password, revoke_token
from ..schemas import AuthLogin, PasswordChange


router = APIRouter(prefix="/api/auth")


@router.post("/login")
def login(payload: AuthLogin) -> dict:
    token = authenticate(payload.password)
    return {"ok": True, "role": "admin", "token": token}


@router.post("/logout")
def logout(authorization: str = Header(default="")) -> dict:
    token = authorization.removeprefix("Bearer ").strip()
    if token:
        revoke_token(token)
    return {"ok": True}


@router.post("/change-password")
def change_password(payload: PasswordChange) -> dict:
    change_admin_password(payload.current_password, payload.new_password)
    return {"ok": True}
