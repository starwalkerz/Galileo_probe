
"""Soil and carbon sampling annotations."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ._common import build_domain_annotation


def build_soil_annotation(
    *,
    measurements: Mapping[str, Any],
    provenance: Mapping[str, Any] | None = None,
    observation_reference: str | None = None,
    timestamp: str | None = None,
) -> dict[str, Any]:
    """Record supplied soil and carbon sampling measurements.

    No carbon-stock calculation, laboratory validation,
    or IPCC inventory classification is implied.
    """

    return build_domain_annotation(
        domain="soil_carbon_sampling",
        measurements=measurements,
        provenance=provenance,
        observation_reference=observation_reference,
        timestamp=timestamp,
    )
