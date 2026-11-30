
"""Infrastructure and energy observation annotations."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ._common import build_domain_annotation


def build_infrastructure_annotation(
    *,
    measurements: Mapping[str, Any],
    provenance: Mapping[str, Any] | None = None,
    observation_reference: str | None = None,
    timestamp: str | None = None,
) -> dict[str, Any]:
    """Record supplied infrastructure or energy measurements.

    No engineering certification, structural assessment,
    or energy-performance calculation is implied.
    """

    return build_domain_annotation(
        domain="infrastructure_energy",
        measurements=measurements,
        provenance=provenance,
        observation_reference=observation_reference,
        timestamp=timestamp,
    )
