
"""User-defined domain annotations."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ._common import build_domain_annotation


def build_user_defined_annotation(
    *,
    domain: str,
    measurements: Mapping[str, Any],
    provenance: Mapping[str, Any] | None = None,
    observation_reference: str | None = None,
    timestamp: str | None = None,
) -> dict[str, Any]:
    """Build an annotation for an arbitrary user-defined protocol."""

    return build_domain_annotation(
        domain=domain,
        measurements=measurements,
        provenance=provenance,
        observation_reference=observation_reference,
        timestamp=timestamp,
    )
