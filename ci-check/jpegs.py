import sys
from pathlib import Path
import PIL.Image
from labelformat import utils
n = bad = fall = 0
for f in Path(sys.argv[1]).rglob("*.jpg"):
    n += 1
    try: got = utils.get_jpeg_dimensions(f)
    except utils.ImageDimensionError: fall += 1; continue
    bad += got != PIL.Image.open(f).size
print(f"EXTRA coco val2017: {n} JPEG files, {bad} sizes differ from Pillow, {fall} not read from the header")
