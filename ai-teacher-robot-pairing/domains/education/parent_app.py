# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Parent-robot intermediary: check-ins and emergency escalation."""
from __future__ import annotations

import numpy as np
from dataclasses import dataclass, field
from typing import Any
import time


@dataclass
class ParentRequest:
    request_id: str
    parent_id: str
    student_id: str
    kind: str  # checkin | emergency
    message: str = ""
    timestamp: float = field(default_factory=time.time)


@dataclass
class ParentResponse:
    request_id: str
    status: str
    detail: str
    teacher_alerted: bool = False
    admin_alerted: bool = False
    timestamp: float = field(default_factory=time.time)


class ParentRobotIntermediary:
    def __init__(self, agents: list, emergency_threshold: float = 0.2):
        self.agents = agents
        self.emergency_threshold = emergency_threshold
        self.log: list[dict] = []

    def _find_student(self, student_id: str) -> dict | None:
        for a in self.agents:
            if a.kind == "student" and str(a.id) == str(student_id):
                return a.state
        return None

    def handle_request(self, req: ParentRequest) -> ParentResponse:
        student = self._find_student(req.student_id)
        if student is None:
            return ParentResponse(request_id=req.request_id, status="error", detail="Student not found")

        if req.kind == "checkin":
            detail = (
                f"Student {req.student_id} — "
                f"grade: {student.get('grade', 0):.2f}, "
                f"engagement: {student.get('engagement', 0):.2f}, "
                f"skill: {student.get('skill', 0):.2f}, "
                f"pace: {student.get('pace', 1):.2f}, "
                f"style: {student.get('learning_style', 'unknown')}"
            )
            self.log.append({"type": "checkin", "request_id": req.request_id, "detail": detail})
            return ParentResponse(request_id=req.request_id, status="ok", detail=detail)

        if req.kind == "emergency":
            grade = student.get("grade", 1.0)
            engagement = student.get("engagement", 1.0)
            skill = student.get("skill", 1.0)
            risk = float(np.clip(1.0 - (0.4 * grade + 0.3 * engagement + 0.3 * skill), 0.0, 1.0))

            teacher_alerted = risk >= self.emergency_threshold
            admin_alerted = risk >= self.emergency_threshold * 1.5
            detail = f"Risk score: {risk:.3f}. Teacher alerted: {teacher_alerted}. Admin alerted: {admin_alerted}."
            if req.message:
                detail = f"{req.message} | {detail}"

            self.log.append({
                "type": "emergency",
                "request_id": req.request_id,
                "risk": risk,
                "teacher_alerted": teacher_alerted,
                "admin_alerted": admin_alerted,
            })
            return ParentResponse(
                request_id=req.request_id,
                status="escalated" if teacher_alerted else "ok",
                detail=detail,
                teacher_alerted=teacher_alerted,
                admin_alerted=admin_alerted,
            )

        return ParentResponse(request_id=req.request_id, status="unknown", detail="Unknown request kind")
