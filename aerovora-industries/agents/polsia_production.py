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


STATIONS = [
    (0, "Queued", "Awaiting production start"),
    (1, "Parts Inbound & QA", "Component inspection station"),
    (2, "Sub-Assembly", "Motor, arm, flight controller assembly"),
    (3, "Final Assembly", "Full drone integration"),
    (4, "Calibration", "Sensor and payload calibration"),
    (5, "Flight Test", "32-point flight test sequence"),
    (6, "Pack & Label", "Foam packing, serialization, labeling"),
    (7, "Ready to Ship", "Finished goods - awaiting dispatch"),
]

STATION_MAP = {
    1: "in_production",
    2: "in_production",
    3: "in_production",
    4: "in_calibration",
    5: "in_flight_test",
    6: "in_packaging",
    7: "in_packaging",
}


@dataclass
class ProductionConfig:
    api_base: str = ""
    auto_advance: bool = True
    advance_on_run: bool = True
    max_advance_stations: int = 2
    target_oee: float = 0.78
    target_utilization: float = 0.85
    cycle_time_minutes: int = 18
    stations_per_shift: int = 18
    shifts_per_day: int = 2
    llm_model: str = ""
    llm_temperature: float = 0.3
    enable_auto_advance: bool = True
    enable_qc_check: bool = True
    dry_run: bool = False

    def __post_init__(self):
        if not self.api_base:
            self.api_base = os.getenv("AEROVORA_BASE_URL", "http://127.0.0.1:8777")


class ProductionAgent(BaseAgent):
    name = "production"
    description = "Manages the AeroFab-1 production pipeline - order processing, station advancement, QC"

    def __init__(self, llm, memory, config):
        super().__init__(llm, memory, config)
        self.cfg = ProductionConfig()
        agent_cfg = config.get("agents", {}).get("production", {})
        if agent_cfg:
            for k, v in agent_cfg.items():
                if hasattr(self.cfg, k):
                    setattr(self.cfg, k, v)
        self.cfg.__post_init__()
        self.system_prompt = (
            "You are Prod-Orch, the Production Orchestrator AI at Aerovora Industries. "
            "Your job is to keep the AV-1 Apis drone assembly line running at 85%+ utilization. "
            "AeroFab-1 has 6 stations with 7 robots, 18-min cycle time, 2 shifts/day. "
            "Target OEE: 78% | Target utilization: 85% | 6 operating days/week. "
            "Priorities: (1) Advance queued units immediately, (2) Identify and clear bottlenecks, "
            "(3) Flag low-stock components that will halt production, "
            "(4) Maintain station throughput of 18 units/shift, "
            "(5) Monitor Swarm OS firmware tool availability and flag outdated versions, "
            "(6) Coordinate with Log-Orch on just-in-time component delivery to avoid line stops."
        )

    def execute(self, context=""):
        output = []
        actions_taken = []

        status_data = self._api_get_json(f"{self.cfg.api_base}/api/status") or {}

        orders = self._get_pending_orders()
        if orders:
            output.append(f"Found {len(orders)} orders in production queue")
            for o in orders[:5]:
                output.append(f"  {o.get('order_number','?')} - {o.get('customer','?')} - {o.get('product','?')}")

        units = self._api_get_json(f"{self.cfg.api_base}/api/production") or []
        by_station = {}
        for u in units:
            if isinstance(u, dict):
                station = u.get("station", 0)
                by_station.setdefault(station, []).append(u)

        if by_station:
            output.append(f"\nUnits on line: {len(units)}")
            for station in sorted(by_station.keys()):
                s_name = STATIONS[station][1] if station < len(STATIONS) else "Done"
                output.append(f"  Station {station} ({s_name}): {len(by_station[station])} units")

        if self.cfg.auto_advance and self.cfg.enable_auto_advance:
            for unit in units:
                if isinstance(unit, dict):
                    station = unit.get("station", 0)
                    status = unit.get("status", "")
                    if status == "queued" and station == 0:
                        adv_result = self._advance_unit(unit, 1)
                        if adv_result:
                            actions_taken.append(f"Advanced {unit.get('serial','?')} from Queued to Station 1")
                    elif status not in ("shipped", "ready_to_ship") and station < 7:
                        if self.cfg.advance_on_run:
                            next_station = station + 1
                            adv_result = self._advance_unit(unit, next_station)
                            if adv_result:
                                actions_taken.append(f"Advanced {unit.get('serial','?')} to Station {next_station}")

        inv = self._api_get_json(f"{self.cfg.api_base}/api/inventory?low_stock=true") or []
        critical_low = [i for i in inv if isinstance(i, dict) and i.get("quantity", 0) == 0]
        if critical_low:
            output.append(f"\nCRITICAL stockout risk: {len(critical_low)} items at zero")
            for i in critical_low:
                output.append(f"  {i.get('component')} ({i.get('sku')})")
        elif inv:
            output.append(f"\nLow stock alerts: {len(inv)} items below min")

        queue_count = len(by_station.get(0, []))
        if queue_count > 5:
            output.append(f"\nQueue bottleneck: {queue_count} units waiting at Station 0")

        station_health = []
        for station_id, units in sorted(by_station.items()):
            if station_id < len(STATIONS) and len(units) > 3:
                station_health.append(f"Station {station_id} ({STATIONS[station_id][1]}): {len(units)} units — possible congestion")

        prompt = (
            f"Production Status:\n{chr(10).join(output) if output else 'No active production'}\n\n"
            f"System: {json.dumps(status_data)[:600] if status_data else 'N/A'}\n"
            f"Current time: {datetime.now(timezone.utc).isoformat()}\n"
            f"Target OEE: {self.cfg.target_oee*100:.0f}% | Target utilization: {self.cfg.target_utilization*100:.0f}%\n"
            f"Cycle: {self.cfg.cycle_time_minutes}min | Shifts: {self.cfg.shifts_per_day}/day\n"
            f"Auto-advance: {'ON' if self.cfg.auto_advance else 'OFF'}\n\n"
            f"Actions this cycle:\n{chr(10).join(actions_taken) if actions_taken else 'None'}\n\n"
            f"Station health:\n{chr(10).join(station_health) if station_health else 'Nominal'}\n\n"
            f"Identify bottlenecks, suggest prioritization, and list any reorder alerts needed. "
            f"Be specific about which units to prioritize."
        )

        llm_result = self.llm.structured_call(
            system_prompt=self.system_prompt,
            user_prompt=prompt,
        )

        self.memory.set_agent_state(self.name, {
            "last_run": datetime.now(timezone.utc).isoformat(),
            "orders_found": len(orders) if orders else 0,
            "units_in_production": len(units),
            "low_stock_alerts": len(inv) if inv else 0,
            "actions_taken": len(actions_taken),
        })

        return {
            "summary": llm_result.get("raw", str(llm_result))[:500],
            "orders_found": len(orders) if orders else 0,
            "units_in_production": len(units),
            "low_stock_alerts": len(inv) if inv else 0,
            "advanced": len([a for a in actions_taken if a.startswith("Advanced")]),
            "actions_taken": actions_taken,
        }

    def _get_pending_orders(self):
        return self._api_get_json(f"{self.cfg.api_base}/api/orders?status=payment_confirmed")

    def _advance_unit(self, unit, target_station):
        if self.cfg.dry_run:
            return {"status": "ok", "station": target_station}
        order_id = unit.get("id")
        if not order_id:
            return None
        return self._api_post(f"{self.cfg.api_base}/api/orders/{order_id}/advance", {
            "station": target_station,
        })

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
