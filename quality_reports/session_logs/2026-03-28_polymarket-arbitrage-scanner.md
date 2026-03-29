# Session Log: Polymarket Arbitrage Scanner

**Date:** 2026-03-28
**Goal:** Build a Polymarket prediction market arbitrage scanner with HTML dashboard.

---

## What Was Built

### 1. Initial Dashboard (Web Search)
- Searched Polymarket via WebSearch for top markets (Eurovision, World Cup, US politics, crypto, geopolitics)
- Generated static HTML dashboard with 12 markets, 5 estimated arb opportunities
- Dark terminal aesthetic, 4-tab layout (Arb / Trending / Top Markets / Spread Scanner)

### 2. API-Powered Scanner (Gamma API)
- Discovered Gamma API is free/public, no auth needed
- Built `scripts/polymarket_scanner.py` — fetches up to 2,000 events via pagination
- **Bug found & fixed:** `outcomePrices` is a JSON string, not an array — must `json.loads()` first

### 3. Five-Layer Filter Pipeline (iteratively developed)
| # | Filter | Why |
|---|--------|-----|
| 1 | Multi-outcome only | Binary Yes/No has no arb |
| 2 | `negRisk=True` | Ensures mutually exclusive outcomes; excludes date sequences, thresholds, non-exclusive groups |
| 3 | YES sum >= 0.1 | Excludes dormant markets (all prices = 0 → fake -100% arb) |
| 4 | Spread 0.5%–10% | Below 0.5% = within fees; above 10% = structural market-maker vig |
| 5 | Liquidity >= $500K | User chose $500K threshold; eliminates untradeable thin markets |

### 4. Sorting
- Changed from sort-by-spread to sort-by-settlement-date (soonest first)
- Applied to both Arb tab and Spread Scanner tab

### 5. Chinese Version
- Created `scripts/polymarket_scanner_cn.py` → outputs `polymarket_dashboard_cn.html`
- All UI text in Chinese, market names and scanner title remain in English
- Registered as separate skill: `polymarket-scanner-cn`

### 6. Skills Updated
- `polymarket-scanner` — rewritten to document Gamma API approach, five-layer filters, API quirks
- `polymarket-scanner-cn` — new skill for Chinese version

## Key Decisions

- **$500K liquidity threshold** — user's choice after seeing distribution analysis (median $95K, kept 38 of ~260 markets)
- **10% max spread** — user requested to exclude "crazy-looking" spreads that are structural vig
- **negRisk field** — key discovery: Polymarket's own flag for mutual exclusivity, much more reliable than heuristic title parsing

## Files Created/Modified

- `scripts/polymarket_scanner.py` — English scanner (API-powered)
- `scripts/polymarket_scanner_cn.py` — Chinese scanner
- `polymarket_dashboard.html` — English dashboard output
- `polymarket_dashboard_cn.html` — Chinese dashboard output

## Final Results

- 2,000 events scanned
- ~800 mutually exclusive multi-outcome markets identified
- ~40 actionable arb opportunities (0.5–10% spread, ≥$500K liquidity)
- Top opportunities: NFL AFC Champion, 2028 Presidential Election, NHL Hart Trophy, Eurovision

## Open Questions

- User interested in additional Polymarket projects (momentum tracker, cross-platform arb, calibration scorecard, election dashboard, etc.)
- No automated refresh yet (cron/GitHub Actions) — could be next step


---
**Context compaction (auto) at 18:59**
Check git log and quality_reports/plans/ for current state.
