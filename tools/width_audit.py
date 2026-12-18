#!/usr/bin/env python3
"""Trace-width inventory for the BMS board, grouped by what each net does.

    python3 /tmp/width_audit.py [board.kicad_pcb]
"""
import collections
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kicadsexp import tokenize, parse, kids, one  # noqa: E402

SRC = sys.argv[1] if len(sys.argv) > 1 else \
    "/Users/Pris/Documents/BMS PCB ONBOARDING/.history/BMS PCB ONBOARDING.kicad_pcb"

GROUPS = [
    ("Cell balance",       r"^CB\d+$"),
    ("Sense (VC taps)",    r"^Net-\(U1-VC\d+\)$"),
    ("Tap junctions",      r"^VC\d+$"),
    ("Ground",             r"^(AVSS|GND)$"),
    ("Top of stack",       r"^(BAT|Net-\(U1-BAT\))$"),
    ("Comms / isolation",  r"(COM|ISO_COMM)|^Net-\((C70\d|FL70\d|D70\d)"),
    ("Pre-reg + rails",    r"^(CVDD|LDOIN|NEG5V|NPNB|V-|Net-\(C602-Pad1\)|Net-\(R603-Pad1\))$"),
    ("Reference rails",    r"^(AVDD|DVDD|TSREF|REFHP)$"),
    ("Host / status",      r"^(I2C_SCL|I2C_SDA|ALERT|DQ|NFAULT|Net-\(U1-GPIO\d*\))$"),
]


def group_of(net):
    for name, pat in GROUPS:
        if re.search(pat, net):
            return name
    return "Other"


root = parse(tokenize(open(SRC, encoding="utf-8", errors="replace").read()))[0]

tracks = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0.0]))
vias = collections.defaultdict(collections.Counter)
padcount = collections.Counter()

for s in kids(root, "segment"):
    nm = (one(s, "net") or [None, None])[1]
    lay = one(s, "layer")[1]
    w = float(one(s, "width")[1])
    L = math.hypot(float(one(s, "end")[1]) - float(one(s, "start")[1]),
                   float(one(s, "end")[2]) - float(one(s, "start")[2]))
    d = tracks[nm][(lay, w)]
    d[0] += 1
    d[1] += L
for v in kids(root, "via"):
    nm = (one(v, "net") or [None, None])[1]
    vias[nm][one(v, "size")[1] + "/" + one(v, "drill")[1]] += 1
for fp in kids(root, "footprint"):
    for pad in kids(fp, "pad"):
        n = one(pad, "net")
        if n and not n[1].startswith("unconnected"):
            padcount[n[1]] += 1

print("board:", SRC)
print("segments: %d   vias: %d   nets with pads: %d"
      % (len(kids(root, "segment")), len(kids(root, "via")), len(padcount)))

zones = [c for c in root if isinstance(c, list) and c and c[0] == "zone"]
print("\n=== copper zones at board level: %d ===" % len(zones))
for z in zones:
    net = kids(z, "net")
    pts = []
    pol = kids(z, "polygon")
    if pol:
        pn = kids(pol[0], "pts")
        if pn:
            pts = [(float(p[1]), float(p[2])) for p in pn[0][1:]]
    box = None
    if pts:
        box = (min(p[0] for p in pts), max(p[0] for p in pts),
               min(p[1] for p in pts), max(p[1] for p in pts))
    cp = kids(z, "connect_pads")
    clr = [k for k in (cp[0] if cp else []) if isinstance(k, list) and k[0] == "clearance"]
    print("  net=%s layer=%s clearance=%s min_thickness=%s fill=%s filled_polys=%d"
          % (net[0][1] if net else None,
             ",".join(l[1] for l in kids(z, "layer")),
             clr[0][1] if clr else "-",
             (kids(z, "min_thickness") or [["", "-"]])[0][1],
             (kids(z, "fill") or [["", "-"]])[0][1],
             len(kids(z, "filled_polygon"))),
          end="")
    if box:
        print("  outline %d pts, box x %.2f..%.2f y %.2f..%.2f"
              % (len(pts), box[0], box[1], box[2], box[3]))
    else:
        print()

bygroup = collections.defaultdict(list)
for nm in tracks:
    bygroup[group_of(nm)].append(nm)

order = [g for g, _ in GROUPS] + ["Other"]
print("\n=== routed copper, by group ===")
for g in order:
    nets = sorted(bygroup.get(g, []))
    if not nets:
        continue
    tot = sum(v[1] for nm in nets for v in tracks[nm].values())
    segs = sum(v[0] for nm in nets for v in tracks[nm].values())
    layers = collections.Counter()
    widths = collections.defaultdict(float)
    wcount = collections.Counter()
    vcount = 0
    for nm in nets:
        for (lay, w), (n, L) in tracks[nm].items():
            layers[lay] += n
            widths[w] += L
            wcount[w] += n
        vcount += sum(vias[nm].values())
    print("\n%s: %d nets, %d segs, %.1f mm, %d vias" % (g, len(nets), segs, tot, vcount))
    print("   widths: " + ", ".join(
        "%g mm %.1f mm of copper (%d segs)" % (w, widths[w], wcount[w])
        for w in sorted(widths)))
    print("   layers: " + ", ".join("%s %d" % (l, layers[l]) for l in sorted(layers)))
    print("   nets: " + ", ".join(nets))
    for nm in nets:
        brk = ", ".join("%s %gmm %d/%.1f" % (l, w, n, L)
                        for (l, w), (n, L) in sorted(tracks[nm].items()))
        print("      %-22s %s" % (nm, brk))

print("\n=== nets with pads but no copper ===")
un = sorted(n for n in padcount if n not in tracks and n not in vias)
for g in order:
    ns = [n for n in un if group_of(n) == g]
    if ns:
        print("  %-18s %d: %s" % (g, len(ns), ", ".join(ns)))
print("  TOTAL unrouted: %d of %d nets" % (len(un), len(padcount)))

print("\n=== vias: size/drill and where ===")
agg = collections.Counter()
for nm, c in vias.items():
    for k, n in c.items():
        agg[k] += n
print("  " + ", ".join("%s um: %d" % (k, n) for k, n in sorted(agg.items())))
print("  on AVSS: %d" % sum(vias["AVSS"].values()))
