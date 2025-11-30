# Fraud Pattern Detector (Rule-based)

A compact rule-based fraud scoring demo for transaction streams.

## What it does
- Reads transactions (`transactions.csv`)
- Applies simple fraud rules:
  - Large amount
  - Odd hour (midnight)
  - New device used
  - Sudden location change
  - Rapid transaction frequency
- Outputs per-transaction fraud scores and an overall account risk level.

## Files
- `transactions.csv` : sample transactions
- `fraud_detector.py` : detector code

## Tech
- Python, Pandas

## Run locally
1. Install requirements:

2. Run:


## Why this is useful
- Decision-science teams use rule engines and scoring systems.
- Easy to extend: add geolocation distance, merchant risk lists, time-series features, or ML fallback.

## Resume line (copy-paste)
- **Fraud Pattern Detector (Python)** — Built a rule-based fraud scoring system that assigns per-transaction risk scores using heuristics (large amount, odd hour, new device, geo-change, rapid frequency). Implemented data parsing and clear alert summaries for decision-making teams.


