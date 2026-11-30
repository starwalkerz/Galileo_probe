"""Georeferenced perimeter waypoint and boundary observations."""

from __future__ import annotations

from typing import Any, Mapping

from ._common import (
    make_payload,
    reject_unknown_fields,
    require_integer,
    require_number,
)


ALLOWED_FIELDS = {
    "waypoint_id",
    "perimeter_order",
    "latitude",
    "longitude",
    "ellipsoid_height_m",
    "polygon_id",
    "geojson",
    "boundary_marker_type",
    "notes",
}


def build_boundary_cadastre(
    manifest: Mapping[str, Any],
    records: list[dict[str, Any]],
    expected_grid: Mapping[str, Any] | None = None,
) -> dict[str, Any]:

    for index, record in enumerate(records):

        reject_unknown_fields(
            record,
            ALLOWED_FIELDS,
        )

        if "latitude" in record:
            require_number(
                record["latitude"],
                "latitude",
                minimum=-90,
                maximum=90,
            )

        if "longitude" in record:
            require_number(
                record["longitude"],
                "longitude",
                minimum=-180,
                maximum=180,
            )

        if "ellipsoid_height_m" in record:
            require_number(
                record["ellipsoid_height_m"],
                "ellipsoid_height_m",
            )

        if "perimeter_order" in record:
            require_integer(
                record["perimeter_order"],
                "perimeter_order",
                minimum=0,
            )

    return make_payload(
        domain="boundary_cadastre",
        manifest=manifest,
        records=records,
        expected_grid=expected_grid,
    )