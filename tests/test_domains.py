import pytest

from galileo_probe.domains import (
    build_user_defined,
    build_canopy_agroforestry,
    build_boundary_cadastre,
    build_hydrology_peatland,
    build_soil_carbon_sampling,
    build_infrastructure_energy,
)

from galileo_probe.domains._common import (
    validate_grid_alignment,
)


GRID = {
    "grid_id": "test-grid-001",
    "crs": "EPSG:4326",
    "width": 10,
    "height": 10,
    "transform": [
        0.0001,
        0,
        35.0,
        0,
        -0.0001,
        -0.5,
    ],
    "pixel_size": [
        0.0001,
        0.0001,
    ],
}


MANIFEST = {
    "schema": "galileo-probe.ground_truth",
    "schema_version": "1.0.0",
    "observations": [],
    "h_acc_m": 0.20,
    "v_acc_m": 0.35,
    "osnma_status": "verified",
    "authenticated": True,
    "correction_source": "has_e6b",
    "correction_timestamp": "2026-01-01T00:00:00Z",
    "geo_probe_grid_alignment": GRID,
}


def test_user_defined_schema():

    result = build_user_defined(
        MANIFEST,
        [
            {
                "soil_ph": 6.3,
                "land_use": "agroforestry",
            }
        ],
        {
            "soil_ph": {
                "type": "number",
                "required": True,
                "minimum": 0,
                "maximum": 14,
            },
            "land_use": {
                "type": "string",
                "enum": [
                    "agroforestry",
                    "cropland",
                    "forest",
                ],
            },
        },
        expected_grid=GRID,
    )

    assert result["domain"] == "user_defined"

    assert (
        result["positioning_provenance"]["h_acc_m"]
        == 0.20
    )


def test_user_defined_rejects_unknown_field():

    with pytest.raises(ValueError):

        build_user_defined(
            MANIFEST,
            [{"unexpected": 10}],
            {
                "known": {
                    "type": "number",
                }
            },
        )


def test_user_defined_required_field():

    with pytest.raises(ValueError):

        build_user_defined(
            MANIFEST,
            [{}],
            {
                "sample_id": {
                    "type": "string",
                    "required": True,
                }
            },
        )


def test_grid_mismatch_fails():

    wrong_grid = {
        **GRID,
        "grid_id": "different-grid",
    }

    with pytest.raises(ValueError):

        validate_grid_alignment(
            MANIFEST,
            wrong_grid,
        )


def test_grid_validation_passes():

    validate_grid_alignment(
        MANIFEST,
        GRID,
    )


@pytest.mark.parametrize(
    "builder,record",
    [
        (
            build_canopy_agroforestry,
            {
                "canopy_height_m": 5.2,
                "crown_diameter_m": 4.1,
                "pixel_index": 23,
            },
        ),
        (
            build_boundary_cadastre,
            {
                "latitude": -0.4,
                "longitude": 35.2,
                "perimeter_order": 2,
            },
        ),
        (
            build_hydrology_peatland,
            {
                "water_table_depth_m": 0.45,
                "flood_marker": False,
            },
        ),
        (
            build_soil_carbon_sampling,
            {
                "sample_id": "S-001",
                "depth_top_cm": 0,
                "depth_bottom_cm": 30,
                "organic_carbon_pct": 4.2,
            },
        ),
        (
            build_infrastructure_energy,
            {
                "asset_id": "PV-001",
                "thermal_c": 37.4,
                "irradiance_w_m2": 820,
            },
        ),
    ],
)
def test_domain_payloads(
    builder,
    record,
):

    result = builder(
        MANIFEST,
        [record],
        expected_grid=GRID,
    )

    assert (
        result["schema"]
        == "galileo-probe.domain_payload"
    )

    assert result["records"] == [record]

    assert (
        result["positioning_provenance"]
        ["geo_probe_grid_alignment"]
        == GRID
    )


def test_canopy_negative_height_rejected():

    with pytest.raises(ValueError):

        build_canopy_agroforestry(
            MANIFEST,
            [
                {
                    "canopy_height_m": -1,
                }
            ],
        )


def test_invalid_boundary_coordinates_rejected():

    with pytest.raises(ValueError):

        build_boundary_cadastre(
            MANIFEST,
            [
                {
                    "latitude": 95,
                    "longitude": 10,
                }
            ],
        )


def test_invalid_soil_depth_interval_rejected():

    with pytest.raises(ValueError):

        build_soil_carbon_sampling(
            MANIFEST,
            [
                {
                    "depth_top_cm": 30,
                    "depth_bottom_cm": 10,
                }
            ],
        )