"""Field measurements for canopy and agroforestry observations."""

from __future__ import annotations

from typing import Any, Mapping

from ._common import (
    make_payload,
    reject_unknown_fields,
    require_integer,
    require_number,
)


ALLOWED_FIELDS = {
    "plot_id",
    "tree_id",
    "canopy_height_m",
    "crown_diameter_m",
    "shade_tree_density_ha",
    "understory_label",
    "species_label",
    "pixel_index",
    "notes",
}


def build_canopy_agroforestry(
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
            "canopy_height_m",
            "crown_diameter_m",
            "shade_tree_density_ha",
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
        domain="canopy_agroforestry",
        manifest=manifest,
        records=records,
        expected_grid=expected_grid,
    )