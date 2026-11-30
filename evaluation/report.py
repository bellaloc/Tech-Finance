"""Reproducible local evaluation report; no network access or data redistribution."""
import argparse
import hashlib
import json
from pathlib import Path

from evaluation.backtest import load_prices
from evaluation.walk_forward import walk_forward


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--source", required=True, help="Provider URL or synthetic fixture description")
    parser.add_argument("--symbol", required=True)
    parser.add_argument("--currency", required=True)
    parser.add_argument("--retrieved", required=True, help="Retrieval date")
    parser.add_argument("--adjustment", required=True, help="Price adjustment policy")
    parser.add_argument("--frequency", required=True)
    parser.add_argument("--synthetic", action="store_true")
    args = parser.parse_args()
    try:
        raw = args.csv.read_bytes()
        rows = load_prices(args.csv)
        result = walk_forward(rows)
        if raw != args.csv.read_bytes():
            raise ValueError("Input changed during evaluation")
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.error(str(exc))
    report = {
        "data_kind": "synthetic" if args.synthetic else "user-supplied; provenance not independently verified",
        "source": args.source, "symbol": args.symbol, "currency": args.currency,
        "retrieved": args.retrieved, "adjustment": args.adjustment,
        "frequency": args.frequency, "normalized_sha256": hashlib.sha256(raw).hexdigest(),
        "first_date": rows[0][0].isoformat(), "last_date": rows[-1][0].isoformat(),
        "observations": len(rows), "evaluation": result,
        "limitations": "One-step price errors, not returns or trading profitability. Do not tune on final test."
    }
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
