import pandas as pd
from datetime import datetime, timedelta
import math

# ========== CONFIG: rule weights ==========
WEIGHTS = {
    "large_amount": 40,        # huge single transaction
    "odd_hour": 15,            # transactions around midnight are suspicious
    "new_device": 20,          # device not seen before
    "location_change": 25,     # sudden geo change
    "rapid_freq": 30,          # many transactions in short time
    "repeat_merchant": 5       # repeated small condition (low weight)
}

# threshold for overall decision
RISK_THRESHOLDS = {
    "LOW": 30,
    "MEDIUM": 60,
    "HIGH": 100
}

# ========== load data ==========
try:
    df = pd.read_csv("transactions.csv", parse_dates=["timestamp"])
except FileNotFoundError:
    print("transactions.csv not found. Create the file or use the sample provided in README.")
    raise

df = df.sort_values("timestamp").reset_index(drop=True)

# ========== helper functions ==========
def is_odd_hour(ts):
    """Return True if transaction occurs in odd (suspicious) hours: 0-4 or 23"""
    hour = ts.hour
    return (hour <= 4) or (hour == 23)

def large_amount_rule(amount):
    """Large single transaction rule (adaptive): consider > mean + 2*std or > fixed cap"""
    # simple adaptive rule: if amount > median*5 or > 5000 treat as large
    return (amount > (df["amount"].median() * 5)) or (amount > 5000)

def compute_score_for_tx(index, row, seen_devices, last_location):
    score = 0
    reasons = []

    # Large amount
    if large_amount_rule(row.amount):
        score += WEIGHTS["large_amount"]
        reasons.append("Large transaction amount")

    # Odd hour
    if is_odd_hour(row.timestamp):
        score += WEIGHTS["odd_hour"]
        reasons.append("Odd hour transaction")

    # New device
    if row.device_id not in seen_devices:
        score += WEIGHTS["new_device"]
        reasons.append("New device used")

    # Location change relative to previous location
    if last_location is not None and row.location != last_location:
        score += WEIGHTS["location_change"]
        reasons.append("Location change detected")

    # Rapid frequency: count transactions within last 5 minutes (including this)
    window_start = row.timestamp - timedelta(minutes=5)
    recent = df[(df.timestamp >= window_start) & (df.timestamp <= row.timestamp)]
    if len(recent) >= 3:  # 3 or more in 5 minutes is suspicious
        score += WEIGHTS["rapid_freq"]
        reasons.append(f"{len(recent)} txs in last 5 minutes")

    # Repeat merchant small rule (low weight)
    merchant_count = len(df[(df.merchant == row.merchant) & (df.timestamp <= row.timestamp)])
    if merchant_count >= 4 and row.amount < 100:  # many tiny repeats
        score += WEIGHTS["repeat_merchant"]
        reasons.append("Many small repeats at same merchant")

    return score, reasons

# ========== run detector ==========
seen_devices = set()
last_location = None
results = []

for idx, r in df.iterrows():
    score, reasons = compute_score_for_tx(idx, r, seen_devices, last_location)
    # Update seen devices and location after computing
    seen_devices.add(r.device_id)
    last_location = r.location
    results.append({
        "tx_id": r.tx_id,
        "timestamp": r.timestamp,
        "amount": r.amount,
        "device": r.device_id,
        "location": r.location,
        "merchant": r.merchant,
        "score": score,
        "reasons": "; ".join(reasons) if reasons else "None"
    })

res_df = pd.DataFrame(results)

# Overall account risk: normalize total possible score
total_score = res_df["score"].sum()
# create a scaled score out of 100 for easier interpretation
scaled_overall = min(100, math.ceil(total_score / (len(res_df) + 1) * 2))  # simple scaling

if scaled_overall >= RISK_THRESHOLDS["HIGH"]:
    overall_risk = "HIGH"
elif scaled_overall >= RISK_THRESHOLDS["MEDIUM"]:
    overall_risk = "MEDIUM"
else:
    overall_risk = "LOW"

# ========== OUTPUT ==========
pd.set_option("display.max_colwidth", 200)
print("\nPer-transaction results:\n")
print(res_df[["tx_id", "timestamp", "amount", "device", "location", "merchant", "score", "reasons"]].to_string(index=False))

print("\nOverall account risk summary:")
print(f"Raw total score: {total_score}")
print(f"Scaled overall score (0-100): {scaled_overall}")
print(f"Overall Risk Level: {overall_risk}")

# nice text summary for README / screenshot use
print("\nTop alerts (score > 20):")
alerts = res_df[res_df.score > 20]
if not alerts.empty:
    for _, a in alerts.iterrows():
        print(f"- TX {a.tx_id} at {a.timestamp} : score={a.score}, reasons=[{a.reasons}]")
else:
    print("No high-alert transactions found.")

