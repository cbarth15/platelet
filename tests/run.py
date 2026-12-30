"""usage: python3 tests/run.py ./platelet-bench BIOS TESTS_DIR [filter]
Compares the emulator with ps1-tests' console captures: printed lines (in order) and VRAM (15-bit pixels)."""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
import numpy as np
emu, bios, root = sys.argv[1:4]; filt = sys.argv[4] if len(sys.argv) > 4 else ""
FRAMES = os.environ.get("FRAMES", "900")
def lines(t): return [l for l in (re.sub(r"^% ?", "", s.rstrip()) for s in re.split(r"\r?\n", t)) if l]
def run(exe):
    d = exe.parent; log = d/"psx.log"; pic = d/"vram.png"; bits = re.search(r"\d+bit", exe.stem)
    if not pic.exists() and bits: pic = d/f"vram-{bits[0]}.png"
    with tempfile.TemporaryDirectory() as t:
        p = subprocess.run([emu, FRAMES, t+"/o", "-", "--bios", bios, "--card", t+"/c", "--tty", *os.environ.get("ARGS", "").split(), str(exe)], capture_output=True)
        out = lines(p.stdout.decode("latin1"))
        if os.environ.get("KEEP"): Path(os.environ["KEEP"], exe.stem+".log").write_text("\n".join(out))
        if p.returncode: return f"CRASH  {exe.relative_to(root)} {p.returncode} {p.stderr[-200:]}"
        ok = True; det = ""
        if log.exists():
            want = lines(log.read_text("latin1")); at = n = 0
            for l in want:
                if l in out[at:]: at = out.index(l, at)+1; n += 1
            ok &= n == len(want); det += f"TTY {n}/{len(want)} "
        if pic.exists():
            v = np.fromfile(t+"/o.vram", "<u2").reshape(512, 1024) & 0x7FFF
            r = np.asarray(Image.open(pic).convert("RGB")).astype(np.uint16) >> 3
            r = r[..., 0] | r[..., 1] << 5 | r[..., 2] << 10
            same = v[:r.shape[0], :r.shape[1]] == r
            a, s = same.mean()*100, same[:240, :320].mean()*100
            ok &= a == 100 or s == 100; det += f"VRAM {a:.3f}% screen {s:.3f}%"
        return f"{('PASS' if ok else 'FAIL') if det else 'NO REF':6} {str(exe.relative_to(root).with_suffix('')):48} {det}"
with ThreadPoolExecutor(16) as ex:
    r = list(ex.map(run, sorted(p for p in Path(root).rglob("*.exe") if filt in str(p))))
print("\n".join(r)); print({k: sum(x.startswith(k) for x in r) for k in ("PASS", "FAIL", "NO REF", "CRASH")})
