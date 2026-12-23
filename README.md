# benchmark-return-align

Audit comparable portfolio and benchmark return periods without dropping unmatched dates silently.

This zero-dependency Python tool is designed for analysts, data engineers, and developers working with explicit, local finance data. It makes no network calls, does not place orders, and is not investment, legal or tax advice.

## Quick start

Python 3.10+; no package installation required.

```sh
git clone https://github.com/1samyak/benchmark-return-align.git
cd benchmark-return-align
python benchmark_align.py example.json
python -m unittest -v
```

Use `-` to read JSON from stdin. Successful output is JSON; malformed or unsupported input returns exit status 2 and a diagnostic to stderr. Decimal results are represented as strings to avoid float rounding.

## Input and output

```json
{
  "portfolio": [
    {
      "start": "2026-01-01",
      "end": "2026-02-01",
      "return": "0.02"
    },
    {
      "start": "2026-02-01",
      "end": "2026-03-01",
      "return": "-0.01"
    }
  ],
  "benchmark": [
    {
      "start": "2026-01-01",
      "end": "2026-02-01",
      "return": "0.01"
    },
    {
      "start": "2026-02-01",
      "end": "2026-03-01",
      "return": "0.00"
    },
    {
      "start": "2026-03-01",
      "end": "2026-04-01",
      "return": "0.03"
    }
  ]
}
```

The included [example output](example-output.json) is generated from this synthetic fixture.

Provide decimal fractional period returns (e.g. 0.02 for 2%), each with exact start/end calendar dates. Returns must already be comparable: same currency, same valuation boundaries, consistent dividends and fees, and portfolio returns adjusted for external cash flows. The tool refuses overlapping and duplicate periods. It never estimates a missing period. Matched contiguous segments compound returns independently; unmatched periods are explicitly reported, so gaps cannot silently inflate comparisons. Active return difference is portfolio minus benchmark return, while relative wealth return divides gross return factors. No annualization.

## License

MIT. See [LICENSE](LICENSE).
