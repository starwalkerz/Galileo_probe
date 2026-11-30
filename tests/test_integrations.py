
from __future__ import annotations

from types import SimpleNamespace

import pytest

from galileo_probe.integrations.drone_user_defined import (
    DroneFieldMapping,
    adapt_drone_observation,
)

from galileo_probe.integrations.drone_mavlink import (
    gps_raw_int_to_observation,
    global_position_int_to_observation,
)


def test_generic_drone_mapping():
    telemetry = {
        "gps_lat": -0.4212,
        "gps_lon": 35.2378,
        "height": 1824.52,
        "utc": "2026-11-30T08:30:00Z",
        "horizontal_error": 0.18,
    }

    mapping = DroneFieldMapping(
        latitude="gps_lat",
        longitude="gps_lon",
        altitude="height",
        timestamp="utc",
        horizontal_accuracy="horizontal_error",
    )

    observation = adapt_drone_observation(
        telemetry,
        mapping,
    )

    assert observation["latitude_deg"] == -0.4212
    assert observation["longitude_deg"] == 35.2378
    assert observation["altitude_m"] == 1824.52
    assert observation["reported_h_acc_m"] == 0.18


def test_generic_drone_does_not_infer_authentication():
    observation = adapt_drone_observation(
        {
            "latitude": 60.0,
            "longitude": 24.0,
        }
    )

    assert "osnma_authenticated" not in observation
    assert "correction_source" not in observation


def test_missing_coordinates_rejected():
    with pytest.raises(ValueError):
        adapt_drone_observation({"latitude": 60.0})


def test_invalid_telemetry_type_rejected():
    with pytest.raises(TypeError):
        adapt_drone_observation([])


def test_gps_raw_int_translation():
    message = SimpleNamespace(
        lat=-4212000,
        lon=352378000,
        alt=1824520,
        eph=18,
        epv=32,
        fix_type=6,
        satellites_visible=18,
        time_usec=1000000,
    )

    observation = gps_raw_int_to_observation(message)

    assert observation["latitude_deg"] == -0.4212
    assert observation["longitude_deg"] == 35.2378
    assert observation["altitude_m"] == 1824.52
    assert observation["altitude_reference"] == "MSL"
    assert observation["hdop_reported"] == 18
    assert observation["vdop_reported"] == 32
    assert "h_acc_m" not in observation


def test_global_position_translation():
    message = SimpleNamespace(
        lat=-4212000,
        lon=352378000,
        alt=1824520,
        relative_alt=120000,
        vx=120,
        vy=50,
        vz=-10,
    )

    observation = global_position_int_to_observation(message)

    assert observation["altitude_m"] == 1824.52
    assert observation["relative_altitude_m"] == 120.0
    assert observation["altitude_reference"] == "MSL"
    assert observation["relative_altitude_reference"] == "HOME"
    assert "h_acc_m" not in observation


def test_mavlink_adapter_does_not_claim_has():
    message = SimpleNamespace(
        lat=600000000,
        lon=240000000,
        alt=100000,
        eph=10,
        epv=10,
    )

    observation = gps_raw_int_to_observation(message)

    assert "correction_source" not in observation
    assert "osnma_authenticated" not in observation
