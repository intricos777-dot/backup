# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Noise Modeling for Urban VTOL Operations
Implements noise prediction, propagation, and community impact assessment
"""

import math
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from enum import Enum
import sys
sys.path.insert(0, '/home/livings/aerospace-simulation-foundation')

from physics.foundations import Vector3D


class NoiseSourceType(Enum):
    """Types of noise sources on VTOL aircraft"""
    MAIN_ROTOR = "main_rotor"           # Main lift rotors
    TAIL_ROTOR = "tail_rotor"           # Tail rotor / anti-torque
    PROPELLER = "propeller"             # Forward flight propellers
    DUCTED_FAN = "ducted_fan"           # Ducted fans
    TILTROTOR = "tiltrotor"             # Tiltrotor in various modes
    JET = "jet"                         # Jet exhaust (vectored thrust)
    ELECTRIC_MOTOR = "electric_motor"   # Motor whine
    AIRFRAME = "airframe"               # Aerodynamic noise
    GEARBOX = "gearbox"                 # Gearbox whine


class NoiseMetric(Enum):
    """Noise metrics for assessment"""
    SEL = "sel"           # Sound Exposure Level (dBA)
    LAEQ = "laeq"         # Equivalent Continuous Sound Level (dBA)
    LMAX = "lmax"         # Maximum Sound Level (dBA)
    LDAY = "lday"         # Daytime Average (dBA)
    LNIGHT = "lnight"     # Nighttime Average (dBA)
    DNL = "dnl"           # Day-Night Average (dBA)
    CNEL = "cnel"         # Community Noise Equivalent Level (dBA)
    N_CONTOUR = "n_contour"  # Number of events above threshold


@dataclass
class RotorNoiseParams:
    """Rotor/propeller noise parameters"""
    rotor_type: NoiseSourceType
    diameter: float  # m
    blades: int
    chord: float  # m
    tip_speed: float  # m/s
    disk_loading: float  # N/m²
    thrust_coefficient: float
    advance_ratio: float = 0.0
    
    # Empirical coefficients (from NASA/FAA models)
    thickness_noise_coeff: float = 1.0
    loading_noise_coeff: float = 1.0
    broadband_coeff: float = 1.0
    tonal_coeff: float = 1.0


@dataclass
class AtmosphericConditions:
    """Atmospheric conditions for noise propagation"""
    temperature: float = 20.0  # °C
    humidity: float = 70.0  # %
    pressure: float = 101325.0  # Pa
    wind_speed: float = 0.0  # m/s
    wind_direction: float = 0.0  # degrees
    temperature_gradient: float = -0.0065  # K/m
    
    def speed_of_sound(self) -> float:
        return 331.3 + 0.606 * self.temperature
    
    def density(self) -> float:
        return self.pressure / (287.058 * (self.temperature + 273.15))


@dataclass
class TerrainProfile:
    """Ground terrain profile for noise propagation"""
    ground_impedance: float = 200.0  # Rayls (typical grass/soil)
    roughness: float = 0.05  # m
    vegetation_height: float = 0.0  # m
    building_density: float = 0.0  # 0-1
    building_height: float = 10.0  # m
    
    def reflection_coefficient(self, angle: float, frequency: float) -> complex:
        """Ground reflection coefficient (simplified)"""
        # Simplified Delany-Bazley model
        rho = self.ground_impedance
        k = 2 * math.pi * frequency / 340.0
        # Normal incidence approximation
        return (rho * math.cos(angle) - 1) / (rho * math.cos(angle) + 1)


class RotorNoiseModel:
    """
    Rotor noise prediction based on semi-empirical models
    Combines thickness noise, loading noise, and broadband noise
    """
    
    def __init__(self, params: RotorNoiseParams):
        self.params = params
    
    def thickness_noise_spl(self, distance: float, angle: float, 
                            rpm: float, mach_tip: float) -> float:
        """
        Rotor thickness noise (displacement effect)
        Based on Farassat's formulation / Lowson's model
        """
        if mach_tip <= 0:
            return 0.0
        
        # Thickness noise scales with M_tip^3 * (chord/diameter) * blades
        M = mach_tip
        B = self.params.blades
        c_over_D = self.params.chord / self.params.diameter
        
        # Directivity factor
        theta = angle  # Angle from rotor plane
        directivity = (math.sin(theta)**2) / (1 - M * math.cos(theta))**2
        
        # Distance attenuation (spherical spreading)
        dist_factor = 1.0 / distance if distance > 1 else 1.0
        
        # RPM scaling
        rpm_factor = (rpm / 1000)**2
        
        # Empirical base level (dBA at 100m for reference rotor)
        base_spl = 80.0 + 20 * math.log10(M) + 10 * math.log10(B) + 10 * math.log10(c_over_D)
        
        spl = base_spl + 10 * math.log10(directivity + 0.01) - 20 * math.log10(distance / 100)
        spl += 20 * math.log10(rpm_factor)
        
        return max(0, spl * self.params.thickness_noise_coeff)
    
    def loading_noise_spl(self, distance: float, angle: float,
                          rpm: float, thrust: float, mach_tip: float) -> float:
        """
        Rotor loading noise (thrust/force effect)
        """
        if mach_tip <= 0 or thrust <= 0:
            return 0.0
        
        M = mach_tip
        B = self.params.blades
        
        # Loading noise scales with thrust^2
        thrust_factor = (thrust / 1000)**2
        
        # Directivity - peaked in plane of rotor
        theta = angle
        directivity = (math.cos(theta)**2) / (1 - M * math.cos(theta))**3
        
        # Distance attenuation
        dist_factor = 1.0 / distance if distance > 1 else 1.0
        
        # Base level
        base_spl = 75.0 + 20 * math.log10(M) + 10 * math.log10(B)
        
        spl = base_spl + 10 * math.log10(directivity + 0.01) - 20 * math.log10(distance / 100)
        spl += 10 * math.log10(thrust_factor)
        
        return max(0, spl * self.params.loading_noise_coeff)
    
    def broadband_noise_spl(self, distance: float, rpm: float, 
                            mach_tip: float) -> float:
        """
        Broadband (turbulent) noise
        """
        if mach_tip <= 0:
            return 0.0
        
        M = mach_tip
        B = self.params.blades
        
        # Broadband scales with M^5
        mach_factor = M**5
        
        # Omnidirectional (simplified)
        directivity = 1.0
        
        base_spl = 70.0 + 10 * math.log10(B)
        
        spl = base_spl + 10 * math.log10(directivity) - 20 * math.log10(distance / 100)
        spl += 50 * math.log10(mach_factor + 0.001)
        spl += 20 * math.log10(rpm / 1000)
        
        return max(0, spl * self.params.broadband_coeff)
    
    def tonal_noise_spl(self, distance: float, rpm: float, 
                        harmonic: int = 1) -> float:
        """
        Tonal noise at blade passage frequency harmonics
        BPF = blades * RPM / 60
        """
        bpf = self.params.blades * rpm / 60.0
        freq = bpf * harmonic
        
        if freq < 20 or freq > 20000:
            return 0.0
        
        # Tonal noise decreases with harmonic number
        harmonic_factor = 1.0 / harmonic**1.5
        
        # A-weighting correction
        a_weight = self._a_weighting(freq)
        
        base_spl = 85.0 - 20 * math.log10(distance / 100)
        
        spl = base_spl + a_weight + 20 * math.log10(harmonic_factor)
        
        return max(0, spl * self.params.tonal_coeff)
    
    def total_noise_spl(self, distance: float, angle: float,
                        rpm: float, thrust: float = None) -> float:
        """Total rotor noise at given position"""
        if rpm <= 0:
            return 0.0
        
        mach_tip = self.params.tip_speed * (rpm / self.params.max_rpm) / 340.0 if self.params.max_rpm > 0 else 0
        
        if thrust is None:
            # Estimate thrust from rpm
            thrust = self.params.disk_loading * math.pi * (self.params.diameter/2)**2 * (rpm / self.params.max_rpm)**2
        
        # Sum noise components (energy addition)
        spls = [
            self.thickness_noise_spl(distance, angle, rpm, mach_tip),
            self.loading_noise_spl(distance, angle, rpm, thrust, mach_tip),
            self.broadband_noise_spl(distance, rpm, mach_tip)
        ]
        
        # Add tonal components (first 3 harmonics)
        for h in range(1, 4):
            spls.append(self.tonal_noise_spl(distance, rpm, h))
        
        # Energy sum
        total_energy = sum(10**(spl/10) for spl in spls if spl > 0)
        if total_energy <= 0:
            return 0.0
        
        return 10 * math.log10(total_energy)
    
    def _a_weighting(self, freq: float) -> float:
        """A-weighting correction for frequency"""
        if freq <= 0:
            return 0.0
        
        f = freq
        # IEC 61672 A-weighting formula
        num = 12200**2 * f**4
        den = (f**2 + 20.6**2) * math.sqrt((f**2 + 107.7**2) * (f**2 + 737.9**2)) * (f**2 + 12200**2)
        return 20 * math.log10(num / den) + 2.0


class DuctedFanNoiseModel:
    """Noise model for ducted fans (e.g., Lilium Jet)"""
    
    def __init__(self, diameter: float, blades: int, duct_length: float,
                 tip_clearance: float = 0.001):
        self.diameter = diameter
        self.blades = blades
        self.duct_length = duct_length
        self.tip_clearance = tip_clearance
    
    def noise_spl(self, distance: float, rpm: float, thrust: float,
                  angle: float = 0) -> float:
        """Ducted fan noise - reduced tip noise, increased tonal"""
        if rpm <= 0:
            return 0.0
        
        tip_speed = rpm / 60 * math.pi * self.diameter
        mach_tip = tip_speed / 340.0
        
        # Duct reduces tip noise but increases tonal at BPF
        # Simplified model based on NASA ducted fan data
        
        # Broadband reduction due to duct
        broadband_reduction = -10.0  # dB
        
        # Tonal increase at BPF
        bpf = self.blades * rpm / 60.0
        tonal_boost = 5.0  # dB
        
        # Base noise (similar to open rotor but modified)
        base_spl = 75.0 + 20 * math.log10(mach_tip + 0.01) + 10 * math.log10(self.blades)
        base_spl += 10 * math.log10(thrust / 1000) if thrust > 0 else 0
        
        # Directivity - ducted fans more directional
        # Peak noise at duct exit angle
        directivity = math.cos(angle)**2 + 0.1
        
        spl = base_spl + broadband_reduction + tonal_boost
        spl += 10 * math.log10(directivity)
        spl -= 20 * math.log10(distance / 100)
        spl += 20 * math.log10(rpm / 1000)
        
        return max(0, spl)


class JetNoiseModel:
    """Noise model for jet/vectored thrust (e.g., Lilium, Vectored Thrust)"""
    
    def __init__(self, nozzle_diameter: float, nozzle_pressure_ratio: float):
        self.nozzle_diameter = nozzle_diameter
        self.npr = nozzle_pressure_ratio
    
    def noise_spl(self, distance: float, thrust: float, 
                  angle: float = 0, temperature: float = 800) -> float:
        """Jet noise prediction (simplified Stone model)"""
        if thrust <= 0:
            return 0.0
        
        # Jet velocity from thrust
        rho = 1.225
        A = math.pi * (self.nozzle_diameter/2)**2
        v_jet = math.sqrt(2 * thrust / (rho * A))
        mach_jet = v_jet / 340.0
        
        # Jet noise scales with M^8 (subsonic) or M^3 (supersonic)
        if mach_jet < 1:
            mach_factor = mach_jet**8
        else:
            mach_factor = mach_jet**3
        
        # Directivity - peak at ~30° from jet axis
        theta = abs(angle - math.pi)  # Angle from downstream
        directivity = math.sin(theta)**2 * math.cos(theta)**2 + 0.01
        
        base_spl = 120.0 + 80 * math.log10(mach_jet + 0.01)
        
        spl = base_spl + 10 * math.log10(directivity) - 20 * math.log10(distance / 100)
        spl += 10 * math.log10(mach_factor)
        
        return max(0, spl)


class NoisePropagator:
    """
    Outdoor sound propagation model
    Includes geometric spreading, atmospheric absorption, ground effect, diffraction
    """
    
    def __init__(self, atmosphere: AtmosphericConditions = None,
                 terrain: TerrainProfile = None):
        self.atmosphere = atmosphere or AtmosphericConditions()
        self.terrain = terrain or TerrainProfile()
    
    def propagate(self, source_spl: float, distance: float, 
                  height_source: float, height_receiver: float,
                  frequency: float = 1000) -> float:
        """
        Propagate noise from source to receiver
        Returns SPL at receiver (dBA)
        """
        if distance <= 0:
            return source_spl
        
        spl = source_spl
        
        # 1. Geometric spreading (spherical)
        spl -= 20 * math.log10(distance)
        
        # 2. Atmospheric absorption
        abs_coeff = self._absorption_coefficient(frequency)
        spl -= abs_coeff * distance / 1000  # dB/km
        
        # 3. Ground effect
        ground_effect = self._ground_effect(distance, height_source, height_receiver, frequency)
        spl += ground_effect
        
        # 4. Diffraction (simplified - barrier attenuation)
        # Not implemented in detail
        
        # 5. Meteorological effects (wind, temperature gradient)
        met_effect = self._meteorological_effect(distance, height_source, height_receiver)
        spl += met_effect
        
        return max(0, spl)
    
    def _absorption_coefficient(self, freq: float) -> float:
        """Atmospheric absorption coefficient (dB/km) - ISO 9613-1 simplified"""
        # Simplified formula for 20°C, 70% humidity
        f = freq / 1000.0  # kHz
        # Approximate: 0.1 to 10 dB/km for 100Hz to 10kHz
        return 0.1 * f**1.5 + 0.01 * f**2
    
    def _ground_effect(self, distance: float, hs: float, hr: float, freq: float) -> float:
        """Ground reflection effect"""
        if distance < 1:
            return 0.0
        
        # Path difference between direct and reflected ray
        path_diff = math.sqrt(distance**2 + (hs + hr)**2) - math.sqrt(distance**2 + (hs - hr)**2)
        
        # Phase difference
        wavelength = 340.0 / freq
        phase_diff = 2 * math.pi * path_diff / wavelength
        
        # Ground reflection coefficient
        angle = math.atan2(hs + hr, distance)
        R = self.terrain.reflection_coefficient(angle, freq)
        
        # Interference
        interference = 20 * math.log10(abs(1 + R * complex(math.cos(phase_diff), math.sin(phase_diff))))
        
        return interference
    
    def _meteorological_effect(self, distance: float, hs: float, hr: float) -> float:
        """Wind and temperature gradient effects (simplified)"""
        if distance < 100:
            return 0.0
        
        # Wind refraction
        wind_effect = 0.0
        if self.atmosphere.wind_speed > 1.0:
            # Upwind vs downwind
            # Simplified: upwind reduces, downwind increases
            wind_effect = 0.01 * self.atmosphere.wind_speed * (distance / 1000)
        
        # Temperature gradient (inversion = more noise downwind)
        temp_effect = 0.0
        if self.atmosphere.temperature_gradient < -0.01:
            # Strong inversion - ducting
            temp_effect = 2.0 * (distance / 1000)
        
        return wind_effect + temp_effect


class CommunityNoiseAssessment:
    """
    Community noise impact assessment
    Implements FAA/ICAO/WHO guidelines for noise assessment
    """
    
    def __init__(self):
        self.receptors: List[Dict] = []  # Noise-sensitive receptors
        self.events: List[Dict] = []     # Noise events
    
    def add_receptor(self, name: str, position: Vector3D, 
                     receptor_type: str = "residential",
                     population: int = 100):
        """Add a noise-sensitive receptor"""
        self.receptors.append({
            'name': name,
            'position': position,
            'type': receptor_type,  # residential, school, hospital, park
            'population': population,
            'criteria': self._get_criteria(receptor_type)
        })
    
    def _get_criteria(self, receptor_type: str) -> Dict:
        """Get noise criteria for receptor type"""
        criteria = {
            'residential': {'day': 55, 'night': 45, 'dnl': 55},
            'school': {'day': 50, 'night': 40, 'dnl': 50},
            'hospital': {'day': 45, 'night': 40, 'dnl': 45},
            'park': {'day': 55, 'night': 50, 'dnl': 55},
            'commercial': {'day': 65, 'night': 60, 'dnl': 65}
        }
        return criteria.get(receptor_type, criteria['residential'])
    
    def add_event(self, source_position: Vector3D, noise_level: float,
                  duration: float, time_of_day: float,
                  source_type: str = "vtol"):
        """Add a noise event"""
        self.events.append({
            'source_position': source_position,
            'noise_level': noise_level,  # dBA at source reference
            'duration': duration,  # seconds
            'time_of_day': time_of_day,  # 0-24 hours
            'source_type': source_type
        })
    
    def compute_impact(self, propagator: NoisePropagator) -> Dict:
        """Compute noise impact at all receptors"""
        results = {
            'receptors': [],
            'exceedances': [],
            'population_exposed': 0,
            'dnl_contours': {}
        }
        
        for receptor in self.receptors:
            # Compute noise level at receptor from all events
            total_energy_day = 0.0
            total_energy_night = 0.0
            max_level = 0.0
            event_count = 0
            
            for event in self.events:
                dist = (event['source_position'] - receptor['position']).magnitude()
                if dist < 1:
                    dist = 1.0
                
                # Propagate
                spl = propagator.propagate(
                    event['noise_level'], dist,
                    event['source_position'].z, receptor['position'].z
                )
                
                # Time of day weighting
                hour = event['time_of_day']
                is_night = hour < 7 or hour > 22
                
                # Energy for this event
                energy = 10**(spl/10) * event['duration']
                
                if is_night:
                    total_energy_night += energy * 10  # 10x penalty for night
                else:
                    total_energy_day += energy
                
                max_level = max(max_level, spl)
                event_count += 1
            
            # Compute metrics
            total_energy = total_energy_day + total_energy_night
            total_duration = 24 * 3600  # 24 hours
            
            laeq_day = 10 * math.log10(total_energy_day / (15*3600)) if total_energy_day > 0 else 0
            laeq_night = 10 * math.log10(total_energy_night / (9*3600)) if total_energy_night > 0 else 0
            dnl = 10 * math.log10(total_energy / total_duration) if total_energy > 0 else 0
            
            # Check exceedances
            exceedances = []
            if laeq_day > receptor['criteria']['day']:
                exceedances.append({'metric': 'LAeq_day', 'value': laeq_day, 'limit': receptor['criteria']['day']})
            if laeq_night > receptor['criteria']['night']:
                exceedances.append({'metric': 'LAeq_night', 'value': laeq_night, 'limit': receptor['criteria']['night']})
            if dnl > receptor['criteria']['dnl']:
                exceedances.append({'metric': 'DNL', 'value': dnl, 'limit': receptor['criteria']['dnl']})
            
            results['receptors'].append({
                'name': receptor['name'],
                'type': receptor['type'],
                'population': receptor['population'],
                'LAeq_day': laeq_day,
                'LAeq_night': laeq_night,
                'Lmax': max_level,
                'DNL': dnl,
                'event_count': event_count,
                'exceedances': exceedances
            })
            
            if exceedances:
                results['exceedances'].extend([
                    {**exc, 'receptor': receptor['name']} for exc in exceedances
                ])
                results['population_exposed'] += receptor['population']
        
        return results


def create_vtol_noise_model(vehicle_type: str) -> Dict[NoiseSourceType, RotorNoiseModel]:
    """Create noise models for standard VTOL configurations"""
    models = {}
    
    if vehicle_type == "evtol":
        # 4 lift rotors + 1 pusher prop
        models[NoiseSourceType.MAIN_ROTOR] = RotorNoiseModel(RotorNoiseParams(
            rotor_type=NoiseSourceType.MAIN_ROTOR,
            diameter=1.2, blades=3, chord=0.16,
            tip_speed=200, disk_loading=400, thrust_coefficient=0.01
        ))
        models[NoiseSourceType.PROPELLER] = RotorNoiseModel(RotorNoiseParams(
            rotor_type=NoiseSourceType.PROPELLER,
            diameter=1.6, blades=5, chord=0.2,
            tip_speed=250, disk_loading=300, thrust_coefficient=0.012
        ))
    
    elif vehicle_type == "tiltrotor":
        # 2 large tiltrotors
        models[NoiseSourceType.TILTROTOR] = RotorNoiseModel(RotorNoiseParams(
            rotor_type=NoiseSourceType.TILTROTOR,
            diameter=3.8, blades=3, chord=0.25,
            tip_speed=250, disk_loading=400, thrust_coefficient=0.008
        ))
    
    elif vehicle_type == "ducted_fan":
        # 12 ducted fans
        models[NoiseSourceType.DUCTED_FAN] = RotorNoiseModel(RotorNoiseParams(
            rotor_type=NoiseSourceType.DUCTED_FAN,
            diameter=0.6, blades=7, chord=0.05,
            tip_speed=300, disk_loading=800, thrust_coefficient=0.015,
            thickness_noise_coeff=0.5,  # Duct reduces thickness noise
            loading_noise_coeff=0.8,
            broadband_coeff=0.7,
            tonal_coeff=1.5  # Duct increases tonal
        ))
    
    elif vehicle_type == "vectored_thrust":
        # 2 vectored jets + 2 roll control jets
        models[NoiseSourceType.JET] = RotorNoiseModel(RotorNoiseParams(
            rotor_type=NoiseSourceType.JET,
            diameter=0.5, blades=1, chord=0.1,
            tip_speed=500, disk_loading=2000, thrust_coefficient=0.02
        ))
    
    return models


def predict_mission_noise(states: List, vehicle_type: str,
                          receptors: List[Dict] = None) -> Dict:
    """Predict noise impact for a complete mission"""
    # Create noise models
    models = create_vtol_noise_model(vehicle_type)
    propagator = NoisePropagator()
    assessment = CommunityNoiseAssessment()
    
    # Add receptors
    if receptors:
        for r in receptors:
            assessment.add_receptor(r['name'], r['position'], r.get('type', 'residential'))
    
    # Add events from trajectory
    for state in states:
        if not hasattr(state, 'rotor_rpms') or not hasattr(state, 'position'):
            continue
        
        # Determine phase and select appropriate model
        phase = getattr(state, 'flight_phase', 'unknown')
        rpm_sum = sum(getattr(state, 'rotor_rpms', [0]))
        
        if rpm_sum == 0:
            continue
        
        # Estimate noise at reference distance
        ref_noise = 0.0
        for source_type, model in models.items():
            if source_type == NoiseSourceType.MAIN_ROTOR and 'hover' in str(phase).lower():
                for rpm in getattr(state, 'rotor_rpms', []):
                    ref_noise = max(ref_noise, model.total_noise_spl(100, math.pi/2, rpm))
            elif source_type == NoiseSourceType.PROPELLER and 'forward' in str(phase).lower():
                for rpm in getattr(state, 'rotor_rpms', []):
                    ref_noise = max(ref_noise, model.total_noise_spl(100, 0, rpm))
            elif source_type == NoiseSourceType.TILTROTOR:
                for rpm in getattr(state, 'rotor_rpms', []):
                    ref_noise = max(ref_noise, model.total_noise_spl(100, math.pi/4, rpm))
            elif source_type == NoiseSourceType.DUCTED_FAN:
                for rpm in getattr(state, 'rotor_rpms', []):
                    ref_noise = max(ref_noise, model.total_noise_spl(100, math.pi/4, rpm))
            elif source_type == NoiseSourceType.JET:
                for rpm in getattr(state, 'rotor_rpms', []):
                    ref_noise = max(ref_noise, model.total_noise_spl(100, math.pi, rpm))
        
        if ref_noise > 0:
            assessment.add_event(
                source_position=state.position,
                noise_level=ref_noise,
                duration=1.0,  # 1 second per state
                time_of_day=12.0  # Assume midday
            )
    
    return assessment.compute_impact(propagator)