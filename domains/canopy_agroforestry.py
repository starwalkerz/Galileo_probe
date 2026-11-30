
"""Canopy and agroforestry observation annotations."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ._common import build_domain_annotation


def build_canopy_annotation(
    *,
    measurements: Mapping[str, Any],
    provenance: Mapping[str, Any] | None = None,
    observation_reference: str | None = None,
    timestamp: str | None = None,
) -> dict[str, Any]:
    """Record supplied canopy or agroforestry measurements.

    This function does not calculate canopy cover, biomass,
    carbon stock, or ecological condition.
    """

    return build_domain_annotation(
        domain="canopy_agroforestry",
        measurements=measurements,
        provenance=provenance,
        observation_reference=observation_reference,
        timestamp=timestamp,
    )
