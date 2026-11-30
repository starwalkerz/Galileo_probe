
# Galileo Probe

**A stdlib-first, vendor-neutral ground-truth geotagging primitive for field observations and drone imagery.** MIT licensed.

`galileo-probe` consumes positioning solutions produced by external Galileo High Accuracy Service (HAS), PPP, or post-processed kinematic (PPK) tooling and emits a versioned JSON manifest that can be associated with `Geo_Probe` raster grids.

This repository is a scaffold and integration layer, not a Galileo HAS receiver or decoder.

## Design principles

- Zero paid APIs and zero mandatory credentials in the core.
- Python standard library only for validation, schema construction and JSON.
- External decoders are isolated behind `has_bridge.py`.
- Optional hardware and software integrations are isolated under `galileo_probe/integrations/`.
- Domain-specific annotations are isolated under `galileo_probe/domains/`.
- Position, accuracy and authentication claims remain explicit provenance fields.
- No regulatory, survey-grade, or universal accuracy guarantee is implied.

## Accuracy and service caveats

Galileo HAS is a correction service, not a blanket guarantee of 20 cm positioning in every field environment. Achieved accuracy depends on receiver capability, antenna quality and placement, constellation visibility, convergence time, correction availability, multipath, atmospheric conditions, and solution mode.

The manifest records accuracy values reported by the upstream solver. It does not independently verify them.

The core does not decode E6-B, implement HAS Internet Data Distribution (IDD), perform PPP, or verify OSNMA cryptographic status. Those capabilities require a compatible receiver/decoder and explicit adapter work.

`osnma_authenticated` must only be set true when an upstream component has actually validated the relevant authentication evidence. `not_checked` is the default status.

## Installation

```bash
git clone https://github.com/starwalkerz/Galileo_probe.git
cd Galileo_probe
python -m pip install -e .
```

Development dependencies:

```bash
python -m pip install -e ".[dev]"
pytest
ruff check .
mypy galileo_probe
```

Optional MAVLink support:

```bash
python -m pip install -e ".[drone]"
```

The `drone` extra installs `pymavlink`. The MAVLink adapter translates `GPS_RAW_INT` and `GLOBAL_POSITION_INT` telemetry. A vendor-neutral adapter also maps user-defined telemetry fields.

These adapters do not authenticate GNSS, verify HAS corrections, infer metre-level accuracy from DOP values, or establish camera-exposure synchronization.

## Output contract

The versioned contract is `galileo-probe.ground_truth / 1.0.0`.

It includes:

- WGS84 coordinates and optional ellipsoid/geoid heights with datum labels.
- Horizontal and vertical accuracy values (`h_acc_m`, `v_acc_m`).
- Correction source: `has_e6b`, `has_idd_ntrip`, or `ppk_rinex`.
- OSNMA authentication boolean and a separate status string.
- Camera trigger provenance.
- `geo_probe_grid_alignment` metadata for the consuming Geo_Probe grid.
- Optional receiver provenance.

The package validates numeric finiteness and coordinate ranges and serializes JSON with `allow_nan=False`.

It does not silently infer geoid separation, transform datums, or snap coordinates to a raster grid. Grid alignment metadata must be produced by a caller that knows the target Geo_Probe grid definition.

## Decoder bridge

Set `GALILEO_PROBE_HAS_COMMAND` to an external decoder command that emits newline-delimited JSON objects on stdout:

```bash
export GALILEO_PROBE_HAS_COMMAND="/path/to/decoder --your-options"
galileo-probe-has-bridge
```

Or pass a command directly:

```bash
galileo-probe-has-bridge /path/to/decoder --your-options
```

Decoder output is intentionally treated as opaque JSON records. A production adapter should map a documented decoder output schema into the `build_ground_truth_manifest()` arguments.

Do not pipe arbitrary decoder fields into trusted provenance without validating their semantics.

## Integrations

### Drone telemetry

`galileo_probe.integrations.drone_user_defined` provides a vendor-neutral mapping adapter.

`galileo_probe.integrations.drone_mavlink` provides basic MAVLink translation for:

- `GPS_RAW_INT`
- `GLOBAL_POSITION_INT`

The MAVLink module imports `pymavlink` lazily. Basic message translation does not require the optional dependency.

### NodeODM / OpenDroneMap

`galileo_probe.integrations.nodeodm` converts eligible ground-truth manifests into an ODM-compatible `geo.txt` file.

It supports:

- EPSG:4326 longitude/latitude coordinate output.
- Ellipsoidal altitude.
- Optional horizontal and vertical accuracy columns.
- Accuracy threshold filtering.
- Optional filtering using the upstream OSNMA authentication boolean.
- Duplicate image filename detection.
- A JSON export report.

The exporter does not independently verify OSNMA, guarantee reconstruction accuracy, or turn camera-position priors into physical ground control points.

See [`docs/nodeodm-workflow.md`](docs/nodeodm-workflow.md) for the workflow.

## Domain annotations

`galileo_probe.domains` provides independent domain-specific annotation builders.

The domain layer preserves measurements and supplied provenance. It does not independently establish scientific validity, regulatory compliance, carbon stocks, cadastral boundaries, or survey certification.

## Architecture

```text
galileo_probe/
├── __init__.py
├── core.py
├── has_bridge.py
├── integrations/
│   ├── __init__.py
│   ├── drone_user_defined.py
│   ├── drone_mavlink.py
│   └── nodeodm.py
└── domains/
    ├── __init__.py
    ├── _common.py
    ├── user_defined.py
    ├── canopy_agroforestry.py
    ├── boundary_cadastre.py
    ├── hydrology_peatland.py
    ├── soil_carbon_sampling.py
    └── infrastructure_energy.py
```

Repository-level documentation and tests remain outside the importable package.

## Roadmap

1. Add documented HASlib/RTKLIB-demo5 output adapters and fixture-based tests.
2. Add optional NTRIP transport configuration using `GALILEO_HAS_NTRIP_*`.
3. Add OSNMA status ingestion with a clearly defined trust boundary.
4. Add MAVLink `CAMERA_IMAGE_CAPTURED` and exposure-synchronized position handling.
5. Define the Geo_Probe `RasterReferenceGrid` interchange contract and reproducible coordinate-to-pixel alignment checks.
6. Add RINEX/PPK workflow documentation and field-validation datasets.

## License

MIT. See `LICENSE`.
