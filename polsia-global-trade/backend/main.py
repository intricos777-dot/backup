# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from datetime import datetime, timezone
from typing import Optional
import os
import json
import sqlite3
import pathlib

DB_PATH = pathlib.Path(__file__).resolve().parent.parent / "data" / "polsia_global_trade.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Polsia Global Trade", version="0.1.0")

# --- Models ---

class Product(BaseModel):
    id: Optional[int] = None
    sku: str
    name: str
    category: str
    source_country: str
    target_markets: list[str]
    cost_price_usd: float
    sell_price_usd: float
    currency: str = "USD"
    crypto_settlement: Optional[str] = None
    supplier_name: str
    lead_time_days: int
    moq: int
    duty_pct: float
    tax_pct: float
    shipping_estimate_usd: float
    rating: float = 0.0
    active: bool = True

class Supplier(BaseModel):
    id: Optional[int] = None
    name: str
    country: str
    region: str
    contact_email: Optional[str] = None
    api_key_ref: Optional[str] = None
    payment_terms: str = "T/T"
    currency: str = "USD"
    crypto_wallet: Optional[str] = None
    lead_time_days: int
    min_order_value_usd: float
    rating: float = 0.0
    active: bool = True

class Shipment(BaseModel):
    id: Optional[int] = None
    tracking_number: Optional[str] = None
    supplier_id: Optional[int] = None
    destination_country: str
    destination_warehouse: Optional[str] = None
    carrier: str
    service_level: str
    status: str = "pending"
    incoterms: str = "FOB"
    estimated_departure: Optional[str] = None
    estimated_arrival: Optional[str] = None
    actual_arrival: Optional[str] = None
    cost_usd: float
    weight_kg: float
    customs_value_usd: float
    duty_paid_usd: Optional[float] = None
    tax_paid_usd: Optional[float] = None

class Order(BaseModel):
    id: Optional[int] = None
    channel: str
    external_id: Optional[str] = None
    customer_name: str
    customer_country: str
    currency: str = "USD"
    crypto_used: Optional[str] = None
    fx_rate_to_usd: float = 1.0
    subtotal_usd: float
    shipping_usd: float
    duty_usd: float = 0.0
    tax_usd: float = 0.0
    total_usd: float
    status: str = "pending"
    payment_status: str = "pending"
    fulfillment_status: str = "pending"
    created_at: Optional[str] = None

class Quote(BaseModel):
    id: Optional[int] = None
    product_sku: str
    supplier_id: Optional[int] = None
    quantity: int
    unit_cost_usd: float
    freight_cost_usd: float
    duty_cost_usd: float
    tax_cost_usd: float
    total_cost_usd: float
    margin_pct: float
    currency: str = "USD"
    settlement_crypto: Optional[str] = None
    valid_until: Optional[str] = None
    status: str = "draft"

