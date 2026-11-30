
"""Optional external hardware and software integrations."""

from .drone_user_defined import (
    DroneFieldMapping,
    adapt_drone_observation,
)

from .nodeodm import (
    NodeODMExportError,
    export_geo_txt,
    render_geo_txt,
)

__all__ = [
    "DroneFieldMapping",
    "adapt_drone_observation",
    "NodeODMExportError",
    "export_geo_txt",
    "render_geo_txt",
]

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
