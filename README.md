# CIO Global Technology Discretionary Mandate Dashboard

Interactive multi-tab portfolio dashboard for the **Standard Chartered CIO Global Technology Discretionary Mandate** (`Signature Securities Portfolio – Global Technology Equity`).

## Features
- **Mandate Overview**: Strategy composite performance vs MSCI ACWI Growth Net TR USD benchmark (Apr–Oct 2026), Strategy AUM growth, SCB 70-20-10 allocation breakdown, and Monthly Factsheet archive.
- **Live Portfolio View**: Market-close valuation (`04 Dec 2026`), December MTD attribution movers, interactive market-shock simulator, inline per-ticker price overrides, and serverless `/api/live-prices` Yahoo Finance refresh support (when hosted on Netlify).
- **Ticker Deep-Dive (49 Tickers)**: Dedicated per-ticker views for all 38 active holdings and 11 exited positions covering Position P&L, Portfolio Changes Over Time, Key Financials / Valuation / Analyst Recommendations, Portfolio Manager Commentary, and Price-Sensitive News Commentary.
- **Pitch Book & CIO Playbook**: SCB 70-20-10 framework, Early/Mid/Late tech cycle playbook, historical drawdowns & stress scenarios, mandate guidelines, and CIO/DPM team.
- **Statements & Audit Ledger**: Monthly reconciliation waterfall (Aug–Nov 2026), filterable 131-row trade & stock-split ledger with CSV export, and dividend ledger.

## Privacy
All personal client identifiers (account holder names, account number, and tax invoice ID) have been redacted in the published bundle, and source PDF statements/factsheets are excluded via `.gitignore`.
