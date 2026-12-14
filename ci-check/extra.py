import sys, tempfile, logging
from pathlib import Path
import PIL.Image
from labelformat.formats.kitti import KittiObjectDetectionInput
with tempfile.TemporaryDirectory() as d:
    d = Path(d); (d / "images").mkdir(); (d / "labels").mkdir()
    PIL.Image.new("RGB", (10, 10)).save(d / "images" / "a.jpg")
    try: print("EXTRA", sys.argv[1], list(KittiObjectDetectionInput(d / "labels", "cat").get_labels()))
    except Exception as e: print("EXTRA", sys.argv[1], type(e).__name__)
