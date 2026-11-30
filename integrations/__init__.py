
"""Optional external hardware and software integrations.

Integrations translate external observations and export positioning
metadata. They do not authenticate positioning solutions.
"""

from .drone_user_defined import (
    DroneFieldMapping,
    adapt_drone_observation,
)

from .drone_mavlink import (
    connect_mavlink,
    global_position_int_to_observation,
    gps_raw_int_to_observation,
    read_observations,
)

from .nodeodm import (
    NodeODMExportError,
    export_geo_txt,
    render_geo_txt,
)

__all__ = [
    "DroneFieldMapping",
    "adapt_drone_observation",
    "connect_mavlink",
    "gps_raw_int_to_observation",
    "global_position_int_to_observation",
    "read_observations",
    "NodeODMExportError",
    "export_geo_txt",
    "render_geo_txt",
]
