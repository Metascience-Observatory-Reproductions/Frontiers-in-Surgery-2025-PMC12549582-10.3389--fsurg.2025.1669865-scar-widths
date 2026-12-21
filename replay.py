"""Regenerate the scar widths of Supplementary file 1 ("Scar width raw data") from NumPy's
legacy generator seeded with 42, and compare every cell with the published value.

Recipe (one program, draws in order):
    np.random.seed(42)
    for each group (experimental: means 0.20, 0.25, 0.30, 0.35 mm, SD 0.05;
                    control:      means 3, 4, 5, 6 mm, SD 1.5),
      for each time point (1, 3, 6, 12 months):
        width = np.random.normal(mean, sd, 40) + np.random.normal(0, 0.05 * sd, 40)
        printed = round(width, 2)

Writes compare.csv (published, exact generated value, diff = published - generated) and exits
non-zero unless every cell outside the NOT_REPRODUCED list equals the generated value at the
printed precision (two decimals), and every listed cell does not.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TIMES = ["One month after surgery", "Three months after surgery",
         "Six months after surgery", "12 months after surgery"]
GROUPS = [("Experimental", [0.20, 0.25, 0.30, 0.35], 0.05),
          ("Control", [3.0, 4.0, 5.0, 6.0], 1.5)]

# Published cells that the recipe does not reproduce: (group, patient ID, column).
NOT_REPRODUCED = {
    ("Experimental", 3, TIMES[2]), ("Experimental", 4, TIMES[1]), ("Experimental", 7, TIMES[0]),
    ("Experimental", 21, TIMES[2]), ("Experimental", 21, TIMES[3]),
    ("Control", 5, TIMES[1]), ("Control", 5, TIMES[3]), ("Control", 10, TIMES[1]),
    ("Control", 17, TIMES[3]), ("Control", 20, TIMES[2]), ("Control", 24, TIMES[3]),
    ("Control", 26, TIMES[2]), ("Control", 27, TIMES[0]), ("Control", 27, TIMES[3]),
    ("Control", 28, TIMES[0]), ("Control", 31, TIMES[0]), ("Control", 32, TIMES[0]),
    ("Control", 32, TIMES[1]), ("Control", 32, TIMES[2]), ("Control", 32, TIMES[3]),
}

# --- the generating recipe --------------------------------------------------------------
rs = np.random.RandomState(42)          # = np.random.seed(42)
gen, draws = {}, {}
pos = 0
for group, means, sd in GROUPS:
    for t, mean in zip(TIMES, means):
        base = rs.normal(mean, sd, 40)               # draws pos .. pos+39
        noise = rs.normal(0, 0.05 * sd, 40)          # draws pos+40 .. pos+79
        gen[group, t] = base + noise
        draws[group, t] = (pos, pos + 79)
        pos += 80

# --- compare with the transcription of Supplementary file 1 -------------------------------
rows = list(csv.DictReader(open(HERE / "scar_widths.csv", encoding="utf-8")))
out = []
n_ok = n_claimed = n_listed_ok = n_listed = 0
bad = []
per_col = {}
for r in rows:
    group, pid = r["Group"], int(r["Patient ID"])
    rec = {"Group": group, "Patient ID": pid}
    for t in TIMES:
        pub = float(r[t])
        g = float(gen[group, t][pid - 1])
        d = pub - g
        reproduced = abs(d) <= 0.005 + 1e-9          # equal at the printed precision
        key = (group, pid, t)
        if key in NOT_REPRODUCED:
            n_listed += 1
            n_listed_ok += reproduced
        else:
            n_claimed += 1
            n_ok += reproduced
            if not reproduced:
                bad.append(key)
        c = per_col.setdefault((group, t), [0, 0])
        c[0] += reproduced
        c[1] += 1
        rec[f"{t}_published"] = r[t]
        rec[f"{t}_generated"] = repr(g)
        rec[f"{t}_diff"] = "0" if d == 0 else f"{d:.2e}"
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for group, means, sd in GROUPS:
    for t, mean in zip(TIMES, means):
        a, b = draws[group, t]
        ok, n = per_col[group, t]
        print(f"{group:12s} {t:27s} draws {a:3d}-{b:3d}  normal({mean:g}, {sd:g}) + normal(0, {0.05 * sd:g})"
              f"  {ok:2d} of {n} reproduced")
print(f"\nListed as not reproduced: {n_listed} cells ({n_listed_ok} of them unexpectedly reproduced).")
for key in bad:
    print("MISMATCH:", key)
print(f"{n_ok} of {n_claimed} claimed cells reproduced (two decimals, NumPy RandomState(42)).")
sys.exit(0 if n_ok == n_claimed and n_listed_ok == 0 else 1)
