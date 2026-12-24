# Reproducing data in "Investigating the efficacy of the application of tension-reducing suture technique in maxillofacial plastic and cosmetic surgery" with a random number generator

**Summary**

- 300 of the 320 per-patient scar widths in Supplementary file 1 ("Scar width raw data", both groups, four time points) equal, at the printed two decimals, the output of NumPy's legacy generator after `np.random.seed(42)`.
- Recipe: for each group and time point, `np.random.normal(mean, sd, 40) + np.random.normal(0, 0.05 * sd, 40)`, rounded to two decimals; experimental means 0.20, 0.25, 0.30, 0.35 mm with SD 0.05; control means 3, 4, 5, 6 mm with SD 1.5. The eight columns use draws 0-639 of one stream, in order.
- The paper presents these values as measurements: "Scar width: Using a high-precision measuring tool, the width of the widest part of the scar was measured at 1, 3, 6 and 12 months postoperatively" (Materials and methods). The supplement is headed "Supplementary materials: Raw data". No simulation is mentioned.
- The supplement's values give the mean ± SD of the article's Table 4 in all 8 columns. The 20 cells that differ from the generated values are needed for that: the generated values alone give Table 4 in 2 or 3 of 8 columns (the generated experimental 12-month mean is exactly 0.345, which rounds to 0.34 or 0.35).
- The perioperative sheets and the Vancouver Scar Scale sheet of the same supplement also follow this seed-42 stream (correlations up to r = 0.99), but no exact recipe for them was found.

## Paper

