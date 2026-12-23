#!/usr/bin/env python3
"""poisson-sim-figure-auditor 的檢核腳本（只用標準函式庫，Python 3.9+）。

用法：
    python check_sim.py <模擬輸出.csv> <claims.json>

CSV 必要欄位：date (YYYY-MM-DD), platform, scenario, count
claims.json：設定檔（日期範圍、情境日期、報告/圖表宣稱的數字、可選的 lambda）

判定：PASS / FAIL / WARN / SKIP；只要有 FAIL，結束碼為 1。
腳本只做「數字一致性」檢查，不判斷統計結論是否成立。
"""
import csv, json, math, sys
from collections import defaultdict
import datetime as dt

results = []

def rec(name, status, detail):
    results.append((name, status, detail))

def main(csv_path, cfg_path):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    start = dt.date.fromisoformat(cfg["period"]["start"])
    end = dt.date.fromisoformat(cfg["period"]["end"])
    platforms = cfg["platforms"]
    eve = {dt.date.fromisoformat(x) for x in cfg["calendar"]["eve_dates"]}
    hol = {dt.date.fromisoformat(x) for x in cfg["calendar"]["holiday_dates"]}
    claims = cfg.get("claims", {})

    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    need = {"date", "platform", "scenario", "count"}
    if not rows or not need.issubset(rows[0].keys()):
        rec("C0 欄位檢查", "FAIL", f"缺少欄位，需要 {sorted(need)}")
        return report()
    rec("C0 欄位檢查", "PASS", "date, platform, scenario, count 皆存在")

    # C1 列數 = 天數 x 平台數，且 (date, platform) 不重複不缺漏
    ndays = (end - start).days + 1
    expect_rows = ndays * len(platforms)
    keys = [(r["date"], r["platform"]) for r in rows]
    dup = len(keys) - len(set(keys))
    expected_keys = {(str(start + dt.timedelta(i)), p) for i in range(ndays) for p in platforms}
    missing = len(expected_keys - set(keys))
    ok = len(rows) == expect_rows and dup == 0 and missing == 0
    rec("C1 列數與完整性", "PASS" if ok else "FAIL",
        f"列數 {len(rows)}（應為 {ndays} 天 x {len(platforms)} 平台 = {expect_rows}）；重複 {dup}；缺漏 {missing}")
    if not ok:
        rec("停止規則", "FAIL", "列數或鍵值不完整，後續統計不可信，停止解讀圖表")
        return report()

    # C2 count 為非負整數
    bad = []
    for r in rows:
        try:
            v = float(r["count"])
            if v < 0 or v != int(v):
                bad.append(r["count"])
        except ValueError:
            bad.append(r["count"])
    rec("C2 非負整數", "PASS" if not bad else "FAIL",
        "全部 count 皆為非負整數" if not bad else f"異常值 {bad[:5]}（共 {len(bad)} 筆）")
    if bad:
        rec("停止規則", "FAIL", "出現負值或非整數，Poisson 計數不成立，停止解讀圖表")
        return report()

    # C3 情境標籤與日曆一致、各情境天數
    def scen(d):
        if d in eve: return "eve"
        if d in hol: return "holiday"
        return "weekend" if d.weekday() >= 5 else "weekday"
    mism = [r["date"] for r in rows if r["scenario"] != scen(dt.date.fromisoformat(r["date"]))]
    rec("C3 情境標籤對日曆", "PASS" if not mism else "FAIL",
        "標籤與日曆一致" if not mism else f"{len(mism)} 筆標籤不符，例 {mism[:3]}")
    days = defaultdict(set)
    for r in rows: days[r["scenario"]].add(r["date"])
    want = cfg["scenario_days"]
    got = {k: len(v) for k, v in days.items()}
    rec("C4 各情境天數", "PASS" if got == want else "FAIL", f"實際 {got}；宣稱 {want}")

    cnt = lambda r: int(float(r["count"]))
    total = sum(cnt(r) for r in rows)
    by_sc, by_pf = defaultdict(int), defaultdict(int)
    by_day = defaultdict(lambda: defaultdict(int))
    for r in rows:
        by_sc[r["scenario"]] += cnt(r); by_pf[r["platform"]] += cnt(r)
        by_day[r["date"]][r["platform"]] += cnt(r)

    def cmp(name, actual, claimed, tol=0.0):
        ok = abs(actual - claimed) <= tol
        rec(name, "PASS" if ok else "FAIL", f"實際 {actual}；報告/圖表宣稱 {claimed}")

    if "total" in claims: cmp("C5 總趟數", total, claims["total"])
    for p, v in claims.get("platform_total", {}).items(): cmp(f"C6 平台總數 {p}", by_pf[p], v)
    for s, v in claims.get("scenario_total", {}).items(): cmp(f"C7 情境總數 {s}", by_sc[s], v)
    for s, v in claims.get("scenario_mean", {}).items():
        cmp(f"C8 情境日均 {s}", round(by_sc[s] / want[s], 2), v, tol=0.005)
    if "peak_share_pct" in claims:
        pk = sum(by_sc[s] for s in claims.get("peak_share_scenarios", ["eve", "holiday"]))
        cmp("C9 連假占比(%)", round(pk / total * 100, 1), claims["peak_share_pct"], tol=0.05)
    dd = [d for d, v in by_day.items() if sum(v.values()) > 0]
    if "days_with_demand" in claims: cmp("C10 有需求天數", len(dd), claims["days_with_demand"])
    if "one_sided_pct" in claims:
        one = sum(1 for d in dd if sum(1 for p in platforms if by_day[d][p] > 0) == 1)
        cmp("C11 單邊需求占比(%)", round(one / len(dd) * 100, 1), claims["one_sided_pct"], tol=0.05)

    # C12 λ 與模擬日均：z 分數（樣本平均的標準誤 = sqrt(λ/n)）
    lam = cfg.get("lambda")
    if not lam:
        rec("C12 λ 一致性", "SKIP", "claims.json 未提供 lambda 表")
    else:
        flags = []
        for s, d in lam.items():
            for p, l in d.items():
                n = want[s]
                m = sum(cnt(r) for r in rows if r["scenario"] == s and r["platform"] == p) / n
                z = (m - l) / math.sqrt(l / n) if l > 0 else 0
                if abs(z) > 3: flags.append(f"{s}/{p}: 日均 {m:.2f} vs λ {l}（z={z:.1f}）")
        rec("C12 λ 一致性", "PASS" if not flags else "WARN",
            "各情境平台日均皆在 λ 的 3 個標準誤內" if not flags else "；".join(flags))
    report()

def report():
    w = max(len(n) for n, _, _ in results)
    for n, s, d in results:
        print(f"[{s:<4}] {n:<{w}}  {d}")
    f = sum(1 for _, s, _ in results if s == "FAIL")
    wn = sum(1 for _, s, _ in results if s == "WARN")
    print(f"\n摘要：共 {len(results)} 項，FAIL {f}，WARN {wn}。"
          + ("整體：不可視為定稿。" if f else "整體：數字一致性通過（統計結論仍需人工判斷）。"))
    sys.exit(1 if f else 0)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
