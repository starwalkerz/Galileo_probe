
"""NodeODM / OpenDroneMap camera geolocation exporter.

Converts Galileo Probe ground-truth manifests into ODM-compatible geo.txt.

Standard library only.

Important:
    - Requires galileo-probe.ground_truth / 1.0.0.
    - Requires an image filename in camera_trigger.
    - Requires ellipsoid_height_m.
    - Exports EPSG:4326 coordinates as longitude, latitude, altitude.
    - Preserves supplied horizontal and vertical accuracy metadata.
    - Does not independently verify OSNMA authentication.
    - Does not guarantee photogrammetric or survey accuracy.

ODM geo.txt format:

    EPSG:4326
    image_name longitude latitude altitude yaw pitch roll h_acc v_acc

Documentation:
    https://docs.opendronemap.org/geo/
"""

from __future__ import annotations

import json
import math
import os
import tempfile

from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

from ..core import (
    CORRECTION_SOURCES,
    SCHEMA_NAME,
    SCHEMA_VERSION,
)


DEFAULT_PROJECTION = "EPSG:4326"


class NodeODMExportError(ValueError):
    """Raised when a manifest cannot be exported to ODM geo.txt."""


def _number(
    name: str,
    value: Any,
    *,
    minimum: float | None = None,
) -> float:
    """Validate and normalize a finite numeric value."""

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise NodeODMExportError(f"{name} must be numeric")

    try:
        result = float(value)
    except (OverflowError, ValueError):
        raise NodeODMExportError(
            f"{name} is outside the supported numeric range"
        ) from None

    if not math.isfinite(result):
        raise NodeODMExportError(f"{name} must be finite")

    if minimum is not None and result < minimum:
        raise NodeODMExportError(f"{name} must be >= {minimum}")

    return result


def _image_name(camera_trigger: Any) -> str:
    """Extract a safe image basename from camera-trigger metadata."""

    if not isinstance(camera_trigger, Mapping):
        raise NodeODMExportError(
            "camera_trigger must contain an image filename"
        )

    value = camera_trigger.get("image_name") or camera_trigger.get("filename")

    if not isinstance(value, str) or not value:
        raise NodeODMExportError(
            "camera_trigger must contain a non-empty image filename"
        )

    if value != value.strip() or any(char.isspace() for char in value):
        raise NodeODMExportError(
            "Image filename must not contain whitespace"
        )

    if (
        "/" in value
        or "\\" in value
        or Path(value).name != value
        or value in {".", ".."}
        or "\x00" in value
    ):
        raise NodeODMExportError(
            "Image filename must be a basename, not a path"
        )

    return value


def _validate_manifest(
    manifest: Mapping[str, Any],
    *,
    require_osnma_authenticated: bool,
    max_h_acc_m: float | None,
    max_v_acc_m: float | None,
) -> tuple[dict[str, Any] | None, str | None]:
    """Validate a manifest and return a normalized ODM camera record.

    A filtered manifest returns (None, reason).
    A malformed manifest raises NodeODMExportError.
    """

    if not isinstance(manifest, Mapping):
        raise NodeODMExportError("Each manifest must be a mapping")

    if manifest.get("schema") != SCHEMA_NAME:
        raise NodeODMExportError("Unsupported ground-truth schema")

    if manifest.get("schema_version") != SCHEMA_VERSION:
        raise NodeODMExportError("Unsupported ground-truth schema version")

    correction_source = manifest.get("correction_source")

    if (
        not isinstance(correction_source, str)
        or correction_source not in CORRECTION_SOURCES
    ):
        raise NodeODMExportError(
            "Manifest contains an unsupported correction source"
        )

    position = manifest.get("position")

    if not isinstance(position, Mapping):
        raise NodeODMExportError("Manifest position must be a mapping")

    latitude = _number(
        "latitude_deg",
        position.get("latitude_deg"),
    )

    longitude = _number(
        "longitude_deg",
        position.get("longitude_deg"),
    )

    if not -90.0 <= latitude <= 90.0:
        raise NodeODMExportError("Latitude outside valid range")

    if not -180.0 <= longitude <= 180.0:
        raise NodeODMExportError("Longitude outside valid range")

    altitude = _number(
        "ellipsoid_height_m",
        position.get("ellipsoid_height_m"),
    )

    if position.get("horizontal_datum") != "WGS84":
        raise NodeODMExportError(
            "Only WGS84 horizontal datum is supported"
        )

    accuracy = manifest.get("accuracy")

    if not isinstance(accuracy, Mapping):
        raise NodeODMExportError("Manifest accuracy must be a mapping")

    h_acc = _number(
        "h_acc_m",
        accuracy.get("h_acc_m"),
        minimum=0.0,
    )

    v_acc = _number(
        "v_acc_m",
        accuracy.get("v_acc_m"),
        minimum=0.0,
    )

    if max_h_acc_m is not None and h_acc > max_h_acc_m:
        return None, "horizontal_accuracy_exceeds_threshold"

    if max_v_acc_m is not None and v_acc > max_v_acc_m:
        return None, "vertical_accuracy_exceeds_threshold"

    osnma = manifest.get("osnma")

    if not isinstance(osnma, Mapping):
        raise NodeODMExportError(
            "Manifest OSNMA metadata must be a mapping"
        )

    authenticated = osnma.get("osnma_authenticated")

    if not isinstance(authenticated, bool):
        raise NodeODMExportError(
            "osnma_authenticated must be boolean"
        )

    if require_osnma_authenticated and not authenticated:
        return None, "osnma_authentication_flag_not_set"

    image_name = _image_name(
        manifest.get("camera_trigger")
    )

    return {
        "image_name": image_name,
        "longitude": longitude,
        "latitude": latitude,
        "altitude": altitude,
        "h_acc_m": h_acc,
        "v_acc_m": v_acc,
        "correction_source": correction_source,
        "osnma_authenticated_flag": authenticated,
    }, None


