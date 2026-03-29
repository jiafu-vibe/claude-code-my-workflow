---
name: polymarket-whale-alert
description: Generate a Polymarket whale alert dashboard detecting abnormal volume spikes and price movements.
argument-hint: "[no arguments needed]"
allowed-tools: ["Bash", "Read", "Write", "Edit", "Glob", "Grep"]
---

# Polymarket Whale Alert Dashboard

Scan Polymarket prediction markets for whale activity -- abnormal volume spikes, large price movements, and fresh capital inflows. Outputs a Chinese-language HTML dashboard.

## Quick Run

```bash
python scripts/polymarket_whale_alert.py
open polymarket_whale_alert.html
```

## How It Works

### Data Source

- **Gamma API** (free, no auth): `https://gamma-api.polymarket.com/events`
- Fetches up to 2,000 active events sorted by `volume24hr` (descending)
- Pagination: 100 events per page via `limit`/`offset`

### API Quirk (Critical)

`outcomePrices` is a **JSON string**, not an array:
```python
# WRONG: prices_raw[0] gives "[" character
# RIGHT:
prices_raw = m.get("outcomePrices", "[]")
if isinstance(prices_raw, str):
    prices_raw = json.loads(prices_raw)
```

### Alert Detection (6 Types)

| Alert Type | Trigger | Description |
|-----------|---------|-------------|
| MEGA_VOLUME | 24h volume >= $1M | Massive absolute volume |
| EXTREME_SPIKE | 24h vol / weekly avg >= 6x | Extreme spike ratio |
| VOLUME_SPIKE | 24h vol / weekly avg >= 3x | Significant spike ratio |
| MASSIVE_MOVE | Max price change >= 10% | Large price movement |
| BIG_MOVE | Max price change >= 5% | Notable price movement |
| FRESH_ACTION | 24h vol > 10% of total vol | Fresh capital rushing in |

### Severity Scoring (0-100)

Composite score from four weighted factors:
- **Spike ratio** (30%): `min(spike_ratio / 10, 1) * 30`
- **Absolute volume** (25%): `min(vol_24h / 2M, 1) * 25`
- **Price movement** (25%): `min(max_move / 0.20, 1) * 25`
- **Volume concentration** (20%): `min(concentration / 0.25, 1) * 20`

### Volume Metrics

- **24h volume**: `volume24hr` field from API
- **Weekly average**: `(totalVolume - volume24hr) / 30` as proxy (API has no 7-day field)
- **Spike ratio**: `volume24hr / weekly_avg_daily`
- **Concentration**: `volume24hr / totalVolume` (how much of lifetime volume happened in last 24h)

### Price Movement Detection

For each outcome in a market:
- Compute implied price from `outcomePrices`
- Flag if any outcome moved significantly (heuristic: deviation from 0.50 baseline for binary, or proportional for multi-outcome)
- Track per-outcome price and label for display

## Dashboard Output

**File:** `polymarket_whale_alert.html` (project root)

### 3-Tab Layout (Chinese UI)

1. **鲸鱼警报 (Whale Alerts)**: Alert cards sorted by severity score
   - Severity badge (0-100), alert type tags
   - Spike ratio bar visualization
   - Per-outcome price grid with movers highlighted
   - 24h volume, total volume, spike ratio stats

2. **成交排行 (Volume Leaderboard)**: Top markets by 24h volume
   - Rank, market name, 24h volume, total volume, spike ratio

3. **价格波动榜 (Price Movers)**: Markets with biggest price swings
   - Per-outcome price display, movement magnitude

### Design

- Dark terminal aesthetic (consistent with arb scanner)
- Color coding: red for extreme alerts, orange for high, yellow for moderate
- Responsive layout, auto-generated timestamp

## Quality Checklist

- [ ] Script runs without errors
- [ ] 2,000 events fetched (check console output)
- [ ] Alert count is reasonable (50-200 typical)
- [ ] Severity scores range from 0-100
- [ ] All three tabs render correctly
- [ ] Chinese text displays properly
- [ ] No stale data (check timestamp in footer)

## Customization

Edit constants at top of `scripts/polymarket_whale_alert.py`:

```python
MEGA_VOLUME_THRESHOLD = 1_000_000   # $1M for mega volume
EXTREME_SPIKE_RATIO = 6.0           # 6x for extreme spike
SPIKE_RATIO_THRESHOLD = 3.0         # 3x for volume spike
MASSIVE_MOVE_THRESHOLD = 0.10       # 10% price move
BIG_MOVE_THRESHOLD = 0.05           # 5% price move
FRESH_ACTION_RATIO = 0.10           # 24h > 10% of total
```
