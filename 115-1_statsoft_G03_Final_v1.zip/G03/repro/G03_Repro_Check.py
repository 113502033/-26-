#!/usr/bin/env python3
"""Independent verification script for G03 simulation.csv (zero external dependencies).

Checks C0-C11 rules documented in G03_Report.docx Appendix B.4-1 (poisson-sim-figure-auditor):
- C0: Required header columns (date, platform, scenario, count)
- C1: Row count (244 = 122 days x 2 platforms) and unique (date, platform) keys
- C2: count values are non-negative integers; platform in {Line, Dcard} with no whitespace
- C3: scenario label matches actual 2026 calendar rules
- C4: Scenario day counts (weekday=80, weekend=28, pre_holiday=3, holiday=11)
- C5-C8: Total rides (134), platform totals (Line=74, Dcard=60), scenario means
- C9: Holiday + pre_holiday demand share (53/134 = 39.6%)
- C10-C11: Active days (80), single-platform share (all=70.0%, regular=84.8%)

Exit code: 0 if all checks PASS, 1 if any check FAIL.
"""

import csv
import datetime
import sys
from collections import Counter, defaultdict

EXPECTED_HEADER = ["date", "platform", "scenario", "count"]
HOLIDAYS_2026 = {
    "2026-03-01",
    "2026-04-03", "2026-04-04", "2026-04-05", "2026-04-06",
    "2026-05-01", "2026-05-02", "2026-05-03",
    "2026-06-19", "2026-06-20", "2026-06-21",
}
PRE_HOLIDAYS_2026 = {"2026-04-02", "2026-04-30", "2026-06-18"}


def expected_scenario(iso_date: str) -> str:
    if iso_date in HOLIDAYS_2026:
        return "holiday"
    if iso_date in PRE_HOLIDAYS_2026:
        return "pre_holiday"
    d = datetime.date.fromisoformat(iso_date)
    return "weekend" if d.isoweekday() in (6, 7) else "weekday"


def check(results: list, code: str, desc: str, ok: bool, detail: str) -> bool:
    status = "PASS" if ok else "FAIL"
    results.append((code, status, desc, detail))
    print(f"[{status}] {code}: {desc} -- {detail}")
    return ok


