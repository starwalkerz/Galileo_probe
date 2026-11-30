"""Opt-in domain modules for Galileo Probe."""

from .user_defined import build_user_defined
from .canopy_agroforestry import build_canopy_agroforestry
from .boundary_cadastre import build_boundary_cadastre
from .hydrology_peatland import build_hydrology_peatland
from .soil_carbon_sampling import build_soil_carbon_sampling
from .infrastructure_energy import build_infrastructure_energy

__all__ = [
    "build_user_defined",
    "build_canopy_agroforestry",
    "build_boundary_cadastre",
    "build_hydrology_peatland",
    "build_soil_carbon_sampling",
    "build_infrastructure_energy",
]