
# Galileo Probe Architecture

## 1. Purpose

Galileo Probe is a standard-library-first positioning observation
and ground-truth geotagging primitive.

It provides:

- Positioning manifest construction
- Coordinate validation
- Timestamp normalization
- Accuracy metadata preservation
- Correction-source provenance
- OSNMA status recording
- Deterministic JSON serialization
- Optional external decoder integration
- Optional hardware and domain adapters

It does not implement its own Galileo HAS positioning engine.

## 2. Architectural layers

### Core

Location: `galileo_probe/core.py`

The core owns:

- Ground-truth schema
- Coordinate validation
- Timestamp validation
- Accuracy fields
- Correction-source enumeration
- Authentication metadata
- Provenance
- Serialization

The core has no mandatory third-party dependencies.

### HAS bridge

Location: `galileo_probe/has_bridge.py`

The bridge communicates with externally installed decoders.

It does not bundle a decoder or interpret authentication claims.

The external executable must provide JSON-line output.

### Integrations

Location: `galileo_probe/integrations/`

Integrations translate external hardware and telemetry.

Current integrations:

- Generic drone telemetry
- MAVLink GPS_RAW_INT
- MAVLink GLOBAL_POSITION_INT

Optional dependencies remain isolated.

### Domains

Location: `galileo_probe/domains/`

Domains describe application-specific observations.

Current domains:

- Canopy and agroforestry
- Boundary and cadastre
- Hydrology and peatland
- Soil and carbon sampling
- Infrastructure and energy
- User-defined protocols

Domain annotations remain separate from the core manifest.

## 3. Data flow

External GNSS receiver
    |
    v
External HAS / PPP / PPK decoder
    |
    v
HAS bridge or custom integration
    |
    v
Ground-truth manifest builder
    |
    v
Validation and serialization
    |
    v
JSON manifest
    |
    +---- GIS
    +---- Geo_Probe
    +---- Research datasets
    +---- Computer vision pipelines
    +---- Field audit workflows

Drone telemetry can enter through a separate integration path.

It must not automatically be classified as HAS-corrected positioning.

## 4. Provenance principles

Galileo Probe preserves externally supplied claims.

It does not independently establish:

- HAS correction validity
- OSNMA authentication
- Survey-grade accuracy
- Receiver calibration
- Legal boundary validity
- Scientific measurement validity

Reported accuracy is not equivalent to independently verified accuracy.

## 5. Altitude references

Altitude references must remain explicit.

Examples:

- Ellipsoidal height
- Mean sea level height
- Relative altitude above home

These values must not be silently treated as interchangeable.

## 6. Dependency policy

Core dependencies:

    None

Optional drone dependencies:

    pymavlink

Development dependencies:

    pytest
    ruff
    mypy
    build

No paid APIs or mandatory credentials are required.

## 7. Extension policy

New hardware integrations belong in `integrations/`.

New application-specific measurement protocols belong in `domains/`.

Changes to the ground-truth schema belong in `core.py`
and require corresponding tests and schema-version consideration.

The core should remain small and stable.
