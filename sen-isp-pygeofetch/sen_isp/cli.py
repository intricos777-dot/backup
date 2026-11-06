# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""CLI for SEN-ISP PyGeoFetch.

Commands:
    search       - Search for satellite imagery
    download     - Download search results
    coverage     - Analyze coverage for ground stations
    pipeline     - Run YAML monitoring pipelines
    auth         - Manage provider credentials
"""

from __future__ import annotations

import asyncio
import json
import logging
from pathlib import Path
from typing import Any

import typer
from rich.console import Console
from rich.logging import RichHandler
from rich.table import Table

from sen_isp.config.settings import settings
from sen_isp.core.engine import SENGeoFetch

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    datefmt="[%X]",
    handlers=[RichHandler(rich_tracebacks=True)],
)

app = typer.Typer(
    name="sen-geofetch",
    help="SEN-ISP satellite data fetcher. Search, download, and analyze satellite imagery for ISP infrastructure.",
    no_args_is_help=True,
)

console = Console()
gf = SENGeoFetch()


@app.command()
def search(
    providers: list[str] = typer.Option(
        ["copernicus"],
        "--providers", "-p",
        help="Providers to search (e.g., copernicus usgs)",
    ),
    bbox: str = typer.Option(
        None,
        "--bbox", "-b",
        help="Bounding box: minx,miny,maxx,maxy (WGS84)",
    ),
    lat: float = typer.Option(None, "--lat", help="Center latitude"),
    lon: float = typer.Option(None, "--lon", help="Center longitude"),
    start_date: str = typer.Option(None, "--start", help="Start date (YYYY-MM-DD)"),
    end_date: str = typer.Option(None, "--end", help="End date (YYYY-MM-DD)"),
    cloud_max: float = typer.Option(20.0, "--cloud-max", help="Max cloud cover %"),
    limit: int = typer.Option(10, "--limit", "-n", help="Max results per provider"),
    output: str = typer.Option(None, "--output", "-o", help="Save results to JSON file"),
):
    """Search for satellite imagery."""
    bbox_tuple = None
    if bbox:
        parts = [float(x.strip()) for x in bbox.split(",")]
        if len(parts) != 4:
            console.print("[red]Error: bbox must be 4 values: minx,miny,maxx,maxx[/red]")
            raise typer.Exit(1)
        bbox_tuple = tuple(parts)

    with console.status("Searching..."):
        results = gf.search(
            providers=providers,
            bbox=bbox_tuple,
            lat=lat,
            lon=lon,
            start_date=start_date,
            end_date=end_date,
            cloud_cover_max=cloud_max,
            limit=limit,
        )

    table = Table(title=f"Search Results ({len(results)} found)")
    table.add_column("ID", style="cyan")
    table.add_column("Provider", style="magenta")
    table.add_column("Date", style="green")
    table.add_column("Cloud %", style="yellow")
    table.add_column("Collection", style="blue")

    for r in results[:50]:
        table.add_row(
            r.id,
            r.provider.value,
            r.acquisition_date.strftime("%Y-%m-%d"),
            f"{r.cloud_cover_pct:.1f}" if r.cloud_cover_pct else "N/A",
            r.collection,
        )

    console.print(table)

    if output:
        output_path = Path(output)
        data = [
            {
                "id": r.id,
                "provider": r.provider.value,
                "collection": r.collection,
                "date": r.acquisition_date.isoformat(),
                "cloud_cover": r.cloud_cover_pct,
                "bbox": r.bbox,
                "assets": [{"name": a.name, "url": a.url} for a in r.assets],
            }
            for r in results
        ]
        with open(output_path, "w") as f:
            json.dump(data, f, indent=2)
        console.print(f"[green]Results saved to: {output_path}[/green]")


@app.command()
def download(
    input_file: str = typer.Argument(..., help="JSON file with search results"),
    output: str = typer.Option(
        "./data/sen-isp/raw", "--output", "-o", help="Output directory"
    ),
    parallel: int = typer.Option(3, "--parallel", "-j", help="Parallel downloads"),
):
    """Download search results from a JSON file."""
    input_path = Path(input_file)
    if not input_path.exists():
        console.print(f"[red]Error: File not found: {input_path}[/red]")
        raise typer.Exit(1)

    with open(input_path) as f:
        data = json.load(f)

    from sen_isp.core.models import DataAsset, ProviderName, SearchResult

    results = []
    for item in data:
        assets = [
            DataAsset(url=a["url"], name=a["name"])
            for a in item.get("assets", [])
        ]
        results.append(
            SearchResult(
                id=item["id"],
                provider=ProviderName(item["provider"]),
                collection=item["collection"],
                acquisition_date=__import__("datetime").datetime.fromisoformat(item["date"]),
                cloud_cover_pct=item.get("cloud_cover"),
                bbox=tuple(item["bbox"]) if item.get("bbox") else None,
                assets=assets,
            )
        )

    with console.status("Downloading..."):
        paths = gf.download(results, output=output, parallel=parallel)

    success = sum(1 for p in paths if p is not None)
    console.print(f"[green]Downloaded {success}/{len(results)} files to {output}[/green]")


@app.command()
def coverage(
    station_name: str = typer.Option(None, "--station", "-s", help="Ground station name"),
    lat: float = typer.Option(None, "--lat", help="Station latitude"),
    lon: float = typer.Option(None, "--lon", help="Station longitude"),
    providers: list[str] = typer.Option(
        ["copernicus", "usgs"], "--providers", "-p", help="Providers to search"
    ),
    start_date: str = typer.Option(None, "--start", help="Start date"),
    end_date: str = typer.Option(None, "--end", help="End date"),
    cloud_max: float = typer.Option(25.0, "--cloud-max", help="Max cloud cover %"),
):
    """Analyze satellite coverage for a ground station."""
    from sen_isp.config.settings import GroundStation

    if lat is not None and lon is not None:
        station = GroundStation(
            name=station_name or f"Station({lat:.3f},{lon:.3f})",
            latitude=lat,
            longitude=lon,
        )
    else:
        console.print("[red]Error: Provide --lat and --lon[/red]")
        raise typer.Exit(1)

    with console.status("Analyzing coverage..."):
        reports = gf.coverage(
            ground_station=station,
            providers=providers,
            start_date=start_date,
            end_date=end_date,
            cloud_cover_max=cloud_max,
        )

    for report in reports:
        table = Table(title=f"Coverage: {report.ground_station_name}")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")

        table.add_row("Available Scenes", str(report.available_scenes))
        table.add_row("Avg Cloud Cover", f"{report.avg_cloud_cover:.1f}%" if report.avg_cloud_cover else "N/A")
        table.add_row("Date Range", f"{report.date_range_start} to {report.date_range_end}")
        table.add_row("Providers", ", ".join(report.providers))

        console.print(table)

        if report.recommendations:
            console.print("[bold]Recommendations:[/bold]")
            for rec in report.recommendations:
                console.print(f"  - {rec}")


@app.command()
def pipeline(
    config: str = typer.Argument(..., help="Pipeline YAML file"),
):
    """Run a monitoring pipeline from YAML config."""
    from sen_isp.pipeline.runner import MonitoringPipeline

    with console.status("Running pipeline..."):
        pipe = MonitoringPipeline.from_yaml(config)
        results = pipe.execute(gf)

    console.print(f"[bold]Pipeline:[/bold] {results['pipeline']}")
    console.print(f"[bold]Success:[/bold] {'Yes' if results['success'] else 'No'}")
    console.print(f"[bold]Started:[/bold] {results['started']}")
    console.print(f"[bold]Finished:[/bold] {results['finished']}")
    console.print()

    table = Table(title="Pipeline Steps")
    table.add_column("Step", style="cyan")
    table.add_column("Action", style="magenta")
    table.add_column("Status", style="green")

    for step in results["steps"]:
        status = step.get("status", "unknown")
        if status == "error":
            status = f"[red]{status}[/red]"
        table.add_row(step["name"], step["action"], status)

    console.print(table)


@app.command()
def auth(
    provider: str = typer.Argument(..., help="Provider name (copernicus, usgs)"),
    username: str = typer.Option(..., "--username", "-u", help="Username"),
    password: str = typer.Option(..., "--password", "-p", help="Password"),
):
    """Add credentials for a provider."""
    gf.add_credentials(provider, username=username, password=password)
    console.print(f"[green]Credentials added for: {provider}[/green]")


if __name__ == "__main__":
    app()
