
"""Stdlib-only validation and manifest construction for field geolocation.

This module does not decode Galileo HAS, perform PPP, or promise a particular
positioning accuracy. It validates and records solutions supplied by an
external receiver/decoder.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime, timezone
from typing import Any, Mapping

SCHEMA_NAME = "galileo-probe.ground_truth"
SCHEMA_VERSION = "1.0.0"
CORRECTION_SOURCES = frozenset({"has_e6b", "has_idd_ntrip", "ppk_rinex"})


class ValidationError(ValueError):
    """Raised when a position solution cannot satisfy the output contract."""


def _finite_number(name: str, value: Any, *, minimum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValidationError(f"{name} must be a number")
    result = float(value)
    if not math.isfinite(result):
        raise ValidationError(f"{name} must be finite")
    if minimum is not None and result < minimum:
        raise ValidationError(f"{name} must be >= {minimum}")
    return result


def _utc_timestamp(value: str) -> str:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValidationError("timestamp must be ISO-8601") from exc
    if parsed.tzinfo is None:
        raise ValidationError("timestamp must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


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

    Accuracy values are reported bounds/estimates from the upstream solution;
    they are not independently certified by this package.
    """
    lat = _finite_number("latitude_deg", latitude_deg)
    lon = _finite_number("longitude_deg", longitude_deg)
    if not -90.0 <= lat <= 90.0:
        raise ValidationError("latitude_deg must be within [-90, 90]")
    if not -180.0 <= lon <= 180.0:
        raise ValidationError("longitude_deg must be within [-180, 180]")
    if correction_source not in CORRECTION_SOURCES:
        raise ValidationError(f"correction_source must be one of {sorted(CORRECTION_SOURCES)}")
    if not isinstance(osnma_authenticated, bool):
        raise ValidationError("osnma_authenticated must be boolean")
    if not horizontal_datum:
        raise ValidationError("horizontal_datum must be non-empty")

    position: dict[str, Any] = {
        "latitude_deg": lat,
        "longitude_deg": lon,
        "horizontal_datum": horizontal_datum,
    }
    if ellipsoid_height_m is not None:
        position["ellipsoid_height_m"] = _finite_number("ellipsoid_height_m", ellipsoid_height_m)
    if geoid_height_m is not None:
        position["geoid_height_m"] = _finite_number("geoid_height_m", geoid_height_m)
    if vertical_datum is not None:
        position["vertical_datum"] = vertical_datum

    manifest: dict[str, Any] = {
        "schema": SCHEMA_NAME,
        "schema_version": SCHEMA_VERSION,
        "timestamp_utc": _utc_timestamp(timestamp),
        "position": position,
        "accuracy": {
            "h_acc_m": _finite_number("h_acc_m", h_acc_m, minimum=0.0),
            "v_acc_m": _finite_number("v_acc_m", v_acc_m, minimum=0.0),
        },
        "correction_source": correction_source,
        "osnma": {
            "osnma_authenticated": osnma_authenticated,
            "status": osnma_status,
        },
        "camera_trigger": dict(camera_trigger) if camera_trigger is not None else None,
        "geo_probe_grid_alignment": (
            dict(geo_probe_grid_alignment) if geo_probe_grid_alignment is not None else None
        ),
        "receiver_provenance": dict(receiver_provenance) if receiver_provenance is not None else None,
    }
    serialize_manifest(manifest)
    return manifest


def serialize_manifest(manifest: Mapping[str, Any]) -> str:
    """Serialize a manifest deterministically; reject non-standard JSON numbers."""
    return json.dumps(
        manifest,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="galileo-probe",
        description="Validate and serialize a Galileo HAS ground-truth manifest.",
    )
    parser.add_argument("--version", action="version", version="galileo-probe 0.1.0")
    parser.add_argument("--example", action="store_true", help="print a minimal example manifest")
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
