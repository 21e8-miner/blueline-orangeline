# BLUE LINE ⁄ ORANGE LINE

One-minute **VWAP gap-reversion** desk instruments — Bravias Financial.

## Live (one entry point)

| Cut | URL | What it is |
|-----|-----|------------|
| **Desk** (canonical · rev R · v16.1) | [21e8-miner.github.io/blueline-orangeline](https://21e8-miner.github.io/blueline-orangeline/) | Full desk: journal, edge report with **the reading**, day annotations, prefix-honest replay, morning line + evening brief, KM on the live ticket, parameter fuzzer, ER autoscan, gappers, desk alerts, backup/restore |
| **Scanner** | […/scanner.html](https://21e8-miner.github.io/blueline-orangeline/scanner.html) | Fast multi-name ledger + local relay batch scan |

Both pages share a **Desk · Scanner** switcher in the masthead.

**Legacy:** `/equity.html` redirects to the desk root (old bookmarks keep working).

- **Blue** = day-anchored VWAP ±σ  
- **Orange** = prior-day-anchored VWAP  
- State machine: gap → fakeout → confirmation → target  

Versioned desk freezes live under [`archive/`](./archive/) (do not edit for product work).

See **[ROADMAP.md](./ROADMAP.md)** for doctrine and remaining backlog.

## Run (recommended)

Public CORS proxies are slow and flaky. Use the local relay — the desk auto-detects it when served from this process:

```bash
cd blueline-orangeline
python3 server.py
# → desk     http://127.0.0.1:8780/
# → scanner  http://127.0.0.1:8780/scanner
```

Flags: `--no-open` · `--scanner` (open the scanner instead of the desk).

`GET /api/chart?symbol=SPY` pulls Yahoo **1m/8d** with cache (~25s).  
`GET /api/charts?symbols=SPY,QQQ` batch variant for the scanner.

Yahoo’s free 1-minute hard-cap is **8 calendar days** per request. Fetching `8d` instead of `5d` feeds RVOL more same-minute baseline sessions. The relay keeps the longer of yfinance vs direct chart.

## Desk (rev R · v16.1 · “the reading”)

| Feature | Notes |
|---------|--------|
| Local chart relay | Same-origin `/api/chart` when opened via `server.py` |
| Setup journal | Local-only expectancy / MAE / MFE; backup+restore |
| Prefix-honest replay | Chart + ticket clamped to the narration prefix (eye-training safe) |
| **The reading** | Head of the Edge report: deterministic synthesis of panel verdicts |
| **Day annotations** | Short human notes on journaled days (from replay) |
| **Parameter fuzzer** | Randomized rule-set through the full invariant battery |
| Delivery-chaos fuzzer | `?fuzz=1` or `runDeliveryFuzz()` |
| Gappers discovery | Yahoo screeners; join watchlist on click |
| Desk alerts | Desktop notifications when tab is hidden (opt-in) |
| ER autoscan | Nasdaq + Yahoo calendar + quote |
| Paper book | Session memory only — not a broker |

Proving ground (as shipped in v16): **321 fixture tests** across sixteen suites; parameter fuzzer **16,478 checks** across 1,000 sessions with **zero findings**.

## Scanner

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