Yang Du, Jiang N. Yang, Zhi G. Liao, De Y. Fu. "Investigating the efficacy of the application of tension-reducing suture technique in maxillofacial plastic and cosmetic surgery". *Frontiers in Surgery* 12 (2025), article 1669865. DOI [10.3389/fsurg.2025.1669865](https://doi.org/10.3389/fsurg.2025.1669865). Europe PMC: [PMC12549582](https://europepmc.org/article/PMC/PMC12549582).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at https://doi.org/10.3389/fsurg.2025.1669865 and download its Supplementary Material ("Supplementary file 1", a Word document, from the article's Supplementary Material section at https://www.frontiersin.org/articles/10.3389/fsurg.2025.1669865/full#supplementary-material). Under the heading "Scar width" are two tables: "Experimental group (n=40) Scar width raw data (unit: mm)" and "Control group (n=40) Scar width raw data (unit: mm)", each with columns `Patient ID`, `One month after surgery`, `Three months after surgery`, `Six months after surgery`, `12 months after surgery` and 40 patient rows. `scar_widths.csv` in this repository is a transcription of those 320 cells (column `Group` says which table a row comes from), so you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Surgery-2025-PMC12549582-10.3389--fsurg.2025.1669865-scar-widths.git
   cd Frontiers-in-Surgery-2025-PMC12549582-10.3389--fsurg.2025.1669865-scar-widths
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (what `np.random.seed` and `np.random.normal` use), whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Experimental One month after surgery     draws   0- 79  normal(0.2, 0.05) + normal(0, 0.0025)  39 of 40 reproduced
   Experimental Three months after surgery  draws  80-159  normal(0.25, 0.05) + normal(0, 0.0025)  39 of 40 reproduced
   Experimental Six months after surgery    draws 160-239  normal(0.3, 0.05) + normal(0, 0.0025)  38 of 40 reproduced
   Experimental 12 months after surgery     draws 240-319  normal(0.35, 0.05) + normal(0, 0.0025)  39 of 40 reproduced
   Control      One month after surgery     draws 320-399  normal(3, 1.5) + normal(0, 0.075)  36 of 40 reproduced
   Control      Three months after surgery  draws 400-479  normal(4, 1.5) + normal(0, 0.075)  37 of 40 reproduced
   Control      Six months after surgery    draws 480-559  normal(5, 1.5) + normal(0, 0.075)  37 of 40 reproduced
   Control      12 months after surgery     draws 560-639  normal(6, 1.5) + normal(0, 0.075)  35 of 40 reproduced

   Listed as not reproduced: 20 cells (0 of them unexpectedly reproduced).
   300 of 300 claimed cells reproduced (two decimals, NumPy RandomState(42)).
   ```
   Success is the last line `300 of 300 claimed cells reproduced` and exit status 0. The script writes `compare.csv` with the published value, the exact generated value and the difference for every one of the 320 cells. It fails if any cell outside its list of 20 non-reproduced cells differs, or if a listed cell turns out to match.
5. **Check it by hand, without this repository's code.** In a plain Python session:
   ```python
   import numpy as np
   np.random.seed(42)
   base = np.random.normal(0.20, 0.05, 40)    # experimental group, 1 month
   noise = np.random.normal(0, 0.0025, 40)
   print(np.round(base + noise, 2)[:5])
   ```
   Output: `[0.23 0.19 0.23 0.28 0.18]`. These equal the experimental group's "One month after surgery" cells for Patient ID 1 (0.23), 2 (0.19), 3 (0.23), 4 (0.28) and 5 (0.18).

## Dataset

The article compares 40 patients treated with a layered tension-reducing suture ("experimental group") with 40 treated by conventional suturing ("control group"). Its Methods say: "The clinical data of 80 patients who underwent maxillofacial cosmetic or reconstructive surgery in our outpatient department between March 2022 and March 2024 were retrospectively analyzed" (Materials and methods, General information), and "Scar width: Using a high-precision measuring tool, the width of the widest part of the scar was measured at 1, 3, 6 and 12 months postoperatively" (Observation indicators).

Table 4 ("Scar width") reports mean ± SD per group and time point, for example "0.19 ± 0.05" and "2.84 ± 1.15" at one month, with "P-value <0.001" in every column. The Discussion repeats the one-month result: "the experimental group showing significantly narrower scar widths (0.19 ± 0.05 mm vs. 2.84 ± 1.15 mm at 1 month, P < 0.001, Table 4)".

The Data availability statement reads: "The original contributions presented in the study are included in the article/Supplementary Material, further inquiries can be directed to the corresponding authors." The supplement's first line is "Supplementary materials: Raw data". It also holds the perioperative parameters of both groups (with age and gender) and a Vancouver Scar Scale table (320 rows: 40 patients × 2 groups × 4 time points).

## Finding

```python
import numpy as np

np.random.seed(42)

# Experimental group: mean scar width 0.20, 0.25, 0.30, 0.35 mm, SD 0.05 mm; noise SD 0.0025 mm
base = np.random.normal(0.20, 0.05, 40)       # draws 0-39
noise = np.random.normal(0, 0.0025, 40)       # draws 40-79
exp_1_month = np.round(base + noise, 2)

base = np.random.normal(0.25, 0.05, 40)       # draws 80-119
noise = np.random.normal(0, 0.0025, 40)       # draws 120-159
exp_3_months = np.round(base + noise, 2)

base = np.random.normal(0.30, 0.05, 40)       # draws 160-199
noise = np.random.normal(0, 0.0025, 40)       # draws 200-239
exp_6_months = np.round(base + noise, 2)

base = np.random.normal(0.35, 0.05, 40)       # draws 240-279
noise = np.random.normal(0, 0.0025, 40)       # draws 280-319
exp_12_months = np.round(base + noise, 2)

# Control group: mean scar width 3, 4, 5, 6 mm, SD 1.5 mm; noise SD 0.075 mm
base = np.random.normal(3.0, 1.5, 40)         # draws 320-359
noise = np.random.normal(0, 0.075, 40)        # draws 360-399
ctl_1_month = np.round(base + noise, 2)

base = np.random.normal(4.0, 1.5, 40)         # draws 400-439
noise = np.random.normal(0, 0.075, 40)        # draws 440-479
ctl_3_months = np.round(base + noise, 2)

base = np.random.normal(5.0, 1.5, 40)         # draws 480-519
noise = np.random.normal(0, 0.075, 40)        # draws 520-559
ctl_6_months = np.round(base + noise, 2)

base = np.random.normal(6.0, 1.5, 40)         # draws 560-599
noise = np.random.normal(0, 0.075, 40)        # draws 600-639
ctl_12_months = np.round(base + noise, 2)

# Row i of each array is Patient ID i + 1 of the supplement's table
for name, col in [("exp_1_month", exp_1_month), ("exp_3_months", exp_3_months),
                  ("exp_6_months", exp_6_months), ("exp_12_months", exp_12_months),
                  ("ctl_1_month", ctl_1_month), ("ctl_3_months", ctl_3_months),
                  ("ctl_6_months", ctl_6_months), ("ctl_12_months", ctl_12_months)]:
    print(name, col.tolist())
```

- **Distributions.** Every column is a normal draw with a round mean (0.20 to 0.35 mm in steps of 0.05 for the experimental group, 3 to 6 mm in steps of 1 for the control group) and a round SD (0.05 and 1.5 mm), plus a second normal draw whose SD is 5% of the first (0.0025 and 0.075 mm). The second draw is needed: without it, 134 of 320 cells match; with it, 300 (`checks.py`, observation 3).
- **Stream positions.** One stream, seeded once with 42, used in order: experimental 1, 3, 6 and 12 months (draws 0-319), then control 1, 3, 6 and 12 months (draws 320-639). Each column uses 40 draws for the widths and the next 40 for the noise. No draw of 0-639 is unused.
- **Derived columns.** None in this table. The Vancouver Scar Scale totals follow these widths (see Supporting observations).
- **Other seeds.** The same recipe with each seed from 0 to 999 other than 42 matches at most 21 of the 320 cells (observation 3).
- The article does not say that any value was simulated.

To run and check it, see "How to reproduce".

## Published vs generated values

First and last three patients of each group, from `compare.csv` (generated values rounded to two decimals as printed; **≠** marks a cell that does not reproduce). All 320 cells are in `compare.csv`.

<table>
<tr><th rowspan="2">Group</th><th rowspan="2">Patient ID</th><th colspan="2">One month after surgery</th><th colspan="2">Three months after surgery</th><th colspan="2">Six months after surgery</th><th colspan="2">12 months after surgery</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>Experimental</td><td>1</td><td>0.23</td><td>0.23</td><td>0.24</td><td>0.24</td><td>0.25</td><td>0.25</td><td>0.31</td><td>0.31</td></tr>
<tr><td>Experimental</td><td>2</td><td>0.19</td><td>0.19</td><td>0.27</td><td>0.27</td><td>0.34</td><td>0.34</td><td>0.35</td><td>0.35</td></tr>
<tr><td>Experimental</td><td>3</td><td>0.23</td><td>0.23</td><td>0.33</td><td>0.33</td><td>0.48</td><td>0.36 **≠**</td><td>0.38</td><td>0.38</td></tr>
<tr><td colspan="10">patients 4-37: see compare.csv</td></tr>
<tr><td>Experimental</td><td>38</td><td>0.1</td><td>0.10</td><td>0.19</td><td>0.19</td><td>0.31</td><td>0.31</td><td>0.32</td><td>0.32</td></tr>
<tr><td>Experimental</td><td>39</td><td>0.13</td><td>0.13</td><td>0.3</td><td>0.30</td><td>0.3</td><td>0.30</td><td>0.35</td><td>0.35</td></tr>
<tr><td>Experimental</td><td>40</td><td>0.2</td><td>0.20</td><td>0.29</td><td>0.29</td><td>0.24</td><td>0.24</td><td>0.33</td><td>0.33</td></tr>
<tr><td>Control</td><td>1</td><td>3.18</td><td>3.18</td><td>1.64</td><td>1.64</td><td>4.68</td><td>4.68</td><td>6.49</td><td>6.49</td></tr>
<tr><td>Control</td><td>2</td><td>4.01</td><td>4.01</td><td>3.1</td><td>3.10</td><td>3.61</td><td>3.61</td><td>9.04</td><td>9.04</td></tr>
<tr><td>Control</td><td>3</td><td>1.76</td><td>1.76</td><td>3.85</td><td>3.85</td><td>2.54</td><td>2.54</td><td>7.37</td><td>7.37</td></tr>
<tr><td colspan="10">patients 4-37: see compare.csv</td></tr>
<tr><td>Control</td><td>38</td><td>2.67</td><td>2.67</td><td>1.95</td><td>1.95</td><td>3.5</td><td>3.50</td><td>4.54</td><td>4.54</td></tr>
<tr><td>Control</td><td>39</td><td>3.48</td><td>3.48</td><td>1.68</td><td>1.68</td><td>5.18</td><td>5.18</td><td>5.24</td><td>5.24</td></tr>
<tr><td>Control</td><td>40</td><td>1.85</td><td>1.85</td><td>4</td><td>4.00</td><td>6.1</td><td>6.10</td><td>6.47</td><td>6.47</td></tr>
</table>

## Supporting observations

`python checks.py` prints these, numbered as here.

1. **Table 4 is computed from the supplement as published.** Recomputed from `scar_widths.csv`, all 8 group-by-time means and SDs equal Table 4 at two decimals (for example control 12 months: 5.947 ± 1.757 vs "5.95 ± 1.76"). From the generated values alone, only 2 of 8 do, or 3 of 8 if the experimental 12-month mean of exactly 0.345 is rounded up to Table 4's 0.35 (control 12 months would be 6.049 ± 1.535; control 1 month 2.893 ± 1.196).
2. **Table 4's P-values.** Each time point gives t-test P between 6e-34 and 6e-24 and Mann-Whitney P = 1.4e-14, consistent with "<0.001".
3. **Recipe and seed.** Seed 42 with the noise term: 300 of 320 cells; without it: 134; the same recipe with seeds 0-999 other than 42: at most 21 (median 10).
4. **The 20 cells that do not reproduce** (5 experimental, 15 control) are listed with published and generated values. Five differ from the generated value by a whole number of millimetres and keep its two decimals (control patient 5: 3.23 generated, "2.23" published, and 7.83 vs "2.83"; patient 27: 5.24 vs "3.24"; patient 32: 5.25 vs "4.25" and 5.40 vs "6.4"). Control patient 32 differs at all four time points, for example 0.77 generated and "4.83" published at three months.
5. **Trailing zeros.** Only 3 of the 320 cells are printed with a trailing zero ("6.20", "4.30", "11.20"; elsewhere the table prints "0.3", "6.1", "4"). All 3 are among the 20 cells that do not reproduce.
6. **VSS sheet.** "Total VSS" equals the sum of its four items in 320 of 320 rows.
7. **Table 5** (VSS mean ± SD) agrees with the VSS sheet in 8 of 8 columns at two decimals (six means end in 5 at the third decimal).
8. **VSS totals track the scar widths.** Each VSS total column correlates with one scar-width column of the same group (r = 0.72 to 0.97) and with none of the others (|r| ≤ 0.19). For four columns that width is from another time point (experimental VSS at 3 and 12 months follow the widths at 12 and 3 months; control VSS at 6 and 12 months follow the widths at 12 and 6 months). Control VSS totals equal round(width) in 36-40 of 40 rows; experimental totals equal floor(10 × width) in 36-39 of 40. For control 3 months the generated width fits all 40 rows, the published width 37: patient 5's VSS of 3 matches the generated width 3.23, not the published 2.23.
9. **Perioperative sheets** correlate with 40-draw windows of the same seed-42 normal stream far beyond chance: control incision length r = 0.990 and control age r = 0.971 with draws 200-239, experimental incision length r = 0.941 with draws 0-39, control wound-healing time r = 0.828 with draws 320-359. The largest |r| of each column over draws 1,000-20,000 is 0.56-0.65.
10. **Table 1** agrees with the perioperative sheets in 7 of 10 mean ± SD cells. The other three differ by one digit ("118.35" for 118.55) or two exchanged digits ("0.48" for 0.84, "1.18" for 1.81). Ages (19-54, 33.95 ± 8.18; 20-51, 31.40 ± 6.63) and sex counts (10 and 15 males) agree with the Results text.

## Figures

The scar widths appear in Table 4 only; the article's one figure is a set of clinical photographs, so there is no figure to compare them with.

## Not explained

- **20 of the 320 scar-width cells** (observation 4) do not equal the generated value at two decimals. Five differ by a whole number of millimetres; the others by 0.02 to 4.06 mm. With them, the supplement's means and SDs equal Table 4; without them, 5 or 6 of 8 columns would not. Whether they were typed, corrected or taken from another source cannot be told from the files.
- **The perioperative sheets** (incision length, operation time, edema duration, wound healing time, cost, age; 480 numeric cells) follow the same seed-42 stream (observation 9), but no exact recipe was found: the correlations are below 1, so the values carry other terms that were not identified. The Discussion describes a fee schedule by incision length ("the base fee for incisions up to 3 cm is approximately 1,500 RMB"); no cost formula on top of the draws was found. A CPU `rngdetect screen` of these sheets did not finish within its 600-second limit per file, so they have not been screened for exact matches. These cells are not claimed as reproduced.
- **The VSS sheet** (1,600 integer cells) follows the scar widths (observation 8), but the rule is an inference fitted to the data and leaves 0-4 rows per column unexplained; the split of each total into its four items was not reconstructed. These cells are not claimed as reproduced.
- **Gender** (categorical) was not examined against the stream.

## Open checks

- Screen the perioperative sheets one column at a time, and find the rule (draw order, transforms, rounding) behind them and the VSS items.
- Check whether the 20 differing scar-width cells can be derived from other draws of the stream.
- Search for an earlier version of the work (preprint, thesis, conference abstract) by the same authors; none was searched for here.
- Compare with the published version of the Supplementary Material on the journal's site, in case it was updated after the Europe PMC copy.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- NumPy's legacy `normal(loc, scale, n)` returns `loc + scale * z` for standard normal draws `z` (polar method, generated in pairs). All blocks have 40 draws, an even number, so no cached half-pair crosses a block boundary, and `np.random.seed(42)` followed by these eight `normal` pairs gives standard normal draws 0-639 of `RandomState(42).standard_normal()`.
- `replay.py` counts a cell as reproduced when |published − generated| ≤ 0.005, i.e. when the generated value rounds to the printed two decimals. The noise SD is written as `0.05 * sd` in `replay.py` and as `0.0025` / `0.075` in the program above; both give the same 320 rounded values.
- The screen's kit (below; "[table 3]" is the third table of the Word file, the experimental scar widths) covers block F1B1, "Three months after surgery" for Patient IDs 5-40 (draws 84-119), and F1B2, "One month after surgery" for Patient IDs 8-34 (draws 7-33). It fits these without the noise term, which is why it reports 56 of 62 values with 6 more within one unit of the last digit; `replay.py`, with the noise term, reproduces 78 of the 80 cells of these two columns.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Supplementaryfile1.docx [table 3], column | `np.random.seed(42)`, then `np.random.normal(0.249715867807549, 0.049369691918697264, 120)` | — | 84–119 | 33 of 36 |
| F1B2 | Supplementaryfile1.docx [table 3], column | `np.random.seed(42)`, then `np.random.normal(0.1993337210215413, 0.04794703999843442, 34)` | — | 7–33 | 23 of 26 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `scar_widths.csv` | transcription of the two "Scar width raw data" tables (320 cells) |
| `perioperative.csv` | transcription of the two perioperative "raw data" tables |
| `vss.csv` | transcription of the "VSS Score" table |
| `replay.py` | regenerates the scar widths with NumPy and compares every cell; writes `compare.csv` |
| `compare.csv` | published, exact generated value and difference for each of the 320 cells |
| `checks.py` | the supporting observations above (Tables 1, 4, 5; other seeds; the 20 cells; VSS; perioperative correlations) |
| `requirements.txt` | `numpy`, `scipy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "The author(s) declare that no financial support was received for the research and/or publication of this article."
