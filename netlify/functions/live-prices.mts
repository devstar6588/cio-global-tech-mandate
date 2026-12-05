const YAHOO_SYMBOL_MAP: Record<string, string> = {
  NVDA: "NVDA", GOOGL: "GOOGL", AMZN: "AMZN", MSFT: "MSFT",
  META: "META", AAPL: "AAPL", ANT: "ANT", AVGO: "AVGO",
  TSM: "TSM", AMD: "AMD", "ASML.AS": "ASML.AS", MU: "MU",
  INTC: "INTC", AMAT: "AMAT", LRCX: "LRCX", MRVL: "MRVL",
  ARM: "ARM", SNDK: "SNDK", "8035.T": "8035.T", MA: "MA",
  V: "V", CRWD: "CRWD", NFLX: "NFLX", UBER: "UBER",
  NOW: "NOW", CSCO: "CSCO", PANW: "PANW", ANET: "ANET",
  ADBE: "ADBE", COST: "COST", "9988.HK": "9988.HK",
  "0700.HK": "0700.HK", "SMSN.IL": "SMSN.IL", HY9H: "HY9H.F",
  IGV: "IGV", "IUIT.L": "IUIT.L", "SXLV.L": "SXLV.L", "EWSP.L": "EWSP.L",
  KLAC: "KLAC", ORCL: "ORCL", NBIS: "NBIS", ASX: "ASX",
  GLW: "GLW", LITE: "LITE", QCOM: "QCOM", "9888.HK": "9888.HK",
  "1024.HK": "1024.HK", "SEMI.L": "SEMI.L", "IKOR.L": "IKOR.L"
};

const FX_YAHOO_MAP: Record<string, string> = {
  EUR: "EURUSD=X",
  HKD: "HKDUSD=X",
  JPY: "JPYUSD=X"
};

async function fetchYahooQuote(symbol: string): Promise<{ price: number; dayChangePct: number }> {
  const url = `https://query1.finance.yahoo.com/v8/finance/chart/${encodeURIComponent(symbol)}?interval=1d&range=5d`;
  const resp = await fetch(url, {
    headers: {
      "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    },
    signal: AbortSignal.timeout(6500)
  });
  if (!resp.ok) {
    throw new Error(`Yahoo HTTP ${resp.status}`);
  }
  const data = await resp.json();
  const meta = data?.chart?.result?.[0]?.meta;
  const price = Number(meta?.regularMarketPrice);
  const prev = Number(meta?.chartPreviousClose ?? meta?.previousClose);
  if (!Number.isFinite(price) || price <= 0) {
    throw new Error("Invalid price");
  }
  const dayChangePct = Number.isFinite(prev) && prev > 0
    ? Math.round(((price - prev) / prev) * 10000) / 100
    : 0;
  return { price, dayChangePct };
}

export default async (_req: Request) => {
  const quotes: Record<string, { livePrice: number; dayChangePct: number }> = {};
  const fx: Record<string, number> = { USD: 1.0 };
  let errorsCount = 0;

  const tasks: Array<Promise<void>> = [];

  for (const [tk, ysym] of Object.entries(YAHOO_SYMBOL_MAP)) {
    tasks.push(
      fetchYahooQuote(ysym)
        .then(({ price, dayChangePct }) => {
          quotes[tk] = { livePrice: price, dayChangePct };
        })
        .catch(() => {
          errorsCount += 1;
        })
    );
  }

  for (const [ccy, ysym] of Object.entries(FX_YAHOO_MAP)) {
    tasks.push(
      fetchYahooQuote(ysym)
        .then(({ price }) => {
          fx[ccy] = price;
        })
        .catch(() => {
          errorsCount += 1;
        })
    );
  }

  await Promise.allSettled(tasks);

  const payload = {
    ok: Object.keys(quotes).length > 0,
    fetchedCount: Object.keys(quotes).length,
    timestamp: new Date().toISOString(),
    fx,
    quotes,
    errorsCount
  };

  return new Response(JSON.stringify(payload), {
    status: 200,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store"
    }
  });
};

export const config = {
  path: "/api/live-prices",
  method: "GET"
};
