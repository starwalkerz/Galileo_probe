"""Geotagged energy and infrastructure field inspections."""

from __future__ import annotations

from typing import Any, Mapping

from ._common import (
    make_payload,
    reject_unknown_fields,
    require_integer,
    require_number,
)


ALLOWED_FIELDS = {
    "asset_id",
    "asset_type",
    "inspection_id",
    "camera_trigger_id",
    "thermal_c",
    "irradiance_w_m2",
    "wind_speed_m_s",
    "voltage_v",
    "current_a",
    "inspection_label",
    "damage_class",
    "pixel_index",
    "notes",
}


def build_infrastructure_energy(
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
            "thermal_c",
            "irradiance_w_m2",
            "wind_speed_m_s",
            "voltage_v",
            "current_a",
        ):

            if field in record:
                require_number(
                    record[field],
                    field,
                )

        for field in (
            "irradiance_w_m2",
            "wind_speed_m_s",
            "voltage_v",
            "current_a",
        ):

            if field in record:
                require_number(
                    record[field],
                    field,
                    minimum=0,
                )

        if "pixel_index" in record:
            require_integer(
                record["pixel_index"],
                "pixel_index",
                minimum=0,
            )

    return make_payload(
        domain="infrastructure_energy",
        manifest=manifest,
        records=records,
        expected_grid=expected_grid,
    )