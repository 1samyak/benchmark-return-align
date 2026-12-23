# Benchmark Return Align

Use this before comparing strategy performance with a benchmark. It checks that both series describe the same time intervals and keeps unmatched dates visible rather than merging on the nearest date.

## Example

```sh
python benchmark_align.py example.json
```

The [sample data](example.json) contains two portfolio periods and three benchmark periods. Two periods match exactly; their compounded returns are 0.98% and 1.00%. The extra March–April benchmark period appears in unmatched_benchmark, and fully_aligned is false.

See the full [expected result](example-output.json).

## Input rules

Supply portfolio and benchmark arrays. Each row has start, end and return (a decimal fraction, such as "0.02" for 2%). Dates are ISO calendar dates; each period must have start < end. Duplicate and overlapping periods, and returns below -100%, are invalid.

Matched contiguous segments compound separately. Active return difference is portfolio return minus benchmark return; relative wealth return divides their gross return factors, or returns null if the benchmark gross factor is zero. No period is filled, no annualization is performed.

Use returns that already have the same currency, valuation boundaries and fee/dividend convention. Portfolio returns should account for external cashflows before being passed here.

## Integration

```python
import json
from benchmark_align import analyze
with open("example.json") as f:
    result = analyze(json.load(f))
assert not result["fully_aligned"]
```

Python 3.10+, no dependencies. JSON from a file or stdin (-); Decimal outputs are strings. Exit 0 means a valid audit, not necessarily fully aligned; malformed input exits 2. This is a data-validation utility, not advice.

```sh
python -m unittest -v
```

Fixtures are synthetic. No network calls or order placement; not investment, legal or tax advice.

[MIT License](LICENSE).