# --- DB ---

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.executescript(
        """
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sku TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            source_country TEXT NOT NULL,
            target_markets TEXT NOT NULL,
            cost_price_usd REAL NOT NULL,
            sell_price_usd REAL NOT NULL,
            currency TEXT DEFAULT 'USD',
            crypto_settlement TEXT,
            supplier_name TEXT NOT NULL,
            lead_time_days INTEGER NOT NULL,
            moq INTEGER NOT NULL,
            duty_pct REAL NOT NULL,
            tax_pct REAL NOT NULL,
            shipping_estimate_usd REAL NOT NULL,
            rating REAL DEFAULT 0.0,
            active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            country TEXT NOT NULL,
            region TEXT NOT NULL,
            contact_email TEXT,
            api_key_ref TEXT,
            payment_terms TEXT DEFAULT 'T/T',
            currency TEXT DEFAULT 'USD',
            crypto_wallet TEXT,
            lead_time_days INTEGER NOT NULL,
            min_order_value_usd REAL NOT NULL,
            rating REAL DEFAULT 0.0,
            active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS shipments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tracking_number TEXT,
            supplier_id INTEGER,
            destination_country TEXT NOT NULL,
            destination_warehouse TEXT,
            carrier TEXT NOT NULL,
            service_level TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            incoterms TEXT DEFAULT 'FOB',
            estimated_departure TEXT,
            estimated_arrival TEXT,
            actual_arrival TEXT,
            cost_usd REAL NOT NULL,
            weight_kg REAL NOT NULL,
            customs_value_usd REAL NOT NULL,
            duty_paid_usd REAL,
            tax_paid_usd REAL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            channel TEXT NOT NULL,
            external_id TEXT,
            customer_name TEXT NOT NULL,
            customer_country TEXT NOT NULL,
            currency TEXT DEFAULT 'USD',
            crypto_used TEXT,
            fx_rate_to_usd REAL DEFAULT 1.0,
            subtotal_usd REAL NOT NULL,
            shipping_usd REAL NOT NULL,
            duty_usd REAL DEFAULT 0.0,
            tax_usd REAL DEFAULT 0.0,
            total_usd REAL NOT NULL,
            status TEXT DEFAULT 'pending',
            payment_status TEXT DEFAULT 'pending',
            fulfillment_status TEXT DEFAULT 'pending',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS quotes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_sku TEXT NOT NULL,
            supplier_id INTEGER,
            quantity INTEGER NOT NULL,
            unit_cost_usd REAL NOT NULL,
            freight_cost_usd REAL NOT NULL,
            duty_cost_usd REAL NOT NULL,
            tax_cost_usd REAL NOT NULL,
            total_cost_usd REAL NOT NULL,
            margin_pct REAL NOT NULL,
            currency TEXT DEFAULT 'USD',
            settlement_crypto TEXT,
            valid_until TEXT,
            status TEXT DEFAULT 'draft',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS agent_state (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent TEXT NOT NULL,
            state_json TEXT NOT NULL,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,
            kind TEXT NOT NULL,
            payload TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        """
    )
    conn.commit()
    conn.close()

@app.on_event("startup")
def startup():
    init_db()

# --- Helpers ---

def row_to_dict(row):
    if row is None:
        return None
    return dict(row)

# --- Routes ---

@app.get("/api/health")
def health():
    return {
        "service": "polsia-global-trade",
        "status": "ok",
        "time": datetime.now(timezone.utc).isoformat(),
        "db": str(DB_PATH),
    }

@app.get("/api/status")
def status():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT count(*) FROM products WHERE active=1")
    products = cur.fetchone()[0]
    cur.execute("SELECT count(*) FROM suppliers WHERE active=1")
    suppliers = cur.fetchone()[0]
    cur.execute("SELECT count(*) FROM shipments WHERE status != 'delivered'")
    open_shipments = cur.fetchone()[0]
    cur.execute("SELECT count(*) FROM orders WHERE status != 'cancelled'")
    open_orders = cur.fetchone()[0]
    conn.close()
    return {
        "active_products": products,
        "active_suppliers": suppliers,
        "open_shipments": open_shipments,
        "open_orders": open_orders,
        "time": datetime.now(timezone.utc).isoformat(),
    }

# Products
@app.post("/api/products")
def create_product(p: Product):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO products (sku,name,category,source_country,target_markets,cost_price_usd,sell_price_usd,
        currency,crypto_settlement,supplier_name,lead_time_days,moq,duty_pct,tax_pct,shipping_estimate_usd,rating)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """,
        (
            p.sku, p.name, p.category, p.source_country, json.dumps(p.target_markets),
            p.cost_price_usd, p.sell_price_usd, p.currency, p.crypto_settlement,
            p.supplier_name, p.lead_time_days, p.moq, p.duty_pct, p.tax_pct,
            p.shipping_estimate_usd, p.rating,
        ),
    )
    conn.commit()
    pid = cur.lastrowid
    conn.close()
    return {"id": pid}

@app.get("/api/products")
def list_products(active: Optional[str] = None, category: Optional[str] = None):
    conn = get_db()
    cur = conn.cursor()
    sql = "SELECT * FROM products"
    params = []
    where = []
    if active is not None:
        where.append("active = ?")
        params.append(1 if active == "true" else 0)
    if category:
        where.append("category = ?")
        params.append(category)
    if where:
        sql += " WHERE " + " AND ".join(where)
    cur.execute(sql, params)
    rows = [row_to_dict(r) for r in cur.fetchall()]
    conn.close()
    for r in rows:
        if isinstance(r.get("target_markets"), str):
            try:
                r["target_markets"] = json.loads(r["target_markets"])
            except Exception:
                r["target_markets"] = []
    return rows

@app.get("/api/products/{product_id}")
def get_product(product_id: int):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Product not found")
    r = row_to_dict(row)
    if isinstance(r.get("target_markets"), str):
        try:
            r["target_markets"] = json.loads(r["target_markets"])
        except Exception:
            r["target_markets"] = []
    return r

# Suppliers
@app.post("/api/suppliers")
def create_supplier(s: Supplier):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO suppliers (name,country,region,contact_email,api_key_ref,payment_terms,currency,crypto_wallet,
        lead_time_days,min_order_value_usd,rating)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)
        """,
        (
            s.name, s.country, s.region, s.contact_email, s.api_key_ref,
            s.payment_terms, s.currency, s.crypto_wallet,
            s.lead_time_days, s.min_order_value_usd, s.rating,
        ),
    )
    conn.commit()
    sid = cur.lastrowid
    conn.close()
    return {"id": sid}

