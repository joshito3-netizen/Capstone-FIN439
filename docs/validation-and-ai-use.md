# Validation and AI use

OpenAI Codex assisted with integration, tests, and draft documentation. Education, not investment advice.

**Disposition for decision use — NO-GO.** Recommend revision. The historical demonstration is reproducible locally. Independent cold review, student-owned evidence, access checks, and submission are pending.

## Evidence graph

| Claim | Decision use | Component | Source/as-of | Convention/units | Calculation/output | Test/result | Owner | Reversal trigger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Defer new capital and keep direct MSFT at 0% | December capital action | Integration | Issuer Sep 9, optimizer Sep 30, Dec 8 decision | Common review cutoff required | Stale evidence, 0% direct MSFT | Synthetic quote opens paper sleeve only | Lead analyst | Verified common-cutoff data and committee re-approval |
| $230.21 base, $112.21–$356.33 range, 81.0% terminal contribution | Establish valuation and model risk | Issuer | FY ended Jun 30, Sep 9 cutoff | USD per FY26 diluted share, terminal PV/EV | Five-year FCFF plus terminal value and equity bridge | Reused articulation checks pass | Issuer analyst | Cloud returns, capex, leases or WACC move the range materially |
| $491.65 snapshot versus $195.68 entry | Screen direct MSFT | Issuer to portfolio | Inherited Sep 9 close, capstone assumption | Unadjusted USD/share, 15% below base DCF | Gate compares full-precision USD/share | Exact threshold passes, next float above fails | Issuer analyst | Refreshed quote crosses refreshed trigger |
| 60% SGOV / 40% SPGM, 6.74% net and 6.02% risk | Paper reference | ETF optimizer | 59 return observations, Sep 30 replay | NAV weights, annual arithmetic estimate and volatility | Minimum-volatility feasible 5-point grid | Reused engine reproduces the archived base | Portfolio reviewer | Base mandate fails or estimates materially change |
| 85% SGOV / 15% SPGM, 25-point move above 20-point gate | Block adoption | ETF optimizer | Latest 36 returns, Sep 30 replay | Maximum absolute base-relative weight change | 85% minus 60% = 25 points for SGOV | Reoptimized shorter window | Portfolio reviewer | Refreshed feasible windows stay within threshold |
| 5.26% versus 5.00% | Flag regime review | Rate card | Sep 29 observation, Sep 30 vintage | Annual yield in percentage points | Card clears date and unit check, exceeds threshold | Reproduction of source vintage pending | Data owner | Verified newer vintage clears gate or regime is revalidated |
| 0–5% direct MSFT paper sleeve | Set exposure bound | Portfolio overlay | Capstone policy, synthetic stress | NAV, SPGM funds direct allocation | At $190, SGOV 60%, SPGM 35%, MSFT 5% | Net 6.73%, risk 6.15%, weights tie | Portfolio reviewer | Mandate, total look-through or systematic risk fails |
| Revise before decision use | Governance ask | Integration | Dec 8 review | Paper-only demonstration | Additional data and review gates | Date and window independently block release | Committee chair | Verified refresh, look-through, measured covariance, independent cold review |

[Data sources and assumptions](data-provenance.md). Output and memo agree on the dates, case, and committee action. The table assigns functional roles for the exercise.

## Interface audit

| Interface | Expected contract | Actual | Failure consequence | Repair or qualification |
| --- | --- | --- | --- | --- |
| Filing to issuer | MSFT, USD millions, June 30 statements, USD per diluted share out, five annual flows, FY26 diluted share denominator | Project 1 referenced snapshot and forecast | Mixing millions and shares distorts value | Retain source/version anchors and articulation checks |
| Issuer to direct sleeve | MSFT common close, USD/share, unadjusted, dated, base-case DCF with margin, fraction of NAV | September 9 historical quote and DCF feed a 5% direct NAV gate | Stale or adjusted quote may wrongly activate trade; a 5-point weight can be mistaken for 5 times NAV | Explicit units, threshold, and 0–5% sleeve. December remains deferred |
| ETF estimates to optimizer | Four named ETFs, monthly adjusted closes transformed to annual decimal estimates, common September cutoff, immutable windows | Post-cutoff vendor snapshot used to derive 59 and 36 returns; raw prices excluded | Corporate-action look-ahead or mixed availability could masquerade as confirmation | Qualified replay only. Obtain independently reproducible as-of inputs before use |
| Rate card to governance | Daily DGS10 annual percent, observation precedes vintage, distinct from WACC | September archived card with 5.26 expressed in percent units | Confusing percent with decimals can misread regime | Validate contract and confirm vintage at refresh |
| Portfolio to committee | Long-only NAV weights sum to 100%, annual arithmetic return net of one-way cost, model version disclosed | Base and stress both tie. MSFT ETF look-through unavailable | Direct exposure understates total issuer risk | Quantify overlap and covariance before a vote |

The highest-risk interface issue is the cutoff. Separate September inputs can agree on a historical paper action while sharing the same inability to support a December trade. A second issue is the return basis. DCF discount-to-value does not enter the annual expected-return calculation.

## Engineering changed-input test

This AI-assisted engineering case is separate from the student's Locked Changed-Input Record and Fresh Case. Expected direction before execution: lowering only the archived quote to $190 should leave FCFF valuation unchanged, open the issuer entry gate, move five NAV points from SPGM to MSFT, increase modeled annual risk, and preserve the December deferral.

