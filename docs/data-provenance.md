# Data provenance and reuse

| Input | Basis and source |
| --- | --- |
| Microsoft fundamentals | Fiscal year ended June 30, 2026. Financial data in USD millions, diluted weighted-average shares in millions. Filing identifiers and line-item sources are in the Project 1 input. [Microsoft SEC filing](https://www.sec.gov/Archives/edgar/data/789019/000119312526323660/msft-20260630.htm) |
| Microsoft market price | Project 1 recorded USD 491.65 as the unadjusted common-share close for September 9, 2026. Treat it as an inherited snapshot pending independent vendor confirmation. [Price history locator](https://stockanalysis.com/stocks/msft/history/) |
| Portfolio estimates | Project 2's derived arithmetic annual return, sample annual volatility, and correlation summaries, from 59 and 36 monthly adjusted-close returns. The saved Project 2 Yahoo observations were downloaded October 22, 2026, after the September 30 replay cutoff. Monthly dates are start-of-month labels. Raw vendor rows are excluded. [Yahoo Finance historical data locator](https://finance.yahoo.com/quote/SPGM/history/) |
| Rates | Inherited DGS10 card reports September 29 observation in a September 30 vintage. The reported 5.26% is an archived course input pending re-verification. [ALFRED series locator](https://alfred.stlouisfed.org/series?seid=DGS10) |

Project 1 archival reference is commit `2be5af123fd62befa4538ed49bd0b09328929a2e`. The copied issuer engine SHA-256 is `33a0b70829828feb245444cb4b93141ebc83ff53d425cae8bf05c2c7e3deb49c`. Project 2 archival reference is commit `6de6200e3f32d7f671c2d96967a1978f05719545`. The original portfolio engine SHA-256 is `23fc153d1672ca0945a7c4b7b1d317c263e00fa5e90981589cfc7172bdad606f`. This copy removes raw CSV ingestion and its pandas dependency. The estimate snapshot was produced by running the existing Project 2 estimator for both windows on the original checkout. Originals stay outside the capstone.

A 15% margin below the base DCF and a 5% direct paper sleeve are capstone policy assumptions. In the synthetic paper test, MSFT inherits SPGM's expected return and unit market beta and adds an independent 25% annual residual volatility. There is no estimated MSFT alpha. The 20 bp one-way cost, 6.5% net-return floor, 3% reserve floor, 5-point grid, and 20-point stability threshold are reused Project 2 conventions.

## December 7–8 partial refresh status

- **SPGM look-through (verified Dec 7, 2026):** State Street reported MSFT at **3.01%** of SPGM. On the `60% SGOV / 40% SPGM` paper baseline, indirect MSFT exposure is **1.20%** of NAV (`0.40 × 3.01%`). In the synthetic `35% SPGM / 5% MSFT` sleeve test, combined direct and indirect MSFT exposure would be **6.05%** of NAV (`0.35 × 3.01% + 5.00%`).
- **ALFRED DGS10 refresh (incomplete):** The direct ALFRED request failed DNS resolution during the December refresh attempt.
- **Submission reference:** Because the revised run still requires a verified point-in-time ETF return panel, a reproducible DGS10 vintage, and a refreshed issuer model, the **September replay (`16bcc9d`) remains the submission reference**.

