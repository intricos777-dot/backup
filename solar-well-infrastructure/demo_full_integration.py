# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Full integrated demo: clean plastics + radiation sponge + Mars well + Mars base with thermal control."""
from __future__ import annotations

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "clean-plastics-sim"))

from core.engine import EngineConfig
from core.variables import Variable, ExperimentDesign
from core.experiments import run_experiment
from domains.materials import simulate as materials_simulate
from src.well import TippiWell, recommended_well, WellLifecycle
from src.deployment import MarsWellConfig
from src.materials.radiation_sponge import simulate as radiation_simulate
from src.materials.materials_integration import MaterialFormulation
from src.mars_base import MarsBase, MarsBaseModule, ThermalControlSystem
import numpy as np


def run_integrated_demo():
    # 1) Material formulation
    material_inputs = {
        "base_polymer": 0.8,
        "porosity": 0.45,
        "membrane_thickness": 0.35,
        "channel_density": 0.55,
        "trigger_sensitivity": 0.15,
        "salinity": 0.25,
        "temperature": -20.0,
        "uv_exposure": 0.7,
        "microbial_presence": 0.05,
    }
    rng = np.random.default_rng(42)
    material_outputs = materials_simulate(material_inputs, rng, steps=48)
    formulation = MaterialFormulation.from_sim_output("form_A", material_outputs)

    # 2) Radiation sponge
    sponge_inputs = {
        "mineral_fraction": 0.7,
        "alloy_density": 0.6,
        "porosity": 0.45,
        "surface_area_index": 0.8,
        "chemical_affinity": 0.7,
        "degradation_resistance": 0.8,
        "radiation_flux": 0.6,
        "temperature": 25.0,
    }
    sponge_outputs = radiation_simulate(sponge_inputs, rng, steps=50)
    sponge = type("Sponge", (), sponge_outputs)()

    # 3) Mars well
    well = TippiWell(diameter=6.0, depth=5.0, tilt_angle=0.55, material_id="form_A")
    mars = MarsWellConfig(base_diameter=6.0, base_depth=5.0, solar_irradiance_kwh_m2=5.9)
    lifecycle = WellLifecycle(well=well)
    lifecycle.set_material(formulation)
    lifecycle.set_radiation_shield(sponge)
    lifecycle.set_deployment(mars)
    well_life = lifecycle.full_simulation(rng, steps=24)

    # 4) Mars base with thermal control
    base = MarsBase()
    base.set_radiation_sponge(sponge)
    thermal = ThermalControlSystem(heating_capacity=0.5, cooling_capacity=0.5, efficiency=0.9)
    habitat = MarsBaseModule(length=12.0, diameter=5.0, wall_thickness=0.4, insulation_r=25.0, airtightness=0.98, thermal_mass=0.8)
    airlock = MarsBaseModule(length=4.0, diameter=3.0, wall_thickness=0.5, insulation_r=30.0, airtightness=0.99, thermal_mass=0.4)
    greenhouse = MarsBaseModule(length=8.0, diameter=4.0, wall_thickness=0.35, insulation_r=22.0, airtightness=0.95, thermal_mass=0.6)
    base.add_module(habitat)
    base.add_module(airlock)
    base.add_module(greenhouse)

    sim = base.simulate(rng, steps=120)
    for entry in sim["history"][:5]:
        control = thermal.regulate(entry["external_temp_c"], entry["avg_thermal_retention"], rng)
        entry.update(control)

    print("Well lifecycle aggregate:", {k: v for k, v in well_life.items() if k != "history"})
    print("Base aggregate:", {k: v for k, v in sim.items() if k != "history"})
    print("Sample thermal control entries:")
    for entry in sim["history"][:5]:
        print(entry)
    return well_life, sim


if __name__ == "__main__":
    run_integrated_demo()
