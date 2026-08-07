# BLUE LINE ⁄ ORANGE LINE

One-minute **VWAP gap-reversion** desk — Bravias Financial.

## Live

**→ [21e8-miner.github.io/blueline-orangeline](https://21e8-miner.github.io/blueline-orangeline/)**

One file. One product. Multi-name scan + journal / Edge report / the reading / gappers / backup — all on the same desk.

| Legacy URL | Behavior |
|------------|----------|
| `/equity.html` | Redirects to desk root |
| `/scanner.html` | Redirects to desk root (scanner UX absorbed) |

- **Blue** = day-anchored VWAP ±σ  
- **Orange** = prior-day-anchored VWAP  
- State machine: gap → fakeout → confirmation → target  

Version freezes: [`archive/`](./archive/). See **[ROADMAP.md](./ROADMAP.md)**.

## Run (recommended)

```bash
cd blueline-orangeline
python3 server.py
# → desk  http://127.0.0.1:8780/
```

With the local relay up, **Scan** uses `/api/charts` batch multi-symbol (faster multi-name load). Without it, the desk uses the CORS proxy pool + optional MY PROXY.

`GET /api/chart?symbol=SPY` · `GET /api/charts?symbols=SPY,QQQ`

## What’s on the desk (rev R · unified)

| Feature | Notes |
|---------|--------|
| Multi-name scan | Progressive ledger paint; batch via local relay when available |
| Watchlist presets | Index ETFs · Mag 7 · Default 12 · levered/sector · desk universe |
| Setup journal | Local expectancy / MAE / MFE; backup+restore |
| **The reading** | Edge report headline — evidence-ranked, no new claims |
| Prefix-honest replay · day annotations | Eye-training safe |
| Gappers · ER autoscan · desk alerts | Discovery + opt-in OS notifications |
| Parameter + delivery fuzzers | Hardening suite |

Not investment advice. Research instrument only.
