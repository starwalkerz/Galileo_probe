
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
