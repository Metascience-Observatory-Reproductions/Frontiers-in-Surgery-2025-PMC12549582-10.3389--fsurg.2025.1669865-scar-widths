"""Consistency checks for the scar-width reproduction (no detection tool needed).

Reads scar_widths.csv, perioperative.csv and vss.csv (transcriptions of Supplementary file 1)
and prints numbered observations.
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
TIMES = ["One month after surgery", "Three months after surgery",
         "Six months after surgery", "12 months after surgery"]
SHORT = ["1 month", "3 months", "6 months", "12 months"]
GROUPS = [("Experimental", [0.20, 0.25, 0.30, 0.35], 0.05), ("Control", [3.0, 4.0, 5.0, 6.0], 1.5)]

# Table 4 of the article ("Scar width"), mean ± SD
TABLE4 = {"Experimental": [(0.19, 0.05), (0.25, 0.04), (0.31, 0.05), (0.35, 0.05)],
          "Control": [(2.84, 1.15), (4.19, 1.64), (4.81, 1.35), (5.95, 1.76)]}
# Table 5 of the article ("Vancouver scar scale"), mean ± SD
TABLE5 = {"Experimental": [(1.52, 0.68), (3.02, 0.80), (2.60, 0.59), (2.02, 0.53)],
          "Control": [(2.83, 1.24), (4.05, 1.63), (5.88, 1.59), (4.83, 1.30)]}
# Table 1 of the article (perioperative parameters), mean ± SD
TABLE1 = {"Experimental": [(28.93, 18.02), (118.35, 33.03), (5.74, 1.12), (5.17, 0.48), (2215.03, 1174.51)],
          "Control": [(35.26, 20.19), (45.35, 19.28), (6.95, 1.18), (6.89, 1.29), (418.50, 170.95)]}


def recipe(seed, noise=True):
    rs = np.random.RandomState(seed)
    out = {}
    for group, means, sd in GROUPS:
        for t, mean in zip(TIMES, means):
            base = rs.normal(mean, sd, 40)
            eps = rs.normal(0, 0.05 * sd, 40)
            out[group, t] = base + eps if noise else base
    return out


def count_match(gen, pub):
    return sum(int(np.sum(np.abs(pub[k] - gen[k]) <= 0.005 + 1e-9)) for k in pub)


rows = list(csv.DictReader(open(HERE / "scar_widths.csv", encoding="utf-8")))
pub = {(g, t): np.array([float(r[t]) for r in rows if r["Group"] == g]) for g, _, _ in GROUPS for t in TIMES}
text = {(g, t): [r[t] for r in rows if r["Group"] == g] for g, _, _ in GROUPS for t in TIMES}
gen = recipe(42)
n_obs = 0


def obs(title):
    global n_obs
    n_obs += 1
    print(f"\n{n_obs}. {title}")


# 1. Table 4 against the supplement
obs("Table 4 (mean ± SD) recomputed from the supplement's scar widths, and from the generated widths")
print(f"   {'':12s} {'':10s} {'Table 4':>12s} {'supplement':>14s} {'generated':>14s}")
for g, _, _ in GROUPS:
    for k, t in enumerate(TIMES):
        p, q = pub[g, t], np.round(gen[g, t], 2)
        m, s = TABLE4[g][k]
        print(f"   {g:12s} {SHORT[k]:10s} {m:5.2f} ± {s:4.2f}  {p.mean():5.3f} ± {p.std(ddof=1):5.3f}"
              f"  {q.mean():5.3f} ± {q.std(ddof=1):5.3f}")
agree = sum(round(pub[g, t].mean(), 2) == TABLE4[g][k][0] and round(pub[g, t].std(ddof=1), 2) == TABLE4[g][k][1]
            for g, _, _ in GROUPS for k, t in enumerate(TIMES))
agree_gen = sum(round(np.round(gen[g, t], 2).mean(), 2) == TABLE4[g][k][0]
                and round(np.round(gen[g, t], 2).std(ddof=1), 2) == TABLE4[g][k][1]
                for g, _, _ in GROUPS for k, t in enumerate(TIMES))
from decimal import Decimal, ROUND_HALF_UP  # exact means: experimental 12 months is exactly 0.345


def half_up(cells):
    m = sum(Decimal(f"{c:.2f}") for c in cells) / len(cells)
    return float(m.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


agree_gen_up = sum(half_up(gen[g, t]) == TABLE4[g][k][0]
                   and round(np.round(gen[g, t], 2).std(ddof=1), 2) == TABLE4[g][k][1]
                   for g, _, _ in GROUPS for k, t in enumerate(TIMES))
print(f"   Supplement values give Table 4's mean and SD (two decimals) in {agree} of 8 columns; "
      f"the generated values alone give them in {agree_gen} of 8 "
      f"({agree_gen_up} of 8 if exact means are rounded half up).")

# 2. Tests of Table 4
obs("Table 4 P-values ('<0.001' in every column), recomputed from the supplement")
for k, t in enumerate(TIMES):
    e, c = pub["Experimental", t], pub["Control", t]
    print(f"   {SHORT[k]:10s} t-test P = {stats.ttest_ind(e, c).pvalue:.1e}   Mann-Whitney P = "
          f"{stats.mannwhitneyu(e, c).pvalue:.1e}")

# 3. The noise term is needed; other seeds do not reproduce the table
obs("The second normal draw (noise, SD = 5% of the column SD) is part of the recipe; other seeds do not fit")
print(f"   seed 42, with the noise term:    {count_match(gen, pub)} of 320 cells equal at two decimals")
print(f"   seed 42, without the noise term: {count_match(recipe(42, noise=False), pub)} of 320")
others = [count_match(recipe(s), pub) for s in range(1000) if s != 42]
print(f"   seeds 0-999 except 42, same recipe: at most {max(others)} of 320 (median {int(np.median(others))})")

# 4. The 20 cells that do not reproduce
obs("The 20 cells the recipe does not reproduce (published vs generated, two decimals)")
bad = []
for g, _, _ in GROUPS:
    for k, t in enumerate(TIMES):
        for i in range(40):
            q = round(float(gen[g, t][i]), 2)
            if abs(pub[g, t][i] - gen[g, t][i]) > 0.005 + 1e-9:
                bad.append((g, i + 1, k, text[g, t][i], q))
whole = 0
for g, pid, k, txt, q in bad:
    d = float(txt) - q
    is_whole = abs(d - round(d)) < 1e-9 and round(d) != 0
    whole += is_whole
    print(f"   {g:12s} patient {pid:2d}  {SHORT[k]:10s} published {txt:>5s}  generated {q:5.2f}"
          f"  difference {d:+.2f}" + ("  (whole number)" if is_whole else ""))
print(f"   {len(bad)} cells: {sum(b[0] == 'Experimental' for b in bad)} experimental, "
      f"{sum(b[0] == 'Control' for b in bad)} control; {whole} differ by a whole number of mm "
      f"with the same two decimals.")
pids = [b[1] for b in bad if b[0] == "Control"]
print(f"   Control patient 32 accounts for {pids.count(32)} of them (all four time points).")

# 5. Trailing zeros
obs("Cells printed with a trailing zero after the decimal point")
tz = [(g, i + 1, SHORT[k], text[g, t][i]) for g, _, _ in GROUPS for k, t in enumerate(TIMES)
      for i in range(40) if "." in text[g, t][i] and text[g, t][i].endswith("0")]
in_bad = sum(any(b[0] == g and b[1] == pid and SHORT[b[2]] == s for b in bad) for g, pid, s, _ in tz)
for g, pid, s, x in tz:
    print(f"   {g} patient {pid}, {s}: '{x}'")
print(f"   {len(tz)} of 320 cells are printed this way (others drop the zero, e.g. '0.3', '4'); "
      f"{in_bad} of the {len(tz)} are among the 20 cells that do not reproduce.")

# 6. VSS table: totals and components
vrows = list(csv.DictReader(open(HERE / "vss.csv", encoding="utf-8")))
items = ["Pigmentation (0-3)", "Vascularity (0-3)", "Height (0-4)", "Pliability (0-5)"]
obs("VSS sheet: Total VSS equals the sum of its four items")
ok = sum(int(r["Total VSS"]) == sum(int(r[c]) for c in items) for r in vrows)
print(f"   {ok} of {len(vrows)} rows")
obs("Table 5 (VSS mean ± SD) recomputed from the supplement")
TP = ["1 Month", "3 Months", "6 Months", "12 Months"]
n5 = 0
for g in ("Experimental", "Control"):
    for k, tp in enumerate(TP):
        v = np.array([float(r["Total VSS"]) for r in vrows if r["Group"] == g and r["Time Point"] == tp])
        m, s = TABLE5[g][k]
        n5 += abs(v.mean() - m) <= 0.005 + 1e-9 and abs(v.std(ddof=1) - s) <= 0.005 + 1e-9
        print(f"   {g:12s} {tp:9s} Table 5 {m:4.2f} ± {s:4.2f}   supplement {v.mean():5.3f} ± {v.std(ddof=1):5.3f}")
print(f"   {n5} of 8 agree at two decimals (means ending in 5 at the third decimal are rounded either way).")

obs("VSS totals follow the scar widths, with time points exchanged in four columns")
# experimental: floor(10 x width); control: round(width); width from the time point that fits best
pairs = {("Experimental", 0): 0, ("Experimental", 1): 3, ("Experimental", 2): 2, ("Experimental", 3): 1,
         ("Control", 0): 0, ("Control", 1): 1, ("Control", 2): 3, ("Control", 3): 2}
for (g, k), kw in pairs.items():
    v = np.array([float(r["Total VSS"]) for r in vrows if r["Group"] == g and r["Time Point"] == TP[k]])
    corr = [np.corrcoef(v, pub[g, t])[0, 1] for t in TIMES]

    def rule(w):
        return np.floor(10 * np.round(w, 2) + 1e-9) if g == "Experimental" else np.round(w)
    n_pub = int(np.sum(rule(pub[g, TIMES[kw]]) == v))
    n_gen = int(np.sum(rule(gen[g, TIMES[kw]]) == v))
    rs = "floor(10 x width)" if g == "Experimental" else "round(width)"
    print(f"   {g:12s} VSS {TP[k]:9s}: r with widths at 1/3/6/12 months = "
          + "/".join(f"{c:.2f}" for c in corr)
          + f"; = {rs} of the {SHORT[kw]} width in {n_pub}/40 rows (published width), {n_gen}/40 (generated width)")

# 7. Perioperative sheet: correlation with the seed-42 normal stream
prow = list(csv.DictReader(open(HERE / "perioperative.csv", encoding="utf-8")))
pcols = ["Incision length (mm)", "Operation time (min)", "Durability of edema (d)", "Wound healing time (d)",
         "Treatment cost (RMB)", "Age (Years)"]
z = np.random.RandomState(42).standard_normal(20000)
win = np.lib.stride_tricks.sliding_window_view(z, 40)
wc = win - win.mean(1, keepdims=True)
wn = np.linalg.norm(wc, axis=1)
obs("Perioperative sheets: correlation of each column with 40 consecutive draws of the same seed-42 normal "
    "stream (draws 0-1,000), against the largest |r| over draws 1,000-20,000")
for g in ("Experimental", "Control"):
    for c in pcols:
        y = np.array([float(r[c]) for r in prow if r["Group"] == g])
        yc = y - y.mean()
        r = wc @ yc / (wn * np.linalg.norm(yc))
        k = int(np.argmax(np.abs(r[:1000])))
        null = float(np.max(np.abs(r[1000:])))
        print(f"   {g:12s} {c:25s} best r = {r[k]:+.3f} at draws {k}-{k + 39}   (null max |r| {null:.3f})")
print("   No exact recipe for these sheets was found; see README 'Not explained'.")

obs("Table 1 (mean ± SD) recomputed from the perioperative sheets")
n1 = 0
for g in ("Experimental", "Control"):
    for j, c in enumerate(pcols[:5]):
        y = np.array([float(r[c]) for r in prow if r["Group"] == g])
        m, s = TABLE1[g][j]
        hit = abs(y.mean() - m) <= 0.005 + 1e-9 and abs(y.std(ddof=1) - s) <= 0.005 + 1e-9
        n1 += hit
        print(f"   {g:12s} {c:25s} Table 1 {m:8.2f} ± {s:7.2f}   sheet {y.mean():8.2f} ± {y.std(ddof=1):7.2f}")
print(f"   {n1} of 10 agree at two decimals; the other three differ in one digit (118.55 printed as 118.35) "
      f"or by two exchanged digits (0.84 as 0.48, 1.81 as 1.18).")
for g in ("Experimental", "Control"):
    a = np.array([float(r["Age (Years)"]) for r in prow if r["Group"] == g])
    males = sum(r["Gender"] == "Male" for r in prow if r["Group"] == g)
    print(f"   {g}: age {a.min():.0f}-{a.max():.0f}, {a.mean():.2f} ± {a.std(ddof=1):.2f}; {males} males")
