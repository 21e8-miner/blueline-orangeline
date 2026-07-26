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
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path(__file__).resolve().parent
HTML = BASE / "index.html"
PORT = 8780
CACHE_TTL = 25.0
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


def yahoo_chart_yfinance(symbol: str, interval: str, range_: str) -> tuple[dict | None, str | None]:
    # Map common range labels to yfinance period
    period = range_ if range_ in ("1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "ytd", "max") else "5d"
    try:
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


def get_chart(symbol: str, interval: str = "1m", range_: str = "5d") -> tuple[dict | None, str | None, str]:
    key = f"{symbol}|{interval}|{range_}"
    now = time.time()
    with _LOCK:
        hit = _CACHE.get(key)
        if hit and now - hit["ts"] <= CACHE_TTL:
            return hit["data"], None, hit.get("via", "cache")

    # Prefer yfinance (handles cookies / rate limits better than raw chart URL)
    data, err = yahoo_chart_yfinance(symbol, interval, range_)
    via = "yfinance"
    if err or not data or not (data.get("chart") or {}).get("result"):
        data2, err2 = yahoo_chart_direct(symbol, interval, range_)
        if data2 and (data2.get("chart") or {}).get("result"):
            data, err, via = data2, None, "yahoo-direct"
        else:
            return None, err or err2 or "no data", via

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
            range_ = (qs.get("range") or ["5d"])[0]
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
            range_ = (qs.get("range") or ["5d"])[0]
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

        if path in ("/", "/index.html"):
            if not HTML.exists():
                self.send_error(404)
                return
            body = HTML.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self._cors()
            self.end_headers()
            self.wfile.write(body)
            return

        if path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return

        self.send_error(404)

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
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            pass
    try:
        httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError:
        port = PORT + 1
        httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}/"
    print("═" * 52)
    print("  BLUE LINE ⁄ ORANGE LINE — chart relay")
    print(f"  board  {url}")
    print(f"  chart  {url}api/chart?symbol=SPY")
    print("═" * 52)
    if "--no-open" not in sys.argv:
        try:
            webbrowser.open(url)
        except Exception:
            pass
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")


if __name__ == "__main__":
    main()
