<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Aerospace Simulation Foundation

**Version 1.0.0** - Theoretical Rocket & Antigravity Propulsion Models

---

## ⚠️ IMPORTANT DISCLAIMER

This framework contains **theoretical models for exotic/antigravity propulsion** that **violate established physics**. These are included solely for:

- Educational purposes
- Science fiction worldbuilding
- Theoretical research exploration
- NOT for practical engineering applications

**No real antigravity technology exists.** The antigravity modules are speculative constructs.

---

## Features

### Core Modules

| Module | Description |
|--------|-------------|
| `physics.foundations` | Vector math, gravity models, propulsion types |
| `core.config` | Celestial bodies, rocket configs, simulation parameters |
| `propulsion.trajectory` | RK4 trajectory simulator, state vectors |
| `orbits.orbital_mechanics` | Keplerian orbits, Hohmann transfers, Lambert targeting |
| `control.guidance` | PID controllers, guidance algorithms |
| `propulsion.exotic_physics` | **Theoretical antigravity/spacetime models** |
| `visualization.schematics` | ASCII diagrams, documentation generation |

---

## Installation

```bash
cd /path/to/aerospace-simulation-foundation

# Run main demonstration
python3 main.py

# Or import as module
python3 -c "
import sys
sys.path.insert(0, '/home/livings/aerospace-simulation-foundation')
from physics.foundations import Vector3D
from core.config import CelestialBody
print('Ready for simulation work')
"
```

---

## Quick Examples

### Basic Trajectory Simulation

```python
from physics.foundations import Vector3D
from core.config import CelestialBody
from propulsion.trajectory import TrajectorySimulator, StateVector

# Setup simulation
sim = TrajectorySimulator()
earth = CelestialBody.earth()
sim.add_celestial_body(earth)

# Initial state (LEO)
initial = StateVector(
    position=Vector3D(earth.radius + 400000, 0, 0),
    velocity=Vector3D(0, 7700, 0),
    mass=8000,
    fuel=7000
)

# Run simulation
states = sim.simulate(initial, duration=100)
```

### Orbital Transfer Calculation

```python
from orbits.orbital_mechanics import Orbit, calculate_hohmann_transfer

# Create LEO orbit
leo = Orbit(
    semi_major_axis=7000000,
    eccentricity=0.01,
    central_body_mass=5.972e24,
    central_body_radius=6371000
)

# Calculate transfer to geostationary
burn1, burn2, transfer = calculate_hohmann_transfer(leo, 42164000)
print(f"ΔV required: {burn1.delta_v + burn2.delta_v:.0f} m/s")
```

### Antigravity Theoretical Model (Speculative!)

```python
from propulsion.exotic_physics import AntigravityFieldConfiguration

# Configure theoretical antigravity field
field = AntigravityFieldConfiguration(
    field_strength=0.85,  # 85% gravity reduction
    energy_density=1e15,  # J/m³ (highly speculative)
    confinement_radius=10.0,
    power_source="technical",
    stability=0.3
)

# Effects on vehicle
vehicle_mass = 10000  # kg
effective_weight = field.effective_mass_reduction(vehicle_mass)
thrust_available = field.thrust_available(vehicle_mass)

print(f"Effective weight: {effective_weight:.0f} N")
print(f"Available thrust: {thrust_available/9.81:.0f} kg-force")
```

---

## Project Structure

```
aerospace-simulation-foundation/
├── core/
│   ├── __init__.py
│   └── config.py              # Constants and data classes
├── physics/
│   └── foundations.py         # Vector math, physics models
├── propulsion/
│   ├── trajectory.py          # Trajectory engine
│   └── exotic_physics.py      # Antigravity models
├── orbits/
│   └── orbital_mechanics.py   # Orbital calculations
├── control/
│   └── guidance.py            # Guidance algorithms
├── visualization/
│   └── schematics.py          # Diagrams
├── docs/
│   └── README.md              # Documentation
├── main.py                    # Entry point
└── README.md                  # This file
```

---

## Theoretical Physics Notes

### Antigravity Model Basis

The exotic propulsion module explores several speculative concepts:

1. **Gravitational Coupling**: Field that couples to gravitational interaction
2. **Negative Energy Density**: Requirements for exotic matter effects
3. **Spacetime Warping**: Concept inspired by Alcubierre drive theory
4. **Casimir Effect**: Vacuum energy exploitation (extreme theoretical limits)

### Reality Check

Current physics shows:
- No known mechanism for antigravity
- Conservation of energy/momentum must be preserved
- Quantum field theory forbids negative mass energy
- Even if exotic fields existed, they'd require impossible energy densities

---

## Development

This is a simulation/educational tool, not a real propulsion system designer.

```bash
# Run main demo
python3 main.py

# Validate individual modules
python3 -c "import core.config as c; print('OK')"
```

---

## License

Educational/Research Use Only - Not for real spacecraft design.

---

## Credits

Created as theoretical aerospace simulation framework for educational exploration of orbital mechanics and speculative propulsion concepts.