
# Galileo Probe → NodeODM → Geo_Probe

## 1. Overview

This workflow connects three independent open-source components.

| Component | Responsibility |
|---|---|
| Galileo Probe | Positioning observations and camera geolocation provenance |
| NodeODM / ODM | Photogrammetric reconstruction |
| Geo_Probe | Satellite imagery analysis and raster alignment |

The integration does not introduce NodeODM or GIS dependencies
into Galileo Probe.

## 2. Data flow

    GNSS receiver / Galileo HAS decoder
                  |
                  v
             Galileo Probe
                  |
                  v
       ground-truth manifests
                  |
                  v
       integrations/nodeodm.py
                  |
                  v
               geo.txt
                  |
                  v
             NodeODM / ODM
                  |
          +-------+-------+
          |               |
          v               v
      Orthophoto        Elevation
          |               |
          +-------+-------+
                  |
                  v
              Geo_Probe
                  |
                  v
       Sentinel-2 reference grid
                  |
                  v
       Multispectral analysis
                  |
                  v
       Research and training data

## 3. Prepare camera observations

Each image needs a corresponding Galileo Probe manifest.

The manifest must contain:

- WGS84 latitude and longitude
- Ellipsoidal height
- Timestamp
- Horizontal accuracy
- Vertical accuracy
- Correction-source metadata
- OSNMA status
- Camera-trigger metadata containing the image filename

Example:

    camera_trigger = {
        "image_name": "DJI_0001.JPG"
    }

The camera trigger should be synchronized with the
positioning observation.

A nearby GNSS position is not automatically the
camera's exposure-time position.

## 4. Generate geo.txt

Install Galileo Probe:

    pip install -e .

Create the exporter:

    from galileo_probe.core import build_ground_truth_manifest
    from galileo_probe.integrations.nodeodm import export_geo_txt

    manifests = []

    # Append one validated manifest per camera exposure.

    report = export_geo_txt(
        manifests,
        "project/geo.txt",
        max_h_acc_m=0.50,
        max_v_acc_m=0.75,
        require_osnma_authenticated=False,
    )

    print(report)

The exporter creates:

    project/
        geo.txt
        geo.report.json

The first line of geo.txt identifies the projection.

    EPSG:4326

Each following line contains:

    image_name longitude latitude altitude yaw pitch roll h_acc v_acc

The exporter uses zero placeholders for unavailable
camera angles when accuracy columns are included.

Accuracy values are passed through as supplied by the
positioning solution.

They are not independently certified by Galileo Probe.

## 5. OSNMA filtering

The exporter supports:

    require_osnma_authenticated=True

This filters observations using the manifest's
`osnma_authenticated` boolean.

Important:

This is a filter on an upstream assertion.

Galileo Probe does not cryptographically verify OSNMA
inside the NodeODM adapter.

A production workflow should retain the original decoder
evidence and its verification provenance.

## 6. Run NodeODM

Place geo.txt alongside the source images in the
NodeODM project input.

For local ODM, place geo.txt in the project directory
or provide its path using the --geo argument.

For NodeODM, upload the geolocation file together
with the image files using the task upload interface.

Then start the reconstruction.

The geo.txt file supplies camera-position priors.

It does not replace physical ground control points
or independent accuracy checkpoints.

## 7. Photogrammetric outputs

Typical outputs include:

- Orthophoto
- Digital surface model
- Digital terrain model
- Point cloud
- Textured 3D model

Retain the original coordinate reference system,
vertical datum, reconstruction parameters and
processing logs.

Do not assume that a high-resolution orthophoto
has equivalent absolute positional accuracy.

## 8. Geo_Probe integration

After reconstruction, inspect the output rasters.

Before combining them with Sentinel-2 imagery:

1. Inspect the ODM raster CRS.
2. Inspect horizontal and vertical coordinate references.
3. Inspect pixel resolution and affine transform.
4. Inspect nodata and mask information.
5. Check image acquisition dates.
6. Check temporal compatibility.
7. Reproject onto the intended reference grid.
8. Resample using a method appropriate to the data.

For categorical data, use nearest-neighbour resampling.

For continuous elevation data, select a suitable
interpolation method.

For reflectance data, account for radiometric
calibration and spectral-band compatibility.

A 10 m Sentinel-2 reference grid does not itself
make a drone-derived raster spectrally equivalent
to Sentinel-2.

## 9. Training-data considerations

Potential applications:

- Canopy cover estimation
- Agroforestry structure
- Vegetation segmentation
- Field boundary delineation
- Tree-crown detection
- Terrain analysis
- Land-cover classification

Drone-derived observations can provide useful
high-resolution reference data.

However, training labels require:

- Temporal matching
- Spatial registration
- Independent validation
- Appropriate sampling
- Sensor and spectral compatibility
- Explicit uncertainty tracking

A DSM minus DTM difference can produce a
canopy-height-related surface where the terrain
model and surface model are suitable.

It is not automatically a biomass or carbon-stock
measurement.

## 10. Accuracy and validation

Keep these concepts separate:

### Positioning accuracy

Quality of the GNSS camera-position solution.

### Relative photogrammetric accuracy

Internal consistency of the reconstructed image geometry.

### Absolute geospatial accuracy

Agreement between reconstructed coordinates and
independent reference coordinates.

### Scientific measurement accuracy

Agreement between derived environmental measurements
and independently validated observations.

These are different quantities.

Galileo Probe addresses positioning provenance.
NodeODM performs photogrammetric reconstruction.
Geo_Probe performs downstream geospatial analysis.

Independent checkpoints remain necessary when
quantitative accuracy claims are made.

## 11. Architectural principle

Galileo Probe does not depend on ODM.

NodeODM does not depend on Galileo Probe.

The integration is a file-format translation boundary.

This preserves vendor neutrality and permits the
same positioning manifests to be consumed by
other photogrammetry systems.
