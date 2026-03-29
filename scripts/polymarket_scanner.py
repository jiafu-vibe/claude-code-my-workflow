#!/usr/bin/env python3
"""
Jiafu's Polymarket Arbitrage Scanner
=====================================
Fetches ALL active multi-outcome events from the Gamma API,
calculates YES-sum spreads, and generates an HTML dashboard.

Usage:
    python scripts/polymarket_scanner.py

Output:
    polymarket_dashboard.html (in project root)
"""

import json
import urllib.request
import urllib.parse
from datetime import datetime, timezone
from html import escape

# ── Config ──────────────────────────────────────────────────────────
API_BASE = "https://gamma-api.polymarket.com"
PAGE_LIMIT = 100          # max per request
MAX_PAGES = 20            # safety cap: 2000 events max
ARB_THRESHOLD = 0.005     # 0.5% minimum spread to flag
ARB_MAX_SPREAD = 0.10     # 10% max — above this is structural vig, not real arb
MIN_VOLUME = 50_000       # skip illiquid markets (< $50K volume)
MIN_LIQUIDITY = 500_000   # skip thin markets (< $500K liquidity)
MIN_YES_SUM = 0.10        # skip dormant markets where prices haven't formed
OUTPUT_FILE = "polymarket_dashboard.html"


# ── API Helpers ─────────────────────────────────────────────────────
def fetch_json(url: str) -> list | dict:
    """Fetch JSON from a URL, return parsed object."""
    req = urllib.request.Request(url, headers={"User-Agent": "JiafuScanner/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


def fetch_all_active_events() -> list[dict]:
    """Paginate through all active, open events sorted by volume."""
    all_events = []
    for page in range(MAX_PAGES):
        offset = page * PAGE_LIMIT
        params = urllib.parse.urlencode({
            "limit": PAGE_LIMIT,
            "offset": offset,
            "active": "true",
            "closed": "false",
            "order": "volume",
            "ascending": "false",
        })
        url = f"{API_BASE}/events?{params}"
        print(f"  Fetching page {page + 1} (offset={offset})...")
        data = fetch_json(url)
        if not data:
            break
        all_events.extend(data)
        if len(data) < PAGE_LIMIT:
            break  # last page
    return all_events


# ── Analysis ────────────────────────────────────────────────────────
def classify_event(event: dict) -> dict | None:
    """
    Classify an event and compute YES-sum for multi-outcome events.
    Returns enriched dict or None if not useful.
    """
    markets = event.get("markets", [])
    title = event.get("title", "Unknown")
    slug = event.get("slug", "")
    volume = float(event.get("volume", 0) or 0)
    liquidity = float(event.get("liquidity", 0) or 0)
    end_date_str = event.get("endDate", "")

    # Parse end date
    end_date = None
    if end_date_str:
        try:
            end_date = datetime.fromisoformat(end_date_str.replace("Z", "+00:00"))
        except (ValueError, TypeError):
            pass

    # negRisk=True means Polymarket treats outcomes as mutually exclusive
    is_neg_risk = bool(event.get("negRisk") or event.get("enableNegRisk"))

    # Single market = binary (Yes/No), skip for arb
    if len(markets) <= 1:
        return {
            "title": title,
            "slug": slug,
            "url": f"https://polymarket.com/event/{slug}",
            "type": "binary",
            "volume": volume,
            "liquidity": liquidity,
            "end_date": end_date,
            "end_date_str": end_date_str,
            "outcomes": [],
            "yes_sum": None,
            "spread": None,
            "num_outcomes": 1,
        }

    # Multi-outcome: each market is one outcome
    outcomes = []
    yes_sum = 0.0
    has_valid_prices = False

    for m in markets:
        group_title = m.get("groupItemTitle", m.get("question", "?"))
        prices_raw = m.get("outcomePrices", "[]")

        # outcomePrices is a JSON string like '["0.55", "0.45"]'
        if isinstance(prices_raw, str):
            try:
                prices_raw = json.loads(prices_raw)
            except (json.JSONDecodeError, TypeError):
                prices_raw = []

        # prices_raw is now [YES_price, NO_price]
        if prices_raw and len(prices_raw) >= 1:
            try:
                yes_price = float(prices_raw[0])
            except (ValueError, TypeError):
                yes_price = 0.0
        else:
            yes_price = 0.0

        if yes_price > 0:
            has_valid_prices = True

        m_volume = float(m.get("volume", 0) or 0)

        outcomes.append({
            "name": group_title,
            "yes_price": yes_price,
            "volume": m_volume,
        })
        yes_sum += yes_price

    if not has_valid_prices:
        return None

    # Sort outcomes by YES price descending
    outcomes.sort(key=lambda x: x["yes_price"], reverse=True)

    spread = yes_sum - 1.0

    return {
        "title": title,
        "slug": slug,
        "url": f"https://polymarket.com/event/{slug}",
        "type": "multi",
        "exclusive": is_neg_risk,  # True = mutually exclusive, safe for arb
        "volume": volume,
        "liquidity": liquidity,
        "end_date": end_date,
        "end_date_str": end_date_str,
        "outcomes": outcomes,
        "yes_sum": yes_sum,
        "spread": spread,
        "num_outcomes": len(outcomes),
    }


def days_remaining(end_date) -> str:
    """Return human-readable days remaining string."""
    if not end_date:
        return "Unknown"
    now = datetime.now(timezone.utc)
    delta = end_date - now
    days = delta.days
    if days < 0:
        return "Expired"
    elif days == 0:
        return "Today"
    elif days == 1:
        return "1 day"
    else:
        return f"{days} days"


def urgency_class(end_date) -> tuple[str, str]:
    """Return (css_class, label) based on settlement urgency."""
    if not end_date:
        return ("urgency-long", "LONG-TERM")
    now = datetime.now(timezone.utc)
    delta = end_date - now
    if delta.days <= 1:
        return ("urgency-urgent", "URGENT")
    elif delta.days <= 7:
        return ("urgency-medium", "MEDIUM")
    else:
        return ("urgency-long", "LONG-TERM")


def format_volume(v: float) -> str:
    """Format volume as $1.2M, $530K, etc."""
    if v >= 1_000_000_000:
        return f"${v / 1_000_000_000:.1f}B"
    elif v >= 1_000_000:
        return f"${v / 1_000_000:.1f}M"
    elif v >= 1_000:
        return f"${v / 1_000:.0f}K"
    else:
        return f"${v:.0f}"


def format_date(end_date) -> str:
    """Format end date as 'May 16, 2026'."""
    if not end_date:
        return "TBD"
    return end_date.strftime("%b %d, %Y")


def category_tag(title: str) -> tuple[str, str]:
    """Guess category from title. Returns (css_class, label)."""
    t = title.lower()
    if any(w in t for w in ["election", "senate", "house", "congress", "president", "governor", "midterm", "party", "democrat", "republican", "political", "trump", "biden"]):
        return ("tag-politics", "Politics")
    elif any(w in t for w in ["bitcoin", "btc", "ethereum", "eth", "crypto", "solana", "token"]):
        return ("tag-crypto", "Crypto")
    elif any(w in t for w in ["world cup", "fifa", "nba", "nfl", "mlb", "nhl", "champions league", "premier league", "tennis", "f1", "formula", "cricket", "ipl", "super bowl"]):
        return ("tag-sports", "Sports")
    elif any(w in t for w in ["eurovision", "oscar", "grammy", "emmy", "movie", "film", "music", "celebrity", "reality"]):
        return ("tag-entertainment", "Entertainment")
    elif any(w in t for w in ["iran", "war", "strike", "ceasefire", "invasion", "nato", "china", "russia", "military", "nuclear"]):
        return ("tag-geopolitics", "Geopolitics")
    elif any(w in t for w in ["fed", "rate", "inflation", "gdp", "unemployment", "recession", "tariff"]):
        return ("tag-economics", "Economics")
    else:
        return ("tag-other", "Other")


# ── HTML Generation ─────────────────────────────────────────────────
def generate_html(arbs: list[dict], all_events: list[dict], scan_time: str) -> str:
    """Generate the full dashboard HTML."""

    multi_events = [e for e in all_events if e and e["type"] == "multi"]
    binary_events = [e for e in all_events if e and e["type"] == "binary"]
    total_events = len(all_events)
    total_volume = sum(e["volume"] for e in all_events if e)

    # ── Arb cards HTML ──
    arb_cards = ""
    for a in arbs:
        cat_class, cat_label = category_tag(a["title"])
        urg_class, urg_label = urgency_class(a["end_date"])
        spread_pct = a["spread"] * 100
        signal = "OVERBOUGHT" if a["spread"] > 0 else "UNDERBOUGHT"
        signal_class = "tag-overbought" if a["spread"] > 0 else "tag-underbought"
        spread_css = "spread-positive" if a["spread"] > 0 else "spread-negative"
        sign = "+" if a["spread"] > 0 else ""

        # Strategy
        if a["spread"] > 0:
            net = spread_pct - 1.5  # rough fee estimate
            if net > 1.5:
                strat = f"Sell all YES positions — ~{net:.1f}% profit after fees"
            elif net > 0:
                strat = f"Sell all YES positions — marginal ~{net:.1f}% after fees"
            else:
                strat = "Spread near fee threshold — monitor for widening"
        else:
            net = abs(spread_pct) - 1.5
            if net > 1.5:
                strat = f"Buy all YES positions — ~{net:.1f}% profit after fees"
            elif net > 0:
                strat = f"Buy all YES positions — marginal ~{net:.1f}% after fees"
            else:
                strat = "Spread near fee threshold — monitor for widening"

        # Outcome chips (top 12 + others)
        outcome_chips = ""
        display_outcomes = a["outcomes"][:12]
        remaining = a["outcomes"][12:]

        for o in display_outcomes:
            pct = o["yes_price"] * 100
            outcome_chips += f'<div class="outcome-chip"><span class="outcome-name">{escape(o["name"])}</span><span class="outcome-price">{pct:.1f}%</span></div>\n'

        if remaining:
            others_sum = sum(o["yes_price"] for o in remaining) * 100
            outcome_chips += f'<div class="outcome-chip"><span class="outcome-name">+{len(remaining)} others</span><span class="outcome-price">~{others_sum:.1f}%</span></div>\n'

        border_color = "#ff6b6b44" if spread_pct > 3 else "#ff6b6b22" if spread_pct > 1.5 else "#1e293b"

        arb_cards += f'''
    <div class="arb-card" style="border-color: {border_color};">
      <div class="arb-card-header">
        <div>
          <a href="{escape(a['url'])}" class="arb-card-title">{escape(a['title'])}</a>
          <span class="tag {signal_class}" style="margin-left:10px">{signal}</span>
          <span class="settlement-badge" style="margin-left:8px">Settles: {format_date(a['end_date'])}</span>
        </div>
        <div class="arb-card-spread {spread_css}">{sign}{spread_pct:.1f}%</div>
      </div>
      <div class="arb-card-meta">
        <span><span class="tag {cat_class}">{cat_label}</span></span>
        <span>{days_remaining(a['end_date'])} remaining</span>
        <span>Volume: {format_volume(a['volume'])}</span>
        <span>Liquidity: {format_volume(a.get('liquidity', 0))}</span>
        <span>{a['num_outcomes']} outcomes</span>
      </div>
      <div class="outcomes-grid">
        {outcome_chips}
      </div>
      <div class="sum-line">
        <span>YES Sum: <strong style="color:{'#ff6b6b' if a['spread'] > 0 else '#00ff88'}">{a['yes_sum']:.3f}</strong></span>
        <span class="strategy">Strategy: {strat}</span>
      </div>
    </div>
'''

    # ── Top markets table rows ──
    top_rows = ""
    top_sorted = sorted([e for e in all_events if e], key=lambda x: x["volume"], reverse=True)[:30]
    for e in top_sorted:
        cat_class, cat_label = category_tag(e["title"])
        type_tag = '<span class="tag tag-multi">MULTI</span>' if e["type"] == "multi" else '<span class="tag tag-binary">BINARY</span>'
        lead = ""
        odds = ""
        if e["type"] == "multi" and e["outcomes"]:
            lead = escape(e["outcomes"][0]["name"])
            odds = f'{e["outcomes"][0]["yes_price"] * 100:.0f}%'
        top_rows += f'''<tr>
          <td><a href="{escape(e['url'])}">{escape(e['title'])}</a></td>
          <td>{type_tag}</td>
          <td><span class="tag {cat_class}">{cat_label}</span></td>
          <td>{format_volume(e['volume'])}</td>
          <td>{lead}</td>
          <td>{odds}</td>
        </tr>\n'''

    # ── Spread scanner rows ──
    # Same filters as arb tab: exclusive, spread ≤10%, liquidity ≥$500K, not dormant
    far_future = datetime(2099, 1, 1, tzinfo=timezone.utc)
    scanner_rows = ""
    scanner_filtered = [
        e for e in multi_events
        if e["yes_sum"] is not None
        and e.get("exclusive")
        and e["yes_sum"] >= MIN_YES_SUM
        and abs(e["spread"]) < ARB_MAX_SPREAD
        and e.get("liquidity", 0) >= MIN_LIQUIDITY
    ]
    # Sort by settlement date (soonest first)
    scanner_filtered.sort(key=lambda x: x["end_date"] or far_future)
    for e in scanner_filtered:
        spread_pct = e["spread"] * 100
        sign = "+" if e["spread"] > 0 else ""
        spread_css = "spread-positive" if e["spread"] > 0 else "spread-negative"
        signal = "OVERBOUGHT" if e["spread"] > 0 else "UNDERBOUGHT"
        signal_class = "tag-overbought" if e["spread"] > 0 else "tag-underbought"
        is_arb = abs(spread_pct) > 2.0
        arb_label = '<span style="color:#00ff88; font-weight:700">YES</span>' if is_arb else '<span style="color:#ffb84d; font-weight:700">MARGINAL</span>' if abs(spread_pct) > 0.5 else '<span style="color:#5a6a80">NO</span>'

        scanner_rows += f'''<tr>
          <td><a href="{escape(e['url'])}">{escape(e['title'])}</a></td>
          <td><span class="tag tag-multi">MULTI</span></td>
          <td>{e['yes_sum']:.3f}</td>
          <td class="{spread_css}">{sign}{spread_pct:.1f}%</td>
          <td><span class="tag {signal_class}">{signal}</span></td>
          <td>{arb_label}</td>
          <td>{format_date(e['end_date'])}</td>
          <td>{days_remaining(e['end_date'])}</td>
          <td>{format_volume(e.get('liquidity', 0))}</td>
        </tr>\n'''

    # ── Trending (highest volume multi-outcome) ──
    trending_rows = ""
    trending = sorted(multi_events, key=lambda x: x["volume"], reverse=True)[:20]
    for e in trending:
        cat_class, cat_label = category_tag(e["title"])
        lead = escape(e["outcomes"][0]["name"]) if e["outcomes"] else ""
        odds = f'{e["outcomes"][0]["yes_price"] * 100:.0f}%' if e["outcomes"] else ""
        trending_rows += f'''<tr>
          <td><a href="{escape(e['url'])}">{escape(e['title'])}</a></td>
          <td><span class="tag {cat_class}">{cat_label}</span></td>
          <td>{format_volume(e['volume'])}</td>
          <td>{lead}</td>
          <td>{odds}</td>
          <td>{e['num_outcomes']} outcomes</td>
        </tr>\n'''

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Jiafu's Polymarket Arbitrage Scanner</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500;600;700&display=swap');
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    background: #0a0e17; color: #c8d6e5;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px; line-height: 1.6; min-height: 100vh;
  }}
  a {{ color: #00ff88; text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}
  .container {{ max-width: 1400px; margin: 0 auto; padding: 20px; }}

  .header {{
    text-align: center; padding: 30px 0 20px;
    border-bottom: 1px solid #1a2035; margin-bottom: 24px;
  }}
  .header h1 {{ font-size: 28px; font-weight: 700; color: #00ff88; letter-spacing: 2px; text-transform: uppercase; }}
  .header .subtitle {{ color: #5a6a80; font-size: 12px; margin-top: 6px; }}
  .header .timestamp {{ color: #ffb84d; font-size: 11px; margin-top: 10px; }}

  .stats-bar {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 16px; margin-bottom: 28px; }}
  .stat-card {{ background: #111827; border: 1px solid #1e293b; border-radius: 8px; padding: 16px 20px; text-align: center; }}
  .stat-card .label {{ color: #5a6a80; font-size: 10px; text-transform: uppercase; letter-spacing: 1px; }}
  .stat-card .value {{ font-size: 26px; font-weight: 700; color: #00ff88; margin-top: 4px; }}
  .stat-card .value.warn {{ color: #ffb84d; }}
  .stat-card .value.hot {{ color: #ff6b6b; }}

  .tabs {{ display: flex; gap: 0; border-bottom: 2px solid #1a2035; }}
  .tab {{
    padding: 12px 24px; cursor: pointer; color: #5a6a80;
    font-size: 12px; font-weight: 500; letter-spacing: 0.5px;
    border-bottom: 2px solid transparent; margin-bottom: -2px;
    transition: all 0.2s; user-select: none;
  }}
  .tab:hover {{ color: #c8d6e5; }}
  .tab.active {{ color: #00ff88; border-bottom-color: #00ff88; }}
  .tab-content {{ display: none; padding-top: 20px; }}
  .tab-content.active {{ display: block; }}

  table {{ width: 100%; border-collapse: collapse; margin-bottom: 20px; }}
  th {{
    text-align: left; padding: 10px 14px; font-size: 10px;
    text-transform: uppercase; letter-spacing: 1px; color: #5a6a80;
    border-bottom: 1px solid #1a2035; font-weight: 600;
  }}
  td {{ padding: 12px 14px; border-bottom: 1px solid #111827; font-size: 12px; }}
  tr:hover {{ background: #111827; }}

  .tag {{
    display: inline-block; padding: 2px 8px; border-radius: 4px;
    font-size: 10px; font-weight: 600; letter-spacing: 0.5px;
  }}
  .tag-overbought {{ background: rgba(255,107,107,0.15); color: #ff6b6b; border: 1px solid rgba(255,107,107,0.3); }}
  .tag-underbought {{ background: rgba(0,255,136,0.1); color: #00ff88; border: 1px solid rgba(0,255,136,0.3); }}
  .tag-multi {{ background: rgba(99,179,237,0.1); color: #63b3ed; border: 1px solid rgba(99,179,237,0.3); }}
  .tag-binary {{ background: rgba(160,174,192,0.1); color: #a0aec0; border: 1px solid rgba(160,174,192,0.3); }}
  .tag-politics {{ background: rgba(159,122,234,0.1); color: #9f7aea; }}
  .tag-sports {{ background: rgba(72,187,120,0.1); color: #48bb78; }}
  .tag-entertainment {{ background: rgba(237,137,54,0.1); color: #ed8936; }}
  .tag-crypto {{ background: rgba(246,224,94,0.1); color: #f6e05e; }}
  .tag-geopolitics {{ background: rgba(252,129,129,0.1); color: #fc8181; }}
  .tag-economics {{ background: rgba(99,179,237,0.1); color: #63b3ed; }}
  .tag-other {{ background: rgba(160,174,192,0.1); color: #a0aec0; }}

  .spread-positive {{ color: #ff6b6b; font-weight: 600; }}
  .spread-negative {{ color: #00ff88; font-weight: 600; }}

  .strategy {{ font-size: 11px; color: #8899aa; margin-top: 4px; font-style: italic; }}

  .arb-card {{
    background: #111827; border: 1px solid #1e293b;
    border-radius: 8px; padding: 20px; margin-bottom: 16px;
  }}
  .arb-card:hover {{ border-color: #2d3a4f; }}
  .arb-card-header {{
    display: flex; justify-content: space-between;
    align-items: flex-start; margin-bottom: 12px;
  }}
  .arb-card-title {{ font-size: 15px; font-weight: 600; color: #e2e8f0; }}
  .arb-card-spread {{ font-size: 20px; font-weight: 700; }}
  .arb-card-meta {{
    display: flex; gap: 16px; font-size: 11px;
    color: #5a6a80; margin-bottom: 12px; flex-wrap: wrap;
  }}
  .outcomes-grid {{
    display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
    gap: 8px; margin: 12px 0;
  }}
  .outcome-chip {{
    background: #0d1321; border: 1px solid #1a2035;
    border-radius: 6px; padding: 8px 12px;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .outcome-name {{ color: #a0aec0; font-size: 11px; }}
  .outcome-price {{ color: #e2e8f0; font-weight: 600; font-size: 12px; }}

  .sum-line {{
    margin-top: 12px; padding-top: 12px;
    border-top: 1px dashed #1a2035;
    display: flex; justify-content: space-between; align-items: center;
  }}

  .settlement-badge {{
    display: inline-block; background: rgba(99,179,237,0.1);
    border: 1px solid rgba(99,179,237,0.3); color: #63b3ed;
    padding: 4px 12px; border-radius: 4px;
    font-size: 11px; font-weight: 600; letter-spacing: 0.5px;
  }}

  .info-box {{
    background: #111827; border: 1px solid #1e293b;
    border-left: 3px solid #00ff88; border-radius: 4px;
    padding: 16px 20px; margin-bottom: 24px;
    font-size: 12px; color: #8899aa; line-height: 1.8;
  }}
  .info-box h3 {{
    color: #00ff88; font-size: 12px; margin-bottom: 8px;
    text-transform: uppercase; letter-spacing: 1px;
  }}

  .disclaimer {{
    text-align: center; padding: 24px; margin-top: 32px;
    border-top: 1px solid #1a2035; color: #3a4a5a;
    font-size: 10px; line-height: 1.8;
  }}

  @media (max-width: 768px) {{
    .stats-bar {{ grid-template-columns: repeat(2, 1fr); }}
    .tabs {{ flex-wrap: wrap; }}
    .outcomes-grid {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>
<div class="container">

  <div class="header">
    <h1>Jiafu's Polymarket Arbitrage Scanner</h1>
    <div class="subtitle">by Jiafu An &mdash; Multi-Outcome Spread Detection &amp; Market Intelligence</div>
    <div class="timestamp">Last scan: {scan_time}</div>
  </div>

  <div class="stats-bar">
    <div class="stat-card">
      <div class="label">Events Scanned</div>
      <div class="value">{total_events}</div>
    </div>
    <div class="stat-card">
      <div class="label">Multi-Outcome</div>
      <div class="value warn">{len(multi_events)}</div>
    </div>
    <div class="stat-card">
      <div class="label">Total Volume</div>
      <div class="value warn">{format_volume(total_volume)}</div>
    </div>
    <div class="stat-card">
      <div class="label">Arb Opportunities</div>
      <div class="value hot">{len(arbs)}</div>
    </div>
    <div class="stat-card">
      <div class="label">Data Source</div>
      <div class="value" style="font-size:12px; color:#63b3ed;">Gamma API</div>
    </div>
  </div>

  <div class="info-box">
    <h3>How Arbitrage Works on Polymarket</h3>
    In multi-outcome markets, each outcome trades as an independent YES/NO contract.
    Since exactly one outcome will occur, the sum of all YES prices should equal 1.00.<br>
    <strong style="color:#ff6b6b">Sum &gt; 1.00 = OVERBOUGHT</strong> &mdash; Sell all YES positions to lock in spread as profit.<br>
    <strong style="color:#00ff88">Sum &lt; 1.00 = UNDERBOUGHT</strong> &mdash; Buy all YES positions to lock in spread as profit.<br>
    Profitable only when spread &gt; transaction fees (~1&ndash;2%).
  </div>

  <div class="tabs">
    <div class="tab active" onclick="switchTab('arb')">&#9889; Arbitrage ({len(arbs)})</div>
    <div class="tab" onclick="switchTab('trending')">&#128293; Trending Multi</div>
    <div class="tab" onclick="switchTab('top')">&#128202; Top Markets</div>
    <div class="tab" onclick="switchTab('scanner')">&#128269; Spread Scanner</div>
  </div>

  <div class="tab-content active" id="tab-arb">
    {arb_cards if arb_cards else '<div class="info-box" style="border-left-color:#ffb84d;"><h3 style="color:#ffb84d;">No Strong Arbitrage Found</h3>All multi-outcome markets have YES sums within 0.5% of 1.00. Check back later — spreads fluctuate constantly.</div>'}
  </div>

  <div class="tab-content" id="tab-trending">
    <table>
      <thead><tr><th>Event</th><th>Category</th><th>Volume</th><th>Leader</th><th>Odds</th><th>Depth</th></tr></thead>
      <tbody>{trending_rows}</tbody>
    </table>
  </div>

  <div class="tab-content" id="tab-top">
    <table>
      <thead><tr><th>Event</th><th>Type</th><th>Category</th><th>Volume</th><th>Leader</th><th>Odds</th></tr></thead>
      <tbody>{top_rows}</tbody>
    </table>
  </div>

  <div class="tab-content" id="tab-scanner">
    <div class="info-box" style="border-left-color: #ffb84d;">
      <h3 style="color:#ffb84d;">Spread Scanner</h3>
      Shows all multi-outcome markets sorted by absolute spread from 1.00.
      Only mutually exclusive, exhaustive outcome sets qualify for true arbitrage.
    </div>
    <table>
      <thead><tr><th>Event</th><th>Type</th><th>YES Sum</th><th>Spread</th><th>Signal</th><th>Arb?</th><th>Settles</th><th>Remaining</th><th>Liquidity</th></tr></thead>
      <tbody>{scanner_rows}</tbody>
    </table>
  </div>

  <div class="disclaimer">
    <strong>DISCLAIMER:</strong> Not financial advice. Always verify on
    <a href="https://polymarket.com">polymarket.com</a> before trading.<br>
    Data fetched live from Gamma API ({scan_time}). Spreads shown before transaction fees (~1-2%).<br>
    Built by Jiafu An with Claude Code
  </div>

</div>

<script>
  function switchTab(id) {{
    document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
    document.querySelectorAll('.tab').forEach(el => el.classList.remove('active'));
    document.getElementById('tab-' + id).classList.add('active');
    event.target.classList.add('active');
  }}
</script>
</body>
</html>'''
    return html


# ── Main ────────────────────────────────────────────────────────────
def main():
    print("=" * 60)
    print("  Jiafu's Polymarket Arbitrage Scanner")
    print("  Powered by Gamma API")
    print("=" * 60)

    # 1. Fetch all active events
    print("\n[1/3] Fetching active events from Gamma API...")
    raw_events = fetch_all_active_events()
    print(f"  → Fetched {len(raw_events)} events")

    # 2. Classify and analyze
    print("\n[2/3] Analyzing markets...")
    all_events = []
    for ev in raw_events:
        result = classify_event(ev)
        if result:
            all_events.append(result)

    multi = [e for e in all_events if e["type"] == "multi"]
    binary = [e for e in all_events if e["type"] == "binary"]
    print(f"  → {len(multi)} multi-outcome events, {len(binary)} binary events")

    # 3. Find arbitrage opportunities
    #    ONLY in mutually exclusive events (negRisk=True)
    #    with spread > threshold
    exclusive_multi = [e for e in multi if e.get("exclusive")]
    non_exclusive = [e for e in multi if not e.get("exclusive")]
    print(f"  → {len(exclusive_multi)} mutually exclusive, {len(non_exclusive)} non-exclusive (skipped for arb)")

    arbs = [
        e for e in exclusive_multi
        if e["spread"] is not None
        and e["yes_sum"] >= MIN_YES_SUM           # skip dormant markets (prices = 0)
        and abs(e["spread"]) > ARB_THRESHOLD
        and abs(e["spread"]) < ARB_MAX_SPREAD     # filter out structural vig
        and e["volume"] >= MIN_VOLUME              # skip illiquid markets
        and e.get("liquidity", 0) >= MIN_LIQUIDITY # skip thin markets
    ]
    # Sort by settlement date (soonest first), with no-date at the end
    far_future = datetime(2099, 1, 1, tzinfo=timezone.utc)
    arbs.sort(key=lambda x: x["end_date"] or far_future)
    print(f"  → {len(arbs)} actionable arb opportunities ({ARB_THRESHOLD*100:.1f}%-{ARB_MAX_SPREAD*100:.0f}% spread, ≥${MIN_LIQUIDITY/1000:.0f}K liquidity)")

    if arbs:
        print("\n  Top 5 spreads:")
        for a in arbs[:5]:
            print(f"    {a['spread']*100:+.1f}%  {a['title'][:60]}")

    # 4. Generate HTML
    print(f"\n[3/3] Generating dashboard...")
    scan_time = datetime.now().strftime("%b %d, %Y %I:%M %p")
    html = generate_html(arbs, all_events, scan_time)

    output_path = OUTPUT_FILE
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"  → Saved to {output_path}")

    print(f"\n{'=' * 60}")
    print(f"  DONE — {len(all_events)} events scanned, {len(arbs)} arb opportunities")
    print(f"  Open {output_path} in your browser")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
