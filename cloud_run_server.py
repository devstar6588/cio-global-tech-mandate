#!/usr/bin/env python3
"""
Google Cloud Run HTTP Server & Live Market Quote API for the
Standard Chartered CIO Global Technology Discretionary Mandate Dashboard.

Binds 0.0.0.0:$PORT, serves the PII-redacted static bundle from `dist/`,
provides `GET /healthz`, and serves `GET /api/live-prices` via Yahoo Finance.
"""

import json
import os
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DIST_DIR = os.path.join(APP_DIR, "dist")

YAHOO_SYMBOL_MAP = {
    "NVDA": "NVDA", "GOOGL": "GOOGL", "AMZN": "AMZN", "MSFT": "MSFT",
    "META": "META", "AAPL": "AAPL", "ANT": "ANT", "AVGO": "AVGO",
    "TSM": "TSM", "AMD": "AMD", "ASML.AS": "ASML.AS", "MU": "MU",
    "INTC": "INTC", "AMAT": "AMAT", "LRCX": "LRCX", "MRVL": "MRVL",
    "ARM": "ARM", "SNDK": "SNDK", "8035.T": "8035.T", "MA": "MA",
    "V": "V", "CRWD": "CRWD", "NFLX": "NFLX", "UBER": "UBER",
    "NOW": "NOW", "CSCO": "CSCO", "PANW": "PANW", "ANET": "ANET",
    "ADBE": "ADBE", "COST": "COST", "9988.HK": "9988.HK",
    "0700.HK": "0700.HK", "SMSN.IL": "SMSN.IL", "HY9H": "HY9H.F",
    "IGV": "IGV", "IUIT.L": "IUIT.L", "SXLV.L": "SXLV.L", "EWSP.L": "EWSP.L",
    "KLAC": "KLAC", "ORCL": "ORCL", "NBIS": "NBIS", "ASX": "ASX",
    "GLW": "GLW", "LITE": "LITE", "QCOM": "QCOM", "9888.HK": "9888.HK",
    "1024.HK": "1024.HK", "SEMI.L": "SEMI.L", "IKOR.L": "IKOR.L"
}

FX_YAHOO_MAP = {
    "EUR": "EURUSD=X",
    "HKD": "HKDUSD=X",
    "JPY": "JPYUSD=X"
}


def fetch_yahoo_chart_price(symbol: str):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(symbol)}?interval=1d&range=5d"
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    })
    with urllib.request.urlopen(req, timeout=6) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    meta = data["chart"]["result"][0]["meta"]
    price = meta.get("regularMarketPrice")
    prev = meta.get("chartPreviousClose") or meta.get("previousClose")
    day_chg = ((price - prev) / prev * 100.0) if (price and prev) else 0.0
    return float(price), round(day_chg, 2)


class CloudRunHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIST_DIR, **kwargs)

    def end_headers(self):
        self.send_header("X-Robots-Tag", "noindex, nofollow")
        self.send_header("Referrer-Policy", "no-referrer")
        super().end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/healthz":
            body = b'{"status":"ok"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/api/live-prices":
            self.handle_live_prices()
            return
        super().do_GET()

    def handle_live_prices(self):
        quotes = {}
        fx_rates = {"USD": 1.0}
        errors_count = 0

        with ThreadPoolExecutor(max_workers=12) as pool:
            fut_map = {}
            for tk, ysym in YAHOO_SYMBOL_MAP.items():
                fut_map[pool.submit(fetch_yahoo_chart_price, ysym)] = ("ticker", tk)
            for ccy, ysym in FX_YAHOO_MAP.items():
                fut_map[pool.submit(fetch_yahoo_chart_price, ysym)] = ("fx", ccy)

            for fut in as_completed(fut_map):
                kind, key = fut_map[fut]
                try:
                    price, day_chg = fut.result()
                    if price and price > 0:
                        if kind == "ticker":
                            quotes[key] = {"livePrice": price, "dayChangePct": day_chg}
                        else:
                            fx_rates[key] = price
                except Exception:
                    errors_count += 1

        payload = {
            "ok": len(quotes) > 0,
            "fetchedCount": len(quotes),
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "fx": fx_rates,
            "quotes": quotes,
            "errorsCount": errors_count
        }
        body = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    port = int(os.environ.get("PORT", "8080"))
    server = ThreadingHTTPServer(("0.0.0.0", port), CloudRunHandler)
    print(f"CIO Global Technology Dashboard Cloud Run server listening on 0.0.0.0:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
