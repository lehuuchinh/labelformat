import pathlib, subprocess, sys
P = pathlib.Path("src/labelformat/formats/yolov8.py")
SETS = {
 "odd": [
  ("check off", "if len(xy_points) % 2 != 0:", "if False:"),
  ("even refused", "if len(xy_points) % 2 != 0:", "if len(xy_points) % 2 == 0:"),
  ("counts from zero", "enumerate(file, start=1)", "enumerate(file)"),
  ("blank lines not counted", "for line_number, line in enumerate(file, start=1)\n                    if line.strip()", "for line_number, line in enumerate([l for l in file if l.strip()], start=1)"),
 ],
 "clip": [
  ("box left", "xmin=max(box.xmin, 0)", "xmin=box.xmin"),
  ("box top", "ymin=max(box.ymin, 0)", "ymin=box.ymin"),
  ("box right", "xmax=min(box.xmax, width)", "xmax=box.xmax"),
  ("box bottom", "ymax=min(box.ymax, height)", "ymax=box.ymax"),
  ("box outside kept, x", "if clipped.xmin >= clipped.xmax or clipped.ymin >= clipped.ymax:", "if clipped.ymin >= clipped.ymax:"),
  ("box outside kept, y", "if clipped.xmin >= clipped.xmax or clipped.ymin >= clipped.ymax:", "if clipped.xmin >= clipped.xmax:"),
  ("polygon left", "            (0, 0, 1),\n", ""),
  ("polygon right", "            (0, width, -1),\n", ""),
  ("polygon top", "            (1, 0, 1),\n", ""),
  ("polygon bottom", "            (1, height, -1),\n", ""),
  ("parts inside clipped too", "if all(0 <= x <= width and 0 <= y <= height for x, y in polygon):", "if False:"),
  ("no area kept", "if not math.isclose(_signed_area(polygon=clipped), 0.0, abs_tol=1e-6):", "if clipped:"),
  ("empty label written", "if obj.segmentation.polygons and not segmentation.polygons:", "if False:"),
 ],
}
which = pathlib.Path("ci-check/which").read_text().strip()
src = P.read_text(encoding="utf-8"); missed = 0
for name, old, new in SETS[which]:
    assert src.count(old) == 1, (name, src.count(old))
    P.write_text(src.replace(old, new), encoding="utf-8")
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "--no-header", "--tb=no", "tests/unit/formats/test_yolov8.py"], capture_output=True, text=True)
    P.write_text(src, encoding="utf-8")
    found = r.returncode == 1; missed += not found
    print("found " if found else "MISSED", name, "|", r.stdout.strip().splitlines()[-1], flush=True)
sys.exit(missed)