@app.get("/api/suppliers")
def list_suppliers(active: Optional[str] = None, country: Optional[str] = None, region: Optional[str] = None):
    conn = get_db()
    cur = conn.cursor()
    sql = "SELECT * FROM suppliers"
    params = []
    where = []
    if active is not None:
        where.append("active = ?")
        params.append(1 if active == "true" else 0)
    if country:
        where.append("country = ?")
        params.append(country)
    if region:
        where.append("region = ?")
        params.append(region)
    if where:
        sql += " WHERE " + " AND ".join(where)
    cur.execute(sql, params)
    rows = [row_to_dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

@app.get("/api/suppliers/{supplier_id}")
def get_supplier(supplier_id: int):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM suppliers WHERE id = ?", (supplier_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Supplier not found")
    return row_to_dict(row)

# Shipments
@app.post("/api/shipments")
def create_shipment(s: Shipment):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO shipments (tracking_number,supplier_id,destination_country,destination_warehouse,
        carrier,service_level,status,incoterms,estimated_departure,estimated_arrival,cost_usd,weight_kg,
        customs_value_usd,duty_paid_usd,tax_paid_usd)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """,
        (
            s.tracking_number, s.supplier_id, s.destination_country, s.destination_warehouse,
            s.carrier, s.service_level, s.status, s.incoterms,
            s.estimated_departure, s.estimated_arrival, s.cost_usd, s.weight_kg,
            s.customs_value_usd, s.duty_paid_usd, s.tax_paid_usd,
        ),
    )
    conn.commit()
    sid = cur.lastrowid
    conn.close()
    return {"id": sid}

@app.get("/api/shipments")
def list_shipments(status: Optional[str] = None, destination_country: Optional[str] = None):
    conn = get_db()
    cur = conn.cursor()
    sql = "SELECT * FROM shipments"
    params = []
    where = []
    if status:
        where.append("status = ?")
        params.append(status)
    if destination_country:
        where.append("destination_country = ?")
        params.append(destination_country)
    if where:
        sql += " WHERE " + " AND ".join(where)
    cur.execute(sql, params)
    rows = [row_to_dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

@app.get("/api/shipments/{shipment_id}")
def get_shipment(shipment_id: int):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM shipments WHERE id = ?", (shipment_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Shipment not found")
    return row_to_dict(row)

# Orders
@app.post("/api/orders")
def create_order(o: Order):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO orders (channel,external_id,customer_name,customer_country,currency,crypto_used,
        fx_rate_to_usd,subtotal_usd,shipping_usd,duty_usd,tax_usd,total_usd,status,payment_status,fulfillment_status)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """,
        (
            o.channel, o.external_id, o.customer_name, o.customer_country, o.currency, o.crypto_used,
            o.fx_rate_to_usd, o.subtotal_usd, o.shipping_usd, o.duty_usd, o.tax_usd,
            o.total_usd, o.status, o.payment_status, o.fulfillment_status,
        ),
    )
    conn.commit()
    oid = cur.lastrowid
    conn.close()
    return {"id": oid}