Execute `python3 run.py` then `python3 run.py --case-price 190`. The archived output and synthetic output are preserved [before](../outputs/visible-output.md) and [after](../outputs/engineering-stress.md). The $230.21 base was invariant. Direct weight increased from 0% to 5%. The risk estimate increased from 6.02% to 6.15%. The one-way turnover cost increased by one basis point of NAV, so net return went from 6.74% to 6.73%. A separate arithmetic calculation verified the added variance `(0.05 × 0.25)^2` and charge `0.05 × 20 bps`. The archived and changed cases preserve the same December capital action.

**AI contradiction check.** Codex suggested testing whether a passing valuation gate could be mistaken for approval using stale inputs. The engineering test changes the issuer gate and paper allocation while the current action and system disposition stay fixed. The analyst still needs to independently challenge the freshness rule and verify the dated source inputs.

## Failure budget

| Priority | Failure mode | Evidence / uncertainty | Decision impact | Decisive test | Response / owner |
| --- | --- | --- | --- | --- | --- |
| 1 | Mixed cutoffs or revised data | Sep 9 issuer, Sep 30 replay, vendor capture in October | Could reverse December abstention or create false entry | Rebuild from verified common-cutoff inputs and reproduce ALFRED vintage | Maintain deferral / data owner |
| 2 | Issuer value or issuer exposure understated | Terminal PV is 81.0% of EV. ETF look-through and MSFT covariance are unverified | Could reverse the sleeve decision or breach the intended risk budget | Re-run capex, lease and WACC stresses, then compute total direct and indirect issuer exposure with tested covariance | Suspend sleeve approval / issuer and portfolio reviewers |
| 3 | Portfolio weights unstable across windows | 25-point move versus a 20-point gate | Could reverse system approval or invalidate the funding reference | Reestimate multiple pre-specified windows on point-in-time returns and rerun feasibility and stability checks | Keep paper-only status / portfolio reviewer |

## AI component and guardrails

[ai_review.py](../ai_review.py) renders AI-selected evidence IDs using deterministic text produced from the executed result. Codex selected disposition, freshness and stability in the [frozen response](../data/ai-selection.json) because they address the system ask, the current capital block and its instability evidence. This is a presentation tool. Quotes, calculations, and trade gates come from the finance pipeline. Run `python3 ai_review.py --prompt` for model input and `python3 ai_review.py --selection PATH` to check the response. The no-account replay uses the frozen selection.

Accepted the three supported IDs after checking the rendered numbers and decision against the executed report. Intentionally invalid AI response fixtures added a trade instruction, duplicated evidence, changed the JSON shape, and returned free prose. All were rejected. The deterministic report remains available on failure. A human must still choose whether the selected emphasis is suitable. No private prompt history is included.

## Cold-run record

Clean-copy rehearsal on the build machine, Darwin 26.6.2 arm64, Python 3.13.1. Copied project files to a temporary directory without Git state, bytecode, or generated outputs. With a minimal environment, ran the README commands `python3 run.py` and `python3 ai_review.py` in **0.081 seconds** combined. First failure: none. Response: compared the visible Markdown and JSON byte-for-byte to the original run. Visible output: `outputs/visible-output.md`. AI evidence appeared in the terminal. Independent reviewer and second-machine result pending.

## Student-owned and submission evidence

- **Locked Changed-Input Record (student-owned, AI-closed template):** Preserve your own AI-closed timestamp, starting commit, single input and old/new values, directional and decision predictions, subsequent execution, before/after output, and diagnosis. The engineering case above does not count for this requirement.
  - **AI-closed timestamp:** `2026-12-1 2:00pm EST`
  - **Starting commit:** `16bcc9d`
  - **Single input changed (old → new):** `wacc in data/model_inputs.json: .095 → .12`
  - **Pre-execution directional & decision prediction:** `I expect the DCF valuation to decrease as well as the portfolio weight. Required return will increase. If this were the case I would likely decide to defer. `
  - **Command executed:** `cd /Users/joshclawson/Projects/FIN43900-Capstone && python3 run.py`
  - **Before → after output:** `Base DCF $230.21->$160.15, Direct sleeve entry trigger $195.68->$136.12, valuation range unchanged, Gate and etf unchanged`
  - **Diagnosis:** `DCF and entry trigger were lowered because raising wacc discounts all future cash flows more heavily. This cuts both the enterprise value as well as into any returns on the 15% discounted price. Terminal share value dropped due to the terminal cash flows are divided by a larger denominator so the terminal present value shrinks a lot faster than the 5 year cash flows. The valuation range stayed the same because the scenarios pull from driver bounds not base drivers. Portfolio weight didnt change and neither did require return because the lower entry gate was still failed and the weights stayed the same with 0% MSFT and 60% SGOV / 40% SPGM`
- Fresh Case and no-AI defense remain student-owned. Keep Editions A and B for personal comparison. Record the three actual videos and reconcile corrected captions and text transcripts against the memo and output.
- Local files and local rehearsal are available. Repository host access, raw-source redistribution clearance for anything added later, independent cold run, video playback, manifest freeze, and Brightspace receipt remain open. Confirm the assignment header and manifest template before final submission.

## Revision follow-up

With identical archived estimates, finer grids reduced the maximum weight move from 25 points to 22.5 points at 2.5-point spacing and 23 points at 1-point spacing. Each exceeds 20 points. See the [grid results](../outputs/grid-sensitivity.md). This isolates discretization from estimation-window choice; it does not establish a market regime change.

The [common-cutoff revision](common-cutoff-revision.md) adds estimated MSFT covariance, direct optimization and the SPGM look-through cap. State Street reported 3.01% MSFT in SPGM for December 7. The revised code has fixture validation. A verified point-in-time return panel, refreshed issuer model, and live December ALFRED vintage run remain open. The archived finance recommendation and launch-post claims therefore remain tied to the September replay.
