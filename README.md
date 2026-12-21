# Myntra Bulk Manager — starter project

An independent Telegram Mini App + FastAPI starter for manual account records, Myntra product URL cataloguing, saved configuration references, and order-status tracking.

## Safety and scope
- Does not log in to Myntra, scrape private account data, add items to checkout carts, place orders, automate COD/UPI, rotate accounts, or bypass platform controls.
- Order records are tracking records only. A person must complete any purchase through Myntra's normal, authorized checkout.
- Never collect passwords, OTPs, UPI PINs, card data, or full residential addresses in this app.
- Use official/authorized commerce APIs if an integration becomes available and permitted.

## Run locally
1. Install Python 3.11+.
2. Create a virtual environment:
   `python -m venv .venv`
3. Activate it and install:
   `pip install -r requirements.txt`
4. Copy `.env.example` to `.env`; add your Telegram bot token and your Telegram numeric user ID to `ADMIN_TELEGRAM_IDS`.
5. For local testing, `DEV_AUTH_BYPASS=true` is convenient. Do not deploy publicly with this enabled.
6. Start API:
   `uvicorn app.main:app --reload`
7. Open `http://127.0.0.1:8000`.
8. In another terminal, start the bot:
   `python bot.py`

## Production checklist
- Set `DEV_AUTH_BYPASS=false`.
- Set `MINI_APP_URL` to the public HTTPS URL.
- Set a strong secret/configuration and restrict admin Telegram IDs.
- Use PostgreSQL instead of SQLite for multi-user production.
- Add HTTPS, backups, logging, rate limits, CSRF/origin controls, and privacy/retention policies.
- Validate Telegram Web App `initData` server-side (implemented in `app/auth.py`).
- Configure the Telegram bot's menu button / Mini App domain in BotFather.
- Keep `.env`, database files, and personal data out of Git.

## API
- `GET /api/health`
- `GET/POST /api/accounts`
- `GET/POST /api/products`
- `GET/POST /api/carts`
- `GET/POST /api/addresses`
- `GET/POST /api/orders`
- `PATCH /api/orders/{id}?status=...&external_order_ref=...`

The API currently has a development authentication bypass. Set `DEV_AUTH_BYPASS=false` before any internet deployment.
For Render, use a hosted PostgreSQL `DATABASE_URL` (Neon is one option). SQLite on a Render Free web service is temporary because its filesystem is ephemeral.
The `bot.py` polling process is for local testing only. On Render Free, deploy the FastAPI web service and configure the Telegram Mini App menu button in BotFather to open the deployed HTTPS URL. This starter does not yet implement a Telegram webhook or automatic checkout.