def render_geo_txt(
    manifests: Iterable[Mapping[str, Any]],
    *,
    projection: str = DEFAULT_PROJECTION,
    require_osnma_authenticated: bool = False,
    max_h_acc_m: float | None = None,
    max_v_acc_m: float | None = None,
    include_accuracy: bool = True,
) -> tuple[str, dict[str, Any]]:
    """Render ODM geo.txt contents and an export report.

    ODM receives the reported accuracy values as optional camera-position
    accuracy columns. Their statistical interpretation and effect on
    reconstruction are controlled by ODM.

    When accuracy columns are enabled, zero yaw/pitch/roll placeholders
    are included to preserve the documented column order.
    """

    if projection != DEFAULT_PROJECTION:
        raise NodeODMExportError(
            "Only EPSG:4326 is supported. Reproject coordinates externally "
            "before adding other projection support."
        )

    if not isinstance(include_accuracy, bool):
        raise NodeODMExportError("include_accuracy must be boolean")

    if not isinstance(require_osnma_authenticated, bool):
        raise NodeODMExportError(
            "require_osnma_authenticated must be boolean"
        )

    if max_h_acc_m is not None:
        max_h_acc_m = _number(
            "max_h_acc_m",
            max_h_acc_m,
            minimum=0.0,
        )

    if max_v_acc_m is not None:
        max_v_acc_m = _number(
            "max_v_acc_m",
            max_v_acc_m,
            minimum=0.0,
        )

    rows: list[str] = []
    skipped: list[dict[str, str]] = []
    included_names: set[str] = set()

    total = 0

    for manifest in manifests:
        total += 1

        record, reason = _validate_manifest(
            manifest,
            require_osnma_authenticated=require_osnma_authenticated,
            max_h_acc_m=max_h_acc_m,
            max_v_acc_m=max_v_acc_m,
        )

        if reason is not None:
            skipped.append(
                {
                    "index": str(total - 1),
                    "reason": reason,
                }
            )
            continue

        assert record is not None

        image_name = record["image_name"]

        if image_name in included_names:
            raise NodeODMExportError(
                f"Duplicate image filename: {image_name}"
            )

        included_names.add(image_name)

        fields = [
            image_name,
            f"{record['longitude']:.10f}",
            f"{record['latitude']:.10f}",
            f"{record['altitude']:.4f}",
        ]

        if include_accuracy:
            fields.extend(
                [
                    "0",
                    "0",
                    "0",
                    f"{record['h_acc_m']:.4f}",
                    f"{record['v_acc_m']:.4f}",
                ]
            )

        rows.append(" ".join(fields))

    if not rows:
        raise NodeODMExportError(
            "No eligible camera observations remain for export"
        )

    content = "\n".join([projection, *rows]) + "\n"

    report = {
        "schema": "galileo-probe.nodeodm-export",
        "schema_version": "1.0.0",
        "projection": projection,
        "total_manifests": total,
        "included_images": len(rows),
        "skipped_manifests": len(skipped),
        "accuracy_columns_included": include_accuracy,
        "osnma_filter_enabled": require_osnma_authenticated,
        "maximum_horizontal_accuracy_m": max_h_acc_m,
        "maximum_vertical_accuracy_m": max_v_acc_m,
        "skipped": skipped,
        "limitations": [
            "OSNMA authentication is not independently verified.",
            "Accuracy values are supplied by upstream observations.",
            "ODM reconstruction accuracy is not guaranteed.",
            "Camera position priors are not physical ground control points.",
            "Ellipsoidal height is required.",
        ],
    }

    return content, report


def export_geo_txt(
    manifests: Iterable[Mapping[str, Any]],
    output_path: str | Path,
    *,
    projection: str = DEFAULT_PROJECTION,
    require_osnma_authenticated: bool = False,
    max_h_acc_m: float | None = None,
    max_v_acc_m: float | None = None,
    include_accuracy: bool = True,
    write_report: bool = True,
) -> dict[str, Any]:
    """Export geo.txt and optionally a JSON audit report.

    Each output file is written atomically to avoid partial file contents.
    The two-file operation as a whole is not transactional.
    """

    if not isinstance(write_report, bool):
        raise NodeODMExportError("write_report must be boolean")

    content, report = render_geo_txt(
        manifests,
        projection=projection,
        require_osnma_authenticated=require_osnma_authenticated,
        max_h_acc_m=max_h_acc_m,
        max_v_acc_m=max_v_acc_m,
        include_accuracy=include_accuracy,
    )

    destination = Path(output_path)

    if destination.name != "geo.txt":
        raise NodeODMExportError(
            "Output filename must be geo.txt"
        )

    destination.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    def atomic_write(path: Path, data: str) -> None:
        temporary_path: str | None = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="\n",
                dir=path.parent,
                prefix=f".{path.name}.",
                suffix=".tmp",
                delete=False,
            ) as handle:
                temporary_path = handle.name
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())

            os.replace(
                temporary_path,
                path,
            )

        finally:
            if temporary_path is not None:
                try:
                    os.unlink(temporary_path)
                except FileNotFoundError:
                    pass

    report["geo_path"] = str(destination)

    if write_report:
        report_path = destination.with_name("geo.report.json")
        report["report_path"] = str(report_path)

    atomic_write(
        destination,
        content,
    )

    if write_report:
        atomic_write(
            report_path,
            json.dumps(
                report,
                ensure_ascii=False,
                allow_nan=False,
                indent=2,
                sort_keys=True,
            ) + "\n",
        )

    return report
