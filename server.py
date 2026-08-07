#!/usr/bin/env python3
"""Blue Line / Orange Line — local Yahoo/yfinance chart relay + static host."""
from __future__ import annotations

import json
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path(__file__).resolve().parent
# Consolidated cuts: desk is site root; scanner is /scanner.html
DESK = BASE / "index.html"
SCANNER = BASE / "scanner.html"
# legacy alias path (file is a redirect page on disk; local server serves desk directly)
EQUITY = BASE / "equity.html"
PORT = 8780
CACHE_TTL = 25.0
# Yahoo: "Only 8 days worth of 1m granularity data are allowed per request."
# Chart API accepts range=7d/8d for 1m (10d → 422). 5d starved RVOL baselines.
DEFAULT_RANGE = "8d"
YAHOO_1M_MAX_DAYS = 8
# yfinance period= only knows 1d/5d/1mo/… — map free-form ranges to calendar lookback.
# For 1m, never request > YAHOO_1M_MAX_DAYS or Yahoo rejects the window.
RANGE_LOOKBACK_DAYS = {
    "1d": 1,
    "5d": 5,
    "7d": 7,
    "8d": 8,
    "10d": 8,  # clamp — Yahoo rejects >8d of 1m
    "1mo": 32,
    "3mo": 95,
    "6mo": 185,
    "1y": 370,
    "2y": 740,
    "5y": 1850,
    "ytd": 370,
    "max": 3650,
}
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)
_CACHE: dict[str, dict] = {}
_LOCK = threading.Lock()

try:
    import yfinance as yf
    import pandas as pd
except ImportError:
    import subprocess

    subprocess.check_call([sys.executable, "-m", "pip", "install", "--quiet", "yfinance", "pandas"])
    import yfinance as yf
    import pandas as pd


def yahoo_chart_direct(symbol: str, interval: str, range_: str) -> tuple[dict | None, str | None]:
    qs = urllib.parse.urlencode(
        {
            "interval": interval,
            "range": range_,
            "includePrePost": "true",
            "events": "div,split",
        }
    )
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(symbol)}?{qs}"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=18) as resp:
            return json.loads(resp.read().decode("utf-8")), None
    except Exception as e:
        return None, str(e)


def history_to_chart_payload(symbol: str, hist: "pd.DataFrame") -> dict:
    """Shape yfinance history like Yahoo chart API so the browser parser is unchanged."""
    if hist is None or hist.empty:
        return {"chart": {"result": None, "error": {"description": "empty history"}}}

    # Ensure UTC timestamps (seconds)
    idx = hist.index
    if getattr(idx, "tz", None) is not None:
        ts = [int(x.timestamp()) for x in idx.to_pydatetime()]
    else:
        ts = [int(pd.Timestamp(x).timestamp()) for x in idx]

    def col(name: str):
        if name not in hist.columns:
            return [None] * len(hist)
        out = []
        for v in hist[name].tolist():
            if v is None or (isinstance(v, float) and v != v):
                out.append(None)
            else:
                out.append(float(v))
        return out

    opens, highs, lows, closes, vols = col("Open"), col("High"), col("Low"), col("Close"), col("Volume")
    # volume as int-ish
    vols = [int(v) if v is not None else 0 for v in vols]

    meta = {
        "symbol": symbol,
        "instrumentType": "EQUITY",
        "regularMarketPrice": closes[-1] if closes else None,
    }
    return {
        "chart": {
            "result": [
                {
                    "meta": meta,
                    "timestamp": ts,
                    "indicators": {
                        "quote": [
                            {
                                "open": opens,
                                "high": highs,
                                "low": lows,
                                "close": closes,
                                "volume": vols,
                            }
                        ]
                    },
                }
            ],
            "error": None,
        }
    }


def _bar_count(payload: dict | None) -> int:
    if not payload:
        return 0
    try:
        r = (payload.get("chart") or {}).get("result") or []
        if not r:
            return 0
        return len(r[0].get("timestamp") or [])
    except Exception:
        return 0


