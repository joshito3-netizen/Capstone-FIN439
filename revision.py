"""Run the revised optimizer on a documented common-cutoff data packet."""

import argparse
import csv
import io
import json
import math
from datetime import date, timedelta
from pathlib import Path
from statistics import correlation, mean, stdev
from urllib.parse import urlencode
from urllib.request import urlopen

import issuer
import portfolio

ASSETS = (*portfolio.ASSETS, "MSFT")
MINIMUM_MONTHS = 59
MAX_WEIGHT_CHANGE = 0.20


def alfred_vintage(cutoff):
    """Fetch the strictly dated vintage, with no current-history fallback."""
    query = urlencode({
        "id": "DGS10", "vintage_date": cutoff.isoformat(),
        "cosd": (cutoff - timedelta(days=14)).isoformat(), "coed": cutoff.isoformat(),
    })
    url = f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?{query}"
    with urlopen(url, timeout=15) as response:
        rows = csv.reader(io.StringIO(response.read().decode("utf-8-sig")))
        header = next(rows, [])
        expected = f"DGS10_{cutoff:%Y%m%d}"
        if len(header) != 2 or header[1] != expected:
            raise ValueError("ALFRED response does not identify the requested vintage.")
        values = []
        for day, value in rows:
            observation = date.fromisoformat(day)
            if observation > cutoff:
                raise ValueError("ALFRED returned a future observation.")
            if value.strip() not in {"", "."}:
                rate = float(value)
                if not math.isfinite(rate):
                    raise ValueError("Invalid DGS10 observation.")
                values.append((observation, rate))
    if not values:
        raise ValueError("No DGS10 observation in the vintage.")
    observation, rate = max(values)
    return {"cutoff": cutoff.isoformat(), "observation": observation.isoformat(),
            "percent": rate, "source": url}


def read_total_returns(path, cutoff):
    """Read aligned monthly USD total returns in decimal units."""
    with path.open(newline="", encoding="utf-8") as stream:
        rows = csv.DictReader(stream)
        if rows.fieldnames != ["period_end", *ASSETS]:
            raise ValueError("Expected period_end and five ordered asset columns.")
        dates = []
        series = {asset: [] for asset in ASSETS}
        for row in rows:
            day = date.fromisoformat(row["period_end"])
            if day >= cutoff or (day + timedelta(days=1)).month == day.month:
                raise ValueError("Each observation must be a completed calendar month before the cutoff.")
            if dates and (day.year * 12 + day.month) - (dates[-1].year * 12 + dates[-1].month) != 1:
                raise ValueError("Monthly returns must be consecutive and ordered.")
            dates.append(day)
            for asset in ASSETS:
                value = float(row[asset])
                if not math.isfinite(value) or value <= -1:
                    raise ValueError("Invalid decimal total return.")
                series[asset].append(value)
    prior_month_end = cutoff.replace(day=1) - timedelta(days=1)
    if len(dates) < MINIMUM_MONTHS or dates[-1] != prior_month_end:
        raise ValueError("Need at least 59 observations through the last completed month.")
    return series


def estimate(series, window):
    samples = {asset: values[-window:] if window else values for asset, values in series.items()}
    return {
        "expected_returns": {asset: 12 * mean(values) for asset, values in samples.items()},
        "volatilities": {asset: math.sqrt(12) * stdev(values) for asset, values in samples.items()},
        "correlations": {asset: {other: correlation(values, sample) for other, sample in samples.items()}
                         for asset, values in samples.items()},
    }


def optimize(estimates, eligible, spgm_weight, exposure_cap, step):
    assets = ASSETS if eligible else portfolio.ASSETS

    def allowed(weights):
        exposure = weights.get("MSFT", 0.0) + weights["SPGM"] * spgm_weight
        return exposure <= exposure_cap + 1e-12

    best = portfolio.search_lowest_risk(estimates, step=step, assets=assets, allowed=allowed)
    if best is not None:
        best["weights"].setdefault("MSFT", 0.0)
        best["spgm_indirect_msft"] = best["weights"]["SPGM"] * spgm_weight
        best["total_msft"] = best["weights"]["MSFT"] + best["spgm_indirect_msft"]
    return best


