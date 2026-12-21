
import hmac
import hashlib
import time
from urllib.parse import parse_qsl


def verify_telegram_init_data(init_data: str, bot_token: str):
    if not init_data or not bot_token:
        return None

    try:
        data = dict(parse_qsl(init_data, keep_blank_values=True))

        received_hash = data.pop("hash", None)
        if not received_hash:
            return None

        data_check_string = "\n".join(
            f"{key}={value}"
            for key, value in sorted(data.items())
        )

        secret_key = hmac.new(
            b"WebAppData",
            bot_token.encode(),
            hashlib.sha256
        ).digest()

        calculated_hash = hmac.new(
            secret_key,
            data_check_string.encode(),
            hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(calculated_hash, received_hash):
            return None

        auth_date = int(data.get("auth_date", "0"))

        if time.time() - auth_date > 3600:
            return None

        if auth_date > time.time() + 60:
            return None

        return data

    except (ValueError, TypeError):
        return None
