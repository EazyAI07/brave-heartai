from fastapi import APIRouter, Request, Query
import requests
import os

from app.api.chat import chat  # reuse existing chat endpoint
from app.utils.logger import log_event

router = APIRouter()

META_TOKEN = os.getenv("META_ACCESS_TOKEN")
PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
VERIFY_TOKEN = os.getenv("META_VERIFY_TOKEN")


# --------------------------------------------------
# 1. Webhook verification (Meta handshake)
# --------------------------------------------------
@router.get("/webhook/whatsapp")
async def verify_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
):
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN:
        return int(hub_challenge)
    return {"error": "Verification failed"}


# --------------------------------------------------
# 2. Receive WhatsApp messages
# --------------------------------------------------
@router.post("/webhook/whatsapp")
async def receive_message(request: Request):
    data = await request.json()

    log_event(f"📩 WhatsApp payload received: {data}")

    try:
        entry = data["entry"][0]
        change = entry["changes"][0]
        value = change["value"]

        messages = value.get("messages")
        if not messages:
            return {"status": "ignored"}

        message = messages[0]

        # Only handle text messages
        if message.get("type") != "text":
            return {"status": "non-text ignored"}

        user_text = message["text"]["body"]
        user_number = message["from"]  # e.g. 2347032937014

        log_event(f"📨 Message from {user_number}: {user_text}")

        # Call your existing chat logic
        payload = {
            "message": user_text,
            "session_id": user_number
        }

        response = await chat(payload)
        reply_text = response["response"]

        send_whatsapp_message(user_number, reply_text)

    except Exception as e:
        print("❌ WhatsApp webhook error:", e)

    return {"status": "ok"}


# --------------------------------------------------
# 3. Send WhatsApp message
# --------------------------------------------------
def send_whatsapp_message(to: str, text: str):
    url = f"https://graph.facebook.com/v18.0/{PHONE_NUMBER_ID}/messages"

    headers = {
        "Authorization": f"Bearer {META_TOKEN}",
        "Content-Type": "application/json",
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text},
    }

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code != 200:
        print("❌ Failed to send WhatsApp message:", response.text)
