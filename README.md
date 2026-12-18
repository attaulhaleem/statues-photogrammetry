# Photogrammetric Reconstruction of Statues

3D reconstruction of two statues in the Jardin du Luxembourg, Paris:
- *La Liberté éclairant le monde* (Statue of Liberty), a bronze copy of Bartholdi's 1889 reduction
- *La Bocca della Verità* (Mouth of Truth), a marble statue by Jules Blanchard

The photos were taken with an iPhone 13 and processed in Agisoft Metashape Pro 2.3.2, and the models are scaled with tape measurements.
The full method and results are in the report: [docs/report.pdf](docs/report.pdf).

<p align="center">
  <img src="docs/figures/liberty_3879.jpg" height="300" alt="Statue of Liberty, photo">
  <img src="docs/figures/liberty_height.png" height="300" alt="Statue of Liberty, textured mesh">
  <img src="docs/figures/bocca_3587.jpg" height="300" alt="Bocca della Verità, photo">
  <img src="docs/figures/bocca_height.png" height="300" alt="Bocca della Verità, textured mesh">
</p>

## Results

| | Statue of Liberty | Bocca della Verità |
|---|---|---|
| Images (all aligned) | 183 | 187 |
| RMS reprojection error | 0.72 px | 0.94 px |
| Point cloud (cleaned) | 3 667 448 points | 8 667 187 points |
| Textured mesh | 2 077 424 faces | 2 621 594 faces |
| Scale bars, RMS error (control / check) | 3 / 1 mm | 2 / 1 mm |
| Height (model / published) | 2.871 m / 2.85 m | 1.625 m / – |

## Downloads

The photos and the reconstructions can be downloaded from the [latest release](https://github.com/attaulhaleem/statues-photogrammetry/releases/latest), one archive per statue:

| File | Contents |
|---|---|
| `statue_of_liberty.zip` | Photos, measurements and exports of the Statue of Liberty |
| `bocca_della_verita.zip` | Photos, measurements and exports of the Bocca della Verità |

Each archive has the same layout (shown for the Statue of Liberty; the Bocca files start with `bocca_` instead of `liberty_`):

```
statue_of_liberty/
├── dataset/
│   ├── metadata.csv               EXIF metadata of the photos
│   ├── images/                    photos of the statue
│   └── measurements/              photos of the tape measurements used for scaling
└── exports/
    ├── mesh/
    │   ├── liberty_mesh.obj       mesh with vertex colours and normals
    │   ├── liberty_mesh.mtl       material
    │   └── liberty_mesh.jpg       texture, 8192 × 8192 px
    ├── pointcloud/
    │   └── liberty_pointcloud.ply cleaned point cloud (binary PLY): position, normal, colour and confidence
    ├── cameras/
    │   └── liberty_cameras.xml    camera calibration and poses (Agisoft XML)
    └── reference/
        ├── liberty_markers.txt    estimated marker positions (CSV)
        └── liberty_scalebars.txt  scale bars: measured length, length in the model and error (CSV)
```

## Repository

```
statues-photogrammetry/
├── README.md
├── docs/
│   ├── report.pdf                 report with the method, analysis and results
│   ├── report.tex                 LaTeX source of the report
│   └── figures/                   images used in the report and this README
└── scripts/
    ├── create_metadata_csv.sh     writes the EXIF metadata of a folder of photos to a CSV file (needs ExifTool)
    └── analyze_metadata.py        summarises the metadata of one or more datasets (needs NumPy and pandas)
```

The archives already contain `metadata.csv`. To regenerate it and analyse both datasets, pass the paths of the unzipped archives:

```bash
scripts/create_metadata_csv.sh statue_of_liberty/dataset/images statue_of_liberty/dataset/metadata.csv
python scripts/analyze_metadata.py statue_of_liberty/dataset/metadata.csv bocca_della_verita/dataset/metadata.csv
```
