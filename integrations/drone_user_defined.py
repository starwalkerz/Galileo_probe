
"""Vendor-neutral drone telemetry adapter.

No mandatory dependencies.
No vendor SDK.
No arbitrary code execution.

The adapter translates external telemetry into normalized records.
It does not build or authenticate ground-truth manifests.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping


@dataclass(frozen=True)
class DroneFieldMapping:
    """Map external telemetry keys to normalized observation fields."""

    latitude: str = "latitude"
    longitude: str = "longitude"

    altitude: str | None = "altitude_m"
    timestamp: str | None = "timestamp"

    horizontal_accuracy: str | None = "h_acc_m"
    vertical_accuracy: str | None = "v_acc_m"

    camera_trigger: str | None = "camera_trigger"
    receiver: str | None = "receiver"

    correction_source: str | None = "correction_source"
    osnma_status: str | None = "osnma_status"


def _get_field(
    telemetry: Mapping[str, Any],
    field_name: str | None,
) -> Any:
    if field_name is None:
        return None

    return telemetry.get(field_name)


def adapt_drone_observation(
    telemetry: Mapping[str, Any],
    mapping: DroneFieldMapping | None = None,
) -> dict[str, Any]:
    """Convert one external drone telemetry observation.

    Returned values preserve their external provenance.

    No correction source, accuracy, datum, or authentication claim
    is inferred when the input does not provide it.
    """

    if not isinstance(telemetry, Mapping):
        raise TypeError("telemetry must be a mapping")

    if mapping is None:
        mapping = DroneFieldMapping()

    latitude = _get_field(
        telemetry,
        mapping.latitude,
    )

    longitude = _get_field(
        telemetry,
        mapping.longitude,
    )

    if latitude is None or longitude is None:
        raise ValueError(
            "Telemetry must include latitude and longitude."
        )

    observation: dict[str, Any] = {
        "latitude_deg": latitude,
        "longitude_deg": longitude,
        "source": "external_drone_telemetry",
    }

    optional_fields = {
        "altitude_m": mapping.altitude,
        "timestamp": mapping.timestamp,
        "reported_h_acc_m": mapping.horizontal_accuracy,
        "reported_v_acc_m": mapping.vertical_accuracy,
        "camera_trigger": mapping.camera_trigger,
        "receiver": mapping.receiver,
        "correction_source": mapping.correction_source,
        "osnma_status": mapping.osnma_status,
    }

    for output_name, input_name in optional_fields.items():
        value = _get_field(
            telemetry,
            input_name,
        )

        if value is not None:
            observation[output_name] = value

    return observation