def yahoo_chart_yfinance(symbol: str, interval: str, range_: str) -> tuple[dict | None, str | None]:
    """
    Prefer start/end so non-standard Yahoo ranges (7d/8d) actually return more than 5d.
    yfinance period= only accepts 1d/5d/1mo/… and would silently collapse 7d → 5d.
    Yahoo hard-caps 1m to 8 calendar days per request.
    """
    lookback = RANGE_LOOKBACK_DAYS.get(range_, RANGE_LOOKBACK_DAYS[DEFAULT_RANGE])
    if (interval or "").lower() in ("1m", "1min"):
        lookback = min(lookback, YAHOO_1M_MAX_DAYS)
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=lookback)
    try:
        hist = yf.Ticker(symbol).history(
            start=start,
            end=end,
            interval=interval,
            prepost=True,
            auto_adjust=False,
            actions=False,
        )
        if hist is None or hist.empty:
            # fallback to nearest named period (5d is the longest named 1m-safe period)
            period = range_ if range_ in ("1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "ytd", "max") else "5d"
            if (interval or "").lower() in ("1m", "1min") and period not in ("1d", "5d"):
                period = "5d"
            hist = yf.Ticker(symbol).history(
                period=period,
                interval=interval,
                prepost=True,
                auto_adjust=False,
                actions=False,
            )
        if hist is None or hist.empty:
            return None, "yfinance empty history"
        return history_to_chart_payload(symbol, hist), None
    except Exception as e:
        return None, f"yfinance: {e}"


def get_chart(symbol: str, interval: str = "1m", range_: str = DEFAULT_RANGE) -> tuple[dict | None, str | None, str]:
    key = f"{symbol}|{interval}|{range_}"
    now = time.time()
    with _LOCK:
        hit = _CACHE.get(key)
        if hit and now - hit["ts"] <= CACHE_TTL:
            return hit["data"], None, hit.get("via", "cache")

    # Fetch both when possible and keep the longer series.
    # yfinance is cookie-friendly; chart range=8d often returns more 1m bars.
    data_yf, err_yf = yahoo_chart_yfinance(symbol, interval, range_)
    data_d, err_d = yahoo_chart_direct(symbol, interval, range_)

    n_yf = _bar_count(data_yf)
    n_d = _bar_count(data_d)

    if n_yf == 0 and n_d == 0:
        return None, err_yf or err_d or "no data", "none"
    if n_d > n_yf:
        data, via = data_d, "yahoo-direct"
    else:
        data, via = data_yf, "yfinance"

    with _LOCK:
        _CACHE[key] = {"ts": time.time(), "data": data, "via": via}
    return data, None, via


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        if args and str(args[0]).startswith(("4", "5")):
            super().log_message(fmt, *args)

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Cache-Control", "no-store")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        if path in ("/api/health", "/health"):
            with _LOCK:
                n = len(_CACHE)
            self._json(
                {
                    "ok": True,
                    "service": "blueline-orangeline",
                    "port": self.server.server_address[1],
                    "cache": n,
                }
            )
            return

        if path in ("/api/charts", "/charts"):
            raw = (qs.get("symbols") or qs.get("s") or [""])[0]
            symbols = [s.strip().upper() for s in raw.split(",") if s.strip()]
            if not symbols:
                self._json({"error": "missing symbols"}, 400)
                return
            interval = (qs.get("interval") or ["1m"])[0]
            range_ = (qs.get("range") or [DEFAULT_RANGE])[0]
            t0 = time.time()
            charts = {}
            # sequential with short cache reuse — yfinance is happier than stampeding
            for sym in symbols:
                data, err, via = get_chart(sym, interval, range_)
                if err or not data:
                    charts[sym] = {"error": err or "empty", "symbol": sym}
                else:
                    charts[sym] = {
                        "symbol": sym,
                        "source": via,
                        "chart": data.get("chart"),
                    }
            self._json(
                {
                    "charts": charts,
                    "requested": len(symbols),
                    "ok": sum(1 for v in charts.values() if not v.get("error")),
                    "elapsed_ms": int((time.time() - t0) * 1000),
                }
            )
            return

        if path in ("/api/chart", "/chart"):
            sym = (qs.get("symbol") or qs.get("s") or [""])[0].strip().upper()
            if not sym:
                self._json({"error": "missing symbol"}, 400)
                return
            interval = (qs.get("interval") or ["1m"])[0]
            range_ = (qs.get("range") or [DEFAULT_RANGE])[0]
            t0 = time.time()
            data, err, via = get_chart(sym, interval, range_)
            if err or not data:
                self._json({"error": err or "empty", "symbol": sym}, 502)
                return
            chart = data.get("chart")
            self._json(
                {
                    "symbol": sym,
                    "source": via,
                    "elapsed_ms": int((time.time() - t0) * 1000),
                    "chart": chart,
                }
            )
            return

        # Desk is the site root (canonical). Scanner is a secondary cut.
        if path in ("/", "/index.html", "/desk", "/desk.html", "/equity", "/equity.html"):
            return self._send_file(DESK if DESK.exists() else SCANNER, "text/html; charset=utf-8")

        if path in ("/scanner", "/scanner.html"):
            return self._send_file(SCANNER if SCANNER.exists() else DESK, "text/html; charset=utf-8")

        # Archive + other local static assets (html/js/css/md only)
        if path.startswith("/") and ".." not in path:
            rel = path.lstrip("/")
            if rel:
                candidate = (BASE / rel).resolve()
                try:
                    candidate.relative_to(BASE.resolve())
                except ValueError:
                    self.send_error(403)
                    return
                if candidate.is_file() and candidate.suffix.lower() in {".html", ".js", ".css", ".md", ".json", ".txt", ".svg"}:
                    ctype = {
                        ".html": "text/html; charset=utf-8",
                        ".js": "application/javascript; charset=utf-8",
                        ".css": "text/css; charset=utf-8",
                        ".md": "text/markdown; charset=utf-8",
                        ".json": "application/json; charset=utf-8",
                        ".txt": "text/plain; charset=utf-8",
                        ".svg": "image/svg+xml",
                    }[candidate.suffix.lower()]
                    return self._send_file(candidate, ctype)

        if path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return

        self.send_error(404)

    def _send_file(self, path: Path, content_type: str):
        if not path.exists():
            self.send_error(404)
            return
        body = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, status=200):
        body = json.dumps(obj, separators=(",", ":")).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self._cors()
        self.end_headers()
        self.wfile.write(body)


def main():
    port = PORT
    for arg in sys.argv[1:]:
        if arg.startswith("-"):
            continue
        try:
            port = int(arg)
            break
        except ValueError:
            pass
    try:
        httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError:
        port = PORT + 1
        httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}/"
    desk_url = url
    scanner_url = f"http://127.0.0.1:{port}/scanner"
    print("═" * 52)
    print("  BLUE LINE ⁄ ORANGE LINE — chart relay")
    print(f"  desk         {desk_url}")
    print(f"  scanner      {scanner_url}")
    print(f"  chart        {url}api/chart?symbol=SPY")
    print("═" * 52)
    open_url = desk_url
    if "--scanner" in sys.argv:
        open_url = scanner_url
    if "--no-open" not in sys.argv:
        try:
            webbrowser.open(open_url)
        except Exception:
            pass
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")


if __name__ == "__main__":
    main()
