#!/usr/bin/env python3
import argparse, collections, pathlib, re, subprocess, sys
ap = argparse.ArgumentParser(); ap.add_argument("--set", required=True, dest="s")
ap.add_argument("--start", type=int, required=True); ap.add_argument("--end", type=int, required=True)
a = ap.parse_args()
root = pathlib.Path(a.s); files = [root/"chapters"/f"ch{i:03d}.txt" for i in range(a.start, a.end+1)]
present = [f for f in files if f.exists()]
gate = subprocess.run([sys.executable, str(root/"quality_gate.py")]+[str(f) for f in present], capture_output=True, text=True)
lockname = {"a": "alpha", "b": "beta"}[a.s]
lock = subprocess.run([sys.executable, "tools/check_a.py", "--book", lockname, str(root/"chapters")], capture_output=True, text=True)
sents = collections.Counter()
for f in present:
    for s in re.split(r"[。！？\n]", f.read_text(encoding="utf-8")):
        s = s.strip()
        if len(s) >= 20: sents[s] += 1
dup = sum(1 for s,c in sents.items() if c > 1)
chars = sum(len(re.sub(r"\s","",f.read_text(encoding="utf-8"))) for f in present)
pathlib.Path("reports").mkdir(exist_ok=True)
out = pathlib.Path(f"reports/{a.s}-{a.start}-{a.end}.txt")
out.write_text(f"set={a.s} range={a.start}-{a.end} items={len(present)} missing={len(files)-len(present)} chars={chars} gate_pass={gate.stdout.count(': PASS')} gate_fail={gate.stdout.count(': FAIL')} lock_lines={len(lock.stdout.splitlines())} dup={dup}\n", encoding="utf-8")
print(out.read_text())
