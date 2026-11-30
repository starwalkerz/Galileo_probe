
"""Shared domain annotation construction.

Domain records are independent of the ground-truth positioning schema.
They preserve measurements and their supplied provenance without
claiming scientific or regulatory validation.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any

DOMAIN_SCHEMA_NAME = "galileo-probe.domain_annotation"
DOMAIN_SCHEMA_VERSION = "1.0.0"


def _validate_json_mapping(
    name: str,
    value: Mapping[str, Any],
) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise TypeError(f"{name} must be a mapping")

    result = dict(value)

    try:
        json.dumps(result, allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"{name} must contain JSON-compatible values"
        ) from exc

    return result


def build_domain_annotation(
    *,
    domain: str,
    measurements: Mapping[str, Any],
    provenance: Mapping[str, Any] | None = None,
    observation_reference: str | None = None,
    timestamp: str | None = None,
) -> dict[str, Any]:
    """Build a domain-specific annotation.

    Measurements are preserved as supplied.
    No units, thresholds, or scientific interpretations are inferred.
    """

    if not isinstance(domain, str) or not domain.strip():
        raise ValueError("domain must be a non-empty string")

    normalized_measurements = _validate_json_mapping(
        "measurements",
        measurements,
    )

    normalized_provenance = (
        _validate_json_mapping("provenance", provenance)
        if provenance is not None
        else None
    )

    if observation_reference is not None:
        if not isinstance(observation_reference, str):
            raise TypeError("observation_reference must be a string")

        if not observation_reference.strip():
            raise ValueError("observation_reference cannot be empty")

    if timestamp is None:
        normalized_timestamp = (
            datetime.now(timezone.utc)
            .isoformat()
            .replace("+00:00", "Z")
        )
    else:
        if not isinstance(timestamp, str):
            raise TypeError("timestamp must be a string")

        try:
            normalized_timestamp = datetime.fromisoformat(
                timestamp[:-1] + "+00:00"
                if timestamp.endswith("Z")
                else timestamp
            )
        except ValueError as exc:
            raise ValueError("timestamp must be ISO-8601") from exc

        if (
            normalized_timestamp.tzinfo is None
            or normalized_timestamp.utcoffset() is None
        ):
            raise ValueError("timestamp must include a timezone")

        normalized_timestamp = (
            normalized_timestamp.astimezone(timezone.utc)
            .isoformat()
            .replace("+00:00", "Z")
        )

    record: dict[str, Any] = {
        "schema": DOMAIN_SCHEMA_NAME,
        "schema_version": DOMAIN_SCHEMA_VERSION,
        "domain": domain.strip(),
        "timestamp_utc": normalized_timestamp,
        "measurements": normalized_measurements,
        "provenance": normalized_provenance,
        "observation_reference": observation_reference,
    }

    json.dumps(record, allow_nan=False)

    return record
