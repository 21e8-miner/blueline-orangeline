# Roadmap — Blue Line / Orange Line Equity Desk

Prioritized backlog for the **unified desk** (site root `index.html`, **rev R · v16.1** + scanner absorb).

Doctrine: **meets reality on your click** — discovery/autoscan surfaces candidates; nothing mutates the trade book without an explicit click. Fail loudly when upstream data is missing or wrong.

## Shipped

### Hardening · delivery-chaos fuzzer ✅ (rev O)
Live repolls do not deliver clean append-only bars. Fuzzer weather: re-delivered forming bars, equal-timestamp updates.

Run: open `/equity?fuzz=1` or `runDeliveryFuzz()` in the console.

### Hardening · parameter fuzzing ✅ (rev Q)
Every generated session runs a randomized rule-set (K, gap floor, stop buffer, ATR mode, late-cut) through the full invariant battery, including batch-vs-incremental identity. Zero findings across 1,000 sessions (16,478 checks) as of v16 ship.

### Prefix-honest replay chart ✅ (rev O)
During replay, chart + ticket use `replayView()` clamped to the prefix end.

### Gapper discovery ✅
Gappers button · Yahoo screeners · gap floor + sanity · add only on click.

### Desk notifications ✅
OS notifications for confirmed / tagged / stopped when tab is backgrounded; Alerts opt-in; visibility-gated.

### Desk sense · statistics at decision moment ✅ (rev Q)
- KM median on the open ticket (descriptive, not exit signal)
- Correlated-exposure warning when multiple same-direction setups are live
- Morning line at first pre-market scan (bookends evening brief)
- Evidence sparkline (log capital path + 1×/20×/100× thresholds)
- Doctor rotation candidates (12+ sessions, zero confirms — suggestion only)

### The reading · composed Edge verdict ✅ (rev R)
- `deskReading()` synthesizes panel verdicts into one conservative headline at the head of the Edge report
- Adds no evidence of its own; defaults to “not established”; lists locked gates and the sample each still needs
- Projections there are extrapolations of the current trajectory, not forecasts
- Parameter-fragility caution when the sign flips across neighbouring rule sets

### Day annotations ✅ (rev R)
- Short human notes on journaled days (from replay)
- Notes travel with the record into analogs, backups, and merges
- Context only — never a data edit; no note can change a number

## Deliberately not doing yet

- Auto-adding gappers to the watchlist
- Letting sequential evidence / anytime capital change live trade rules (observation only)
- Invented OHLC when a relay fails
- Treating KM ticket copy, morning line, or the reading as signals rather than posture narration

## Site consolidation (2026-08-07)

- **One product URL:** `/` (`index.html`) — desk + multi-name scan path
- **Absorbed from scanner:** watchlist presets, scan progress bar, local-relay `/api/charts` batch, progressive ledger paint, 8d chart window when relay-fed
- **Legacy `/equity.html` and `/scanner.html`:** client redirects to `/`
- **Version freezes:** `archive/`

## Issue hygiene

- **#1 Gapper discovery** and **#2 Desk notifications** track shipped work on the desk; verify on the root desk URL before re-closing.

## Next optional (post rev R · v16.1)

Prioritized only when the desk needs more surface area — not blocking use of equity.html:

1. **Relay packaging** — one-command local relay (`server.py`) for non-technical desk users (installer / double-click start), so public CORS proxies are never the default path.
2. **Journal export pack** — single download (JSON + day notes + Edge reading snapshot) for end-of-week review without opening the browser store.
3. **Analog recall UI** — surface prior journaled days with similar gap/K/session shape next to the live ticket (context only; no auto-fill of rules).
4. **Regression watch** — keep delivery-chaos + parameter fuzz as a pre-release checklist when bumping past v16.1; no new features without both green.
