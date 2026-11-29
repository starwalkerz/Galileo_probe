
# Galileo_probe

**A stdlib-first, vendor-neutral ground-truth geotagging primitive for field
observations and drone imagery.** MIT licensed.

`galileo-probe` is designed to consume positioning solutions produced by
external Galileo High Accuracy Service (HAS), PPP, or post-processed kinematic
(PPK) tooling and emit a versioned JSON manifest that can be associated with
`geo-probe` raster grids.

This repository is a scaffold, not a Galileo HAS receiver or decoder.

## Design principles

- Zero paid APIs and zero mandatory credentials in the core.
- Python standard library only for validation, schema construction and JSON.
- External decoders are isolated behind `has_bridge.py`.
- Optional drone integrations are installed with `pip install "galileo-probe[drone]"`.
- Position, accuracy and authentication claims remain explicit provenance fields.
- No regulatory, survey-grade, or universal accuracy guarantee is implied.

## Accuracy and service caveats

Galileo HAS is a correction service, not a blanket guarantee of 20 cm positioning
in every field environment. Achieved accuracy depends on receiver capability,
antenna quality and placement, constellation visibility, convergence time,
correction availability, multipath, atmospheric conditions, and the solution
mode. The manifest records the accuracy bounds reported by the upstream solver;
it does not independently verify them.

The initial scaffold does not decode E6-B, implement HAS Internet Data
Distribution (IDD), perform PPP, or verify OSNMA cryptographic status. Those
capabilities require a compatible receiver/decoder and explicit adapter work.
`osnma_authenticated` must only be set true when an upstream component has
actually validated the relevant authentication evidence. `not_checked` is the
default status.

## Install

```bash
git clone https://github.com/starwalkerz/galileo-probe.git
cd galileo-probe
python -m pip install -e .
```

Development:

```bash
python -m pip install -e ".[dev]"
pytest
ruff check .
mypy galileo_probe
```

Optional drone support:

```bash
pip install "galileo-probe[drone]"
```

The `drone` extra reserves optional dependencies for MAVLink camera-trigger
ingestion (`pymavlink`) and EXIF metadata handling (`piexif`). The current
scaffold defines the manifest slot but does not yet implement those adapters.

## Output contract

The versioned contract is `galileo-probe.ground_truth / 1.0.0`. It includes:

- WGS84 coordinates and optional ellipsoid/geoid heights with datum labels.
- Horizontal and vertical accuracy values (`h_acc_m`, `v_acc_m`).
- Correction source: `has_e6b`, `has_idd_ntrip`, or `ppk_rinex`.
- OSNMA authentication boolean and a separate status string.
- Camera trigger provenance.
- `geo_probe_grid_alignment` metadata for the consuming Geo_Probe grid.

The package validates numeric finiteness and coordinate ranges and serializes
JSON with `allow_nan=False`. It does not silently infer geoid separation,
transform datums, or snap coordinates to a raster grid. Grid alignment metadata
must be produced by a caller that knows the target Geo_Probe grid definition.

## Decoder bridge

Set `GALILEO_PROBE_HAS_COMMAND` to an external decoder command that emits
newline-delimited JSON objects on stdout:

```bash
export GALILEO_PROBE_HAS_COMMAND="/path/to/decoder --your-options"
galileo-probe-has-bridge
```

Or pass a command directly:

```bash
galileo-probe-has-bridge /path/to/decoder --your-options
```

Decoder output is intentionally treated as opaque JSON records. A production
adapter should map a documented decoder output schema into the
`build_ground_truth_manifest()` arguments. Do not pipe arbitrary decoder
fields into trusted provenance without validating their semantics.

## Architecture

- `galileo_probe/core.py` — stdlib validation, schema builder and serialization.
- `galileo_probe/has_bridge.py` — subprocess JSON-lines bridge to external tools.
- `tests/` — contract and bridge smoke tests.

## Roadmap

1. Add documented HASlib/RTKLIB-demo5 output adapters and fixture-based tests.
2. Add optional NTRIP transport configuration using `GALILEO_HAS_NTRIP_*`.
3. Add OSNMA status ingestion with a clearly defined trust boundary.
4. Add optional MAVLink `CAMERA_IMAGE_CAPTURED` and EXIF timestamp adapters.
5. Define the Geo_Probe `RasterReferenceGrid` interchange contract and
   reproducible coordinate-to-pixel alignment checks.
6. Add RINEX/PPK workflow documentation and field-validation datasets.

## License

MIT. See `LICENSE`.
