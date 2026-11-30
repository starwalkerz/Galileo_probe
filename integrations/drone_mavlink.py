
"""Basic MAVLink telemetry adapter.

Optional dependency:
    pip install "galileo-probe[drone]"

Supported messages:
    GPS_RAW_INT
    GLOBAL_POSITION_INT

Telemetry translation only.

This module does not control aircraft, authenticate GNSS,
validate HAS corrections, or guarantee positioning accuracy.
"""

from __future__ import annotations

from typing import Any


def _coordinate(value: Any, scale: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric")

    return float(value) / scale


def gps_raw_int_to_observation(
    message: Any,
) -> dict[str, Any]:
    """Translate MAVLink GPS_RAW_INT.

    Coordinates are converted from degrees multiplied by 1e7.

    Altitude is the MAVLink altitude above mean sea level,
    converted from millimetres to metres.

    eph and epv are preserved as dilution-of-precision values.
    They are not converted into metre accuracy estimates.
    """

    result: dict[str, Any] = {
        "latitude_deg": _coordinate(
            message.lat,
            1e7,
            "latitude",
        ),
        "longitude_deg": _coordinate(
            message.lon,
            1e7,
            "longitude",
        ),
        "altitude_m": _coordinate(
            message.alt,
            1000.0,
            "altitude",
        ),
        "altitude_reference": "MSL",
        "altitude_source": "GPS_RAW_INT",
        "source_message": "GPS_RAW_INT",
    }

    if hasattr(message, "eph"):
        result["hdop_reported"] = message.eph

    if hasattr(message, "epv"):
        result["vdop_reported"] = message.epv

    if hasattr(message, "fix_type"):
        result["gps_fix_type"] = message.fix_type

    if hasattr(message, "satellites_visible"):
        result["satellites_visible"] = message.satellites_visible

    if hasattr(message, "time_usec"):
        result["time_usec"] = message.time_usec

    return result


def global_position_int_to_observation(
    message: Any,
) -> dict[str, Any]:
    """Translate MAVLink GLOBAL_POSITION_INT.

    Absolute altitude is above mean sea level.
    Relative altitude is relative to the autopilot home reference.

    This message does not provide independently established
    horizontal or vertical accuracy.
    """

    result: dict[str, Any] = {
        "latitude_deg": _coordinate(
            message.lat,
            1e7,
            "latitude",
        ),
        "longitude_deg": _coordinate(
            message.lon,
            1e7,
            "longitude",
        ),
        "altitude_m": _coordinate(
            message.alt,
            1000.0,
            "altitude",
        ),
        "altitude_reference": "MSL",
        "altitude_source": "GLOBAL_POSITION_INT",
        "relative_altitude_m": _coordinate(
            message.relative_alt,
            1000.0,
            "relative_altitude",
        ),
        "relative_altitude_reference": "HOME",
        "source_message": "GLOBAL_POSITION_INT",
    }

    for field in ("vx", "vy", "vz"):
        if hasattr(message, field):
            result[f"{field}_cm_s"] = getattr(message, field)

    return result


def connect_mavlink(
    connection_string: str,
    *,
    baud: int = 57600,
) -> Any:
    """Open a MAVLink connection.

    pymavlink is imported only when this function is invoked.
    """

    try:
        from pymavlink import mavutil
    except ImportError as exc:
        raise RuntimeError(
            'Install the optional dependency: pip install "galileo-probe[drone]"'
        ) from exc

    return mavutil.mavlink_connection(
        connection_string,
        baud=baud,
    )


def read_observations(
    connection: Any,
    *,
    max_messages: int = 10,
) -> list[dict[str, Any]]:
    """Read a bounded number of supported MAVLink messages."""

    if max_messages < 1:
        raise ValueError("max_messages must be >= 1")

    observations: list[dict[str, Any]] = []

    for _ in range(max_messages):
        message = connection.recv_match(
            type=[
                "GPS_RAW_INT",
                "GLOBAL_POSITION_INT",
            ],
            blocking=True,
        )

        if message is None:
            break

        message_type = message.get_type()

        if message_type == "GPS_RAW_INT":
            observations.append(
                gps_raw_int_to_observation(message)
            )

        elif message_type == "GLOBAL_POSITION_INT":
            observations.append(
                global_position_int_to_observation(message)
            )

    return observations
