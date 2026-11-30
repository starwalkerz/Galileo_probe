
# Galileo Probe integrations

Integrations translate external hardware and software observations
into normalized Galileo Probe records.

They are separate from the positioning core.

## MAVLink

`drone_mavlink.py` supports:

- GPS_RAW_INT
- GLOBAL_POSITION_INT

Install the optional dependency:

    pip install "galileo-probe[drone]"

The adapter is telemetry-only.

It does not:

- Control aircraft
- Send flight commands
- Guarantee positioning accuracy
- Verify HAS corrections
- Verify OSNMA
- Certify flight logs
- Synchronize imagery automatically
- Convert dilution-of-precision values into metre accuracy

Altitude references are explicitly preserved.

## User-defined drone integration

`drone_user_defined.py` supports arbitrary telemetry dictionaries.

Users can map their own field names to normalized fields.

Potential sources include:

- MAVLink
- PX4
- ArduPilot
- Companion computers
- Vendor SDKs
- Camera systems
- Robotics frameworks
- Custom flight loggers

No vendor-specific dependency is required.

## Architectural principle

Integrations translate external data.

Domains describe what an observation represents.

The core owns manifest validation and serialization.

External values remain external provenance until independently verified.


## NodeODM / OpenDroneMap

`nodeodm.py` exports Galileo Probe positioning manifests
into the OpenDroneMap camera geolocation format.

Capabilities:

- WGS84 camera coordinates
- Ellipsoidal altitude
- Horizontal accuracy metadata
- Vertical accuracy metadata
- Optional OSNMA assertion filtering
- Per-image camera trigger mapping
- Duplicate filename detection
- Accuracy threshold filtering
- Export audit report

No NodeODM client or GIS dependency is required.

Install:

    pip install galileo-probe

Usage:

    from galileo_probe.integrations.nodeodm import export_geo_txt

    report = export_geo_txt(
        manifests,
        "project/geo.txt",
        max_h_acc_m=0.5,
        max_v_acc_m=0.75,
    )

The exporter produces:

    geo.txt
    geo.report.json

The exporter currently supports EPSG:4326 only.

It requires WGS84 coordinates and ellipsoidal height.
Coordinate transformations must be performed externally.

Camera-position accuracy metadata is passed to ODM.
It does not guarantee absolute reconstruction accuracy.

OSNMA filtering uses the supplied manifest boolean.
It does not independently verify cryptographic authentication.

NodeODM remains an external photogrammetry service.
No NodeODM dependency is imported by Galileo Probe.

