
from __future__ import annotations

import json

import pytest

from galileo_probe.core import (
    CORRECTION_SOURCES,
    SCHEMA_NAME,
    SCHEMA_VERSION,
    ValidationError,
    build_ground_truth_manifest,
    serialize_manifest,
)


def valid_manifest():
    return build_ground_truth_manifest(
        latitude_deg=60.1699,
        longitude_deg=24.9384,
        timestamp="2026-11-30T08:30:00Z",
        h_acc_m=0.5,
        v_acc_m=1.0,
        correction_source="has_e6b",
    )


def test_manifest_schema():
    manifest = valid_manifest()

    assert manifest["schema"] == SCHEMA_NAME
    assert manifest["schema_version"] == SCHEMA_VERSION


def test_correction_sources():
    assert CORRECTION_SOURCES == {
        "has_e6b",
        "has_idd_ntrip",
        "ppk_rinex",
    }


@pytest.mark.parametrize(
    "latitude",
    [-91, 91, float("inf"), float("nan")],
)
def test_invalid_latitude(latitude):
    with pytest.raises(ValidationError):
        build_ground_truth_manifest(
            latitude_deg=latitude,
            longitude_deg=0,
            timestamp="2026-11-30T08:30:00Z",
            h_acc_m=1,
            v_acc_m=1,
            correction_source="has_e6b",
        )


def test_invalid_longitude():
    with pytest.raises(ValidationError):
        build_ground_truth_manifest(
            latitude_deg=0,
            longitude_deg=181,
            timestamp="2026-11-30T08:30:00Z",
            h_acc_m=1,
            v_acc_m=1,
            correction_source="has_e6b",
        )


def test_boolean_is_not_numeric():
    with pytest.raises(ValidationError):
        build_ground_truth_manifest(
            latitude_deg=True,
            longitude_deg=0,
            timestamp="2026-11-30T08:30:00Z",
            h_acc_m=1,
            v_acc_m=1,
            correction_source="has_e6b",
        )


def test_numeric_overflow_rejected():
    with pytest.raises(ValidationError):
        build_ground_truth_manifest(
            latitude_deg=10**10000,
            longitude_deg=0,
            timestamp="2026-11-30T08:30:00Z",
            h_acc_m=1,
            v_acc_m=1,
            correction_source="has_e6b",
        )


def test_invalid_correction_source():
    with pytest.raises(ValidationError):
        build_ground_truth_manifest(
            latitude_deg=0,
            longitude_deg=0,
            timestamp="2026-11-30T08:30:00Z",
            h_acc_m=1,
            v_acc_m=1,
            correction_source="ordinary_gps",
        )


def test_accuracy_must_be_nonnegative():
    with pytest.raises(ValidationError):
        build_ground_truth_manifest(
            latitude_deg=0,
            longitude_deg=0,
            timestamp="2026-11-30T08:30:00Z",
            h_acc_m=-1,
            v_acc_m=1,
            correction_source="has_e6b",
        )


def test_timestamp_normalization():
    manifest = build_ground_truth_manifest(
        latitude_deg=0,
        longitude_deg=0,
        timestamp="2026-11-30T10:30:00+02:00",
        h_acc_m=1,
        v_acc_m=1,
        correction_source="has_e6b",
    )

    assert manifest["timestamp_utc"] == "2026-11-30T08:30:00Z"


def test_naive_timestamp_rejected():
    with pytest.raises(ValidationError):
        build_ground_truth_manifest(
            latitude_deg=0,
            longitude_deg=0,
            timestamp="2026-11-30T08:30:00",
            h_acc_m=1,
            v_acc_m=1,
            correction_source="has_e6b",
        )


def test_authentication_is_not_inferred():
    manifest = valid_manifest()

    assert manifest["osnma"]["osnma_authenticated"] is False
    assert manifest["osnma"]["status"] == "not_checked"


def test_authenticated_flag_requires_checked_status():
    with pytest.raises(ValidationError):
        build_ground_truth_manifest(
            latitude_deg=0,
            longitude_deg=0,
            timestamp="2026-11-30T08:30:00Z",
            h_acc_m=1,
            v_acc_m=1,
            correction_source="has_e6b",
            osnma_authenticated=True,
            osnma_status="not_checked",
        )


def test_authenticated_flag_can_be_supplied_with_status():
    manifest = build_ground_truth_manifest(
        latitude_deg=0,
        longitude_deg=0,
        timestamp="2026-11-30T08:30:00Z",
        h_acc_m=1,
        v_acc_m=1,
        correction_source="has_e6b",
        osnma_authenticated=True,
        osnma_status="authenticated",
    )

    assert manifest["osnma"]["osnma_authenticated"] is True
    assert manifest["osnma"]["status"] == "authenticated"


def test_non_json_provenance_rejected():
    with pytest.raises(ValidationError):
        build_ground_truth_manifest(
            latitude_deg=0,
            longitude_deg=0,
            timestamp="2026-11-30T08:30:00Z",
            h_acc_m=1,
            v_acc_m=1,
            correction_source="has_e6b",
            receiver_provenance={"invalid": object()},
        )


def test_deterministic_serialization():
    manifest = valid_manifest()

    first = serialize_manifest(manifest)
    second = serialize_manifest(manifest)

    assert first == second
    assert json.loads(first) == manifest


def test_serialization_rejects_nan():
    with pytest.raises(ValidationError):
        serialize_manifest({"value": float("nan")})
