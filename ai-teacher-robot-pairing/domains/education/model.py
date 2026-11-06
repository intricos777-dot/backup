# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Education domain: students, teachers, and AI robots."""
from __future__ import annotations

import numpy as np
from core.agent import Agent


class Student(Agent):
    def step(self, macro: dict, rng: np.random.Generator) -> None:
        grade = self.state.get("grade", 0.7)
        engagement = self.state.get("engagement", 0.8)
        skill = self.state.get("skill", 0.5)
        style = self.state.get("learning_style", "balanced")
        tutor_effect = macro.get("tutor_effect", 0.0)
        content_effect = macro.get("content_effect", 0.0)
        direct_effect = macro.get("direct_effect", 0.0)
        audio_effect = macro.get("audio_effect", 0.0)

        style_bonus = 0.0
        if style == "visual":
            style_bonus = 0.02 * tutor_effect
        elif style == "kinesthetic":
            style_bonus = 0.02 * direct_effect
        elif style == "auditory":
            style_bonus = 0.02 * audio_effect
        else:
            style_bonus = 0.01 * (tutor_effect + direct_effect + audio_effect)

        pace = self.state.get("pace", 1.0)
        skill = np.clip(skill + 0.05 * pace * tutor_effect + 0.03 * pace * content_effect + style_bonus + rng.normal(0, 0.02), 0.0, 1.0)
        engagement = np.clip(engagement - 0.01 + 0.04 * tutor_effect + 0.02 * direct_effect, 0.1, 1.0)
        grade = np.clip(skill * engagement, 0.0, 1.0)

        self.state["skill"] = skill
        self.state["engagement"] = engagement
        self.state["grade"] = grade


class Teacher(Agent):
    def step(self, macro: dict, rng: np.random.Generator) -> None:
        students = self.state.get("students", 25)
        hours = self.state.get("hours", 8.0)
        grading_load = self.state.get("grading_load", 0.5)
        assist_effect = macro.get("assist_effect", 0.0)

        effective_students = students / (1 + 0.5 * assist_effect)
        grading_load = np.clip(grading_load * (1 - 0.2 * assist_effect), 0.05, 1.0)
        hours = np.clip(hours + 0.01 * assist_effect, 4.0, 12.0)

        self.state["effective_students"] = effective_students
        self.state["grading_load"] = grading_load
        self.state["hours"] = hours


class RobotTutor(Agent):
    def step(self, macro: dict, rng: np.random.Generator) -> None:
        count = self.state.get("count", 1.0)
        quality = self.state.get("quality", 0.7)
        macro["tutor_effect"] = count * quality * 0.1


class RobotGrader(Agent):
    def step(self, macro: dict, rng: np.random.Generator) -> None:
        count = self.state.get("count", 1.0)
        accuracy = self.state.get("accuracy", 0.9)
        macro["assist_effect"] = macro.get("assist_effect", 0.0) + count * accuracy * 0.05


class RobotContent(Agent):
    def step(self, macro: dict, rng: np.random.Generator) -> None:
        count = self.state.get("count", 1.0)
        relevance = self.state.get("relevance", 0.8)
        macro["content_effect"] = count * relevance * 0.05


class RobotDirect(Agent):
    def step(self, macro: dict, rng: np.random.Generator) -> None:
        count = self.state.get("count", 1.0)
        clarity = self.state.get("clarity", 0.7)
        macro["direct_effect"] = count * clarity * 0.05


class RobotAudio(Agent):
    def step(self, macro: dict, rng: np.random.Generator) -> None:
        count = self.state.get("count", 1.0)
        clarity = self.state.get("clarity", 0.7)
        macro["audio_effect"] = count * clarity * 0.05


class RobotClassroomAssistant(Agent):
    def step(self, macro: dict, rng: np.random.Generator) -> None:
        count = self.state.get("count", 1.0)
        attention = self.state.get("attention_boost", 0.1)
        macro["assist_effect"] = macro.get("assist_effect", 0.0) + count * attention * 0.1


def build_agents(rng: np.random.Generator, inputs: dict) -> list:
    agents = []
    n_students = int(inputs.get("n_students", 25))
    n_teachers = int(inputs.get("n_teachers", 1))
    n_tutors = int(inputs.get("n_robot_tutors", 1))
    n_graders = int(inputs.get("n_robot_graders", 1))
    n_content = int(inputs.get("n_robot_content", 1))
    n_direct = int(inputs.get("n_robot_direct", 0))
    n_audio = int(inputs.get("n_robot_audio", 0))
    n_assistants = int(inputs.get("n_robot_assistants", 0))
    learning_style_mix = inputs.get("learning_style_mix", 0.33)

    for _ in range(n_teachers):
        agents.append(Teacher(id=len(agents), kind="teacher", state={"students": n_students / max(n_teachers, 1), "hours": 8.0, "grading_load": 0.5}))
    for _ in range(n_students):
        style = rng.choice(["visual", "kinesthetic", "auditory"], p=[learning_style_mix, learning_style_mix, max(0.0, 1.0 - 2*learning_style_mix)])
        agents.append(Student(id=len(agents), kind="student", state={"grade": 0.7, "engagement": 0.8, "skill": 0.5, "learning_style": style, "pace": 1.0}))
    for _ in range(n_tutors):
        agents.append(RobotTutor(id=len(agents), kind="robot_tutor", state={"count": 1, "quality": 0.7}))
    for _ in range(n_graders):
        agents.append(RobotGrader(id=len(agents), kind="robot_grader", state={"count": 1, "accuracy": 0.9}))
    for _ in range(n_content):
        agents.append(RobotContent(id=len(agents), kind="robot_content", state={"count": 1, "relevance": 0.8}))
    for _ in range(n_direct):
        agents.append(RobotDirect(id=len(agents), kind="robot_direct", state={"count": 1, "clarity": 0.7}))
    for _ in range(n_audio):
        agents.append(RobotAudio(id=len(agents), kind="robot_audio", state={"count": 1, "clarity": 0.7}))
    for _ in range(n_assistants):
        agents.append(RobotClassroomAssistant(id=len(agents), kind="robot_assistant", state={"count": 1, "attention_boost": 0.1}))
    return agents


def simulate(inputs: dict, rng: np.random.Generator, steps: int) -> dict:
    agents = build_agents(rng, inputs)
    macro = {
        "tutor_effect": 0.0,
        "content_effect": 0.0,
        "direct_effect": 0.0,
        "audio_effect": 0.0,
        "assist_effect": 0.0,
        "grading_load": 0.5,
    }
    history = []
    for _ in range(steps):
        for agent in agents:
            agent.step(macro, rng)
        grades = [a.state.get("grade", 0.0) for a in agents if a.kind == "student"]
        engagements = [a.state.get("engagement", 0.0) for a in agents if a.kind == "student"]
        teachers = [a.state.get("hours", 0.0) for a in agents if a.kind == "teacher"]
        history.append({
            "avg_grade": float(np.mean(grades)),
            "avg_engagement": float(np.mean(engagements)),
            "teacher_hours": float(np.mean(teachers)),
        })
    return {
        "history": history,
        "avg_grade": float(np.mean([h["avg_grade"] for h in history])),
        "avg_engagement": float(np.mean([h["avg_engagement"] for h in history])),
        "teacher_hours": float(np.mean([h["teacher_hours"] for h in history])),
        "equity_score": float(np.std([a.state.get("grade", 0.0) for a in agents if a.kind == "student"])),
    }
