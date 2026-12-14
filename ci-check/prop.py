"""Clipping must not change which pixels of the image a polygon covers."""
import random
import numpy as np
from labelformat.formats import yolov8
from labelformat.mask_utils import multipolygon_to_mask
from labelformat.model.multipolygon import MultiPolygon
random.seed(0)
W, H = 40, 25
n = diff = pixels = outside = dropped = wrongly = 0
for i in range(20000):
    k = random.randint(3, 9)
    if i % 2:  # a star around a point: never crosses itself
        cx, cy = random.uniform(-15, W + 15), random.uniform(-15, H + 15)
        a = sorted(random.uniform(0, 6.283185) for _ in range(k))
        poly = [(cx + (r := random.uniform(2, 40)) * np.cos(t), cy + r * np.sin(t)) for t in a]
        poly = [(float(x), float(y)) for x, y in poly]
    else:  # any points, edges may cross
        poly = [(random.uniform(-30, W + 30), random.uniform(-30, H + 30)) for _ in range(k)]
    mp = MultiPolygon(polygons=[poly])
    before = multipolygon_to_mask(mp, width=W, height=H)
    c = yolov8._clip_multipolygon(multipolygon=mp, width=W, height=H)
    after = multipolygon_to_mask(c, width=W, height=H)
    n += 1
    if not c.polygons:
        dropped += 1; wrongly += bool(before.any())
    d = int((before != after).sum()); diff += d > 0; pixels += d
    outside += any(not (0 <= x / W <= 1 and 0 <= y / H <= 1) for p in c.polygons for x, y in p)
print(f"PROP polygons {n}, masks that differ {diff} ({pixels} pixels), with a value outside [0, 1] {outside}, dropped {dropped}, of these with pixels in the image {wrongly}")
assert outside == 0 and wrongly == 0
