"""Estimate prompt costs offline or use token counts from a usage report."""
import argparse
import json
import re
import sys
from decimal import Decimal, localcontext
from pathlib import Path


def rate(value):
    if not re.fullmatch(r"[0-9]{1,8}(?:\.[0-9]{1,10})?", value):
        raise argparse.ArgumentTypeError("Use a nonnegative decimal with up to 10 places")
    return Decimal(value)


def count(value):
    number = int(value)
    if not 0 <= number <= 10**12:
        raise argparse.ArgumentTypeError("Expected 0 to 1 trillion tokens")
    return number


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--file", help="UTF-8 prompt file or - for stdin")
    source.add_argument("--input", type=count, help="known input token count")
    parser.add_argument("--output", type=count, default=0, help="output tokens")
    parser.add_argument("--input-rate", type=rate, help="USD per million input tokens")
    parser.add_argument("--output-rate", type=rate, help="USD per million output tokens")
    parser.add_argument("--budget", type=rate, help="USD limit, exit 1 if exceeded")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    priced = args.input_rate is not None
    if priced != (args.output_rate is not None) or (args.budget is not None and not priced):
        parser.error("Provide both rates for cost or budget checks")
    tokens = args.input
    if args.file is not None:
        try:
            data = sys.stdin.buffer.read() if args.file == "-" else Path(args.file).read_bytes()
            tokens = (len(data.decode("utf-8-sig")) + 3) // 4
        except (OSError, UnicodeError):
            parser.error("Cannot read UTF-8 prompt")
    report = dict(estimated=args.file is not None, input_tokens=tokens,
                  output_tokens=args.output, total_tokens=tokens + args.output)
    if priced:
        with localcontext() as context:
            context.prec = 48
            cost = (tokens * args.input_rate + args.output * args.output_rate) / 1_000_000
        report["cost_usd"] = format(cost, "f")
        if args.budget is not None:
            report["over_budget"] = cost > args.budget
    if args.json:
        print(json.dumps(report))
    else:
        for key, value in report.items():
            print(f"{key.replace('_', ' ').capitalize()}: {value}")
    return int(report.get("over_budget", False))


if __name__ == "__main__":
    sys.exit(main())