def main() -> int:
    csv_path = sys.argv[1] if len(sys.argv) > 1 else "G03/repro/simulation.csv"
    results = []

    with open(csv_path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        try:
            header = next(reader)
        except StopIteration:
            check(results, "C0", "Header check", False, "empty file")
            return 1
        rows = list(reader)

    if not check(results, "C0", "Required columns", header == EXPECTED_HEADER, f"got {header}"):
        print("STOP: C0 failed.")
        return 1

    keys = [(r[0], r[1]) for r in rows if len(r) >= 2]
    dup_count = len(keys) - len(set(keys))
    c1_ok = len(rows) == 244 and dup_count == 0
    if not check(
        results,
        "C1",
        "Row count and unique (date, platform)",
        c1_ok,
        f"rows={len(rows)} (expected 244), duplicates={dup_count}",
    ):
        print("STOP: C1 failed; do not interpret downstream charts.")
        return 1

    bad_count = []
    bad_platform = []
    bad_scenario = []
    parsed = []
    for idx, r in enumerate(rows, start=2):
        date_s, plat_s, scen_s, cnt_s = r[0], r[1], r[2], r[3]
        if plat_s not in ("Line", "Dcard"):
            bad_platform.append((idx, repr(plat_s)))
        try:
            cnt = int(cnt_s)
            if cnt < 0 or str(cnt) != cnt_s:
                bad_count.append((idx, cnt_s))
        except ValueError:
            bad_count.append((idx, cnt_s))
            cnt = 0
        try:
            exp_s = expected_scenario(date_s)
            if scen_s != exp_s:
                bad_scenario.append((idx, date_s, scen_s, exp_s))
        except ValueError:
            bad_scenario.append((idx, date_s, scen_s, "INVALID_DATE"))
        parsed.append((date_s, plat_s, scen_s, cnt))

    check(
        results,
        "C2",
        "Non-negative integer counts & clean platform names",
        len(bad_count) == 0 and len(bad_platform) == 0,
        f"bad_counts={len(bad_count)}, bad_platforms={len(bad_platform)}",
    )
    if bad_count or bad_platform:
        print("STOP: C2 failed; do not interpret downstream charts.")
        return 1

    check(
        results,
        "C3",
        "Scenario labels match 2026 calendar",
        len(bad_scenario) == 0,
        f"mismatches={len(bad_scenario)}",
    )

    by_date = defaultdict(dict)
    date_scen = {}
    for date_s, plat_s, scen_s, cnt in parsed:
        by_date[date_s][plat_s] = cnt
        date_scen[date_s] = scen_s

    scen_days = Counter(date_scen.values())
    exp_days = {"weekday": 80, "weekend": 28, "pre_holiday": 3, "holiday": 11}
    check(
        results,
        "C4",
        "Scenario day counts",
        dict(scen_days) == exp_days,
        f"got={dict(scen_days)}, expected={exp_days}",
    )

    total_rides = sum(x[3] for x in parsed)
    check(results, "C5", "Total simulated rides", total_rides == 134, f"got={total_rides}, expected=134")

    plat_totals = Counter()
    scen_totals = Counter()
    for _, plat_s, scen_s, cnt in parsed:
        plat_totals[plat_s] += cnt
        scen_totals[scen_s] += cnt

    check(
        results,
        "C6",
        "Platform totals",
        plat_totals["Line"] == 74 and plat_totals["Dcard"] == 60,
        f"Line={plat_totals['Line']} (exp 74), Dcard={plat_totals['Dcard']} (exp 60)",
    )

    exp_means = {"weekday": 0.53, "weekend": 1.39, "pre_holiday": 3.33, "holiday": 3.91}
    got_means = {s: round(scen_totals[s] / scen_days[s], 2) for s in exp_means}
    check(
        results,
        "C7",
        "Scenario daily means (rounded to 2 decimals)",
        got_means == exp_means,
        f"got={got_means}, expected={exp_means}",
    )

    hol_total = scen_totals["holiday"] + scen_totals["pre_holiday"]
    hol_share = round(hol_total / total_rides * 100, 1)
    check(
        results,
        "C9",
        "Holiday + pre-holiday demand share",
        hol_total == 53 and hol_share == 39.6,
        f"{hol_total}/{total_rides} = {hol_share}% (expected 53/134 = 39.6%)",
    )

    active_days = [d for d in by_date if sum(by_date[d].values()) > 0]
    all_single = [d for d in active_days if (by_date[d].get("Line", 0) == 0) != (by_date[d].get("Dcard", 0) == 0)]
    all_both = [d for d in active_days if by_date[d].get("Line", 0) > 0 and by_date[d].get("Dcard", 0) > 0]
    reg_active = [d for d in active_days if date_scen[d] in ("weekday", "weekend")]
    reg_single = [d for d in reg_active if d in all_single]
    reg_both = [d for d in reg_active if d in all_both]

    all_single_pct = round(len(all_single) / len(active_days) * 100, 1)
    reg_single_pct = round(len(reg_single) / len(reg_active) * 100, 1)

    check(
        results,
        "C10",
        "Active days & single-platform share (all days)",
        len(active_days) == 80 and all_single_pct == 70.0,
        f"active={len(active_days)}, single={len(all_single)} ({all_single_pct}%), both={len(all_both)}",
    )
    check(
        results,
        "C11",
        "Regular-day single-platform share (excl. holiday/pre_holiday)",
        len(reg_active) == 66 and reg_single_pct == 84.8 and len(reg_both) == 10,
        f"reg_active={len(reg_active)}, single={len(reg_single)} ({reg_single_pct}%), reg_both={len(reg_both)}",
    )

    fails = sum(1 for _, st, _, _ in results if st == "FAIL")
    print(f"\nSUMMARY: {len(results)} checks, {len(results) - fails} PASS, {fails} FAIL")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
