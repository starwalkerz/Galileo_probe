"""
Schema-driven user-defined Galileo Probe observations.

Users can define arbitrary data fields without changing the core
and without executing arbitrary Python code.
"""

from __future__ import annotations

from typing import Any, Mapping

from ._common import (
    make_payload,
    require_number,
)


SUPPORTED_TYPES = {
    "string": str,
    "number": (int, float),
    "integer": int,
    "boolean": bool,
    "object": dict,
    "array": list,
}


def validate_field(
    field_name: str,
    value: Any,
    specification: Mapping[str, Any],
) -> None:
    """Validate one field against its declared schema."""

    field_type = specification.get("type")

    if field_type not in SUPPORTED_TYPES:
        raise ValueError(
            f"Unsupported type for {field_name!r}: "
            f"{field_type!r}"
        )

    expected_type = SUPPORTED_TYPES[field_type]

    if field_type in ("number", "integer"):
        if isinstance(value, bool):
            raise TypeError(
                f"{field_name} cannot be boolean"
            )

    if not isinstance(value, expected_type):
        raise TypeError(
            f"{field_name} must be {field_type}"
        )

    if field_type == "number":
        require_number(value, field_name)

    if field_type == "integer":
        if isinstance(value, bool):
            raise TypeError(
                f"{field_name} cannot be boolean"
            )

    if "minimum" in specification:
        if value < specification["minimum"]:
            raise ValueError(
                f"{field_name} below minimum"
            )

    if "maximum" in specification:
        if value > specification["maximum"]:
            raise ValueError(
                f"{field_name} above maximum"
            )

    if "enum" in specification:
        allowed_values = specification["enum"]

        if value not in allowed_values:
            raise ValueError(
                f"{field_name} must be one of "
                f"{allowed_values!r}"
            )


def build_user_defined(
    manifest: Mapping[str, Any],
    records: list[dict[str, Any]],
    field_schema: Mapping[str, Mapping[str, Any]],
    expected_grid: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Build a custom-domain payload.

    Example schema:

        {
            "soil_ph": {
                "type": "number",
                "required": True,
                "minimum": 0,
                "maximum": 14
            },
            "land_use": {
                "type": "string",
                "enum": ["forest", "cropland", "pasture"]
            }
        }
    """

    if not isinstance(field_schema, Mapping):
        raise TypeError("field_schema must be a mapping")

    if not field_schema:
        raise ValueError(
            "field_schema must contain at least one field"
        )

    if not isinstance(records, list):
        raise TypeError("records must be a list")

    for index, record in enumerate(records):

        if not isinstance(record, Mapping):
            raise TypeError(
                f"Record {index} must be a mapping"
            )

        unknown = set(record) - set(field_schema)

        if unknown:
            raise ValueError(
                f"Record {index} contains undeclared "
                f"fields: {sorted(unknown)}"
            )

        for field_name, specification in field_schema.items():

            if not isinstance(specification, Mapping):
                raise TypeError(
                    f"Schema for {field_name!r} must be a mapping"
                )

            required = specification.get(
                "required",
                False,
            )

            if required and field_name not in record:
                raise ValueError(
                    f"Record {index} missing required "
                    f"field {field_name!r}"
                )

            if field_name in record:
                validate_field(
                    field_name,
                    record[field_name],
                    specification,
                )

    return make_payload(
        domain="user_defined",
        manifest=manifest,
        records=records,
        expected_grid=expected_grid,
    )