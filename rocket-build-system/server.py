# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Simple HTTP API for rocket builds."""
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from rocket_builder import build_and_test, Rocket, Part, test_rocket

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/rank':
            data = build_and_test(10)
            self.respond(200, {'ranked': data, 'best': data[0]})
        elif self.path == '/best':
            with open('best_blueprint.json') as f:
                data = json.load(f)
            self.respond(200, data)
        else:
            self.respond(200, {'status': 'ok', 'endpoints': ['/rank', '/best']})

    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        body = json.loads(self.rfile.read(length)) if length else {}
        if self.path == '/evolve':
            generations = body.get('generations', 10)
            with open('blueprint.json') as f:
                base = json.load(f)
            # simplified inline evolve
            parts = base['parts']
            best = base
            best_score = base['score']
            import random
            for g in range(generations):
                mutated = []
                for p in parts:
                    if random.random() < 0.3:
                        from rocket_builder import PART_LIBRARY
                        lp = random.choice(list(PART_LIBRARY.values()))
                        mutated.append({'name': lp.name, 'type': lp.type, 'mass_kg': lp.mass_kg, 'thrust_n': lp.thrust_n, 'cost_musd': lp.cost_musd, 'reliability': lp.reliability})
                    else:
                        mutated.append(p)
                parts = mutated
                rocket = Rocket(name='Evolved', parts=[Part(**p) for p in parts])
                result = test_rocket(rocket)
                if result['score'] > best_score:
                    best_score = result['score']
                    best = {**rocket.to_dict(), **result, 'generation': g+1}
            self.respond(200, best)
        else:
            self.respond(404, {'error': 'not found'})

    def respond(self, code, obj):
        payload = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

if __name__ == '__main__':
    port = 8000
    print(f'Rocket API on :{port}')
    HTTPServer(('0.0.0.0', port), Handler).serve_forever()
