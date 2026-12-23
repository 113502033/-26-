#!/usr/bin/env python3
"""web-prototype-qa-auditor 的檢核腳本（只用標準函式庫，Python 3.9+）。

本網站的總車資由系統依「出發地、目的地」自動計算，使用者只輸入路線與人數。
因此腳本不假設任何車資數字，而是：
  1. 以人工從網站讀到的「系統總車資」為基準，獨立重算每人分攤、節省金額、節省百分比；
  2. 檢查同一路線在不同人數下，系統總車資是否一致；
  3. 檢查應被攔下的輸入（起訖點相同、人數超出 1~4 或非整數）是否真的被攔下。

用法：python check_fare.py test_cases.csv

算式（四捨五入至小數第 2 位，ROUND_HALF_UP）：
  每人平均分攤 = 系統總車資 / 人數
  每人節省金額 = 系統總車資 - 每人平均分攤
  每人節省百分比 = 節省金額 / 系統總車資 * 100
  假設基準：獨自搭乘的車資 = 系統自動計算的總車資

CSV 欄位：
  case_id, origin, destination, passengers, expected_result(ok/blocked),
  site_result(ok/blocked), site_total_fare, site_per_person, site_saving, site_saving_pct
  （site_* 由人工操作網站後填入；留空即為 PENDING）
狀態：SPEC（測試資料本身是否合理）、SITE（網站畫面是否符合）。任一 FAIL 結束碼為 1。
"""
import csv, sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

Q = Decimal("0.01")
q = lambda x: x.quantize(Q, rounding=ROUND_HALF_UP)

def dec(s):
    try:
        v = Decimal(str(s).strip())
        return v if v.is_finite() else None
    except InvalidOperation:
        return None

def should_block(origin, dest, n_s):
    n = dec(n_s)
    if origin.strip() == dest.strip():
        return True
    return n is None or n != n.to_integral_value() or not (1 <= n <= 4)

def derive(total, n):
    per = q(total / n)
    saving = q(total - per)
    pct = q(saving / total * 100)
    return per, saving, pct

def main(path):
    fails = pending = 0
    fares = defaultdict(set)          # (origin, dest) -> 觀察到的系統總車資
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        exp_block = should_block(r["origin"], r["destination"], r["passengers"])
        spec_ok = (r["expected_result"].strip() == "blocked") == exp_block
        site = (r.get("site_result") or "").strip()
        note = ""
        if not site:
            state = "PENDING"; pending += 1
        elif exp_block:
            state = "PASS" if site == "blocked" else "FAIL"
            note = "應被攔下" + ("，已攔下" if state == "PASS" else "，但網站放行")
        else:
            total, n = dec(r.get("site_total_fare") or ""), dec(r["passengers"])
            if site != "ok" or total is None or total <= 0:
                state = "FAIL"; note = "合法輸入卻被攔下，或未取得有效的系統總車資"
            else:
                fares[(r["origin"], r["destination"])].add(total)
                per, saving, pct = derive(total, n)
                got = [dec(r.get(k) or "") for k in ("site_per_person", "site_saving", "site_saving_pct")]
                state = "PASS" if got == [per, saving, pct] else "FAIL"
                note = f"依系統總車資 {total} 重算：{per} / {saving} / {pct}%"
        if not spec_ok or state == "FAIL": fails += 1
        print(f"{r['case_id']:<4} SPEC={'PASS' if spec_ok else 'FAIL'}  SITE={state:<7} {note}")
    print()
    for route, s in fares.items():
        ok = len(s) == 1
        if not ok: fails += 1
        print(f"[{'PASS' if ok else 'FAIL'}] 同一路線總車資一致：{route[0]}→{route[1]}  觀察到 {sorted(map(str, s))}")
    print(f"\n摘要：FAIL {fails} 項，網站實測待填 {pending} 項。"
          + ("任一 FAIL 即不可視為定稿。" if fails else ""))
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
