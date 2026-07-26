# BLUE LINE ⁄ ORANGE LINE

One-minute **VWAP gap-reversion** scanner — Bravias Financial desk instrument.

- **Blue** = day-anchored VWAP  
- **Orange** = prior-day-anchored VWAP  
- State machine: gap → fakeout → confirmation → target  

**→ [Open the scanner](https://21e8-miner.github.io/blueline-orangeline/)**

## Run (recommended)

Public CORS proxies are slow and flaky. Use the local relay:

```bash
cd blueline-orangeline
python3 server.py
# → http://127.0.0.1:8780/
```

`GET /api/chart?symbol=SPY` pulls Yahoo 1m/5d with cache (~25s).

## Desk UX

| Feature | Why |
|---------|-----|
| Local chart relay | 5–10× faster, reliable vs dead CORS proxies |
| Progress bar + progressive table | Feedback while scanning |
| Summary chips | Instant count of tagged / confirmed / fakeouts |
| State filter | Cut noise to actionable rows |
| Sortable columns | Rank by gap, RVOL, capture, runway… |
| Watchlist presets + keys `1–4` | Swap books without typing |
| `S` scan · `/` focus list | Keyboard-first |
| Persist settings | localStorage (`blueline:v1`) |
| Auto-scan on open | Optional live-desk mode |
| Real data only | No invented OHLC; failed fetch = error row |

## Parameters

- **Min |gap| %** — filter for tradeable gaps  
- **Confirm closes** — K consecutive closes beyond blue  
- **VWAP anchor** — pre-market 04:00 or RTH 09:30 ET  
- **Earnings tags** — manual; sorts tagged names up  

Not investment advice. Research instrument only.
