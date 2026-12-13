# Regression CSV fixtures

This directory contains deterministic CSV fixtures for examples and regression
tests. Every file whose name ends in `_synthetic.csv` contains invented data and
marks each row with `is_synthetic=true`.

## Fixtures

| File | Rows | Intended checks |
| --- | ---: | --- |
| `revenue_monthly_synthetic.csv` | 24 | Monthly revenue components, totals, customers, and churn |
| `population_statistics_synthetic.csv` | 32 | Four fictional regions over eight years |
| `weather_observations_synthetic.csv` | 90 | Three fictional stations over 30 days |
| `visa_stock_prices_synthetic.csv` | 260 | Synthetic weekday OHLCV series with 50- and 200-day moving averages |

`demo_sales.csv` is the smaller end-to-end demo input used by
`examples/full_local_demo.py`.

## Stable reference values

The regression tests intentionally pin these values:

- Revenue grand total: `4,893,900 EUR`.
- Total fictional population in 2025: `27,443,368`.
- Total precipitation: `318.5 mm`.
- Final synthetic Visa row: `2025-12-31`, close `293.35 USD`,
  SMA50 `292.9594`, and SMA200 `279.1324`.

The stock fixture uses `V` only as a familiar analysis scenario. It is not real
Visa market data, does not follow an exchange holiday calendar, and must not be
used for financial decisions. Dates include weekdays only. `sma_50` and
`sma_200` are simple arithmetic means of the current and preceding 49 or 199
`close_usd` observations; cells remain empty until a complete window exists.

## Exact scalar measurement fixtures

`exact_measurements_synthetic.json` contains eight invented cases, each marked
`is_synthetic: true`. Stable references include `−15 °C = 5 °F` at `258.15 K`,
`−25 °C = −13 °F` at `248.15 K`, and `7.3 km/h` at `73/36 m/s`. Three
cases pin exact equality alongside distinct business facts. Use
`examples/exact_measurements.py` to verify both numerical presentations offline.

`exact_measurements_holdout_synthetic.json` contains eight separate cases for
evaluating a fixed instruction. Four pairs describe the same fact, three have
equal values but differ by product reference, bound, or operating context, and
one pairs `1.25 m/s` with `4.51 km/h` (`451/360 m/s`) in the same context. The
`axis` and `expected_*` fields are evaluation annotations. The probe uses the
quoted facts and the numerical comparison as model input.

`exact_measurements_transfer_synthetic.json` contains eight new cases for
evaluating a general rule about full product references and load conditions.
It includes a one-letter reference change, partial versus nominal load,
equivalent load descriptions, bounds in different units, and a comparison
of `323.25 K` with `323.15 K` in the same context. Four pairs describe the
same fact.
