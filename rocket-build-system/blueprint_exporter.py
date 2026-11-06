#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Blueprint exporter for X/social posting and markdown summaries."""
import json
from typing import List, Dict

def load_ranked(path: str = "results.json") -> List[Dict]:
    with open(path) as f:
        data = json.load(f)
    if "ranked" in data:
        return data["ranked"]
    return [data]

def load_best(path: str = "best_blueprint.json") -> Dict:
    with open(path) as f:
        return json.load(f)

def format_part(p: Dict) -> str:
    return "- {name} ({type}): {mass} kg, {thrust} N, ${cost}M, {rel} reliability".format(
        name=p.get("name","?"),
        type=p.get("type","?"),
        mass=p.get("mass_kg", p.get("mass","?")),
        thrust=p.get("thrust_n", p.get("thrust","?")),
        cost=p.get("cost_musd", p.get("cost","?")),
        rel=p.get("reliability","?"),
    )

def to_markdown(blueprint: Dict) -> str:
    lines = [
        f"# {blueprint['name']} Blueprint",
        "",
        f"- Total mass: {blueprint['total_mass_kg']} kg",
        f"- Total thrust: {blueprint['total_thrust_n']} N",
        f"- TWR: {blueprint['twr']}",
        f"- Score: {blueprint['score']}",
        f"- Status: {blueprint['status']}",
        "",
        "## Parts",
        "",
    ]
    for p in blueprint.get("parts", []):
        lines.append(format_part(p))
    return "\n".join(lines)

def export_top3_markdown(ranked_path: str = "results.json", out_path: str = "blueprints.md") -> str:
    ranked = load_ranked(ranked_path)[:3]
    parts = [to_markdown(b) for b in ranked]
    md = "\n\n---\n\n".join(parts)
    with open(out_path, "w") as f:
        f.write(md)
    return md

if __name__ == "__main__":
    md = export_top3_markdown()
    print(md)
