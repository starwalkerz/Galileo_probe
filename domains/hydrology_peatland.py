
"""Hydrology and peatland observation annotations."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ._common import build_domain_annotation


def build_hydrology_annotation(
    *,
    measurements: Mapping[str, Any],
    provenance: Mapping[str, Any] | None = None,
    observation_reference: str | None = None,
    timestamp: str | None = None,
) -> dict[str, Any]:
    """Record supplied hydrology and peatland measurements.

    No water-table, flow, moisture, or emissions model is implied.
    """

    return build_domain_annotation(
        domain="hydrology_peatland",
        measurements=measurements,
        provenance=provenance,
        observation_reference=observation_reference,
        timestamp=timestamp,
    )
