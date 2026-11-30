
from __future__ import annotations

import pytest

from galileo_probe.domains._common import (
    DOMAIN_SCHEMA_NAME,
    build_domain_annotation,
)

from galileo_probe.domains.user_defined import (
    build_user_defined_annotation,
)

from galileo_probe.domains.canopy_agroforestry import (
    build_canopy_annotation,
)

from galileo_probe.domains.boundary_cadastre import (
    build_boundary_annotation,
)

from galileo_probe.domains.hydrology_peatland import (
    build_hydrology_annotation,
)

from galileo_probe.domains.soil_carbon_sampling import (
    build_soil_annotation,
)

from galileo_probe.domains.infrastructure_energy import (
    build_infrastructure_annotation,
)


def test_common_annotation():
    result = build_domain_annotation(
        domain="test",
        measurements={"value": 10},
    )

    assert result["schema"] == DOMAIN_SCHEMA_NAME
    assert result["domain"] == "test"


def test_user_defined_annotation():
    result = build_user_defined_annotation(
        domain="custom_protocol",
        measurements={"measurement": 42},
    )

    assert result["domain"] == "custom_protocol"


def test_domain_modules():
    builders = [
        (build_canopy_annotation, "canopy_agroforestry"),
        (build_boundary_annotation, "boundary_cadastre"),
        (build_hydrology_annotation, "hydrology_peatland"),
        (build_soil_annotation, "soil_carbon_sampling"),
        (build_infrastructure_annotation, "infrastructure_energy"),
    ]

    for builder, expected_domain in builders:
        result = builder(
            measurements={"sample": 1},
        )

        assert result["domain"] == expected_domain


def test_reference_preserved():
    result = build_canopy_annotation(
        measurements={"canopy_cover_percent": 65},
        observation_reference="observation-001",
    )

    assert result["observation_reference"] == "observation-001"


def test_invalid_measurements_rejected():
    with pytest.raises(ValueError):
        build_domain_annotation(
            domain="test",
            measurements={"value": float("nan")},
        )


def test_naive_timestamp_rejected():
    with pytest.raises(ValueError):
        build_domain_annotation(
            domain="test",
            measurements={"value": 1},
            timestamp="2026-11-30T08:30:00",
        )
