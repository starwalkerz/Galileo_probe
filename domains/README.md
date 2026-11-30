# Galileo Probe Domain Modules

Galileo Probe separates positioning observations from domain-specific
interpretation and data collection.

The core provides GNSS provenance and observation metadata.

The domain layer provides optional record validation and structured
payload construction.

## Available domains

| Module | Purpose |
|---|---|
| `user_defined` | Arbitrary user-defined field schema |
| `canopy_agroforestry` | Canopy, crown, shade tree, understory |
| `boundary_cadastre` | Boundary waypoint observations |
| `hydrology_peatland` | Hydrology and peatland |
| `soil_carbon_sampling` | Soil sampling and laboratory records |
| `infrastructure_energy` | Energy and infrastructure inspections |

## User-defined fields

Users can create a custom schema without changing the library.

Supported types:

- string
- number
- integer
- boolean
- object
- array

Optional schema constraints:

- required
- minimum
- maximum
- enum

The system does not execute user-supplied code.

## Geo_Probe integration

Domain payloads can optionally require an expected Geo_Probe grid.

The following metadata is compared:

- grid ID
- CRS
- width
- height
- affine transform
- pixel size

A mismatch raises ValueError.

Galileo Probe does not silently reproject, resample, snap, or
modify a grid.

## Provenance

Every domain payload preserves:

- Horizontal accuracy
- Vertical accuracy
- OSNMA status
- Authentication status
- Correction source
- Correction timestamp
- Receiver metadata, if present
- Geo_Probe grid metadata

Preservation of metadata is not independent verification.

## Scientific boundaries

These domain modules are initial validation primitives.

They do not automatically:

- Calculate biomass
- Estimate soil carbon stocks
- Determine legal land boundaries
- Certify land-use classification
- Validate laboratory QA
- Verify sensor calibration
- Establish legal EUDR compliance
- Produce audit certification

Higher-confidence workflows require documented field methods,
multiple observations, calibration, remote sensing, appropriate
open-weight models where useful, human review and ground truth.