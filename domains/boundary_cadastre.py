
"""Boundary and cadastral observation annotations."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ._common import build_domain_annotation


def build_boundary_annotation(
    *,
    measurements: Mapping[str, Any],
    provenance: Mapping[str, Any] | None = None,
    observation_reference: str | None = None,
    timestamp: str | None = None,
) -> dict[str, Any]:
    """Record supplied boundary or cadastral observations.

    This function does not establish legal boundaries,
    ownership, or survey-grade positional accuracy.
    """

    return build_domain_annotation(
        domain="boundary_cadastre",
        measurements=measurements,
        provenance=provenance,
        observation_reference=observation_reference,
        timestamp=timestamp,
    )
