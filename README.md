# TokenLite

Estimate a prompt before sending it, or calculate the cost of a completed request from its token counts. Everything runs offline in Python 3.10+ using the standard library.

## Quick start

Download the source, extract it and open a terminal in the project folder. On Windows you can use `py` in place of `python`.

```sh
python tokenlite.py --file README.md
python tokenlite.py --input 1000 --output 500 --input-rate 2 --output-rate 8 --budget 0.01 --json
```

The second example uses fictional prices in USD per million tokens. The input costs $0.002 and the output costs $0.004. The total of $0.006 fits the $0.01 budget.

## Choose a counting method

- `--input N` uses the count you supply. Add `--output N` for generated tokens, which default to zero.
- `--file PATH` reads UTF-8 text. Use `--file -` for piped input. It divides the Unicode character count by four and rounds up. Code, emoji and non-English text can differ substantially from model tokenization.
- Provide both rates or omit both. Use decimal prices with up to ten fractional digits. The calculation excludes caching discounts, tools and other fees.

## Automation

Use `--json` for numeric counts, an estimated flag for the input, a decimal string for cost when priced, and an over_budget flag when a limit is supplied. Exit codes are 0 for success, 1 for exceeding the limit and 2 for invalid input. A budget check is local and cannot enforce provider spending limits.

Run `python -m unittest -v` to test. See [Contributing](CONTRIBUTING.md) and the [MIT license](LICENSE).
