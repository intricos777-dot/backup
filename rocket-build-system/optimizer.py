# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import json, random
from rocket_builder import PART_LIBRARY, Rocket, test_rocket, Part

def evolve(blueprint_path='blueprint.json', generations=20):
    with open(blueprint_path) as f:
        base = json.load(f)
    best_score = base['score']
    best = base
    for g in range(generations):
        parts = mutate(base['parts'])
        parts = [Part(**p) for p in parts]
        rocket = Rocket(name='Evolved', parts=parts)
        result = test_rocket(rocket)
        if result['score'] > best_score:
            best_score = result['score']
            best = {**rocket.to_dict(), **result, 'generation': g+1}
            if best['status'] == 'PASS' and best['twr'] >= 1.2:
                break
    with open('best_blueprint.json','w') as f:
        json.dump(best, f, indent=2)
    print(json.dumps({'final_best': best, 'generations': g+1}, indent=2))
    return best

def mutate(parts):
    out = []
    for p in parts:
        if random.random() < 0.3:
            library_part = random.choice(list(PART_LIBRARY.values()))
            out.append({
                'name': library_part.name,
                'type': library_part.type,
                'mass_kg': library_part.mass_kg,
                'thrust_n': library_part.thrust_n,
                'cost_musd': library_part.cost_musd,
                'reliability': library_part.reliability,
            })
        else:
            out.append(p)
    return out

if __name__ == '__main__':
    evolve()
