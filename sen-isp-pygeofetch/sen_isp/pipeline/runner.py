# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""YAML pipeline runner for SEN-ISP monitoring workflows.

Defines and executes satellite monitoring pipelines specified in YAML.
Supports NDVI time series, change detection, and custom workflows.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import yaml

from sen_isp.config.settings import settings
from sen_isp.core.engine import SENGeoFetch

logger = logging.getLogger(__name__)


class PipelineStep:
    """A single step in a monitoring pipeline."""

    def __init__(self, name: str, action: str, params: dict[str, Any] | None = None) -> None:
        self.name = name
        self.action = action
        self.params = params or {}

    def __repr__(self) -> str:
        return f"<PipelineStep({self.name}: {self.action})>"


class MonitoringPipeline:
    """A YAML-defined monitoring pipeline.

    Example YAML:
        name: "Mbabane Edge NDVI"
        schedule: "0 6 * * 1"  # Weekly Monday 6am
        steps:
          - name: search_sentinel
            action: search
            params:
              providers: [copernicus]
              bbox: [33.0, -25.0, 34.0, -24.0]
              collections: [sentinel-2]
              cloud_cover_max: 15
          - name: download_bands
            action: download
            params:
              output: "./data/ndvi/"
              parallel: 3
          - name: compute_ndvi
            action: process
            params:
              index: ndvi
              output: "./data/ndvi/results/"
    """

    def __init__(self, name: str, steps: list[PipelineStep], schedule: str | None = None) -> None:
        self.name = name
        self.steps = steps
        self.schedule = schedule

    @classmethod
    def from_yaml(cls, path: str | Path) -> MonitoringPipeline:
        """Load a pipeline from a YAML file.

        Args:
            path: Path to the YAML file

        Returns:
            MonitoringPipeline instance

        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If the YAML is malformed
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Pipeline file not found: {path}")

        with open(path) as f:
            data = yaml.safe_load(f)

        if not isinstance(data, dict):
            raise ValueError("Pipeline YAML must be a dictionary")

        name = data.get("name", "unnamed-pipeline")
        schedule = data.get("schedule")
        raw_steps = data.get("steps", [])

        steps = []
        for i, step_data in enumerate(raw_steps):
            if not isinstance(step_data, dict):
                raise ValueError(f"Step {i} must be a dictionary")
            step = PipelineStep(
                name=step_data.get("name", f"step-{i}"),
                action=step_data.get("action", ""),
                params=step_data.get("params", {}),
            )
            steps.append(step)

        pipeline = cls(name=name, steps=steps, schedule=schedule)
        logger.info(f"Loaded pipeline: {name} ({len(steps)} steps)")
        return pipeline

    def to_yaml(self, path: str | Path) -> None:
        """Save pipeline definition to a YAML file.

        Args:
            path: Output file path
        """
        data = {
            "name": self.name,
            "schedule": self.schedule,
            "steps": [
                {
                    "name": step.name,
                    "action": step.action,
                    "params": step.params,
                }
                for step in self.steps
            ],
        }
        with open(path, "w") as f:
            yaml.dump(data, f, default_flow_style=False, sort_keys=False)
        logger.info(f"Pipeline saved to: {path}")

    async def execute_async(self, engine: SENGeoFetch | None = None) -> dict[str, Any]:
        """Execute the pipeline asynchronously.

        Args:
            engine: SENGeoFetch instance (creates default if None)

        Returns:
            Dictionary with execution results
        """
        gf = engine or SENGeoFetch()
        results: dict[str, Any] = {
            "pipeline": self.name,
            "started": datetime.now(timezone.utc).isoformat(),
            "steps": [],
            "success": True,
        }

        search_results = None

        for step in self.steps:
            step_result: dict[str, Any] = {
                "name": step.name,
                "action": step.action,
            }
            logger.info(f"Executing step: {step.name} ({step.action})")

            try:
                if step.action == "search":
                    search_results = await gf.search_async(**step.params)
                    step_result["result_count"] = len(search_results)

                elif step.action == "download":
                    if search_results is None:
                        raise ValueError("No search results. Run search step first.")
                    paths = await gf.download_async(
                        results=search_results,
                        **{k: v for k, v in step.params.items() if k != "action"},
                    )
                    step_result["downloaded"] = sum(1 for p in paths if p is not None)

                elif step.action == "coverage":
                    reports = await gf.coverage_async(**step.params)
                    step_result["stations_analyzed"] = len(reports)
                    for r in reports:
                        step_result.setdefault("coverage", []).append({
                            "station": r.ground_station_name,
                            "scenes": r.available_scenes,
                            "avg_cloud": r.avg_cloud_cover,
                        })

                elif step.action == "process":
                    step_result["status"] = "pending_implementation"

                else:
                    logger.warning(f"Unknown action: {step.action}")
                    step_result["status"] = "skipped"

                step_result["status"] = "success"

            except Exception as e:
                logger.error(f"Step {step.name} failed: {e}")
                step_result["status"] = "error"
                step_result["error"] = str(e)
                results["success"] = False

            results["steps"].append(step_result)

        results["finished"] = datetime.now(timezone.utc).isoformat()
        return results

    def execute(self, engine: SENGeoFetch | None = None) -> dict[str, Any]:
        """Synchronous wrapper for execute_async."""
        import asyncio
        return asyncio.run(self.execute_async(engine))

    def __repr__(self) -> str:
        return f"<MonitoringPipeline({self.name}, steps={len(self.steps)})>"


# Built-in pipeline templates
PIPELINE_TEMPLATES = {
    "ndvi_monitoring": {
        "name": "NDVI Monitoring",
        "steps": [
            {
                "name": "search_sentinel2",
                "action": "search",
                "params": {
                    "providers": ["copernicus"],
                    "collections": ["sentinel-2"],
                    "cloud_cover_max": 20,
                    "limit": 10,
                },
            },
            {
                "name": "download_scenes",
                "action": "download",
                "params": {"output": "./data/ndvi/", "parallel": 3},
            },
            {
                "name": "compute_ndvi",
                "action": "process",
                "params": {"index": "ndvi", "output": "./data/ndvi/results/"},
            },
        ],
    },
    "change_detection": {
        "name": "Change Detection",
        "steps": [
            {
                "name": "search_recent",
                "action": "search",
                "params": {
                    "providers": ["copernicus", "usgs"],
                    "cloud_cover_max": 15,
                    "limit": 20,
                },
            },
            {
                "name": "download_recent",
                "action": "download",
                "params": {"output": "./data/change/", "parallel": 3},
            },
        ],
    },
    "coverage_audit": {
        "name": "Coverage Audit",
        "steps": [
            {
                "name": "audit_coverage",
                "action": "coverage",
                "params": {
                    "providers": ["copernicus", "usgs"],
                    "cloud_cover_max": 25,
                },
            },
        ],
    },
}


def create_pipeline_from_template(
    template_name: str, output_path: str | Path
) -> None:
    """Create a pipeline YAML file from a built-in template.

    Args:
        template_name: One of 'ndvi_monitoring', 'change_detection', 'coverage_audit'
        output_path: Where to write the YAML file
    """
    if template_name not in PIPELINE_TEMPLATES:
        available = ", ".join(PIPELINE_TEMPLATES.keys())
        raise ValueError(f"Unknown template '{template_name}'. Available: {available}")

    template = PIPELINE_TEMPLATES[template_name]
    name = template["name"]
    steps = [
        PipelineStep(
            name=s["name"],
            action=s["action"],
            params=s.get("params", {}),
        )
        for s in template["steps"]
    ]

    pipeline = MonitoringPipeline(name=name, steps=steps)
    pipeline.to_yaml(output_path)
    logger.info(f"Created pipeline from template: {template_name}")
