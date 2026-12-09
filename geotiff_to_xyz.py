"""
GeoTIFF (DGM / DEM) -> XYZ point file for 3D terrain models (e.g. Vectorworks site models).

Usage:
    python geotiff_to_xyz.py <folder_or_tif> [<more .tif> ...] --step 5 --out terrain_5m.xyz

    --step   take every n-th cell (1 = full 1 m resolution, 5 = 5 m grid, ...)
    --out    output file (all tiles merged into one file)
    --local  subtract an origin so coordinates are small (prints the origin used)

Needs: numpy, pillow, tifffile   (pip install -r requirements.txt)
No GDAL required. Works for single-band float GeoTIFFs with
ModelTiepoint + ModelPixelScale tags (e.g. DGM1 from LGLN Niedersachsen).
"""
import argparse
import glob
import os
import sys

import numpy as np
import tifffile
from PIL import Image

RASTER_TYPE_KEY = 1025  # GeoKey: 1 = PixelIsArea (tiepoint = cell corner), 2 = PixelIsPoint


def read_tile(path):
    """Read one GeoTIFF tile and return its heights and georeferencing."""
    with tifffile.TiffFile(path) as tif:
        page = tif.pages[0]
        tags = page.tags
        sx, sy, _ = tags["ModelPixelScaleTag"].value
        _, _, _, x0, y0, _ = tags["ModelTiepointTag"].value[:6]
        nodata = float(tags["GDAL_NODATA"].value) if "GDAL_NODATA" in tags else None
        geokeys = tags["GeoKeyDirectoryTag"].value if "GeoKeyDirectoryTag" in tags else ()
        try:
            z = np.asarray(Image.open(path), dtype=np.float64)
        except Exception:
            z = page.asarray().astype(np.float64)  # fallback (needs imagecodecs for LZW)

    pixel_is_area = True
    for i in range(4, len(geokeys), 4):
        if geokeys[i] == RASTER_TYPE_KEY:
            pixel_is_area = geokeys[i + 3] == 1

    # with PixelIsArea the tiepoint is the cell corner, so shift to the cell centre
    offset = 0.5 if pixel_is_area else 0.0
    return z, x0, y0, sx, sy, offset, nodata


def collect_files(inputs):
    """Accept folders and single .tif files and return a list of .tif paths."""
    files = []
    for item in inputs:
        if os.path.isdir(item):
            files += sorted(glob.glob(os.path.join(item, "*.tif")))
        else:
            files.append(item)
    return files


def tiles_to_points(files, step):
    """Merge all tiles into one dict {(x, y): z}, so shared tile edges are not duplicated."""
    points = {}
    for path in files:
        z, x0, y0, sx, sy, offset, nodata = read_tile(path)
        rows, cols = z.shape
        for r in range(0, rows, step):
            y = y0 - (r + offset) * sy
            for c in range(0, cols, step):
                value = z[r, c]
                if not np.isfinite(value) or (nodata is not None and value == nodata):
                    continue
                points[(x0 + (c + offset) * sx, y)] = value
        print(f"read {os.path.basename(path)}")
    return points


def write_xyz(points, out_path, local=False):
    """Write points as 'X Y Z' lines, sorted north to south, west to east."""
    ox = oy = 0.0
    if local:
        ox = min(x for x, _ in points)
        oy = min(y for _, y in points)
        print(f"local origin subtracted: X={ox}  Y={oy}")

    with open(out_path, "w") as fh:
        for x, y in sorted(points, key=lambda p: (-p[1], p[0])):
            fh.write(f"{x - ox:.2f} {y - oy:.2f} {points[(x, y)]:.2f}\n")
    print(f"wrote {len(points):,} points -> {out_path}")


def main():
    parser = argparse.ArgumentParser(description="Convert GeoTIFF terrain tiles to one XYZ file.")
    parser.add_argument("inputs", nargs="+", help="folders and/or .tif files")
    parser.add_argument("--step", type=int, default=1, help="take every n-th cell (default 1)")
    parser.add_argument("--out", default="terrain.xyz", help="output file (default terrain.xyz)")
    parser.add_argument("--local", action="store_true", help="use small local coordinates")
    args = parser.parse_args()

    if args.step < 1:
        sys.exit("--step must be 1 or larger")

    files = collect_files(args.inputs)
    if not files:
        sys.exit("no .tif files found")

    points = tiles_to_points(files, args.step)
    if not points:
        sys.exit("no valid height values found")
    write_xyz(points, args.out, args.local)


if __name__ == "__main__":
    main()
