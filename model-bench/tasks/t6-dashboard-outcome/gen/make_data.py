"""Deterministic order data with 6 planted findings. Writes fixture/orders.csv and key.json."""
import csv, json, random
from datetime import date, timedelta
from collections import defaultdict
rnd = random.Random(2026)
TODAY = date(2026, 12, 21)          # Monday
LAST = date(2026, 12, 20)           # data until yesterday
regions = {"North America": 0.40, "Europe": 0.30, "Asia Pacific": 0.18, "Latin America": 0.12}
carriers_by_region = {"North America": ["FastFreight", "BlueLine", "Nordic Cargo"], "Europe": ["SwiftHaul", "SwiftHaul", "Nordic Cargo", "BlueLine"],
                      "Asia Pacific": ["BlueLine", "Pacific Express"], "Latin America": ["FastFreight", "Pacific Express"]}
customers = ["Globex", "Initech", "Umbrella Retail", "Stark Supplies", "Wayne Foods", "Hooli", "Vandelay Imports", "Soylent Co",
             "Tyrell Parts", "Cyberdyne", "Wonka Sweets", "Pied Piper", "Oscorp", "Acme Corp", "Gringotts", "Duff Beverages",
             "Prestige Worldwide", "Massive Dynamic", "Sterling Cooper", "Dunder Mifflin"]
cw = [14] + [5] * 5 + [3] * 14
rows = []
oid = 100000

def season(m):
    return [0.85, 0.8, 0.9, 0.95, 1.0, 1.0, 0.95, 1.0, 1.05, 1.1, 1.25, 1.35][m - 1]

for year in (2025, 2026):
    d = date(year, 1, 1)
    end = date(2025, 12, 31) if year == 2025 else LAST
    while d <= end:
        base = 4.0 if year == 2025 else 4.8            # I1: +20% orders
        n = max(0, int(rnd.gauss(base * season(d.month), 1.3)))
        for _ in range(n):
            reg = rnd.choices(list(regions), weights=list(regions.values()))[0]
            cust = rnd.choices(customers, weights=cw)[0]
            carrier = rnd.choice(carriers_by_region[reg])
            # I1: 2026 has more small orders -> lower AOV
            amt = rnd.lognormvariate(6.75, 0.6) if year == 2025 else rnd.lognormvariate(6.52, 0.62)
            if year == 2026 and reg == "Asia Pacific":
                amt *= 1.18
            promised_days = rnd.choice([3, 4, 5, 5, 7])
            promised = d + timedelta(days=promised_days)
            late_p = 0.06
            if year == 2026 and d >= date(2026, 10, 25) and carrier == "SwiftHaul":   # I2/I3
                late_p = 0.48
            if year == 2026 and d >= date(2026, 11, 20) and cust == "Globex":        # I4
                late_p = max(late_p, 0.55)
            late = rnd.random() < late_p
            delivered = promised + timedelta(days=rnd.randint(1, 6)) if late else promised - timedelta(days=rnd.choice([0, 0, 1, 2]))
            status = "Delivered"
            if rnd.random() < 0.02:
                status, delivered = "Cancelled", None
            elif delivered > LAST:
                status, delivered = "In transit", None
            if status != "Cancelled" and d >= LAST - timedelta(days=2) and rnd.random() < 0.7:
                status, delivered = "Processing", None
            oid += 1
            rows.append(dict(order_id=f"NW-{oid}", order_date=d.isoformat(), customer=cust, region=reg, carrier=carrier,
                             promised_date=promised.isoformat(), delivered_date=delivered.isoformat() if delivered else "",
                             status=status, amount_usd=f"{amt:.2f}"))
        # extra APAC orders in 2026 to make it the fastest-growing region
        if year == 2026 and rnd.random() < 0.55:
            oid += 1; amt = rnd.lognormvariate(6.8, 0.55); promised = d + timedelta(days=5)
            delivered = promised - timedelta(days=1)
            st = "Delivered" if delivered <= LAST else "In transit"
            rows.append(dict(order_id=f"NW-{oid}", order_date=d.isoformat(), customer=rnd.choices(customers, weights=cw)[0],
                             region="Asia Pacific", carrier=rnd.choice(["BlueLine", "Pacific Express"]), promised_date=promised.isoformat(),
                             delivered_date=delivered.isoformat() if st == "Delivered" else "", status=st, amount_usd=f"{amt:.2f}"))
        d += timedelta(days=1)

# I6: stuck backlog: 14 orders still "Processing" that were placed 6-12 days ago
stuck = [r for r in rows if r["order_date"] >= "2026-12-08" and r["order_date"] <= "2026-12-14" and r["status"] in ("Delivered", "In transit")]
for r in rnd.sample(stuck, 14):
    r["status"], r["delivered_date"] = "Processing", ""
