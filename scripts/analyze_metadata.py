"""Analyse the photo metadata of each dataset.

Reads the metadata.csv of each dataset (written by create_metadata_csv.sh) and
prints one section per topic.

Usage: python scripts/analyze_metadata.py <metadata.csv> [<metadata.csv> ...]
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

PAUSE_S = 10  # a longer gap between two photos counts as a pause
COC_PX = 2  # blur (circle of confusion) still accepted as sharp, in pixels
DISTANCES_M = [1, 2, 3]  # camera-to-statue distances for detail size and depth of field
FULL_FRAME_DIAG_MM = 43.27  # diagonal of a 36 x 24 mm sensor ("35 mm equivalent")

pd.set_option("display.width", 120)


def dataset_name(csv):
    """The folder holding metadata.csv, or the one above it in the layout of the
    release archives (<name>/dataset/metadata.csv)."""
    folder = csv.resolve().parent
    return folder.parent.name if folder.name == "dataset" else folder.name


def load(csvs):
    """Read the metadata.csv files into one table, sorted in shooting order."""
    frames = []
    for csv in csvs:
        df = pd.read_csv(csv)
        df["dataset"] = dataset_name(csv)
        frames.append(df)
    m = pd.concat(frames, ignore_index=True)

    m["time"] = pd.to_datetime(
        m.SubSecDateTimeOriginal, format="%Y:%m:%d %H:%M:%S.%f%z"
    )
    m = m.sort_values(["dataset", "time"], ignore_index=True)
    m["number"] = m.FileName.str.extract(r"IMG_(\d+)", expand=False).astype(int)
    m["gap_s"] = m.groupby("dataset").time.diff().dt.total_seconds()
    m["shutter"] = (1 / m.ExposureTime).round()  # 0.000782 s -> 1279, i.e. 1/1279 s

    # Gravity vector "x y z" in g -> camera tilt (+ = looking up). Sign checked on the
    # photos: IMG_3703 (z = +0.65) looks up at the face, IMG_3665 (z = -0.21) looks down
    # at the base.
    acc = m.AccelerationVector.str.split(expand=True).astype(float).to_numpy()
    m["tilt_deg"] = np.degrees(np.arcsin(acc[:, 2] / np.linalg.norm(acc, axis=1)))

    # The compass gives the direction the camera looks (0 = north, 90 = east), so the
    # camera stands on the opposite side of the statue.
    m["position_deg"] = (m.GPSImgDirection + 180) % 360
    turn = m.groupby("dataset").GPSImgDirection.diff()
    m["turn_deg"] = (turn + 180) % 360 - 180  # 350 -> 10 is a +20 turn, not -340

    m["faces"] = m.RegionType.str.count("Face").fillna(0).astype(int)
    return m


def section(title):
    print(f"\n=== {title} " + "=" * (75 - len(title)))


def spread(s):
    """'min – max (median)' of one column, for compact tables."""
    return f"{s.min():.4g} – {s.max():.4g}  (median {s.median():.4g})"


def timeline(m):
    section("1. Timeline")
    for name, g in m.groupby("dataset"):
        minutes = (g.time.max() - g.time.min()).total_seconds() / 60
        missing = sorted(set(range(g.number.min(), g.number.max() + 1)) - set(g.number))
        pauses = g[g.gap_s > PAUSE_S]
        print(
            f"\n{name}: {len(g)} photos, IMG_{g.number.min()} to IMG_{g.number.max()}, "
            f"{len(missing)} numbers missing {missing}"
        )
        print(
            f"  {g.time.min():%H:%M:%S} to {g.time.max():%H:%M:%S} ({minutes:.1f} min)"
        )
        print(
            f"  time between photos: median {g.gap_s.median():.1f} s, "
            f"min {g.gap_s.min():.1f} s, max {g.gap_s.max():.1f} s"
        )
        listed = ", ".join(
            f"before {r.FileName} ({r.gap_s:.0f} s)" for r in pauses.itertuples()
        )
        print(f"  pauses over {PAUSE_S} s: {listed or 'none'}")


def camera(m):
    section("2. Camera geometry (1 = the same value in every photo)")
    geometry = [
        "Model",
        "LensModel",
        "FocalLength",
        "FocalLengthIn35mmFormat",
        "ImageWidth",
        "ImageHeight",
        "Orientation",
        "FocusPosition",
    ]
    print(m.groupby("dataset")[geometry].nunique().T)

    for name, g in m.groupby("dataset"):
        # A new run starts whenever the focus differs from the photo before.
        run = (g.FocusPosition != g.FocusPosition.shift()).cumsum()
        runs = g.groupby(run).agg(
            focus=("FocusPosition", "first"),
            photos=("FileName", "size"),
            first=("FileName", "first"),
            last=("FileName", "last"),
            light_value=("LightValue", "median"),
        )
        print(f"\n{name}: focus over the shoot (one line per run of equal values)")
        print(runs.to_string(index=False))


def exposure(m):
    section("3. Exposure and light")
    columns = [
        "shutter",
        "FNumber",
        "ISO",
        "LightValue",
        "BrightnessValue",
        "ColorTemperature",
        "HDRGain",
        "SignalToNoiseRatio",
        "CompositeImage",
    ]
    print(m.groupby("dataset")[columns].agg(spread).T)


def coverage(m):
    section("4. Coverage")
    print(m.groupby("dataset")[["tilt_deg", "GPSHPositioningError"]].agg(spread).T)
    for name, g in m.groupby("dataset"):
        positions = np.sort(g.position_deg.to_numpy())
        widest = np.diff(np.append(positions, positions[0] + 360)).max()
        loops = g.turn_deg.sum() / 360
        direction = "clockwise" if loops > 0 else "anticlockwise"

        # GPS positions in metres from their mean (1 degree of latitude = 110.5 km).
        lat0 = np.radians(g.GPSLatitude.mean())
        east = (g.GPSLongitude - g.GPSLongitude.mean()) * 111_320 * np.cos(lat0)
        north = (g.GPSLatitude - g.GPSLatitude.mean()) * 110_540
        radius = np.hypot(east, north).max()

        print(f"\n{name}:")
        print(
            f"  compass: {abs(loops):.1f} loops {direction} (seen from above), "
            f"median turn {g.turn_deg.abs().median():.1f}° per photo, "
            f"widest uncovered sector {widest:.0f}°"
        )
        print(
            f"  GPS: positions scattered up to {radius:.0f} m from their mean, "
            f"accuracy ±{g.GPSHPositioningError.median():.0f} m: too coarse for scale"
        )


def optics(m):
    section("5. Derived optics (from EXIF; Metashape refines them)")
    r = m.iloc[0]  # section 2 shows the geometry is the same in every photo
    w, h = r.ImageWidth, r.ImageHeight
    f_px = r.FocalLengthIn35mmFormat * np.hypot(w, h) / FULL_FRAME_DIAG_MM
    pixel_mm = r.FocalLength / f_px
    fov_w, fov_h = (2 * np.degrees(np.arctan(n / 2 / f_px)) for n in (w, h))
    print(
        f"focal length {r.FocalLength} mm = {f_px:.0f} px, pixel size {pixel_mm * 1000:.2f} µm"
    )
    print(f"field of view {fov_h:.0f}° wide x {fov_w:.0f}° tall (portrait)")

    f, c = r.FocalLength / 1000, COC_PX * pixel_mm / 1000  # in metres
    hyperfocal = f**2 / (r.FNumber * c)
    print(
        f"hyperfocal distance {hyperfocal:.1f} m (blur up to {COC_PX} px counts as sharp)"
    )
    for d in DISTANCES_M:
        near = hyperfocal * d / (hyperfocal + d)
        far = hyperfocal * d / (hyperfocal - d) if d < hyperfocal else np.inf
        print(
            f"  focused at {d} m: 1 px = {d / f_px * 1000:.2f} mm on the statue, "
            f"sharp from {near:.1f} to {far:.1f} m"
        )


def faces(m):
    section("6. Faces found by the iPhone (statue or passer-by: check by eye)")
    for name, g in m.groupby("dataset"):
        hits = g[g.faces > 0]
        print(
            f"{name}: {len(hits)} photos, {hits.faces.sum()} faces: "
            + " ".join(hits.FileName.str.removesuffix(".JPG"))
        )


def main():
    parser = argparse.ArgumentParser(
        description="Analyse the photo metadata of each dataset."
    )
    parser.add_argument(
        "csv",
        nargs="+",
        type=Path,
        help="metadata.csv of a dataset, written by create_metadata_csv.sh",
    )
    m = load(parser.parse_args().csv)
    timeline(m)
    camera(m)
    exposure(m)
    coverage(m)
    optics(m)
    faces(m)


if __name__ == "__main__":
    main()
