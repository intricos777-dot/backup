<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# SEN-ISP PyGeoFetch

Satellite data fetcher for the **Space Edge Network (SEN-ISP)** infrastructure. Built on top of [pygeofetch](https://github.com/EOCoreINT/pygeofetch), this package adapts unified satellite imagery access for ISP ground-station siting, coverage analysis, and monitoring pipelines.

## Why

SEN-ISP needs satellite imagery to:
- Analyze terrain for ground-station placement
- Map existing fiber/signal coverage against satellite footprints
- Monitor vegetation encroachment near ground infrastructure
- Track construction progress of new edge nodes

pygeofetch gives us the provider abstraction; SEN-ISP PyGeoFetch adds the ISP-specific workflows on top.

## Install

```bash
pip install -e ".[dev,all]"
```

## Quick Start

```python
from sen_isp import SENGeoFetch

gf = SENGeoFetch()

# Search Copernicus Sentinel-2 for imagery over a ground station
results = gf.search(
    providers=["copernicus"],
    bbox=(33.0, -25.0, 34.0, -24.0),  # Mbabane, eSwatini
    start_date="2025-01-01",
    cloud_cover_max=15,
)

# Download best candidates
gf.download(results[:3], output="./data/sen-isp/", parallel=3)

# Visualize coverage
from sen_isp.viz import SENCoverageMap
m = SENCoverageMap()
m.add_ground_station(-25.5, 33.5, label="Mbabane Edge Node")
m.add_satellite_footprint(results[0].footprint)
m.show()
```

## Providers

| Provider | Auth Required | Use Case |
|----------|---------------|----------|
| Copernicus (Sentinel-1/2/3) | Free (Copernicus Data Space) | Terrain, vegetation, SAR |
| USGS (Landsat, MODIS) | Free (EarthExplorer) | Historical coverage, land change |
| NASA Earthdata | Free (Earthdata Login) | DEM, atmospheric |
| OpenTopography | Free | High-res DEM for siting |

## Structure

```
sen_isp/
  core/        — SENGeoFetch engine, credentials, settings
  providers/   — Provider adapters (Copernicus, USGS, NASA, OpenTopography)
  coverage/    — Coverage analysis: footprints, terrain, signal propagation
  viz/         — SENCoverageMap, satellite footprint plotting
  pipeline/    — YAML monitoring pipelines (NDVI, change detection)
  cli/         — CLI entrypoint (sen-geofetch)
```

## Roadmap

- [x] Repo scaffold
- [ ] Provider layer (Copernicus, USGS)
- [ ] Coverage module (footprint analysis, terrain overlay)
- [ ] Viz module (coverage maps with ground station markers)
- [ ] Pipeline module (YAML monitoring)
- [ ] InSAR module (ground subsidence monitoring for edge nodes)
- [ ] CLI: `sen-geofetch search`, `sen-geofetch download`, `sen-geofetch coverage`

## License

MIT
