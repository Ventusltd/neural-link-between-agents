#!/usr/bin/env python3
"""Independent CC001 diagnostic: exact Python/JS projected-lattice parity.

Usage: python SUPPORT-07-PROJECTION-PARITY.py /path/to/roads-local /path/to/gridatlas
Requires Node and Python; checks pinned source checkouts, no network.
This tests geometry, NOT WGS84-to-OSGB datum transformation, real coverage,
physical access, browser runtime, or release eligibility.
"""
import argparse
import importlib.util
import json
from fractions import Fraction
from pathlib import Path
import subprocess

P = 2048000
ROADS = "e8cfc42c25d6b565caa9d9c1c50eb2b29bb5c541"
ATLAS = "928be263157760b6e16e1f45460fe3739b09ceff"


def pin(root, revision, relative):
    actual = subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True
    ).strip()
    if actual != revision:
        raise SystemExit(f"wrong checkout: {root}: {actual} != {revision}")
    target = root / relative
    # Reject tracked or untracked substitutions of the pinned source bytes.
    expected = subprocess.check_output(
        ["git", "-C", str(root), "show", f"{revision}:{relative}"]
    )
    if target.read_bytes() != expected:
        raise SystemExit(f"working source differs from pin: {target}")
    return target


def cases():
    values = [
        ((0, 0), (0, 0)),
        ((0, -P), (0, P)),
        ((0, 0), (P, P)),
        ((P-1, P-1), (P+1, P+1)),
        ((0, 0), (12*P, 3*P)),
        ((-P-1, 0), (-P+1, 0)),
    ]
    state = 719

    def draw():
        nonlocal state
        state = (state * 1664525 + 1013904223) & 0xffffffff
        return state % (12*P) - 6*P

    for _ in range(2000):
        values.append(((draw(), draw()), (draw(), draw())))
    return [q for a, b in values for q in ((a,b), (b,a))]


def intersects(a, b, i, j):
    lo, hi = Fraction(0), Fraction(1)
    for u, v, k in zip(a, b, (i, j)):
        lower, upper = k*P, (k+1)*P
        d = v-u
        if not d:
            if not lower <= u <= upper:
                return False
            continue
        x, y = sorted((Fraction(lower-u, d), Fraction(upper-u, d)))
        lo, hi = max(lo,x), min(hi,y)
        if lo > hi:
            return False
    return True


def oracle(a, b):
    return {
        (i,j)
        for i in range(min(a[0],b[0])//P-1,max(a[0],b[0])//P+1)
        for j in range(min(a[1],b[1])//P-1,max(a[1],b[1])//P+1)
        if intersects(a,b,i,j)
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("roads", type=Path)
    ap.add_argument("atlas", type=Path)
    args = ap.parse_args()
    py = pin(args.roads, ROADS, "columnar/physical_partition.py")
    js = pin(args.atlas, ATLAS, "tools/vedic/regional-core.mjs")
    spec = importlib.util.spec_from_file_location("physical_partition", py)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    inputs = cases()
    runner = """
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
const {tileCover} = await import(pathToFileURL(process.argv[1]).href);
const cases = JSON.parse(fs.readFileSync(0,'utf8'));
console.log(JSON.stringify(cases.map(q=>tileCover(
    q.map(p=>p.map(x=>x/1000)),
    {pitch:2048,origin:[0,0],radius:0}
).map(t=>[t.i,t.j]))));
"""
    out = subprocess.run(
        ["node", "--input-type=module", "-e", runner, str(js.resolve())],
        input=json.dumps(inputs), text=True, capture_output=True, check=True
    )
    results = json.loads(out.stdout)
    if len(results) != len(inputs):
        raise SystemExit("wrong result count")
    for n, ((a,b), actual) in enumerate(zip(inputs, results)):
        expected = oracle(a,b)
        py_cells = module.segment_tiles(a,b)
        js_cells = set(map(tuple, actual))
        if py_cells != expected or js_cells != expected or len(js_cells)!=len(actual):
            raise SystemExit(json.dumps({
                "case": n, "a":a, "b":b, "oracle": sorted(expected),
                "python":sorted(py_cells), "js":sorted(js_cells)
            }))
    print(json.dumps({
        "directional_cases": len(inputs), "failures":0,
        "roads":ROADS,"atlas":ATLAS,"scope":"projected-lattice-only"
    }))


if __name__ == "__main__":
    main()
