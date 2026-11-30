"""Georeferenced soil sampling and laboratory observations."""

from __future__ import annotations

from typing import Any, Mapping

from ._common import (
    make_payload,
    reject_unknown_fields,
    require_integer,
    require_number,
)


ALLOWED_FIELDS = {
    "sample_id",
    "plot_id",
    "sample_type",
    "depth_top_cm",
    "depth_bottom_cm",
    "bulk_density_g_cm3",
    "organic_carbon_pct",
    "total_carbon_pct",
    "laboratory_id",
    "lab_method",
    "sample_timestamp",
    "pixel_index",
    "notes",
}


def build_soil_carbon_sampling(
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
            "depth_top_cm",
            "depth_bottom_cm",
            "bulk_density_g_cm3",
            "organic_carbon_pct",
            "total_carbon_pct",
        ):

            if field in record:
                require_number(
                    record[field],
                    field,
                    minimum=0,
                )

        if (
            "depth_top_cm" in record
            and "depth_bottom_cm" in record
        ):

            top = record["depth_top_cm"]
            bottom = record["depth_bottom_cm"]

            if bottom <= top:
                raise ValueError(
                    f"Record {index}: bottom depth "
                    "must exceed top depth"
                )

        if "pixel_index" in record:
            require_integer(
                record["pixel_index"],
                "pixel_index",
                minimum=0,
            )

    return make_payload(
        domain="soil_carbon_sampling",
        manifest=manifest,
        records=records,
        expected_grid=expected_grid,
    )