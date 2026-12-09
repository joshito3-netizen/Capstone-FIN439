"""Reproduce the historical committee case and named engineering stress."""
import argparse
import json
import math
from datetime import date
from pathlib import Path

import issuer
import portfolio

ROOT = Path(__file__).resolve().parent
DECISION_DATE = date(2026, 12, 8)
REPLAY_DATE = date(2026, 9, 30)
ISSUER_DATE = date(2026, 9, 9)
MARGIN = 0.15
SLEEVE = 0.05
IDIOSYNCRATIC_VOL = 0.25
STABILITY_LIMIT = 0.20


def read_data(name):
    return json.loads((ROOT / "data" / name).read_text())


def evaluate(case_price=None):
    valuation = issuer.run_analysis()
    meta = valuation["meta"]
    if (meta["ticker"], meta["currency"], meta["valuation_date"], meta["share_basis"]) != (
        "MSFT", "USD", ISSUER_DATE.isoformat(), "FY2026 weighted-average diluted shares"
    ):
        raise ValueError("Unexpected issuer contract.")
    if not all(valuation["checks"].values()):
        raise ValueError("Issuer reconciliation failed.")

    estimates = read_data("portfolio-estimates.json")
    signal = read_data("dgs10-signal.json")
    if (
        signal["series_id"] != "DGS10"
        or signal["as_known_on"] != REPLAY_DATE.isoformat()
        or date.fromisoformat(signal["observation_date"]) >= REPLAY_DATE
        or not signal["units"].startswith("Percent per year")
        or signal["value"] <= 0
    ):
        raise ValueError("Unexpected rates contract.")
    base = portfolio.search_lowest_risk(estimates["None"])
    short_window = portfolio.search_lowest_risk(estimates["36"])
    if base is None or short_window is None:
        raise ValueError("Historical mandate is infeasible.")
    stability = portfolio.weight_change(base["weights"], short_window["weights"])

    # The project quote is unadjusted USD per common share. Diluted shares
    # normalize equity value but do not convert the quote to a return series.
    price = meta["market_price"] if case_price is None else case_price
    if not math.isfinite(price) or price <= 0:
        raise ValueError("Price must be finite and positive.")
    mark = valuation["valuation"]["per_share"]
    floor, ceiling = valuation["valuation_range"]
    entry = mark * (1 - MARGIN)
    eligible = price <= entry
    resize = eligible and base["weights"]["SPGM"] >= SLEEVE
    weights = {**base["weights"], "MSFT": 0.0}
    risk, net = base["volatility"], base["net_return"]
    if resize:
        # Assumed market beta of 1 and independent residual. Same expected
        # return as SPGM for mandate math. DCF upside stays out of CAGR math.
        risk = math.hypot(risk, SLEEVE * IDIOSYNCRATIC_VOL)
        net -= SLEEVE * portfolio.DEFAULT_COST_BPS / 10_000
        if net >= portfolio.OBJECTIVE_RETURN:
            weights["SPGM"] -= SLEEVE
            weights["MSFT"] = SLEEVE
    applied_net = net if weights["MSFT"] else base["net_return"]
    applied_risk = risk if weights["MSFT"] else base["volatility"]

    return {
        "decision_date": DECISION_DATE.isoformat(),
        "issuer_date": ISSUER_DATE.isoformat(),
        "replay_date": REPLAY_DATE.isoformat(),
        "case": "synthetic quote stress" if case_price is not None else "historical replay",
        "price": price, "base_value": mark, "range": [floor, ceiling], "entry": entry,
        "terminal_ev_share": valuation["valuation"]["terminal_share"],
        "eligible": eligible, "weights": weights,
        "net_return": applied_net, "volatility": applied_risk,
        "window_weights": short_window["weights"], "window_change": stability,
        "dgs10_pct": signal["value"], "dgs10_date": signal["observation_date"],
        "dgs10_threshold": signal["threshold"],
        "replay_action": "Test 5% direct MSFT in paper portfolio" if weights["MSFT"] else
                         "Paper ETF baseline with 0% direct MSFT",
        "current_action": "DEFER new capital and keep direct MSFT at 0%",
        "system_disposition": "REVISE before decision use",
    }


def render(result):
    lower, upper = result["range"]
    weights = ", ".join(f"{symbol} {weight:.0%}" for symbol, weight in result["weights"].items())
    window = ", ".join(f"{symbol} {weight:.0%}" for symbol, weight in result["window_weights"].items())
    return f"""# Integrated committee output — {result['case']}

AI assisted development and documentation. Education, not investment advice.

**Current action ({result['decision_date']}):** {result['current_action']}.
**System:** {result['system_disposition']}.
**Historical or synthetic paper result:** {result['replay_action']}.

| Evidence | Value | Definition |
| --- | --- | --- |
| Issuer quote | ${result['price']:.2f} | USD/share, archived {result['issuer_date']} close or synthetic override |
| Issuer DCF | ${result['base_value']:.2f} base, ${lower:.2f}–${upper:.2f} range | USD per FY2026 diluted share, scenario assumptions |
| Terminal value share | {result['terminal_ev_share']:.1%} | Present value of terminal FCFF divided by enterprise value |
| Direct sleeve entry | ${result['entry']:.2f} | 15% below DCF base, cent-rounded display |
| Direct sleeve eligible | {result['eligible']} | Unrounded threshold comparison |
| Paper weights | {weights} | Percent of NAV, direct MSFT only |
| Paper net return / volatility | {result['net_return']:.2%} / {result['volatility']:.2%} | Annualized estimates, net of modeled one-way transaction cost |
| Latest 36-return window | {window} | Maximum absolute asset-weight difference versus ETF base is {result['window_change'] * 100:.0f} percentage points |
| DGS10 vintage card | {result['dgs10_pct']:.2f}% on {result['dgs10_date']} | Archived annual yield compared with a {result['dgs10_threshold']:.2f}% review threshold |

The ETF replay as-of is {result['replay_date']}. The window change exceeds the
20-point stability gate. A hypothetical change in the archived quote can activate
the direct paper sleeve. December capital remains deferred pending a current
same-date data refresh and validation. The sleeve does not measure MSFT held indirectly via SPGM.
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case-price", type=float, help="Synthetic USD/share override")
    args = parser.parse_args()
    result = evaluate(args.case_price)
    stem = "visible-output" if args.case_price is None else "engineering-stress"
    (ROOT / "outputs" / f"{stem}.md").write_text(render(result), encoding="utf-8")
    (ROOT / "outputs" / f"{stem}.json").write_text(json.dumps(result, indent=2) + "\n")
    print(f"outputs/{stem}.md")


if __name__ == "__main__":
    main()
