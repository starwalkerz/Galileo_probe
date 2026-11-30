
"""Stdlib-only validation and manifest construction for field geolocation.

Galileo Probe records externally supplied positioning solutions.

It does not decode Galileo HAS, perform PPP, authenticate OSNMA,
or guarantee positioning accuracy.

The core owns the ground-truth manifest contract, validation,
and deterministic JSON serialization.
"""

from __future__ import annotations

import argparse
import json
import math
import sys

from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any


SCHEMA_NAME = "galileo-probe.ground_truth"
SCHEMA_VERSION = "1.0.0"

CORRECTION_SOURCES = frozenset(
    {
        "has_e6b",
        "has_idd_ntrip",
        "ppk_rinex",
    }
)


class ValidationError(ValueError):
    """Raised when an input cannot satisfy the manifest contract."""


def _finite_number(
    name: str,
    value: Any,
    *,
    minimum: float | None = None,
) -> float:
    """Validate a finite numeric value without accepting booleans."""

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValidationError(f"{name} must be a number")

    try:
        result = float(value)
    except (OverflowError, ValueError):
        raise ValidationError(
            f"{name} is outside the supported numeric range"
        ) from None

    if not math.isfinite(result):
        raise ValidationError(f"{name} must be finite")

    if minimum is not None and result < minimum:
        raise ValidationError(f"{name} must be >= {minimum}")

    return result


def _non_empty_string(name: str, value: Any) -> str:
    """Validate and normalize a non-empty string."""

    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{name} must be a non-empty string")

    return value.strip()


def _utc_timestamp(value: str) -> str:
    """Normalize a timezone-aware ISO-8601 timestamp to UTC."""

    if not isinstance(value, str):
        raise ValidationError("timestamp must be a string")

    try:
        normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
        parsed = datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise ValidationError("timestamp must be ISO-8601") from exc

    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValidationError("timestamp must include a timezone")

    return (
        parsed.astimezone(timezone.utc)
        .isoformat()
        .replace("+00:00", "Z")
    )


def _optional_mapping(
    name: str,
    value: Mapping[str, Any] | None,
) -> dict[str, Any] | None:
    """Validate an optional JSON-compatible mapping."""

    if value is None:
        return None

    if not isinstance(value, Mapping):
        raise ValidationError(f"{name} must be a mapping")

    result = dict(value)

    try:
        json.dumps(result, allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValidationError(
            f"{name} must contain JSON-compatible values"
        ) from exc

    return result


def build_ground_truth_manifest(
    *,
    latitude_deg: float,
    longitude_deg: float,
    timestamp: str,
    h_acc_m: float,
    v_acc_m: float,
    correction_source: str,
    ellipsoid_height_m: float | None = None,
    geoid_height_m: float | None = None,
    horizontal_datum: str = "WGS84",
    vertical_datum: str | None = None,
    osnma_authenticated: bool = False,
    osnma_status: str = "not_checked",
    camera_trigger: Mapping[str, Any] | None = None,
    geo_probe_grid_alignment: Mapping[str, Any] | None = None,
    receiver_provenance: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a validated, JSON-compatible ground-truth manifest.

    Accuracy values are reported by the upstream solution. They are
    not independently measured or certified by Galileo Probe.

    OSNMA authentication is recorded as supplied. It is not verified
    by this function.

    The correction_source field identifies the processing or correction
    provenance. It does not independently establish that provenance.
    """

    lat = _finite_number("latitude_deg", latitude_deg)
    lon = _finite_number("longitude_deg", longitude_deg)

    if not -90.0 <= lat <= 90.0:
        raise ValidationError("latitude_deg must be within [-90, 90]")

    if not -180.0 <= lon <= 180.0:
        raise ValidationError("longitude_deg must be within [-180, 180]")

    if not isinstance(correction_source, str):
        raise ValidationError("correction_source must be a string")

    if correction_source not in CORRECTION_SOURCES:
        raise ValidationError(
            f"correction_source must be one of {sorted(CORRECTION_SOURCES)}"
        )

    if not isinstance(osnma_authenticated, bool):
        raise ValidationError("osnma_authenticated must be boolean")

    horizontal_datum = _non_empty_string(
        "horizontal_datum",
        horizontal_datum,
    )

    osnma_status = _non_empty_string(
        "osnma_status",
        osnma_status,
    )

    if osnma_authenticated and osnma_status == "not_checked":
        raise ValidationError(
            "osnma_authenticated cannot be true when osnma_status is 'not_checked'"
        )

    position: dict[str, Any] = {
        "latitude_deg": lat,
        "longitude_deg": lon,
        "horizontal_datum": horizontal_datum,
    }

    if ellipsoid_height_m is not None:
        position["ellipsoid_height_m"] = _finite_number(
            "ellipsoid_height_m",
            ellipsoid_height_m,
        )

    if geoid_height_m is not None:
        position["geoid_height_m"] = _finite_number(
            "geoid_height_m",
            geoid_height_m,
        )

    if vertical_datum is not None:
        position["vertical_datum"] = _non_empty_string(
            "vertical_datum",
            vertical_datum,
        )

    manifest: dict[str, Any] = {
        "schema": SCHEMA_NAME,
        "schema_version": SCHEMA_VERSION,
        "timestamp_utc": _utc_timestamp(timestamp),
        "position": position,
        "accuracy": {
            "h_acc_m": _finite_number(
                "h_acc_m",
                h_acc_m,
                minimum=0.0,
            ),
            "v_acc_m": _finite_number(
                "v_acc_m",
                v_acc_m,
                minimum=0.0,
            ),
        },
        "correction_source": correction_source,
        "osnma": {
            "osnma_authenticated": osnma_authenticated,
            "status": osnma_status,
        },
        "camera_trigger": _optional_mapping(
            "camera_trigger",
            camera_trigger,
        ),
        "geo_probe_grid_alignment": _optional_mapping(
            "geo_probe_grid_alignment",
            geo_probe_grid_alignment,
        ),
        "receiver_provenance": _optional_mapping(
            "receiver_provenance",
            receiver_provenance,
        ),
    }

    serialize_manifest(manifest)

    return manifest


def serialize_manifest(manifest: Mapping[str, Any]) -> str:
    """Serialize a manifest deterministically."""

    if not isinstance(manifest, Mapping):
        raise ValidationError("manifest must be a mapping")

    try:
        return json.dumps(
            manifest,
            ensure_ascii=False,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        )
    except (TypeError, ValueError) as exc:
        raise ValidationError(
            f"manifest is not valid JSON-compatible data: {exc}"
        ) from exc


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="galileo-probe",
        description=(
            "Validate and serialize a Galileo HAS ground-truth manifest."
        ),
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"galileo-probe {SCHEMA_VERSION}",
    )

    parser.add_argument(
        "--example",
        action="store_true",
        help="Print an example manifest.",
    )

    args = parser.parse_args()

    if args.example:
        example = build_ground_truth_manifest(
            latitude_deg=60.1699,
            longitude_deg=24.9384,
            timestamp=datetime.now(timezone.utc).isoformat(),
            h_acc_m=0.5,
            v_acc_m=1.0,
            correction_source="has_e6b",
            osnma_authenticated=False,
            osnma_status="not_checked",
        )
        print(serialize_manifest(example))

    else:
        parser.print_help()

    return 0


if __name__ == "__main__":
    sys.exit(main())
