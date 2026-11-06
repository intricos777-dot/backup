# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Demo parent-robot app against a simulated classroom."""
from __future__ import annotations

import numpy as np
from domains.education.model import simulate, build_agents
from domains.education.parent_app import ParentRobotIntermediary, ParentRequest


def main():
    rng = np.random.default_rng(42)
    inputs = {
        "n_students": 8,
        "n_teachers": 1,
        "n_robot_tutors": 2,
        "n_robot_graders": 1,
        "n_robot_content": 1,
        "n_robot_direct": 1,
        "n_robot_audio": 1,
        "n_robot_assistants": 1,
        "learning_style_mix": 0.3,
    }
    agents = build_agents(rng, inputs)
    sim = simulate(inputs, rng, steps=20)
    intermediary = ParentRobotIntermediary(agents, emergency_threshold=0.3)

    print("=== Parent App Demo ===\n")
    student_ids = [str(a.id) for a in agents if a.kind == "student"]
    for sid in student_ids[:3]:
        checkin = intermediary.handle_request(ParentRequest(
            request_id=f"chk-{sid}", parent_id="parent-1", student_id=sid, kind="checkin"
        ))
        print(f"Check-in {sid}: {checkin.detail}\n")

    worst = student_ids[-1]
    emergency = intermediary.handle_request(ParentRequest(
        request_id=f"emg-{worst}", parent_id="parent-1", student_id=worst, kind="emergency", message="Child reports not feeling safe"
    ))
    print(f"Emergency {worst}: {emergency.detail}")
    print(f"Teacher alerted: {emergency.teacher_alerted} | Admin alerted: {emergency.admin_alerted}")


if __name__ == "__main__":
    main()
