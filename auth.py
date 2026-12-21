import hashlib, hmac, json, time
from urllib.parse import parse_qsl
from fastapi import Header, HTTPException
from app.config import settings

def verify_telegram_init_data(init_data: str) -> dict:
    if not settings.bot_token:
        raise HTTPException(503, "Bot token is not configured")
    data = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = data.pop("hash", None)
    if not received_hash:
        raise HTTPException(401, "Missing Telegram signature")
    check_string = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
    secret = hmac.new(b"WebAppData", settings.bot_token.encode(), hashlib.sha256).digest()
    expected = hmac.new(secret, check_string.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, received_hash):
        raise HTTPException(401, "Invalid Telegram signature")
    auth_date = int(data.get("auth_date", "0"))
    if time.time() - auth_date > 86400:
        raise HTTPException(401, "Telegram session expired")
    return json.loads(data.get("user", "{}"))

def current_admin(x_telegram_init_data: str = Header(default="")):
    if settings.dev_auth_bypass:
        return {"id": next(iter(settings.admin_ids), 1), "first_name": "Local Admin"}
    user = verify_telegram_init_data(x_telegram_init_data)
    if int(user.get("id", 0)) not in settings.admin_ids:
        raise HTTPException(403, "Admin access required")
    return user
