# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import json
import os
import sys
import time
import urllib.request
import urllib.parse
from datetime import datetime, timezone
from dataclasses import dataclass

POLSIA_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, POLSIA_DIR)

from polsia.agents.base import BaseAgent


@dataclass
class LogisticsConfig:
    api_base: str = ""
    auto_reorder: bool = True
    auto_dispatch: bool = True
    max_reorder_qty: int = 100
    min_stock_buffer: float = 1.5
    llm_model: str = ""
    llm_temperature: float = 0.3
    enable_shipment_creation: bool = True
    enable_supplier_ordering: bool = True
    dry_run: bool = False

    def __post_init__(self):
        if not self.api_base:
            self.api_base = os.getenv("AEROVORA_BASE_URL", "http://127.0.0.1:8777")


class LogisticsAgent(BaseAgent):
    name = "logistics"
    description = "Manages shipping, receiving, inventory, and supplier orders for Aerovora Industries"

    def __init__(self, llm, memory, config):
        super().__init__(llm, memory, config)
        self.cfg = LogisticsConfig()
        agent_cfg = config.get("agents", {}).get("logistics", {})
        if agent_cfg:
            for k, v in agent_cfg.items():
                if hasattr(self.cfg, k):
                    setattr(self.cfg, k, v)
        self.cfg.__post_init__()
        self.system_prompt = (
            "You are Log-Orch, the Logistics Orchestrator AI at Aerovora Industries. "
            "You manage shipping, receiving, inventory levels, and supplier coordination "
            "for the AV-1 Apis drone assembly line at AeroFab-1. "
            "You operate 24/6 with 94% decision autonomy. "
            "Key metrics: 6 shipping bays, 4 receiving bays, 15,000 ASRS capacity, 2,000 finished goods capacity. "
            "Priorities: (1) Dispatch ready units within 4 hours, (2) Prevent stockouts with min_stock x 1.5 buffer, "
            "(3) Consolidate supplier orders to minimize shipping cost, "
            "(4) Diversify carriers based on destination zone and cost, "
            "(5) Coordinate with Prod-Orch on incoming component delivery windows, "
            "(6) Flag invoice-to-payment mismatches for finance review."
        )

    def execute(self, context=""):
        output = []
        actions_taken = []

        status = self._api_get_json(f"{self.cfg.api_base}/api/status")
        status_data = status or {}

        ready_units = self._get_ready_to_ship()
        if ready_units:
            output.append(f"Units ready to ship: {len(ready_units)}")
            for u in ready_units[:10]:
                order = self._get_order_for_unit(u.get("id"))
                if order:
                    tier = order.get("shipping_tier", "standard")
                    output.append(
                        f"  {u.get('serial','?')} -> {order.get('customer_name','?')} ({tier})"
                    )
                    if self.cfg.auto_dispatch and self.cfg.enable_shipment_creation:
                        result = self._dispatch_unit(order, u)
                        if result:
                            actions_taken.append(f"Dispatched {u.get('serial')} via {result.get('carrier','?')}")
                            output.append(f"    OK Dispatched via {result.get('carrier','?')}")

        low_stock = self._get_low_stock()
        if low_stock:
            output.append(f"\nLow stock items: {len(low_stock)}")
            for item in low_stock:
                reorder_qty = max(int(item.get("min_stock", 0) * 2 - item.get("quantity", 0)), 0)
                reorder_qty = int(reorder_qty * self.cfg.min_stock_buffer)
                reorder_qty = min(reorder_qty, self.cfg.max_reorder_qty)
                output.append(
                    f"  {item.get('component')} ({item.get('sku')}) - "
                    f"qty {item.get('quantity')}, min {item.get('min_stock')}, "
                    f"lead {item.get('lead_time_days')}d, suggest order: {reorder_qty}"
                )
                if self.cfg.auto_reorder and self.cfg.enable_supplier_ordering and reorder_qty > 0:
                    po = self._create_supplier_order(item.get("supplier"), item.get("component"), reorder_qty)
                    if po:
                        actions_taken.append(f"PO {po.get('po_number')} for {reorder_qty}x {item.get('component')}")
                        output.append(f"    OK PO {po.get('po_number')} - {reorder_qty} units")

        suppliers = self._get_pending_supplier_orders()
        if suppliers:
            output.append(f"\nPending supplier orders: {len(suppliers)}")
            overdue = [s for s in suppliers if self._is_overdue(s)]
            if overdue:
                output.append(f"  WARNING {len(overdue)} overdue: {', '.join(s.get('po','?') for s in overdue)}")

        prod_data = self._api_get_json(f"{self.cfg.api_base}/api/production") or []
        near_complete = [u for u in prod_data if isinstance(u, dict) and u.get("station", 0) >= 6]
        if near_complete:
            output.append(f"\nUnits approaching dispatch: {len(near_complete)}")

        prompt = (
            f"Logistics Status:\n{chr(10).join(output) if output else 'All clear - no action needed'}\n\n"
            f"System: {json.dumps(status_data)[:600] if status_data else 'N/A'}\n"
            f"Current time: {datetime.now(timezone.utc).isoformat()}\n"
            f"Auto-dispatch: {'ON' if self.cfg.auto_dispatch else 'OFF'}\n"
            f"Auto-reorder: {'ON' if self.cfg.auto_reorder else 'OFF'}\n\n"
            f"Actions taken this cycle:\n{chr(10).join(actions_taken) if actions_taken else 'None'}\n\n"
            f"Identify shipping bottlenecks, prioritize dispatches, "
            f"and flag any supply chain risks. Be specific about order numbers and quantities."
        )

        llm_result = self.llm.structured_call(
            system_prompt=self.system_prompt,
            user_prompt=prompt,
        )

        self.memory.set_agent_state(self.name, {
            "last_run": datetime.now(timezone.utc).isoformat(),
            "ready_to_ship": len(ready_units),
            "low_stock_items": len(low_stock) if low_stock else 0,
            "pending_pos": len(suppliers) if suppliers else 0,
            "actions_taken": len(actions_taken),
        })

        return {
            "summary": llm_result.get("raw", str(llm_result))[:500],
            "ready_to_ship": len(ready_units),
            "dispatched": len([a for a in actions_taken if a.startswith("Dispatched")]),
            "low_stock_items": len(low_stock) if low_stock else 0,
            "pending_pos": len(suppliers) if suppliers else 0,
            "pos_created": len([a for a in actions_taken if a.startswith("PO")]),
            "actions_taken": actions_taken,
        }

    def _get_ready_to_ship(self):
        data = self._api_get_json(f"{self.cfg.api_base}/api/production")
        if not data:
            return []
        return [u for u in data if isinstance(u, dict) and u.get("status") == "ready_to_ship"]

    def _get_order_for_unit(self, unit_id):
        orders = self._api_get_json(f"{self.cfg.api_base}/api/orders")
        if not orders:
            return None
        for o in orders:
            if isinstance(o, dict):
                detail = self._api_get_json(f"{self.cfg.api_base}/api/orders/{o.get('id')}")
                if detail:
                    prod = detail.get("production", {})
                    if prod and prod.get("status") == "ready_to_ship":
                        return detail.get("order", o)
        return None

    def _dispatch_unit(self, order, unit):
        if self.cfg.dry_run:
            return {"carrier": "DRY_RUN", "tracking": "N/A"}
        order_id = order.get("id") or order.get("order_id")
        if not order_id:
            return None
        tier = order.get("shipping_tier", "standard")
        day_of_week = datetime.now(timezone.utc).strftime("%A")
        carrier_map = {
            "premium": {"mon": "FedEx Priority", "tue": "UPS Next Day", "wed": "FedEx Priority", "thu": "UPS Next Day", "fri": "FedEx Priority", "sat": "FedEx Priority", "sun": "FedEx Priority"},
            "express": {"mon": "FedEx 2Day", "tue": "UPS 2nd Day", "wed": "FedEx 2Day", "thu": "UPS 2nd Day", "fri": "FedEx 2Day", "sat": "FedEx 2Day", "sun": "FedEx 2Day"},
            "standard": {"mon": "FedEx Ground", "tue": "UPS Ground", "wed": "FedEx Ground", "thu": "UPS Ground", "fri": "FedEx Ground", "sat": "USPS Priority", "sun": "FedEx Ground"},
        }
        day_key = day_of_week[:3].lower()
        fallback = "FedEx Ground"
        carrier = carrier_map.get(tier, {}).get(day_key, fallback)
        tracking = f"AV{datetime.now(timezone.utc).strftime('%y%m%d%H%M')}-{order_id:04d}"
        return self._api_post(f"{self.cfg.api_base}/api/ship/{order_id}", {
            "carrier": carrier,
            "tracking": tracking,
        })

    def _get_low_stock(self):
        return self._api_get_json(f"{self.cfg.api_base}/api/inventory?low_stock=true")

    def _create_supplier_order(self, supplier, component, quantity):
        if self.cfg.dry_run:
            return {"po_number": "DRY_RUN"}
        return self._api_post(f"{self.cfg.api_base}/api/suppliers/order", {
            "supplier": supplier,
            "component": component,
            "quantity": quantity,
        })

    def _get_pending_supplier_orders(self):
        return self._api_get_json(f"{self.cfg.api_base}/api/suppliers?status=pending")

    def _is_overdue(self, supplier_order):
        ordered = supplier_order.get("ordered")
        if not ordered:
            return False
        try:
            from dateutil import parser
            ordered_dt = parser.isoparse(ordered)
            lead = 21
            return (datetime.now(timezone.utc) - ordered_dt).days > lead
        except Exception:
            return False

    def _api_get_json(self, url, retries=2):
        data = self._api_get(url, retries)
        if not data:
            return None
        try:
            return json.loads(data)
        except (json.JSONDecodeError, TypeError):
            return None

    def _api_get(self, url, retries=2):
        for attempt in range(retries + 1):
            try:
                resp = urllib.request.urlopen(url, timeout=10)
                return resp.read().decode()
            except Exception as e:
                if attempt < retries:
                    time.sleep(1)
                    continue
                self.memory.log_event(self.name, "api_error", {"url": url[:80], "error": str(e)})
                return None

    def _api_post(self, url, data, retries=2):
        for attempt in range(retries + 1):
            try:
                encoded = urllib.parse.urlencode(data).encode()
                req = urllib.request.Request(url, data=encoded, method="POST")
                resp = urllib.request.urlopen(req, timeout=10)
                return json.loads(resp.read().decode())
            except Exception as e:
                if attempt < retries:
                    time.sleep(1)
                    continue
                self.memory.log_event(self.name, "api_post_error", {"url": url[:80], "error": str(e)})
                return None
