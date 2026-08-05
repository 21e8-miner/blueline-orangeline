# BLUE LINE ⁄ ORANGE LINE

One-minute **VWAP gap-reversion** desk instruments — Bravias Financial.

| Cut | URL | What it is |
|-----|-----|------------|
| **Equity desk** (rev O · v14) | [equity.html](https://21e8-miner.github.io/blueline-orangeline/equity.html) | Full desk: journal, edge report, prefix-honest replay, ER autoscan, gappers discovery, desk alerts, backup/restore |
| **Scanner** | [index.html](https://21e8-miner.github.io/blueline-orangeline/) | Fast multi-name ledger + local relay batch scan |

- **Blue** = day-anchored VWAP ±σ  
- **Orange** = prior-day-anchored VWAP  
- State machine: gap → fakeout → confirmation → target  

Live working desk: **`equity.html`** (rev O · discovery, from `blueline_orangeline_equity_v14.html`).  
Versioned snapshots: `blueline_orangeline_equity_v14.html` (current), `blueline_orangeline_equity_v13.html` (prior).

See **[ROADMAP.md](./ROADMAP.md)** for chaos-first hardening, gapper discovery, and desk notifications.

## Run (recommended)

Public CORS proxies are slow and flaky. Use the local relay — the equity desk auto-detects it when served from this process:

```bash
cd blueline-orangeline
python3 server.py
# → equity desk  http://127.0.0.1:8780/equity
# → scanner      http://127.0.0.1:8780/
```

Flags: `--no-open` · `--scanner` (open the scanner instead of equity).

`GET /api/chart?symbol=SPY` pulls Yahoo **1m/8d** with cache (~25s).  
`GET /api/charts?symbols=SPY,QQQ` batch variant for the scanner.

Yahoo’s free 1-minute hard-cap is **8 calendar days** per request. Fetching `8d` instead of `5d` feeds RVOL more same-minute baseline sessions. The relay keeps the longer of yfinance vs direct chart.

## Equity desk (rev O · v14)

| Feature | Notes |
|---------|--------|
| Local chart relay | Same-origin `/api/chart` when opened via `server.py` |
| Setup journal | Local-only expectancy / MAE / MFE; backup+restore |
| Prefix-honest replay | Chart + ticket clamped to the narration prefix (eye-training safe) |
| Delivery-chaos fuzzer | `?fuzz=1` or `runDeliveryFuzz()` — re-delivered forming bars, equal-ts updates |
| Gappers discovery | Yahoo day-gainers/losers via proxy pool; gap floor + price/volume sanity; join watchlist on click |
| Desk alerts | Desktop notifications on confirmed/tagged/stopped when tab is hidden (opt-in) |
| ER autoscan | Nasdaq + Yahoo calendar + quote; tags only names you keep |
| Edge report | Luck / mechanism / loss-clustering honesty gates |
| Paper book | Session memory only — not a broker |

## Scanner (index)

| Feature | Why |
|---------|-----|
| Local chart relay | 5–10× faster, reliable vs dead CORS proxies |
| Progress bar + progressive table | Feedback while scanning |
| Grades · edge · R:R | VWAP Blue fold-in |
| Watchlist presets + keys `1–5` | Swap books without typing |
| Real data only | No invented OHLC; failed fetch = error row |

## Parameters (shared idea)

- **Min |gap| %** — filter for tradeable gaps  
- **Confirm closes** — K consecutive closes beyond blue  
- **VWAP anchor** — pre-market 04:00 or RTH 09:30 ET  
- **Min grade / R / RVOL** — floor for actionable rows  

Not investment advice. Research instrument only.