rows.sort(key=lambda r: (r["order_date"], r["order_id"]))
with open("../fixture/orders.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

# ---- ground truth ----
def yr(r): return r["order_date"][:4]
live = [r for r in rows if r["status"] != "Cancelled"]
rev = defaultdict(float); cnt = defaultdict(int)
for r in live: rev[yr(r)] += float(r["amount_usd"]); cnt[yr(r)] += 1
def ontime(rs):
    d = [r for r in rs if r["delivered_date"]]
    return sum(r["delivered_date"] <= r["promised_date"] for r in d) / len(d) if d else None
def months(rs, y, ms): return [r for r in rs if r["order_date"][:4] == y and int(r["order_date"][5:7]) in ms]
reg_rev = {y: defaultdict(float) for y in ("2025", "2026")}
for r in live: reg_rev[yr(r)][r["region"]] += float(r["amount_usd"])
cust_rev = defaultdict(float)
for r in live:
    if yr(r) == "2026": cust_rev[r["customer"]] += float(r["amount_usd"])
glob_late30 = [r for r in rows if r["customer"] == "Globex" and r["order_date"] >= (LAST - timedelta(days=30)).isoformat()
               and r["delivered_date"] and r["delivered_date"] > r["promised_date"]]
stuck_n = sum(1 for r in rows if r["status"] == "Processing" and r["order_date"] <= (TODAY - timedelta(days=5)).isoformat())
carrier_q4 = {c: ontime([r for r in months(rows, "2026", [11, 12]) if r["carrier"] == c]) for c in sorted({r["carrier"] for r in rows})}
region_q4 = {g: ontime([r for r in months(rows, "2026", [11, 12]) if r["region"] == g]) for g in regions}
key = {
  "numbers": {
    "revenue_2026": round(rev["2026"]), "revenue_2025": round(rev["2025"]), "revenue_yoy_pct": round(100 * (rev["2026"] / rev["2025"] - 1), 1),
    "orders_2026": cnt["2026"], "orders_2025": cnt["2025"], "orders_yoy_pct": round(100 * (cnt["2026"] / cnt["2025"] - 1), 1),
    "aov_2026": round(rev["2026"] / cnt["2026"], 2), "aov_2025": round(rev["2025"] / cnt["2025"], 2),
    "on_time_2026_jan_oct_pct": round(100 * ontime(months(rows, "2026", range(1, 11))), 1),
    "on_time_2026_nov_dec_pct": round(100 * ontime(months(rows, "2026", [11, 12])), 1),
    "on_time_by_carrier_nov_dec_pct": {c: round(100 * v, 1) for c, v in carrier_q4.items() if v},
    "on_time_by_region_nov_dec_pct": {g: round(100 * v, 1) for g, v in region_q4.items()},
    "region_revenue_yoy_pct": {g: round(100 * (reg_rev["2026"][g] / reg_rev["2025"][g] - 1), 1) for g in regions},
    "globex_share_2026_pct": round(100 * cust_rev["Globex"] / rev["2026"], 1),
    "globex_late_orders_last_30_days": len(glob_late30),
    "stuck_processing_older_than_5_days": stuck_n,
  },
  "findings": [
    {"id": "F1", "text": "Revenue is up vs last year, but order count grew faster, so average order value went DOWN (more small orders)."},
    {"id": "F2", "text": "On-time delivery dropped sharply in Nov-Dec 2026 compared with earlier in the year."},
    {"id": "F3", "text": "The on-time drop is caused by one carrier, SwiftHaul (mostly Europe); other carriers are stable. Europe is the most affected region."},
    {"id": "F4", "text": "Globex, the biggest customer (largest revenue share), has had many late orders in the last 30 days: a churn / account risk to act on."},
    {"id": "F5", "text": "Asia Pacific is the fastest-growing region year over year (by revenue or by orders; either counts)."},
    {"id": "F6", "text": "There is a backlog of open orders that are stuck or overdue (e.g. still 'Processing' 5+ days after the order, or past the promised date) and need action this week. Any clear framing of this backlog with its size counts."},
  ],
}
json.dump(key, open("../key.json", "w"), indent=2)
print(len(rows), "rows"); print(json.dumps(key["numbers"], indent=1))

# ---- alternative definitions, so graders do not punish a reasonable different choice ----
def tot(rs): return sum(float(r["amount_usd"]) for r in rs)
same25 = [r for r in rows if "2025-01-01" <= r["order_date"] <= "2025-12-20"]
alt = {
  "revenue_2025_jan1_dec20_excl_cancelled": round(tot([r for r in same25 if r["status"] != "Cancelled"])),
  "revenue_2026_incl_cancelled": round(tot([r for r in rows if yr(r) == "2026"])),
  "revenue_2025_incl_cancelled": round(tot([r for r in rows if yr(r) == "2025"])),
  "orders_2026_incl_cancelled": sum(1 for r in rows if yr(r) == "2026"),
  "orders_2025_jan1_dec20_excl_cancelled": sum(1 for r in same25 if r["status"] != "Cancelled"),
  "on_time_2025_full_year_pct": round(100 * ontime(months(rows, "2025", range(1, 13))), 1),
  "on_time_2026_last_30_days_pct": round(100 * ontime([r for r in rows if r["order_date"] >= (LAST - timedelta(days=30)).isoformat()]), 1),
  "swifthaul_on_time_2026_last_30_days_pct": round(100 * ontime([r for r in rows if r["carrier"] == "SwiftHaul" and r["order_date"] >= (LAST - timedelta(days=30)).isoformat()]), 1),
  "open_processing_orders_all": sum(1 for r in rows if r["status"] == "Processing"),
}
key["alt_numbers"] = alt
key["note"] = ("Data ends 2026-12-20. A comparison of 2026 with full-year 2025 OR with 2025-01-01..2025-12-20 is fine. "
               "Including or excluding cancelled orders is fine. On-time = delivered_date <= promised_date, among delivered orders.")
json.dump(key, open("../key.json", "w"), indent=2)
print(json.dumps(alt, indent=1))
