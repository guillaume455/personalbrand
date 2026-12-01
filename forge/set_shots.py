#!/usr/bin/env python3
"""Replace the shots=[...] of scenes in forge/specs/<spec>.py: python3 forge/set_shots.py <spec> <json {scene id: shots}>"""
import json, re, sys
spec, shots = sys.argv[1], json.loads(open(sys.argv[2]).read())
p = f"forge/specs/{spec}.py"; s = open(p).read()
for sid, sh in shots.items():
    m = re.search(r'(dict\(id="' + re.escape(sid) + r'".*?shots=)\[.*?\](,\n)', s, re.S)
    if not m:
        raise SystemExit(f"set_shots: scene {sid} not found in {p}")
    s = s[:m.start()] + m.group(1) + repr([tuple(x) for x in sh]) + m.group(2) + s[m.end():]
open(p, "w").write(s)
print(spec, len(shots), "scenes")
