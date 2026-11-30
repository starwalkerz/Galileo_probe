
from __future__ import annotations

import json

import pytest

from galileo_probe.core import build_ground_truth_manifest

from galileo_probe.integrations.nodeodm import (
    NodeODMExportError,
    export_geo_txt,
    render_geo_txt,
)


def make_manifest(
    image_name: str = "DJI_0001.JPG",
    *,
    h_acc: float = 0.20,
    v_acc: float = 0.30,
    authenticated: bool = False,
):
    return build_ground_truth_manifest(
        latitude_deg=-0.4212,
        longitude_deg=35.2378,
        timestamp="2026-11-30T08:30:14Z",
        h_acc_m=h_acc,
        v_acc_m=v_acc,
        correction_source="has_e6b",
        ellipsoid_height_m=1824.52,
        osnma_authenticated=authenticated,
        osnma_status="not_checked",
        camera_trigger={
            "image_name": image_name,
        },
    )


def test_geo_txt_header():
    content, report = render_geo_txt(
        [make_manifest()]
    )

    assert content.splitlines()[0] == "EPSG:4326"
    assert report["included_images"] == 1


def test_geo_txt_coordinate_order():
    content, _ = render_geo_txt(
        [make_manifest()]
    )

    fields = content.splitlines()[1].split()

    assert fields[0] == "DJI_0001.JPG"
    assert float(fields[1]) == pytest.approx(35.2378)
    assert float(fields[2]) == pytest.approx(-0.4212)
    assert float(fields[3]) == pytest.approx(1824.52)


def test_geo_txt_accuracy_columns():
    content, _ = render_geo_txt(
        [make_manifest()]
    )

    fields = content.splitlines()[1].split()

    assert len(fields) == 9
    assert fields[4:7] == ["0", "0", "0"]
    assert float(fields[7]) == pytest.approx(0.20)
    assert float(fields[8]) == pytest.approx(0.30)


def test_accuracy_columns_can_be_omitted():
    content, _ = render_geo_txt(
        [make_manifest()],
        include_accuracy=False,
    )

    fields = content.splitlines()[1].split()

    assert len(fields) == 4


def test_horizontal_accuracy_filter():
    content, report = render_geo_txt(
        [
            make_manifest("DJI_0001.JPG", h_acc=0.20),
            make_manifest("DJI_0002.JPG", h_acc=1.50),
        ],
        max_h_acc_m=0.50,
    )

    assert "DJI_0001.JPG" in content
    assert "DJI_0002.JPG" not in content
    assert report["included_images"] == 1
    assert report["skipped_manifests"] == 1


def test_vertical_accuracy_filter():
    content, report = render_geo_txt(
        [
            make_manifest("DJI_0001.JPG", v_acc=0.20),
            make_manifest("DJI_0002.JPG", v_acc=2.00),
        ],
        max_v_acc_m=0.50,
    )

    assert "DJI_0001.JPG" in content
    assert "DJI_0002.JPG" not in content
    assert report["included_images"] == 1


def test_osnma_filter():
    content, report = render_geo_txt(
        [
            make_manifest(
                "DJI_0001.JPG",
                authenticated=False,
            ),
            make_manifest(
                "DJI_0002.JPG",
                authenticated=True,
            ),
        ],
        require_osnma_authenticated=True,
    )

    assert "DJI_0001.JPG" not in content
    assert "DJI_0002.JPG" in content
    assert report["included_images"] == 1


def test_missing_ellipsoid_height_rejected():
    manifest = make_manifest()
    del manifest["position"]["ellipsoid_height_m"]

    with pytest.raises(NodeODMExportError):
        render_geo_txt([manifest])


def test_non_wgs84_datum_rejected():
    manifest = make_manifest()
    manifest["position"]["horizontal_datum"] = "NAD83"

    with pytest.raises(NodeODMExportError):
        render_geo_txt([manifest])


def test_wrong_schema_rejected():
    manifest = make_manifest()
    manifest["schema"] = "other.schema"

    with pytest.raises(NodeODMExportError):
        render_geo_txt([manifest])


def test_duplicate_image_names_rejected():
    with pytest.raises(NodeODMExportError):
        render_geo_txt(
            [
                make_manifest("DJI_0001.JPG"),
                make_manifest("DJI_0001.JPG"),
            ]
        )


def test_empty_export_rejected():
    with pytest.raises(NodeODMExportError):
        render_geo_txt(
            [
                make_manifest(
                    authenticated=False,
                )
            ],
            require_osnma_authenticated=True,
        )


def test_missing_camera_trigger_rejected():
    manifest = make_manifest()
    manifest["camera_trigger"] = None

    with pytest.raises(NodeODMExportError):
        render_geo_txt([manifest])


def test_non_finite_accuracy_rejected():
    manifest = make_manifest()
    manifest["accuracy"]["h_acc_m"] = float("nan")

    with pytest.raises(NodeODMExportError):
        render_geo_txt([manifest])


def test_export_writes_geo_and_report(tmp_path):
    output = tmp_path / "geo.txt"

    report = export_geo_txt(
        [make_manifest()],
        output,
    )

    assert output.exists()

    report_path = tmp_path / "geo.report.json"

    assert report_path.exists()

    data = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    assert data["included_images"] == 1
    assert report["included_images"] == 1
    assert report["geo_path"] == str(output)


def test_export_requires_geo_txt_filename(tmp_path):
    with pytest.raises(NodeODMExportError):
        export_geo_txt(
            [make_manifest()],
            tmp_path / "positions.txt",
        )
