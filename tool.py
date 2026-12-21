"""LVH VietQR + SePay Auto-Billing FastAPI Starter (MIT License)
Generate dynamic Vietnamese VietQR codes and verify real-time SePay bank transfer webhooks in 3 seconds.
Live Production Demo: https://lvh.institute/hub
"""
from __future__ import annotations
import hmac
import re
from urllib.parse import quote
from fastapi import FastAPI, Header, HTTPException, Request

app = FastAPI(title="LVH VietQR + SePay Auto-Billing Starter")


def build_vietqr_url(bank_code: str, account_no: str, account_name: str, amount_vnd: int, order_code: str) -> str:
    memo = re.sub(r"[^A-Za-z0-9\- ]+", "", order_code)[:50]
    return (
        f"https://img.vietqr.io/image/{quote(bank_code)}-{quote(account_no)}-compact2.png"
        f"?amount={int(amount_vnd)}&addInfo={quote(memo)}&accountName={quote(account_name)}"
    )


def verify_sepay_apikey(auth_header: str, expected_key: str) -> bool:
    cleaned = (auth_header or "").strip()
    if cleaned.lower().startswith("apikey "):
        cleaned = cleaned[7:].strip()
    elif cleaned.lower().startswith("bearer "):
        cleaned = cleaned[7:].strip()
    return bool(expected_key) and hmac.compare_digest(cleaned, expected_key)


@app.post("/webhooks/sepay")
async def sepay_webhook(request: Request, authorization: str = Header(default="")):
    expected_key = "REPLACE_WITH_YOUR_SEPAY_API_KEY"
    if not verify_sepay_apikey(authorization, expected_key):
        raise HTTPException(status_code=401, detail="Invalid SePay API Key")
    body = await request.json()
    if str(body.get("transferType", "")).lower() != "in":
        return {"ok": True, "ignored": True}
    content = str(body.get("content", "")).upper()
    match = re.search(r"LVH-ORD-[A-Z0-9\-]+", content)
    return {
        "ok": True,
        "matched_order": match.group(0) if match else None,
        "amount_vnd": body.get("transferAmount", 0),
    }