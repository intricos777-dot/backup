# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from setuptools import setup, find_packages

setup(
    name="polsia-global-trade",
    version="0.1.0",
    packages=find_packages(exclude=["tests*"]),
    install_requires=[
        "fastapi>=0.111",
        "uvicorn>=0.30",
        "pydantic>=2.7",
        "python-dotenv>=1.0",
    ],
    entry_points={"console_scripts": ["polsia-global-trade=polsia.cli:cli"]},
)
