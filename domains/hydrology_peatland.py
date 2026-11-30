"""Hydrological and peatland field observations."""

from __future__ import annotations

from typing import Any, Mapping

from ._common import (
    make_payload,
    reject_unknown_fields,
    require_number,
)


ALLOWED_FIELDS = {
    "site_id",
    "measurement_id",
    "water_table_depth_m",
    "elevation_m",
    "drainage_class",
    "flood_marker",
    "flood_depth_m",
    "water_flow_direction",
    "measurement_method",
    "instrument_id",
    "notes",
}


def build_hydrology_peatland(
    manifest: Mapping[str, Any],
    records: list[dict[str, Any]],
    expected_grid: Mapping[str, Any] | None = None,
) -> dict[str, Any]:

    for index, record in enumerate(records):

        reject_unknown_fields(
            record,
            ALLOWED_FIELDS,
        )

        for field in (
            "water_table_depth_m",
            "elevation_m",
            "flood_depth_m",
        ):

            if field in record:
                require_number(
                    record[field],
                    field,
                )

        if "flood_marker" in record:

            if not isinstance(
                record["flood_marker"],
                bool,
            ):
                raise TypeError(
                    "flood_marker must be boolean"
                )

    return make_payload(
        domain="hydrology_peatland",
        manifest=manifest,
        records=records,
        expected_grid=expected_grid,
    )