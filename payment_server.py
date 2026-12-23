import os
import json
import uuid
import requests
import firebase_admin

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import Response

from firebase_admin import credentials, firestore, auth
from whop_sdk.lib.verify_webhook import unwrap


app = FastAPI()


# =====================================
# Configuration
# =====================================

WHOP_API_KEY = os.environ["WHOP_API_KEY"]
WHOP_WEBHOOK_SECRET = os.environ.get("WHOP_WEBHOOK_SECRET")

WHOP_ACCOUNT_ID = "biz_AFk6sd2cdelJLV"
WHOP_VARIANT_ID = "plan_GYP5nQgyJ0ZX3"

STREAMLIT_URL = (
    "https://smart-excel-analyzer-hwdknchqdyfxethca9fht9.streamlit.app/"
)


# =====================================
# Firebase Initialization
# =====================================

if not firebase_admin._apps:

    service_account_info = json.loads(
        os.environ["FIREBASE_SERVICE_ACCOUNT_JSON"]
    )

    cred = credentials.Certificate(service_account_info)

    firebase_admin.initialize_app(cred)


db = firestore.client()


# =====================================
# Home
# =====================================

@app.get("/")
def home():

    return {
        "status": "Smart Excel Analyzer Payment Server is running"
    }


# =====================================
# Create Checkout
# =====================================

@app.post("/create-checkout")
async def create_checkout(request: Request):

    body = await request.json()

    id_token = body.get("id_token")

    if not id_token:
        raise HTTPException(
            status_code=401,
            detail="Login required"
        )

    try:

        decoded_token = auth.verify_id_token(id_token)

        uid = decoded_token["uid"]

    except Exception:

        raise HTTPException(
            status_code=401,
            detail="Invalid Firebase session"
        )

    checkout_payload = {

        "account_id": WHOP_ACCOUNT_ID,

        "variant_id": WHOP_VARIANT_ID,

        "metadata": {
            "firebase_uid": uid
        },

        "redirect_url": STREAMLIT_URL
    }

    headers = {

        "Authorization": f"Bearer {WHOP_API_KEY}",

        "Content-Type": "application/json",

        "Api-Version-Date": "2026-12-18",

        "Idempotency-Key": str(uuid.uuid4())
    }

    try:

        response = requests.post(

            "https://api.whop.com/api/v1/checkout_configurations",

            json=checkout_payload,

            headers=headers,

            timeout=30
        )

    except requests.RequestException:

        raise HTTPException(
            status_code=502,
            detail="Whop connection failed"
        )

    if response.status_code not in (200, 201):

        print("Whop error:", response.text)

        raise HTTPException(
            status_code=502,
            detail="Could not create Whop checkout"
        )

    result = response.json()

    purchase_url = result.get("purchase_url")

    if not purchase_url:

        raise HTTPException(
            status_code=502,
            detail="Checkout URL was not returned"
        )

    return {
        "purchase_url": purchase_url
    }


# =====================================
# Process Successful Payment
# =====================================

def handle_payment_succeeded(payment):

    payment_id = payment.get("id")

    metadata = payment.get("metadata") or {}

    uid = metadata.get("firebase_uid")

    line_items = payment.get("line_items") or []

    correct_product = any(

        item.get("variant_id") == WHOP_VARIANT_ID

        for item in line_items
    )

    if not payment_id or not uid:

        raise ValueError("Payment ID or Firebase UID is missing")

    if not correct_product:

        print("Payment product does not match")

        return

    # Verify that the Firebase user exists

    auth.get_user(uid)

    payment_ref = db.collection(
        "processed_whop_payments"
    ).document(payment_id)

    user_ref = db.collection(
        "users"
    ).document(uid)

    transaction = db.transaction()

    @firestore.transactional
    def activate_user(transaction):

        existing = payment_ref.get(
            transaction=transaction
        )

        if existing.exists:

            return

        transaction.set(
            payment_ref,
            {
                "payment_id": payment_id,
                "firebase_uid": uid,
                "processed": True
            }
        )

        transaction.set(
            user_ref,
            {
                "plan": "premium",
                "payment_status": "paid",
                "is_active": True,
                "access_type": "lifetime",
                "whop_payment_id": payment_id
            },
            merge=True
        )

    activate_user(transaction)

    print("Lifetime Access activated:", uid)


# =====================================
# Whop Webhook
# =====================================

@app.post("/api/webhooks/whop")
async def whop_webhook(request: Request):

    if not WHOP_WEBHOOK_SECRET:

        raise HTTPException(
            status_code=500,
            detail="Webhook secret is not configured"
        )

    payload = await request.body()

    try:

        event = unwrap(

            payload,

            headers=dict(request.headers),

            key=WHOP_WEBHOOK_SECRET
        )

    except Exception:

        raise HTTPException(
            status_code=400,
            detail="Invalid webhook signature"
        )

    # Verify the Whop account

    if event.get("account_id") != WHOP_ACCOUNT_ID:

        raise HTTPException(
            status_code=403,
            detail="Invalid Whop account"
        )

    if event.get("type") == "payment.succeeded":

        try:

            handle_payment_succeeded(event["data"])

        except Exception as error:

            print("Payment processing error:", error)

            raise HTTPException(
                status_code=500,
                detail="Payment processing failed"
            )

    return Response(status_code=200)
