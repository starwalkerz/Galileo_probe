
import json

import pytest

from galileo_probe.core import (
    ValidationError,
    build_ground_truth_manifest,
    serialize_manifest,
)


def make_manifest(**overrides):
    values = {
        "latitude_deg": 60.0,
        "longitude_deg": 25.0,
        "timestamp": "2026-11-29T08:00:00+02:00",
        "h_acc_m": 0.2,
        "v_acc_m": 0.4,
        "correction_source": "has_e6b",
    }
    values.update(overrides)
    return build_ground_truth_manifest(**values)


def test_manifest_contract_and_utc_normalization():
    manifest = make_manifest()
    assert manifest["schema"] == "galileo-probe.ground_truth"
    assert manifest["schema_version"] == "1.0.0"
    assert manifest["timestamp_utc"] == "2026-11-29T06:00:00Z"
    assert json.loads(serialize_manifest(manifest))["accuracy"]["h_acc_m"] == 0.2


@pytest.mark.parametrize("latitude", [-90.1, 90.1])
def test_rejects_out_of_range_latitude(latitude):
    with pytest.raises(ValidationError):
        make_manifest(latitude_deg=latitude)


def test_rejects_nan_accuracy():
    with pytest.raises(ValidationError):
        make_manifest(h_acc_m=float("nan"))


def test_rejects_unknown_correction_source():
    with pytest.raises(ValidationError):
        make_manifest(correction_source="commercial_magic")
