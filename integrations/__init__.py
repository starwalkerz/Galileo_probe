
"""Optional external hardware and telemetry integrations.

Integrations translate external observations.
They do not authenticate positioning solutions.
"""

from .drone_user_defined import (
    DroneFieldMapping,
    adapt_drone_observation,
)

__all__ = [
    "DroneFieldMapping",
    "adapt_drone_observation",
]
