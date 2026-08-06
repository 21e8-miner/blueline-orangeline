# BLUE LINE ⁄ ORANGE LINE

One-minute **VWAP gap-reversion** desk instruments — Bravias Financial.

| Cut | URL | What it is |
|-----|-----|------------|
| **Equity desk** (rev R · v16.1) | [equity.html](https://21e8-miner.github.io/blueline-orangeline/equity.html) | Full desk: journal, edge report with **the reading**, day annotations, prefix-honest replay, morning line + evening brief, KM on the live ticket, parameter fuzzer, ER autoscan, gappers, desk alerts, backup/restore |
| **Scanner** | [index.html](https://21e8-miner.github.io/blueline-orangeline/) | Fast multi-name ledger + local relay batch scan |

- **Blue** = day-anchored VWAP ±σ  
- **Orange** = prior-day-anchored VWAP  
- State machine: gap → fakeout → confirmation → target  

Live working desk: **`equity.html`** (rev R · the reading, from `blueline_orangeline_equity_v16_1.html`).  
Versioned snapshots: `blueline_orangeline_equity_v16_1.html` (current), `v16`, `v14`, `v13` (prior).

See **[ROADMAP.md](./ROADMAP.md)** for doctrine and remaining backlog.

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

## Equity desk (rev R · v16.1 · “the reading”)

| Feature | Notes |
|---------|--------|
| Local chart relay | Same-origin `/api/chart` when opened via `server.py` |
| Setup journal | Local-only expectancy / MAE / MFE; backup+restore |
| Prefix-honest replay | Chart + ticket clamped to the narration prefix (eye-training safe) |
| **The reading** | Head of the Edge report: deterministic synthesis of panel verdicts into one ranked headline — adds no evidence of its own, defaults to “not established”, lists locked gates with the sample each still needs |
| **Day annotations** | Short human notes on journaled days (from replay); travel with analogs/backups/merges; context only — never a data edit |
| **Parameter fuzzer** | Each generated session randomizes K, gap floor, stop buffer, ATR mode, late-cut through the full invariant battery (incl. batch-vs-incremental identity) |
| Delivery-chaos fuzzer | `?fuzz=1` or `runDeliveryFuzz()` — re-delivered forming bars, equal-ts updates |
| **KM on the live ticket** | Open confirmed setups show elapsed time vs winners’ median (descriptive, not an exit signal; gated behind ≥5 real tag durations) |
| **Correlated-exposure line** | When two+ same-direction setups are live, the breadth line names them as one bet |
| **Morning line** | First pre-market scan of the day: one sentence of posture (candidates, best forming grade, SPY tilt, ER flags, evidence capital) |
| **Evidence sparkline** | Capital path by tape day on a log scale with 1× / 20× / 100× thresholds |
| Doctor · rotation candidates | Symbols with 12+ journaled sessions and zero confirmed setups (suggestion only) |
| Gappers discovery | Yahoo day-gainers/losers via proxy pool; gap floor + price/volume sanity; join watchlist on click |
| Desk alerts | Desktop notifications on confirmed/tagged/stopped when tab is hidden (opt-in) |
| ER autoscan | Nasdaq + Yahoo calendar + quote; tags only names you keep |
| Edge report | Luck / mechanism / loss-clustering honesty gates; parameter-fragility caution when sign flips across neighbouring rule sets |
| Paper book | Session memory only — not a broker |

Proving ground (as shipped in v16): **321 fixture tests** across sixteen suites; parameter fuzzer **16,478 checks** across 1,000 sessions with **zero findings**.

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
