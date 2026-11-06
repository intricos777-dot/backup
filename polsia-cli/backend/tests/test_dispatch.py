# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from datetime import datetime, timezone
from app.services.dispatch import find_nearest_active
from app.routers.incidents import Incident
from app.routers.patrols import PatrolShift

class TestDispatch(unittest.TestCase):
    def test_nearest_active_patrol(self):
        incident = Incident(
            id="i1", type="medical", town="clinton", county="sampson", state="NC",
            lat=35.0, lon=-78.0, priority=2, status="open", assigned_to=None,
            subsidy_case=False, created_at=datetime.now(timezone.utc)
        )
        patrols = [
            PatrolShift(id="p1", responder_id="r1", town="clinton", county="sampson", state="NC",
                        lat=35.0001, lon=-78.0001, status="active",
                        starts_at=datetime.now(timezone.utc), ends_at=datetime.now(timezone.utc)),
            PatrolShift(id="p2", responder_id="r2", town="clinton", county="sampson", state="NC",
                        lat=34.9999, lon=-78.0001, status="active",
                        starts_at=datetime.now(timezone.utc), ends_at=datetime.now(timezone.utc)),
        ]
        nearest = find_nearest_active(incident, patrols)
        self.assertIsNotNone(nearest)
        self.assertEqual(nearest.id, "p1")

if __name__ == "__main__":
    unittest.main()
