# Roadmap — Blue Line / Orange Line Equity Desk

Prioritized backlog for the desk cut (`equity.html`, currently **rev O**).

Doctrine: **meets reality on your click** — discovery/autoscan surfaces candidates; nothing mutates the trade book without an explicit click. Fail loudly when upstream data is missing or wrong.

## 0. Hardening first — delivery-chaos fuzzer ✅ (rev O)

Live repolls do not deliver clean append-only bars. Teach the fuzzer the actual weather:

- **Re-delivered forming bars** (equal timestamp, evolving OHLC on the open minute)
- **Equal-timestamp updates** (replace last; mid-tip replace within a short window; never invent a second print)

Run: open `/equity?fuzz=1` or `runDeliveryFuzz()` in the console.

Anything the fuzzer catches is fixed **before** feature work. Keep extending suites as new live pathologies show up.

## 1. Prefix-honest replay chart ✅ (rev O — rev M debt)

**Problem:** Narration was prefix-true (`replayEval`) while the chart painted the whole session — visual future leak that undermines eye-training.

**Fix:** During replay, chart + ticket state use `replayView()` clamped to the prefix end. Title shows `REPLAY (prefix-only)`.

## 2. Gapper discovery (next feature)

**Problem:** Watchlist is static; the technique’s native practice is scanning the day’s actual movers.

**Spec:**

- **Gappers** button (alongside ER autoscan)
- Query through the existing proxy pool against Yahoo’s predefined screeners (`day_gainers` / premarket gappers / similar)
- Filter candidates by desk **gap floor** + penny/volume sanity gates
- Show a review list; **add to watchlist only on click**
- Fail loudly under the same meets-reality-on-your-click doctrine as ER autoscan (no silent empty success)

## 3. Desk notifications

**Problem:** Audio beep only helps when the tab is focused/audible.

**Spec:**

- OS-level notifications for **confirmed / tagged / stopped** when the tab is backgrounded
- Permission-gated (`Notification.requestPermission`)
- Respect the existing Alerts checkbox; never spam without opt-in
- Prefer `document.visibilityState === "hidden"` gate so foreground stays flash+beep only

## Deliberately not doing yet

- Auto-adding gappers to the watchlist
- Letting sequential evidence / anytime capital change live trade rules (observation only)
- Invented OHLC when a relay fails
