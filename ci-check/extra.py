"""What get_image_dimensions says about broken files and about PNG files named .jpg."""
import io, os, sys, random, tempfile, multiprocessing as mp
from pathlib import Path
import PIL.Image, PIL.features
from labelformat import utils
def call(path, q):
    try: q.put(("size", utils.get_image_dimensions(path)))
    except Exception as e: q.put((type(e).__name__, ""))
def timed(path, seconds=10):
    q = mp.Queue(); p = mp.Process(target=call, args=(path, q)); p.start()
    try: r = q.get(timeout=seconds)
    except Exception: r = ("HANG", f"{seconds} s")
    p.kill(); return r
if __name__ == "__main__":
    which = sys.argv[1]; random.seed(0)
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); good = io.BytesIO()
        PIL.Image.effect_noise((320, 200), 60).convert("RGB").save(good, "JPEG"); good = good.getvalue()
        for name, data in {"4096 zero bytes": bytes(4096), "cut after the first marker": good[:4], "cut in the middle": good[: len(good) // 2], "empty": b""}.items():
            f = d / "x.jpg"; f.write_bytes(data); print("EXTRA", which, name, "->", *timed(f))
        wrong = hang = n = 0; shown = []
        for i in range(400):
            w, h = random.randint(900, 1500), random.randint(900, 1500)
            f = d / f"{i}.jpg"
            PIL.Image.frombytes("RGB", (w, h), os.urandom(w * h * 3)).save(f, "PNG", compress_level=1)
            r = timed(f) if which == "old" else ("size", utils.get_image_dimensions(f)); n += 1
            if r[0] == "HANG": hang += 1
            elif r != ("size", (w, h)):
                wrong += 1; shown.append(f"{w}x{h} read as {r[1]}")
            size = f.stat().st_size; f.unlink()
        print("EXTRA", which, f"PNG files named .jpg (about {size // 10**6} MB each): {n}, wrong size {wrong}, hang {hang}", shown[:3])