@app.get("/api/orders")
def list_orders(status: Optional[str] = None, channel: Optional[str] = None, payment_status: Optional[str] = None):
    conn = get_db()
    cur = conn.cursor()
    sql = "SELECT * FROM orders"
    params = []
    where = []
    if status:
        where.append("status = ?")
        params.append(status)
    if channel:
        where.append("channel = ?")
        params.append(channel)
    if payment_status:
        where.append("payment_status = ?")
        params.append(payment_status)
    if where:
        sql += " WHERE " + " AND ".join(where)
    cur.execute(sql, params)
    rows = [row_to_dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

@app.get("/api/orders/{order_id}")
def get_order(order_id: int):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Order not found")
    return row_to_dict(row)

# Quotes
@app.post("/api/quotes")
def create_quote(q: Quote):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO quotes (product_sku,supplier_id,quantity,unit_cost_usd,freight_cost_usd,duty_cost_usd,
        tax_cost_usd,total_cost_usd,margin_pct,currency,settlement_crypto,valid_until,status)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
        """,
        (
            q.product_sku, q.supplier_id, q.quantity, q.unit_cost_usd, q.freight_cost_usd,
            q.duty_cost_usd, q.tax_cost_usd, q.total_cost_usd, q.margin_pct,
            q.currency, q.settlement_crypto, q.valid_until, q.status,
        ),
    )
    conn.commit()
    qid = cur.lastrowid
    conn.close()
    return {"id": qid}

@app.get("/api/quotes")
def list_quotes(status: Optional[str] = None):
    conn = get_db()
    cur = conn.cursor()
    sql = "SELECT * FROM quotes"
    params = []
    if status:
        sql += " WHERE status = ?"
        params.append(status)
    cur.execute(sql, params)
    rows = [row_to_dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

@app.get("/api/quotes/{quote_id}")
def get_quote(quote_id: int):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM quotes WHERE id = ?", (quote_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Quote not found")
    return row_to_dict(row)

# Currency conversion placeholder
@app.get("/api/currency/convert")
def convert_currency(amount: float, from_currency: str, to_currency: str):
    # TODO: plug live FX API
    return {
        "amount": amount,
        "from": from_currency,
        "to": to_currency,
        "converted": amount,
        "rate": 1.0,
        "note": "Live FX integration pending",
    }

# Agent state persistence
@app.post("/api/agent-state")
def set_agent_state(agent: str, state: dict):
    payload = json.dumps(state)
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO agent_state (agent, state_json, updated_at) VALUES (?, ?, CURRENT_TIMESTAMP) "
        "ON CONFLICT(agent) DO UPDATE SET state_json=excluded.state_json, updated_at=excluded.updated_at",
        (agent, payload),
    )
    conn.commit()
    conn.close()
    return {"ok": True}

@app.get("/api/agent-state")
def get_agent_state(agent: Optional[str] = None):
    conn = get_db()
    cur = conn.cursor()
    if agent:
        cur.execute("SELECT agent, state_json, updated_at FROM agent_state WHERE agent = ?", (agent,))
        row = cur.fetchone()
        conn.close()
        if not row:
            raise HTTPException(status_code=404, detail="Agent not found")
        return {"agent": row["agent"], "state": json.loads(row["state_json"]), "updated_at": row["updated_at"]}
    cur.execute("SELECT agent, state_json, updated_at FROM agent_state")
    rows = cur.fetchall()
    conn.close()
    return [{"agent": r["agent"], "state": json.loads(r["state_json"]), "updated_at": r["updated_at"]} for r in rows]

@app.get("/api/events")
def list_events(limit: int = 50):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, source, kind, payload, created_at FROM events ORDER BY id DESC LIMIT ?", (limit,))
    rows = cur.fetchall()
    conn.close()
    out = []
    for r in rows:
        out.append({
            "id": r["id"],
            "source": r["source"],
            "kind": r["kind"],
            "payload": json.loads(r["payload"]) if r["payload"] else None,
            "created_at": r["created_at"],
        })
    return out

@app.post("/api/events")
def create_event(source: str, kind: str, payload: dict):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO events (source, kind, payload) VALUES (?, ?, ?)", (source, kind, json.dumps(payload)))
    conn.commit()
    conn.close()
    return {"ok": True}

# Dashboard
@app.get("/", response_class=HTMLResponse)
def dashboard():
    return """
<!doctype html>
<html>
<head><title>Polsia Global Trade</title></head>
<body style="font-family:monospace;background:#0a0a0a;color:#d4d4d4;padding:24px;">
<h1>Polsia Global Trade</h1>
<p>OpenAPI docs: <a href="/docs" style="color:#93c5fd;">/docs</a></p>
<p>Status: <a href="/api/status" style="color:#86efac;">/api/status</a></p>
</body>
</html>
"""

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8778)
