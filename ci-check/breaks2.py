import pathlib, subprocess, sys
SETS = {
 "jpeg": ("src/labelformat/utils.py", "tests/unit/test_utils.py", [
  ("marker not checked", "if len(marker) < 2 or marker[0] != 0xFF:", "if len(marker) < 2:"),
  ("length not checked", "if length < 2:", "if False:"),
  ("start not checked", 'if img_file.read(2) != b"\\xff\\xd8":', 'if len(img_file.read(2)) < 2:'),
  ("frame header may be short", "if len(dimensions) < 4:", "if False:"),
  ("length 2 refused", "if length < 2:", "if length <= 20:"),
 ]),
 "kitti": ("src/labelformat/formats/kitti.py", "tests/unit/formats/test_kitti.py", [
  ("no continue", "                continue\n", ""),
 ]),
}
path, tests, breaks = SETS[pathlib.Path("ci-check/which").read_text().strip()]
P = pathlib.Path(path); src = P.read_text(encoding="utf-8"); missed = 0
def run():
    try:
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "--no-header", "--tb=no", tests], capture_output=True, text=True, timeout=60)
        return r.returncode, r.stdout.strip().splitlines()[-1]
    except subprocess.TimeoutExpired:
        return "hang", "no end after 60 s"
code, last = run(); print("control", code, last); assert code == 0
for name, old, new in breaks:
    assert src.count(old) == 1, (name, src.count(old))
    P.write_text(src.replace(old, new), encoding="utf-8")
    code, last = run()
    P.write_text(src, encoding="utf-8")
    found = code in (1, "hang"); missed += not found
    print("found " if found else "MISSED", name, "|", last, flush=True)
sys.exit(missed)
