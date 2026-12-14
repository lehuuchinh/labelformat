import sys, tempfile, logging
from pathlib import Path
from labelformat.formats.coco import COCOObjectDetectionInput
from labelformat.formats.yolov8 import YOLOv8ObjectDetectionOutput
logging.disable(logging.CRITICAL)
for name in ("instances_val2017.json", "instances_train2017.json"):
    with tempfile.TemporaryDirectory() as d:
        src = COCOObjectDetectionInput(input_file=Path(sys.argv[1]) / name)
        YOLOv8ObjectDetectionOutput(output_file=Path(d) / "data.yaml", output_split="train").save(src)
        rows = edge = bad = 0
        for f in (Path(d) / "labels").rglob("*.txt"):
            for line in f.read_text().splitlines():
                cx, cy, w, h = map(float, line.split()[1:]); rows += 1
                bad += not all(0 <= v <= 1 for v in (cx, cy, w, h))
                edge += cx - w / 2 < -1e-9 or cy - h / 2 < -1e-9 or cx + w / 2 > 1 + 1e-9 or cy + h / 2 > 1 + 1e-9
        print(f"REAL {name}: {rows} boxes written, {bad} with a value outside [0, 1], {edge} that reach past the image")
