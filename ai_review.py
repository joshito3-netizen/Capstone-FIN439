"""Render evidence approved by the finance engine, in an AI-selected order."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def evidence(result):
    return {
        "freshness": f"The issuer price is dated {result['issuer_date']} and the ETF replay is dated "
                     f"{result['replay_date']}. {result['current_action']}.",
        "valuation": f"The archived quote was ${result['price']:.2f} and the base DCF was "
                     f"${result['base_value']:.2f} per share.",
        "stability": f"The latest-36-return window changed the largest ETF weight by "
                     f"{result['window_change']:.0%} of NAV.",
        "disposition": f"System recommendation: {result['system_disposition']}.",
    }


def render_selection(raw, bank):
    selection = json.loads(raw)
    if (
        not isinstance(selection, list)
        or len(selection) != 3
        or any(not isinstance(item, str) or item not in bank for item in selection)
        or len(set(selection)) != 3
        or not {"freshness", "disposition"}.issubset(selection)
    ):
        raise ValueError("Choose three distinct evidence IDs including freshness and disposition.")
    return "\n".join(f"- {bank[item]}" for item in selection)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--prompt", action="store_true", help="Print input for a conversational model")
    modes.add_argument("--selection", type=Path, help="Validate and render model JSON")
    args = parser.parse_args()
    result = json.loads((ROOT / "outputs" / "visible-output.json").read_text())
    bank = evidence(result)
    if args.prompt:
        print("For a committee deciding whether to fund the system, select and order three evidence IDs.")
        print("Include freshness and disposition. Return only a JSON array of IDs.")
        print(json.dumps(bank, indent=2))
        return
    response = args.selection or ROOT / "data" / "ai-selection.json"
    try:
        print(render_selection(response.read_text(), bank))
    except (ValueError, OSError) as error:
        parser.exit(2, f"AI brief withheld. Use outputs/visible-output.md. {error}\n")


if __name__ == "__main__":
    main()
