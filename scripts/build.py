"""Build the minimum wage in force in each US state on 1 January, 1975-2026.

archive/mw_state_monthly.xlsx  Vaghul and Zipperer, Historical State and Sub-state Minimum
    Wages v1.4.0 (CC0), monthly to December 2022: the higher of the state and federal
    minimum in force in each state and month. January values give 1975-2022.
archive/dol-state-minimum-wage-jan-YYYY.html  US Department of Labor, State Minimum Wage
    Laws, as archived by the Internet Archive in January of 2022-2026 (each page says
    "Updated January 1, YYYY"). 2023-2026 come from these; 2022 is used only to check
    that the two sources agree.
archive/cpi-monthly.csv  BLS CPI-U (NSA), as published in datasets/us-federal-minimum-wage-history-real.

Writes data/state-minimum-wage.csv and data/summary.csv. Needs openpyxl.
Run: python3 scripts/build.py
"""
import csv
import html
import re
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = ROOT / "archive"
FEDERAL = {1975: 2.10, 1976: 2.30, 1977: 2.30, 1978: 2.65, 1979: 2.90, 1980: 3.10}  # 1 January; 3.35 from 1981 to 1990
STATES = ["Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", "Connecticut", "Delaware",
          "District of Columbia", "Florida", "Georgia", "Hawaii", "Idaho", "Illinois", "Indiana", "Iowa", "Kansas",
          "Kentucky", "Louisiana", "Maine", "Maryland", "Massachusetts", "Michigan", "Minnesota", "Mississippi",
          "Missouri", "Montana", "Nebraska", "Nevada", "New Hampshire", "New Jersey", "New Mexico", "New York",
          "North Carolina", "North Dakota", "Ohio", "Oklahoma", "Oregon", "Pennsylvania", "Rhode Island",
          "South Carolina", "South Dakota", "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington",
          "West Virginia", "Wisconsin", "Wyoming"]
OTHER = {"American Samoa", "Guam", "Puerto Rico", "U.S. Virgin Islands", "Northern Mariana Islands",
         "Commonwealth of the Northern Mariana Islands"}


def federal(year):
    if year in FEDERAL:
        return FEDERAL[year]
    for start, rate in ((2010, 7.25), (2009, 6.55), (2008, 5.85), (1998, 5.15), (1997, 4.75), (1992, 4.25), (1991, 3.80), (1981, 3.35)):
        if year >= start:
            return rate
    raise ValueError(year)


def zipperer():
    wb = openpyxl.load_workbook(ARCHIVE / "mw_state_monthly.xlsx", read_only=True)
    rows = list(wb.active.iter_rows(values_only=True))
    assert rows[0][1] == "Name" and rows[0][2] == "State Abbreviation" and rows[0][5] == "Monthly State Minimum", rows[0]
    out, abbr = {}, {}
    for r in rows[1:]:
        m = re.fullmatch(r"(\d{4})m1", str(r[3]).strip())
        if m and int(m.group(1)) >= 1975:
            out[(int(m.group(1)), r[1])] = round(float(r[5]), 2)
            assert abs(round(float(r[4]), 2) - federal(int(m.group(1)))) < 0.005, ("federal rate differs", r)
            abbr[r[1]] = r[2]
    return out, abbr


def dol_page(year):
    t = (ARCHIVE / f"dol-state-minimum-wage-jan-{year}.html").read_text(encoding="utf-8")
    assert f"Updated January 1, {year}" in t, f"{year}: page is not the 1 January edition"
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
    s = html.unescape(re.sub(r"<[^>]+>", "\n", t))
    lines = [re.sub(r"\s+", " ", l).strip() for l in s.split("\n")]
    lines = [l for l in lines if l]
    lines = lines[lines.index("Historical Table"):]
    seg, cur = {}, None
    for l in lines:
        if (l in STATES or l in OTHER) and l not in seg:
            cur = l
            seg[cur] = []
        elif cur:
            seg[cur].append(l)
    rates = {}
    for st in STATES:
        text = " ".join(seg[st])
        if text.startswith("No state minimum wage law"):
            rates[st] = None
            continue
        vals = []
        # One value per "Basic Minimum Rate" line: the statewide rate (New York lists New York
        # City first and the rest of the state after); across lines (employer-size tiers) the highest.
        for line in re.findall(r"Basic Minimum Rate \(per hour\):(.*?)(?=Basic Minimum Rate|Premium Pay|$)", text):
            rest = re.search(r"\$([\d.]+)\s*\(remainder of the state\)", line)
            first = re.search(r"\$([\d.]+)", line)
            if rest or first:
                vals.append(float((rest or first).group(1).rstrip(".")))
        assert vals, f"{year} {st}: no rate found"
        rates[st] = max(vals)
    return rates


def main():
    z, abbr = zipperer()
    # Check: DOL's 1 January 2022 page against Zipperer's January 2022.
    d22 = dol_page(2022)
    for st in STATES:
        eff = max(d22[st] or 0, 7.25)
        assert abs(eff - z[(2022, st)]) < 0.005, f"2022 {st}: DOL {eff} vs Zipperer {z[(2022, st)]}"
    rows = {}
    for (y, st), v in z.items():
        rows[(y, st)] = (v, "Vaghul-Zipperer")
    for y in (2023, 2024, 2025, 2026):
        for st, v in dol_page(y).items():
            rows[(y, st)] = (max(v or 0, federal(y)), "US Department of Labor")
    cpi = {}
    with open(ARCHIVE / "cpi-monthly.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["month"].endswith("-01-01") and r["cpi_u_all_items_nsa"]:
                cpi[int(r["month"][:4])] = float(r["cpi_u_all_items_nsa"])
    base = cpi[2026]
    out, summary = [], []
    for y in range(1975, 2027):
        fed = federal(y)
        above = 0
        for st in STATES:
            v, src = rows[(y, st)]
            assert v >= fed - 0.005, (y, st, v, fed)
            above += v > fed + 0.005
            out.append([y, st, abbr[st], f"{v:.2f}", f"{fed:.2f}", v > fed + 0.005, f"{v * base / cpi[y]:.2f}", src])
        vals = sorted(float(r[3]) for r in out if r[0] == y)
        summary.append([y, f"{fed:.2f}", f"{fed * base / cpi[y]:.2f}", above, f"{vals[len(vals) // 2]:.2f}", f"{vals[-1]:.2f}"])
    with open(ROOT / "data" / "state-minimum-wage.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["year", "state", "usps", "minimum_wage", "federal_minimum_wage", "above_federal", "minimum_wage_2026_dollars", "source"])
        w.writerows(out)
    with open(ROOT / "data" / "summary.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["year", "federal_minimum_wage", "federal_minimum_wage_2026_dollars", "states_above_federal", "median_state_minimum_wage", "highest_state_minimum_wage"])
        w.writerows(summary)
    print(f"{len(out)} state-years (1975-2026, {len(STATES) - 1} states and DC); DOL Jan 2022 matches Zipperer for all")


if __name__ == "__main__":
    main()
