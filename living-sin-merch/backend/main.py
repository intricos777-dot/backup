# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import stripe
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Living Sin Merch")

STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY", "")
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET", "")
BASE_URL = os.getenv("BASE_URL", "http://0.0.0.0:8779")
SITE_URL = os.getenv("SITE_URL", "https://intricos777-dot.github.io/living-sin-merch")

if STRIPE_SECRET_KEY:
    stripe.api_key = STRIPE_SECRET_KEY

templates = Jinja2Templates(directory="templates")

PRODUCTS = [
    {"id": "tshirt", "name": "Living Sin Tee", "price": 2500, "image": "/static/tee.png"},
    {"id": "hoodie", "name": "Living Sin Hoodie", "price": 4500, "image": "/static/hoodie.png"},
    {"id": "poster", "name": "Channel Poster", "price": 1500, "image": "/static/poster.png"},
]

@app.get("/", response_class=HTMLResponse)
async def storefront(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "products": PRODUCTS, "site_url": SITE_URL})

@app.get("/api/products")
async def list_products():
    return JSONResponse(PRODUCTS)

@app.post("/api/checkout/{product_id}")
async def create_checkout(product_id: str):
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if not product:
        raise HTTPException(404, "Product not found")

    session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        line_items=[{
            "price_data": {
                "currency": "usd",
                "product_data": {"name": product["name"], "images": [f"{SITE_URL}{product['image']}"]},
                "unit_amount": product["price"],
            },
            "quantity": 1,
        }],
        mode="payment",
        success_url=f"{SITE_URL}/success?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{SITE_URL}/",
        shipping_address_collection={"allowed_countries": ["US", "CA"]},
        customer_email=None,
        metadata={"product_id": product_id},
    )
    return JSONResponse({"url": session.url})

@app.post("/webhook/stripe")
async def stripe_webhook(request: Request):
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature", "")
    try:
        event = stripe.Webhook.construct_event(payload, sig_header, STRIPE_WEBHOOK_SECRET)
    except Exception:
        raise HTTPException(400, "Webhook signature failed")

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        print(f"[+] Order completed: {session['id']} — {session.get('metadata', {}).get('product_id')}")
    return JSONResponse({"status": "ok"})

@app.get("/success", response_class=HTMLResponse)
async def success(request: Request):
    return templates.TemplateResponse("success.html", {"request": request})

@app.get("/api/status")
async def status():
    return JSONResponse({"status": "ok", "stripe": bool(STRIPE_SECRET_KEY)})

PAYPAL_BUSINESS = os.getenv("PAYPAL_BUSINESS", "intricos777@gmail.com")

@app.get("/api/paypal/{product_id}")
async def paypal_checkout(product_id: str):
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if not product:
        raise HTTPException(404, "Product not found")
    url = (
        "https://www.paypal.com/cgi-bin/webscr"
        f"?cmd=_xclick&business={PAYPAL_BUSINESS}"
        f"&item_name={product['name']}&amount={product['price'] / 100:.2f}"
        f"&currency_code=USD&return={SITE_URL}/success&cancel_return={SITE_URL}/"
    )
    return JSONResponse({"url": url})

COINBASE_COMMERCE_API_KEY = os.getenv("COINBASE_COMMERCE_API_KEY", "")

@app.post("/api/crypto-checkout/{product_id}")
async def crypto_checkout(product_id: str):
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if not product:
        raise HTTPException(404, "Product not found")

    if not COINBASE_COMMERCE_API_KEY:
        return JSONResponse({"error": "Coinbase Commerce not configured"}, status_code=500)

    headers = {"X-CC-Api-Key": COINBASE_COMMERCE_API_KEY, "Content-Type": "application/json"}
    payload = {
        "name": product["name"],
        "description": f"Living Sin Merch — {product['name']}",
        "pricing_type": "fixed_price",
        "local_price": {"amount": f"{product['price'] / 100:.2f}", "currency": "USD"},
        "redirect_url": f"{SITE_URL}/success?method=crypto",
        "cancel_url": f"{SITE_URL}/",
        "metadata": {"product_id": product_id},
    }

    import httpx
    async with httpx.AsyncClient() as client:
        r = await client.post("https://api.commerce.coinbase.com/charges", json=payload, headers=headers)
        if r.status_code != 201:
            return JSONResponse({"error": "Coinbase charge failed", "detail": r.text}, status_code=500)
        data = r.json()["data"]

    return JSONResponse({"url": data["hosted_url"], "charge_id": data["id"]})
