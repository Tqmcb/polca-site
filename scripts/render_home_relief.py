"""Render the atlas basemap from public Mapzen Terrarium elevation tiles.

Optional cartography build, independent of the static site generator.
Usage: python render_home_relief.py CACHE_DIR OUTPUT.webp [--thumbnail MINI.webp].
Requires NumPy and Pillow.
Coordinates derive from the same Natural Earth geometry as the detailed topic map.
"""

from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
import argparse
import json
from atlas_projection import WIDTH, HEIGHT, CENTRE_X, CENTRE_Y, projection, project
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
PIXELS = 2
ZOOM = 7


def main(cache, output):
    cache.mkdir(parents=True, exist_ok=True)
    geography = json.loads((ROOT / "content/home-map.json").read_text())
    ring = geography["country"]["coordinates"][0]
    params = projection(ring)
    cosine, scale, cx, cy = params

    def image_point(lon, lat):
        x, y = project(lon, lat, params)
        return x * PIXELS, y * PIXELS

    # Reproject a regular geographic output grid into Web Mercator tile pixels.
    x, y = np.meshgrid(
        np.arange(WIDTH * PIXELS) / PIXELS, np.arange(HEIGHT * PIXELS) / PIXELS
    )
    lon = ((x - CENTRE_X) / scale + cx) / cosine
    lat = -((y - CENTRE_Y) / scale + cy)
    world = 256 * 2**ZOOM
    mx = (lon + 180) * world / 360
    my = (1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) * world / 2
    xmin, xmax = int(mx.min()) // 256, (int(mx.max()) + 1) // 256
    ymin, ymax = int(my.min()) // 256, (int(my.max()) + 1) // 256
    heights = np.empty(
        ((ymax - ymin + 1) * 256, (xmax - xmin + 1) * 256), dtype=np.float32
    )

    def tile(pair):
        tx, ty = pair
        dest = cache / f"{ZOOM}-{tx}-{ty}.png"
        if not dest.is_file():
            url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{ZOOM}/{tx}/{ty}.png"
            with urlopen(url, timeout=40) as response:
                raw = response.read()
            Image.open(BytesIO(raw)).verify()
            dest.write_bytes(raw)
        rgb = np.array(Image.open(dest).convert("RGB"), dtype=np.float32)
        return tx, ty, rgb[:, :, 0] * 256 + rgb[:, :, 1] + rgb[:, :, 2] / 256 - 32768

    with ThreadPoolExecutor(max_workers=6) as pool:
        pairs = [
            (tx, ty) for tx in range(xmin, xmax + 1) for ty in range(ymin, ymax + 1)
        ]
        for tx, ty, data in pool.map(tile, pairs):
            i, j = (ty - ymin) * 256, (tx - xmin) * 256
            heights[i : i + 256, j : j + 256] = data
    mx -= xmin * 256
    my -= ymin * 256
    ix, iy = mx.astype(int), my.astype(int)
    a, b = mx - ix, my - iy
    z = (
        (1 - a) * (1 - b) * heights[iy, ix]
        + a * (1 - b) * heights[iy, ix + 1]
        + (1 - a) * b * heights[iy + 1, ix]
        + a * b * heights[iy + 1, ix + 1]
    )
    # Traditional elevation tints with northwest illumination. The same
    # terrain continues beyond the national border in a subdued ink.
    dy, dx = np.gradient(z)
    shade = np.clip((-0.65 * dx - 0.76 * dy) / 9, -1, 1)
    levels = [0, 60, 170, 330, 600, 1100, 1900, 2600]
    colors = np.array([
        [154, 204, 184], [179, 213, 179], [210, 221, 175], [228, 213, 156],
        [206, 170, 119], [173, 131, 98], [183, 166, 145], [244, 236, 218],
    ])
    rgb = np.stack([np.interp(z, levels, channel) for channel in colors.T], axis=-1)
    rgb += shade[:, :, None] * np.array([43, 45, 37])
    surface = Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))
    size = surface.size
    mask = Image.new("L", size, 0)
    boundary = [image_point(*coord[:2]) for coord in ring]
    ImageDraw.Draw(mask).polygon(boundary, fill=255)
    context = np.array([232, 236, 220]) + shade[:, :, None] * 16
    sea = z < -1
    context[sea] = [207, 228, 224]
    outside = Image.fromarray(np.uint8(np.clip(context, 0, 255)))
    ink = ImageDraw.Draw(surface)
    for river in geography["rivers"]:
        geom = river["geometry"]
        streams = (
            geom["coordinates"]
            if geom["type"] == "MultiLineString"
            else [geom["coordinates"]]
        )
        for stream in streams:
            ink.line(
                [image_point(*coord[:2]) for coord in stream], fill="#57999c", width=2
            )
    atlas = Image.composite(surface, outside, mask.filter(ImageFilter.GaussianBlur(0.6)))
    ImageDraw.Draw(atlas).line(boundary + [boundary[0]], fill="#638879", width=2, joint="curve")
    atlas.save(output, "WEBP", quality=88, method=6)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--thumbnail", type=Path)
    opts = parser.parse_args()
    main(opts.cache, opts.output)
    if opts.thumbnail:
        with Image.open(opts.output) as base:
            base.thumbnail((350, 350), Image.Resampling.LANCZOS)
            base.save(opts.thumbnail, quality=84, method=6)
