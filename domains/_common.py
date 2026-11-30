"""
Shared primitives for Galileo Probe domain modules.

Domains remain opt-in and separate from the observation core.
This module validates structural compatibility and preserves
positioning provenance without interpreting scientific results.
"""

from __future__ import annotations

import math
from typing import Any, Mapping


MANIFEST_SCHEMA = "galileo-probe.ground_truth"
MANIFEST_VERSION = "1.0.0"

DOMAIN_SCHEMA = "galileo-probe.domain_payload"
DOMAIN_VERSION = "1.0.0"

GRID_KEYS = (
    "grid_id",
    "crs",
    "width",
    "height",
    "transform",
    "pixel_size",
)


def validate_manifest(manifest: Mapping[str, Any]) -> None:
    """Validate the minimum expected Galileo Probe manifest contract."""

    if not isinstance(manifest, Mapping):
        raise TypeError("manifest must be a mapping")

    if manifest.get("schema") != MANIFEST_SCHEMA:
        raise ValueError(
            f"Unexpected manifest schema: {manifest.get('schema')!r}"
        )

    if manifest.get("schema_version") != MANIFEST_VERSION:
        raise ValueError(
            f"Unsupported manifest version: "
            f"{manifest.get('schema_version')!r}"
        )

    observations = manifest.get("observations")

    if not isinstance(observations, list):
        raise ValueError("manifest observations must be a list")


def require_records(records: list[dict[str, Any]]) -> None:
    """Require a list of mapping-like observation records."""

    if not isinstance(records, list):
        raise TypeError("records must be a list")

    for index, record in enumerate(records):
        if not isinstance(record, Mapping):
            raise TypeError(
                f"Record {index} must be a mapping"
            )


def reject_unknown_fields(
    record: Mapping[str, Any],
    allowed_fields: set[str],
) -> None:
    """Fail closed on undeclared record fields."""

    unknown = set(record) - allowed_fields

    if unknown:
        raise ValueError(
            f"Undeclared fields: {sorted(unknown)}"
        )


def require_number(
    value: Any,
    field: str,
    *,
    minimum: float | None = None,
    maximum: float | None = None,
) -> float:
    """Validate a finite numeric value."""

    if isinstance(value, bool):
        raise TypeError(f"{field} cannot be boolean")

    if not isinstance(value, (int, float)):
        raise TypeError(f"{field} must be numeric")

    value = float(value)

    if not math.isfinite(value):
        raise ValueError(f"{field} must be finite")

    if minimum is not None and value < minimum:
        raise ValueError(
            f"{field} must be >= {minimum}"
        )

    if maximum is not None and value > maximum:
        raise ValueError(
            f"{field} must be <= {maximum}"
        )

    return value


def require_integer(
    value: Any,
    field: str,
    *,
    minimum: int | None = None,
) -> int:
    """Validate an integer without accepting booleans."""

    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{field} must be an integer")

    if minimum is not None and value < minimum:
        raise ValueError(
            f"{field} must be >= {minimum}"
        )

    return value


def validate_grid_alignment(
    manifest: Mapping[str, Any],
    expected_grid: Mapping[str, Any],
) -> None:
    """
    Require exact declared Geo_Probe grid alignment.

    No automatic reprojection, resampling, coordinate snapping,
    affine-transform modification, or pixel reassignment occurs.
    """

    actual = manifest.get("geo_probe_grid_alignment")

    if not isinstance(actual, Mapping):
        raise ValueError(
            "Manifest lacks geo_probe_grid_alignment"
        )

    if not isinstance(expected_grid, Mapping):
        raise TypeError("expected_grid must be a mapping")

    missing = [
        key
        for key in GRID_KEYS
        if key not in actual or key not in expected_grid
    ]

    if missing:
        raise ValueError(
            "Grid metadata missing required keys: "
            + ", ".join(missing)
        )

    mismatches = [
        key
        for key in GRID_KEYS
        if actual[key] != expected_grid[key]
    ]

    if mismatches:
        raise ValueError(
            "Geo_Probe grid alignment mismatch: "
            + ", ".join(mismatches)
        )


def make_payload(
    domain: str,
    manifest: Mapping[str, Any],
    records: list[dict[str, Any]],
    expected_grid: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Construct a domain payload while preserving GNSS provenance.

    This does not claim that the positioning solution is independently
    verified. Authentication and accuracy fields retain their original
    declared values.
    """

    validate_manifest(manifest)
    require_records(records)

    if expected_grid is not None:
        validate_grid_alignment(
            manifest,
            expected_grid,
        )

    provenance_keys = (
        "h_acc_m",
        "v_acc_m",
        "osnma_status",
        "authenticated",
        "correction_source",
        "correction_timestamp",
        "receiver",
        "geo_probe_grid_alignment",
    )

    provenance = {
        key: manifest.get(key)
        for key in provenance_keys
    }

    return {
        "schema": DOMAIN_SCHEMA,
        "schema_version": DOMAIN_VERSION,
        "domain": domain,
        "positioning_provenance": provenance,
        "records": records,
    }