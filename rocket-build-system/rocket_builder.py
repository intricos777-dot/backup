# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import json, random, math
from dataclasses import dataclass, asdict
from typing import List

@dataclass
class Part:
    name: str
    type: str
    mass_kg: float
    thrust_n: float
    cost_musd: float
    reliability: float

@dataclass
class Rocket:
    name: str
    parts: List[Part]
    total_mass_kg: float = 0
    total_thrust_n: float = 0
    total_cost_musd: float = 0
    avg_reliability: float = 0
    twr: float = 0

    def __post_init__(self):
        self.total_mass_kg = sum(p.mass_kg for p in self.parts)
        self.total_thrust_n = sum(p.thrust_n for p in self.parts)
        self.total_cost_musd = sum(p.cost_musd for p in self.parts)
        self.avg_reliability = sum(p.reliability for p in self.parts) / len(self.parts)
        self.twr = self.total_thrust_n / (self.total_mass_kg * 9.81) if self.total_mass_kg else 0

    def to_dict(self):
        d = asdict(self)
        d['parts'] = [asdict(p) for p in self.parts]
        return d

PART_LIBRARY = {
    'Merlin 1D': Part('Merlin 1D', 'engine', mass_kg=470, thrust_n=845_000, cost_musd=1.0, reliability=0.95),
    'Raptor': Part('Raptor', 'engine', mass_kg=1500, thrust_n=2_300_000, cost_musd=2.0, reliability=0.92),
    'F-1': Part('F-1', 'engine', mass_kg=8400, thrust_n=7_700_000, cost_musd=3.5, reliability=0.88),
    'Carbon body': Part('Carbon body', 'body', mass_kg=500, thrust_n=0, cost_musd=0.5, reliability=0.98),
    'Aluminum body': Part('Aluminum body', 'body', mass_kg=1200, thrust_n=0, cost_musd=0.2, reliability=0.95),
    'Stainless body': Part('Stainless body', 'body', mass_kg=900, thrust_n=0, cost_musd=0.3, reliability=0.96),
    'Helix tank': Part('Helix tank', 'tank', mass_kg=300, thrust_n=0, cost_musd=0.4, reliability=0.97),
    'Balloon tank': Part('Balloon tank', 'tank', mass_kg=200, thrust_n=0, cost_musd=0.6, reliability=0.94),
    'GNC avionics': Part('GNC avionics', 'avionics', mass_kg=50, thrust_n=0, cost_musd=0.8, reliability=0.99),
    'Basic avionics': Part('Basic avionics', 'avionics', mass_kg=30, thrust_n=0, cost_musd=0.3, reliability=0.90),
}

def build_random(name='Test Rocket') -> Rocket:
    parts = [
        random.choice([p for p in PART_LIBRARY.values() if p.type=='engine']),
        random.choice([p for p in PART_LIBRARY.values() if p.type=='body']),
        random.choice([p for p in PART_LIBRARY.values() if p.type=='tank']),
        random.choice([p for p in PART_LIBRARY.values() if p.type=='avionics']),
    ]
    return Rocket(name=name, parts=parts)

def test_rocket(rocket: Rocket) -> dict:
    score = 0
    if rocket.twr >= 1.2: score += 40
    elif rocket.twr >= 1.0: score += 25
    else: score += 5
    score += rocket.avg_reliability * 40
    score -= min(rocket.total_cost_musd * 2, 20)
    status = 'PASS' if rocket.twr >= 1.0 and rocket.avg_reliability >= 0.85 else 'FAIL'
    return {'score': round(score, 2), 'status': status, 'twr': round(rocket.twr, 2)}

def build_and_test(n=10):
    results = []
    for i in range(n):
        r = build_random(f'Rocket-{i+1}')
        t = test_rocket(r)
        results.append({**r.to_dict(), **t})
    return sorted(results, key=lambda x: x['score'], reverse=True)

if __name__ == '__main__':
    import sys
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    results = build_and_test(n)
    print(json.dumps({'ranked': results, 'best': results[0]}, indent=2))
