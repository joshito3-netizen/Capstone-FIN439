# Common-cutoff revision

**Status — input verification incomplete.** The historical submission evidence is a September replay. The revised optimizer accepts a verified December packet and reports a separate result for committee review.

State Street's December 7 SPGM disclosure lists Microsoft at **3.01% of fund NAV**. At a hypothetical 40% portfolio weight in SPGM, that observation implies **1.204%** of portfolio NAV in MSFT through this fund. This is an illustration using a December fund holding and a September portfolio weight. The optimizer computes look-through from each candidate's actual SPGM allocation. The issuer's October 28 earnings release includes recast segment disclosures. Reconcile the forecast to those definitions before submitting a December issuer model. [State Street SPGM holdings](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-portfolio-msci-global-stock-market-etf-spgm) · [Microsoft FY27 Q1 release](https://www.microsoft.com/en-us/Investor/earnings/FY-2027-Q1/press-release-webcast)

The direct ALFRED request failed with a DNS resolution error. A verified point-in-time total-return panel for all five assets and a refreshed issuer input file remain open. A current download of revised historical adjusted closes would not certify what was available at the cutoff. Keep redistribution-restricted inputs outside the repository.

## Input contract

Run `python3 revision.py /path/to/packet.json`. The command reads a local issuer model and return panel and requests the specifically dated DGS10 vintage from ALFRED. Forecast and quote as-of dates are the decision cutoff. Financial statement period end, release date, the last fully completed monthly return, the holdings observation and rate observation may legitimately precede it. Each must have been available by that cutoff.

Save a packet using the shape below. Supply an approved cap as a fraction of NAV. The example 5% cap carries forward the previous proposed sleeve ceiling as an illustrative **total** ceiling and has no committee approval. Paths are relative to the packet.

```json
{
  "cutoff": "2026-12-08",
  "max_total_msft": 0.05,
  "spgm": {
    "cutoff": "2026-12-08",
    "observation": "2026-12-07",
    "msft_weight": 0.0301,
    "source": "https://www.ssga.com/us/en/individual/etfs/state-street-spdr-portfolio-msci-global-stock-market-etf-spgm"
  },
  "returns": {
    "cutoff": "2026-12-08",
    "vintage": "2026-12-08",
    "basis": "monthly USD total return, decimal",
    "file": "verified-returns.csv",
    "source": "<vintage source and retrieval reference>"
  },
  "issuer": {
    "cutoff": "2026-12-08",
    "file": "verified-issuer-model.json",
    "source": "<filing, forecast assumption, and quote provenance>"
  }
}
```

The CSV header is `period_end,SGOV,SCHR,USIG,SPGM,MSFT`. Supply at least 59 consecutive observations ending at the last completed calendar month. Each return must include distributions and corporate actions. The issuer file uses the Project 1 model input shape and requires the quote definition `Unadjusted USD common-share close`. Preserve approved source evidence alongside the local packet. Metadata checks enforce consistency but cannot verify a vendor's vintage claim independently.

The optimizer estimates five-asset annualized means and sample covariance from aligned monthly returns. It includes direct MSFT only when the quote clears the 15% DCF margin gate. In every candidate it caps direct MSFT plus SPGM weight multiplied by the sourced Microsoft share of SPGM NAV. It retains the long-only, fully invested, reserve and net-return constraints, and compares the full sample and latest 36 observations at 5- and 2.5-point grid spacing. The cap models equity exposure through SPGM. It does not count Microsoft bond exposure inside corporate credit or exposure via additional funds.

See the separately [executed grid check on September estimates](../outputs/grid-sensitivity.md). Run `python3 -m unittest -v` to verify the threshold, AI response guardrails, covariance calculation, look-through cap and ALFRED vintage parser.
