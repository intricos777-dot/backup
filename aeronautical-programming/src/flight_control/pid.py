#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Flight control primitive for aeronautical programming."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Attitude:
    roll_deg: float = 0.0
    pitch_deg: float = 0.0
    yaw_deg: float = 0.0


@dataclass
class PIDController:
    kp: float
    ki: float = 0.0
    kd: float = 0.0
    setpoint: float = 0.0
    integral: float = 0.0
    prev_error: float = 0.0

    def reset(self) -> None:
        self.integral = 0.0
        self.prev_error = 0.0

    def update(self, measurement: float, dt: float) -> float:
        error = self.setpoint - measurement
        self.integral += error * dt
        derivative = (error - self.prev_error) / dt if dt > 0 else 0.0
        self.prev_error = error
        return self.kp * error + self.ki * self.integral + self.kd * derivative


@dataclass
class FlightControl:
    roll_pid: PIDController
    pitch_pid: PIDController
    yaw_pid: PIDController

    def compute(self, attitude: Attitude, dt: float) -> tuple[float, float, float]:
        roll_cmd = self.roll_pid.update(attitude.roll_deg, dt)
        pitch_cmd = self.pitch_pid.update(attitude.pitch_deg, dt)
        yaw_cmd = self.yaw_pid.update(attitude.yaw_deg, dt)
        return roll_cmd, pitch_cmd, yaw_cmd
