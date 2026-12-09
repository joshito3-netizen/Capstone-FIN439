# Integrated finance capstone — Microsoft and ETF allocation

AI announcement. OpenAI Codex assisted development, testing, and drafting. The AI review selects and orders verified evidence for human review. Education, not investment advice.

**December 8 committee action:** Defer new capital and keep direct MSFT at 0%. **System decision:** Revise before decision use. This is a historical replay for a hypothetical long-only committee with no direct Microsoft position.

## Run from a clean copy

Use Python 3.10 or later. The replay uses the standard library, with no dependencies, network calls, or credentials. Open a terminal at the repository root and run:

```bash
python3 run.py
python3 ai_review.py
```

Open [the visible executed output](outputs/visible-output.md) for the assumptions, dates, and recommendation. The AI brief prints to the terminal. To reproduce the AI-assisted workflow, run `python3 ai_review.py --prompt`, paste the printed public-data prompt into a permitted conversational model, and save its JSON-array response to a local file. Run `python3 ai_review.py --selection /path/to/response.json`. The included frozen response supports a credential-free review.

## Files and evidence

- [Issuer engine](issuer.py) reuses the Project 1 five-year FCFF DCF, enterprise-to-equity bridge, and downside/base/upside scenarios.
- [Portfolio engine](portfolio.py) reuses the Project 2 low-volatility grid search and mandate. It reads derived inputs via [the integration](run.py). The direct MSFT sleeve draws from SPGM only when the issuer valuation gate passes and the paper allocation remains feasible.
- [Committee memo](docs/decision-memo.md) and [validation and AI use](docs/validation-and-ai-use.md) document the decision and evidence.
- [Data provenance](docs/data-provenance.md) links sources and describes the replay dates, assumptions, and known limitations.
- [Submission checklist](docs/submission/project-submission-manifest.csv), [recording notes](docs/submission/video-recording-notes.md), and [launch post draft](docs/submission/launch-post-draft.md) are grouped in `docs/submission/`. Manifest paths are relative to the repository root.

The September quote, portfolio window and rate observation have different dates. The system reports them explicitly. December use requires a refreshed common cutoff, verified estimates, ETF look-through, and a tested MSFT risk estimate. There is no automatic adoption or execution.

## Decision-use revision

The [common-cutoff revision](docs/common-cutoff-revision.md) documents the verified SPGM holding, source requirements and run command for the five-asset optimizer. The archived replay above remains the submission reference until a complete verified packet is available. The [archived grid comparison](outputs/grid-sensitivity.md) shows that the stability breach persists at 2.5- and 1-point resolutions.

Run `python3 -m unittest -v` for automated checks.