def evaluate(packet_path, *, rate_loader=alfred_vintage):
    packet = json.loads(packet_path.read_text())
    cutoff = date.fromisoformat(packet["cutoff"])
    root = packet_path.parent
    returns = packet["returns"]
    holdings = packet["spgm"]
    valuation_model = packet["issuer"]
    for source in (returns, holdings, valuation_model):
        if source["cutoff"] != cutoff.isoformat() or not source["source"].strip():
            raise ValueError("Each input must document availability at the common cutoff.")
    if returns["basis"] != "monthly USD total return, decimal" or returns["vintage"] != cutoff.isoformat():
        raise ValueError("Expected point-in-time monthly USD total returns.")
    holdings_day = date.fromisoformat(holdings["observation"])
    fund_weight = float(holdings["msft_weight"])
    cap = float(packet["max_total_msft"])
    if not 0 <= (cutoff - holdings_day).days <= 4 or not (0 <= fund_weight <= 1 and 0 <= cap <= 1):
        raise ValueError("Invalid or stale SPGM look-through weight or exposure cap.")
    series = read_total_returns(root / returns["file"], cutoff)
    valuation = issuer.run_analysis(input_path=root / valuation_model["file"])
    meta = valuation["meta"]
    if (
        meta["ticker"] != "MSFT" or meta["currency"] != "USD"
        or meta["valuation_date"] != cutoff.isoformat()
        or meta["evidence_cutoff"] != cutoff.isoformat()
        or meta["market_price_definition"] != "Unadjusted USD common-share close"
        or not date.fromisoformat(meta["financial_statement_date"])
        <= date.fromisoformat(meta["filing_date"]) <= cutoff
        or not all(valuation["checks"].values())
    ):
        raise ValueError("Issuer model or quote does not meet the common-cutoff contract.")
    value = valuation["valuation"]["per_share"]
    price = meta["market_price"]
    if not math.isfinite(price) or price <= 0 or not math.isfinite(value):
        raise ValueError("Invalid issuer valuation or close.")
    eligible = price <= value * 0.85
    rate = rate_loader(cutoff)
    if rate["cutoff"] != cutoff.isoformat() or not 0 <= (
        cutoff - date.fromisoformat(rate["observation"])
    ).days <= 7 or not math.isfinite(rate["percent"]):
        raise ValueError("DGS10 observation does not meet the cutoff contract.")
    base_estimates, short_estimates = estimate(series, None), estimate(series, 36)
    windows = {}
    for step in (0.05, 0.025):
        base = optimize(base_estimates, eligible, fund_weight, cap, step)
        short = optimize(short_estimates, eligible, fund_weight, cap, step)
        change = None if base is None or short is None else max(
            abs(base["weights"][asset] - short["weights"][asset]) for asset in ASSETS
        )
        windows[str(step)] = {"full": base, "latest_36": short, "max_weight_change": change}
    finest = windows["0.025"]["max_weight_change"]
    return {
        "cutoff": cutoff.isoformat(), "issuer_price": price, "dcf_base": value,
        "dcf_range": valuation["valuation_range"], "eligible": eligible, "dgs10": rate,
        "spgm_msft_weight": fund_weight, "max_total_msft": cap, "windows": windows,
        "annual_msft_covariance": portfolio.covariance_matrix(base_estimates)["MSFT"],
        "stability_passes": finest is not None and finest <= MAX_WEIGHT_CHANGE + 1e-12,
        "rate_review_required": rate["percent"] > 5.0,
        "system_disposition": "Committee review required",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    print(json.dumps(evaluate(args.packet), indent=2))


if __name__ == "__main__":
    main()
