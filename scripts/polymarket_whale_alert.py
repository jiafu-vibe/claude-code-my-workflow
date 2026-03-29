#!/usr/bin/env python3
"""
Jiafu's Polymarket Whale Alert Dashboard
==========================================
Detects abnormal volume spikes and large price movements across
Polymarket events. Flags potential whale activity, information
cascades, and breaking-news-driven moves.

Usage:
    python scripts/polymarket_whale_alert.py

Output:
    polymarket_whale_alert.html (in project root)
"""

import json
import urllib.request
import urllib.parse
from datetime import datetime, timezone
from html import escape

# ── Config ──────────────────────────────────────────────────────────
API_BASE = "https://gamma-api.polymarket.com"
PAGE_LIMIT = 100
MAX_PAGES = 20
OUTPUT_FILE = "polymarket_whale_alert.html"

# Whale detection thresholds
MIN_24H_VOLUME = 100_000          # $100K min 24h vol to be relevant
VOLUME_SPIKE_RATIO = 3.0          # 24h vol > 3x weekly avg daily = spike
PRICE_MOVE_THRESHOLD = 0.05       # 5%+ price move in 24h = alert
BIG_WHALE_24H = 1_000_000         # $1M+ 24h vol = big whale


# ── API Helpers ─────────────────────────────────────────────────────
def fetch_json(url: str) -> list | dict:
    req = urllib.request.Request(url, headers={"User-Agent": "JiafuWhaleAlert/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


def fetch_all_active_events() -> list[dict]:
    all_events = []
    for page in range(MAX_PAGES):
        offset = page * PAGE_LIMIT
        params = urllib.parse.urlencode({
            "limit": PAGE_LIMIT,
            "offset": offset,
            "active": "true",
            "closed": "false",
            "order": "volume24hr",
            "ascending": "false",
        })
        url = f"{API_BASE}/events?{params}"
        print(f"  Fetching page {page + 1} (offset={offset})...")
        data = fetch_json(url)
        if not data:
            break
        all_events.extend(data)
        if len(data) < PAGE_LIMIT:
            break
    return all_events


# ── Analysis ────────────────────────────────────────────────────────
def analyze_event(event: dict) -> dict | None:
    """Analyze an event for whale activity signals."""
    title = event.get("title", "Unknown")
    slug = event.get("slug", "")
    url = f"https://polymarket.com/event/{slug}"

    vol_24h = float(event.get("volume24hr", 0) or 0)
    vol_1wk = float(event.get("volume1wk", 0) or 0)
    vol_1mo = float(event.get("volume1mo", 0) or 0)
    vol_total = float(event.get("volume", 0) or 0)
    liquidity = float(event.get("liquidity", 0) or 0)
    end_date_str = event.get("endDate", "")

    end_date = None
    if end_date_str:
        try:
            end_date = datetime.fromisoformat(end_date_str.replace("Z", "+00:00"))
        except (ValueError, TypeError):
            pass

    # Skip low-activity events
    if vol_24h < MIN_24H_VOLUME:
        return None

    # Weekly average daily volume
    avg_daily_from_week = vol_1wk / 7.0 if vol_1wk > 0 else 0
    avg_daily_from_month = vol_1mo / 30.0 if vol_1mo > 0 else 0

    # Spike ratio: how many X of normal is today's volume?
    if avg_daily_from_week > 0:
        spike_ratio = vol_24h / avg_daily_from_week
    elif avg_daily_from_month > 0:
        spike_ratio = vol_24h / avg_daily_from_month
    else:
        spike_ratio = 0

    # Volume concentration: what % of total volume happened in last 24h
    vol_concentration = (vol_24h / vol_total * 100) if vol_total > 0 else 0

    # Analyze individual markets for price movers
    markets = event.get("markets", [])
    movers = []
    for m in markets:
        group_title = m.get("groupItemTitle", m.get("question", "?"))
        m_vol_24h = float(m.get("volume24hr", 0) or 0)
        price_change_1d = float(m.get("oneDayPriceChange", 0) or 0)
        price_change_1w = float(m.get("oneWeekPriceChange", 0) or 0)
        last_price = float(m.get("lastTradePrice", 0) or 0)
        best_bid = float(m.get("bestBid", 0) or 0)
        best_ask = float(m.get("bestAsk", 0) or 0)
        m_liquidity = float(m.get("liquidity", 0) or 0)

        prices_raw = m.get("outcomePrices", "[]")
        if isinstance(prices_raw, str):
            try:
                prices_raw = json.loads(prices_raw)
            except (json.JSONDecodeError, TypeError):
                prices_raw = []
        yes_price = float(prices_raw[0]) if prices_raw else 0

        if m_vol_24h > 10_000 or abs(price_change_1d) > 0.01:
            movers.append({
                "name": group_title,
                "vol_24h": m_vol_24h,
                "price_change_1d": price_change_1d,
                "price_change_1w": price_change_1w,
                "yes_price": yes_price,
                "last_price": last_price,
                "best_bid": best_bid,
                "best_ask": best_ask,
                "liquidity": m_liquidity,
            })

    # Sort movers by absolute price change
    movers.sort(key=lambda x: abs(x["price_change_1d"]), reverse=True)

    # Biggest single-outcome price mover
    max_price_move = max((abs(m["price_change_1d"]) for m in movers), default=0)
    top_mover = movers[0] if movers else None

    # Classify alert level
    alerts = []
    if vol_24h >= BIG_WHALE_24H:
        alerts.append("MEGA_VOLUME")
    if spike_ratio >= VOLUME_SPIKE_RATIO * 2:
        alerts.append("EXTREME_SPIKE")
    elif spike_ratio >= VOLUME_SPIKE_RATIO:
        alerts.append("VOLUME_SPIKE")
    if max_price_move >= PRICE_MOVE_THRESHOLD * 2:
        alerts.append("MASSIVE_MOVE")
    elif max_price_move >= PRICE_MOVE_THRESHOLD:
        alerts.append("BIG_MOVE")
    if vol_concentration > 10:
        alerts.append("FRESH_ACTION")

    if not alerts:
        return None

    # Overall severity score (0-100)
    severity = 0
    severity += min(30, spike_ratio * 5)
    severity += min(30, max_price_move * 300)
    severity += min(20, vol_24h / BIG_WHALE_24H * 20)
    severity += min(20, vol_concentration * 2)
    severity = min(100, severity)

    return {
        "title": title,
        "slug": slug,
        "url": url,
        "vol_24h": vol_24h,
        "vol_1wk": vol_1wk,
        "vol_1mo": vol_1mo,
        "vol_total": vol_total,
        "liquidity": liquidity,
        "end_date": end_date,
        "spike_ratio": spike_ratio,
        "vol_concentration": vol_concentration,
        "max_price_move": max_price_move,
        "top_mover": top_mover,
        "movers": movers[:8],  # top 8 movers
        "alerts": alerts,
        "severity": severity,
        "num_markets": len(markets),
    }


# ── Formatters ──────────────────────────────────────────────────────
def format_volume(v: float) -> str:
    if v >= 1_000_000_000:
        return f"${v / 1_000_000_000:.1f}B"
    elif v >= 1_000_000:
        return f"${v / 1_000_000:.1f}M"
    elif v >= 1_000:
        return f"${v / 1_000:.0f}K"
    else:
        return f"${v:.0f}"


def format_date(end_date) -> str:
    if not end_date:
        return "TBD"
    return end_date.strftime("%b %d, %Y")


def format_pct(v: float) -> str:
    return f"{v * 100:+.1f}%"


def severity_color(sev: float) -> str:
    if sev >= 70:
        return "#ff6b6b"
    elif sev >= 40:
        return "#ffb84d"
    else:
        return "#63b3ed"


def alert_tag(alert: str) -> str:
    tags = {
        "MEGA_VOLUME": ("巨额成交", "#ff6b6b", "rgba(255,107,107,0.15)"),
        "EXTREME_SPIKE": ("极端放量", "#ff6b6b", "rgba(255,107,107,0.15)"),
        "VOLUME_SPIKE": ("异常放量", "#ffb84d", "rgba(255,184,77,0.15)"),
        "MASSIVE_MOVE": ("剧烈波动", "#ff6b6b", "rgba(255,107,107,0.15)"),
        "BIG_MOVE": ("大幅波动", "#ffb84d", "rgba(255,184,77,0.15)"),
        "FRESH_ACTION": ("新鲜动向", "#63b3ed", "rgba(99,179,237,0.15)"),
    }
    color, bg = tags.get(alert, ("?", "#888", "rgba(128,128,128,0.1)"))[1:]
    label = tags.get(alert, (alert,))[0]
    return f'<span style="display:inline-block;padding:2px 8px;border-radius:4px;font-size:10px;font-weight:600;color:{color};background:{bg};border:1px solid {color}33;margin-right:4px;">{label}</span>'


def category_tag(title: str) -> tuple[str, str]:
    t = title.lower()
    if any(w in t for w in ["election", "senate", "house", "congress", "president", "governor", "midterm", "party", "democrat", "republican", "political", "trump", "biden"]):
        return ("tag-politics", "政治")
    elif any(w in t for w in ["bitcoin", "btc", "ethereum", "eth", "crypto", "solana", "token"]):
        return ("tag-crypto", "加密货币")
    elif any(w in t for w in ["world cup", "fifa", "nba", "nfl", "mlb", "nhl", "champions league", "premier league", "tennis", "f1", "formula", "cricket", "ipl", "super bowl", "pga", "golf", "ncaa"]):
        return ("tag-sports", "体育")
    elif any(w in t for w in ["eurovision", "oscar", "grammy", "emmy", "movie", "film", "music", "celebrity", "reality", "chef"]):
        return ("tag-entertainment", "娱乐")
    elif any(w in t for w in ["iran", "war", "strike", "ceasefire", "invasion", "nato", "china", "russia", "military", "nuclear"]):
        return ("tag-geopolitics", "地缘政治")
    elif any(w in t for w in ["fed", "rate", "inflation", "gdp", "unemployment", "recession", "tariff"]):
        return ("tag-economics", "经济")
    else:
        return ("tag-other", "其他")


# ── HTML Generation ─────────────────────────────────────────────────
def generate_html(whale_alerts: list[dict], total_events: int, scan_time: str) -> str:

    total_24h_vol = sum(w["vol_24h"] for w in whale_alerts)
    mega_count = sum(1 for w in whale_alerts if "MEGA_VOLUME" in w["alerts"])
    spike_count = sum(1 for w in whale_alerts if any(a in w["alerts"] for a in ["VOLUME_SPIKE", "EXTREME_SPIKE"]))
    move_count = sum(1 for w in whale_alerts if any(a in w["alerts"] for a in ["BIG_MOVE", "MASSIVE_MOVE"]))

    # ── Alert cards ──
    alert_cards = ""
    for w in whale_alerts:
        cat_class, cat_label = category_tag(w["title"])
        sev_color = severity_color(w["severity"])
        alert_tags_html = "".join(alert_tag(a) for a in w["alerts"])

        # Spike bar visualization
        spike_bar_width = min(100, w["spike_ratio"] / 10 * 100)
        spike_bar_color = "#ff6b6b" if w["spike_ratio"] >= 6 else "#ffb84d" if w["spike_ratio"] >= 3 else "#63b3ed"

        # Movers rows
        movers_html = ""
        for m in w["movers"][:6]:
            pct = m["yes_price"] * 100
            change_color = "#00ff88" if m["price_change_1d"] > 0 else "#ff6b6b" if m["price_change_1d"] < 0 else "#5a6a80"
            movers_html += f'''<div class="mover-row">
              <span class="mover-name">{escape(m["name"][:30])}</span>
              <span class="mover-price">{pct:.0f}%</span>
              <span class="mover-change" style="color:{change_color}">{format_pct(m["price_change_1d"])}</span>
              <span class="mover-vol">{format_volume(m["vol_24h"])}</span>
            </div>\n'''

        alert_cards += f'''
    <div class="whale-card" style="border-left: 3px solid {sev_color};">
      <div class="whale-header">
        <div>
          <a href="{escape(w['url'])}" class="whale-title">{escape(w['title'])}</a>
          <div style="margin-top:6px;">{alert_tags_html}</div>
        </div>
        <div class="severity-badge" style="background:{sev_color}22;color:{sev_color};border:1px solid {sev_color}44;">
          {w['severity']:.0f}
        </div>
      </div>
      <div class="whale-meta">
        <span><span class="tag {cat_class}">{cat_label}</span></span>
        <span>24h 成交: <strong style="color:#e2e8f0">{format_volume(w['vol_24h'])}</strong></span>
        <span>放量倍数: <strong style="color:{spike_bar_color}">{w['spike_ratio']:.1f}x</strong></span>
        <span>流动性: {format_volume(w['liquidity'])}</span>
        <span>结算: {format_date(w['end_date'])}</span>
      </div>
      <div class="spike-bar-container">
        <div class="spike-bar-label">24h 成交量 vs 周均日成交</div>
        <div class="spike-bar-bg">
          <div class="spike-bar-fill" style="width:{spike_bar_width}%;background:{spike_bar_color};"></div>
          <span class="spike-bar-text">{w['spike_ratio']:.1f}x</span>
        </div>
      </div>
      <div class="movers-section">
        <div class="movers-header">
          <span>结果</span><span>价格</span><span>24h 变动</span><span>24h 成交</span>
        </div>
        {movers_html}
      </div>
      <div class="whale-footer">
        <span>总成交量: {format_volume(w['vol_total'])}</span>
        <span>24h 占总量: {w['vol_concentration']:.1f}%</span>
        <span>{w['num_markets']} 个结果</span>
      </div>
    </div>
'''

    # ── Volume leaderboard ──
    leaderboard_rows = ""
    for i, w in enumerate(whale_alerts[:30], 1):
        cat_class, cat_label = category_tag(w["title"])
        sev_color = severity_color(w["severity"])
        top_move = format_pct(w["max_price_move"]) if w["max_price_move"] > 0.001 else "—"
        move_color = "#ff6b6b" if w["max_price_move"] >= 0.10 else "#ffb84d" if w["max_price_move"] >= 0.05 else "#c8d6e5"

        leaderboard_rows += f'''<tr>
          <td style="color:{sev_color};font-weight:700;">{i}</td>
          <td><a href="{escape(w['url'])}">{escape(w['title'][:50])}</a></td>
          <td><span class="tag {cat_class}">{cat_label}</span></td>
          <td style="font-weight:600;">{format_volume(w['vol_24h'])}</td>
          <td style="color:{('#ff6b6b' if w['spike_ratio'] >= 3 else '#ffb84d' if w['spike_ratio'] >= 1.5 else '#c8d6e5')}">{w['spike_ratio']:.1f}x</td>
          <td style="color:{move_color}">{top_move}</td>
          <td style="color:{sev_color};font-weight:600;">{w['severity']:.0f}</td>
        </tr>\n'''

    # ── Price movers ──
    all_movers = []
    for w in whale_alerts:
        for m in w["movers"]:
            if abs(m["price_change_1d"]) >= 0.01:
                all_movers.append({**m, "event_title": w["title"], "event_url": w["url"]})
    all_movers.sort(key=lambda x: abs(x["price_change_1d"]), reverse=True)

    mover_rows = ""
    for m in all_movers[:40]:
        change_color = "#00ff88" if m["price_change_1d"] > 0 else "#ff6b6b"
        pct = m["yes_price"] * 100
        mover_rows += f'''<tr>
          <td><a href="{escape(m['event_url'])}">{escape(m['event_title'][:40])}</a></td>
          <td>{escape(m['name'][:30])}</td>
          <td>{pct:.0f}%</td>
          <td style="color:{change_color};font-weight:600;">{format_pct(m['price_change_1d'])}</td>
          <td>{format_pct(m['price_change_1w'])}</td>
          <td>{format_volume(m['vol_24h'])}</td>
        </tr>\n'''

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Jiafu's Polymarket Whale Alert</title>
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
  .header h1 {{ font-size: 28px; font-weight: 700; color: #ff6b6b; letter-spacing: 2px; text-transform: uppercase; }}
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
    font-size: 12px; font-weight: 500;
    border-bottom: 2px solid transparent; margin-bottom: -2px;
    transition: all 0.2s; user-select: none;
  }}
  .tab:hover {{ color: #c8d6e5; }}
  .tab.active {{ color: #ff6b6b; border-bottom-color: #ff6b6b; }}
  .tab-content {{ display: none; padding-top: 20px; }}
  .tab-content.active {{ display: block; }}

  table {{ width: 100%; border-collapse: collapse; margin-bottom: 20px; }}
  th {{
    text-align: left; padding: 10px 14px; font-size: 10px;
    text-transform: uppercase; letter-spacing: 1px; color: #5a6a80;
    border-bottom: 1px solid #1a2035; font-weight: 600;
  }}
  td {{ padding: 10px 14px; border-bottom: 1px solid #111827; font-size: 12px; }}
  tr:hover {{ background: #111827; }}

  .tag {{
    display: inline-block; padding: 2px 8px; border-radius: 4px;
    font-size: 10px; font-weight: 600;
  }}
  .tag-politics {{ background: rgba(159,122,234,0.1); color: #9f7aea; }}
  .tag-sports {{ background: rgba(72,187,120,0.1); color: #48bb78; }}
  .tag-entertainment {{ background: rgba(237,137,54,0.1); color: #ed8936; }}
  .tag-crypto {{ background: rgba(246,224,94,0.1); color: #f6e05e; }}
  .tag-geopolitics {{ background: rgba(252,129,129,0.1); color: #fc8181; }}
  .tag-economics {{ background: rgba(99,179,237,0.1); color: #63b3ed; }}
  .tag-other {{ background: rgba(160,174,192,0.1); color: #a0aec0; }}

  .whale-card {{
    background: #111827; border: 1px solid #1e293b;
    border-radius: 8px; padding: 20px; margin-bottom: 16px;
  }}
  .whale-card:hover {{ border-color: #2d3a4f; }}
  .whale-header {{
    display: flex; justify-content: space-between;
    align-items: flex-start; margin-bottom: 12px;
  }}
  .whale-title {{ font-size: 15px; font-weight: 600; color: #e2e8f0; }}
  .severity-badge {{
    font-size: 20px; font-weight: 700; padding: 6px 14px;
    border-radius: 6px; min-width: 50px; text-align: center;
  }}
  .whale-meta {{
    display: flex; gap: 16px; font-size: 11px;
    color: #5a6a80; margin-bottom: 14px; flex-wrap: wrap;
  }}
  .spike-bar-container {{ margin-bottom: 14px; }}
  .spike-bar-label {{ font-size: 10px; color: #5a6a80; margin-bottom: 4px; text-transform: uppercase; letter-spacing: 0.5px; }}
  .spike-bar-bg {{
    background: #0d1321; border: 1px solid #1a2035;
    border-radius: 4px; height: 24px; position: relative; overflow: hidden;
  }}
  .spike-bar-fill {{
    height: 100%; border-radius: 3px; transition: width 0.5s;
    opacity: 0.7;
  }}
  .spike-bar-text {{
    position: absolute; right: 8px; top: 3px;
    font-size: 11px; font-weight: 600; color: #e2e8f0;
  }}
  .movers-section {{ margin-bottom: 12px; }}
  .movers-header {{
    display: grid; grid-template-columns: 2fr 1fr 1fr 1fr;
    gap: 8px; padding: 6px 10px; font-size: 10px;
    color: #5a6a80; text-transform: uppercase; letter-spacing: 0.5px;
    border-bottom: 1px solid #1a2035;
  }}
  .mover-row {{
    display: grid; grid-template-columns: 2fr 1fr 1fr 1fr;
    gap: 8px; padding: 6px 10px; font-size: 11px;
    border-bottom: 1px solid #0d1321;
  }}
  .mover-row:hover {{ background: #0d1321; }}
  .mover-name {{ color: #a0aec0; }}
  .mover-price {{ color: #e2e8f0; font-weight: 600; }}
  .mover-change {{ font-weight: 600; }}
  .mover-vol {{ color: #5a6a80; }}
  .whale-footer {{
    display: flex; gap: 16px; font-size: 10px;
    color: #3a4a5a; padding-top: 10px;
    border-top: 1px dashed #1a2035;
  }}

  .info-box {{
    background: #111827; border: 1px solid #1e293b;
    border-left: 3px solid #ff6b6b; border-radius: 4px;
    padding: 16px 20px; margin-bottom: 24px;
    font-size: 12px; color: #8899aa; line-height: 1.8;
  }}
  .info-box h3 {{
    color: #ff6b6b; font-size: 12px; margin-bottom: 8px;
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
    .movers-header, .mover-row {{ grid-template-columns: 1fr 1fr; }}
  }}
</style>
</head>
<body>
<div class="container">

  <div class="header">
    <h1>Jiafu's Polymarket Whale Alert</h1>
    <div class="subtitle">by Jiafu An &mdash; 异常成交量与价格波动监控</div>
    <div class="timestamp">最近扫描: {scan_time}</div>
  </div>

  <div class="stats-bar">
    <div class="stat-card">
      <div class="label">扫描事件数</div>
      <div class="value">{total_events}</div>
    </div>
    <div class="stat-card">
      <div class="label">异常信号</div>
      <div class="value hot">{len(whale_alerts)}</div>
    </div>
    <div class="stat-card">
      <div class="label">巨额成交</div>
      <div class="value hot">{mega_count}</div>
    </div>
    <div class="stat-card">
      <div class="label">异常放量</div>
      <div class="value warn">{spike_count}</div>
    </div>
    <div class="stat-card">
      <div class="label">大幅波动</div>
      <div class="value warn">{move_count}</div>
    </div>
  </div>

  <div class="info-box">
    <h3>鲸鱼警报原理</h3>
    本仪表盘监控 Polymarket 全平台的异常交易活动，帮助识别潜在的大额交易者（"鲸鱼"）、信息级联效应和突发新闻驱动的市场波动。<br>
    <strong style="color:#ff6b6b">巨额成交</strong>: 24h 成交量 &gt; $1M &nbsp;
    <strong style="color:#ffb84d">异常放量</strong>: 24h 成交量 &gt; 周均日成交的 3 倍 &nbsp;
    <strong style="color:#ffb84d">大幅波动</strong>: 单个结果 24h 价格变动 &gt; 5% &nbsp;
    <strong style="color:#63b3ed">新鲜动向</strong>: 24h 成交占总成交量 &gt; 10%
  </div>

  <div class="tabs">
    <div class="tab active" onclick="switchTab('alerts')">&#128024; 鲸鱼警报 ({len(whale_alerts)})</div>
    <div class="tab" onclick="switchTab('leaderboard')">&#128200; 成交排行</div>
    <div class="tab" onclick="switchTab('movers')">&#128640; 价格波动榜</div>
  </div>

  <div class="tab-content active" id="tab-alerts">
    {alert_cards if alert_cards else '<div class="info-box"><h3>暂无异常信号</h3>当前所有市场交易活动正常，未检测到鲸鱼活动。</div>'}
  </div>

  <div class="tab-content" id="tab-leaderboard">
    <table>
      <thead><tr><th>#</th><th>事件</th><th>类别</th><th>24h 成交</th><th>放量倍数</th><th>最大波动</th><th>严重度</th></tr></thead>
      <tbody>{leaderboard_rows}</tbody>
    </table>
  </div>

  <div class="tab-content" id="tab-movers">
    <table>
      <thead><tr><th>事件</th><th>结果</th><th>当前价格</th><th>24h 变动</th><th>7d 变动</th><th>24h 成交</th></tr></thead>
      <tbody>{mover_rows}</tbody>
    </table>
  </div>

  <div class="disclaimer">
    <strong>免责声明:</strong> 本页面仅供参考，不构成投资建议。交易前请在
    <a href="https://polymarket.com">polymarket.com</a> 上核实数据。<br>
    数据通过 Gamma API 实时获取（{scan_time}）。<br>
    由 Jiafu An 使用 Claude Code 构建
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
    print("  Jiafu's Polymarket Whale Alert")
    print("  Powered by Gamma API")
    print("=" * 60)

    print("\n[1/3] Fetching active events (sorted by 24h volume)...")
    raw_events = fetch_all_active_events()
    print(f"  → Fetched {len(raw_events)} events")

    print("\n[2/3] Scanning for whale activity...")
    whale_alerts = []
    for ev in raw_events:
        result = analyze_event(ev)
        if result:
            whale_alerts.append(result)

    # Sort by severity score
    whale_alerts.sort(key=lambda x: x["severity"], reverse=True)
    print(f"  → {len(whale_alerts)} whale alerts detected")

    if whale_alerts:
        mega = sum(1 for w in whale_alerts if "MEGA_VOLUME" in w["alerts"])
        spikes = sum(1 for w in whale_alerts if any(a in w["alerts"] for a in ["VOLUME_SPIKE", "EXTREME_SPIKE"]))
        moves = sum(1 for w in whale_alerts if any(a in w["alerts"] for a in ["BIG_MOVE", "MASSIVE_MOVE"]))
        print(f"    巨额成交: {mega} | 异常放量: {spikes} | 大幅波动: {moves}")
        print("\n  Top 5 by severity:")
        for w in whale_alerts[:5]:
            tags = ", ".join(w["alerts"])
            print(f"    [{w['severity']:.0f}] {w['title'][:50]} ({tags})")

    print(f"\n[3/3] Generating dashboard...")
    scan_time = datetime.now().strftime("%Y-%m-%d %H:%M")
    html = generate_html(whale_alerts, len(raw_events), scan_time)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"  → Saved to {OUTPUT_FILE}")

    print(f"\n{'=' * 60}")
    print(f"  DONE — {len(raw_events)} events scanned, {len(whale_alerts)} whale alerts")
    print(f"  Open {OUTPUT_FILE} in your browser")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
