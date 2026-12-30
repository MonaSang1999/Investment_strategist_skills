# notes.txt

Plain text. No quoting or escaping: write quote marks and commas freely. Do not use `|` inside a sentence.
`T` means `English | 中文`. A row is several T cells joined by ` || `. One row per line. Keep cells short.

```
[sum.title]
Tech absorbs higher yields | 科技股消化高利率
[sum.developments]
Truce extended | 贸易休战延长 || Lowers tariff risk | 降低关税风险 || HK equities up | 港股上涨 || High | 高
```

One T each: `sum.title macro.title eq.title fi.title fx.title cmd.title cross.title cap.title risk.title
sum.bottom_line sum.priority sum.narrative_change sum.confirm_diverge sum.decisions eq.take fi.take cmd.text cross.regime cross.take risk.watch sources gaps`

Row blocks (cells per row):
- `sum.developments`: 3-5 rows: development || why || market impact || priority
- `macro.answers`: 5 rows of one cell (global growth, inflation, central banks, liquidity, US/China cycles)
- `fx.currencies`: 4 rows (EUR, JPY, GBP, CNY): driver || signal
- `fx.cny_test`: 5 rows (rates, growth, inflation, flows, sentiment/policy): direction || evidence
- `cross.scorecard`: 4 rows (global growth, inflation, China credit, risk appetite): for || against || read
- `cross.scenarios`: 3 rows (bull, base, bear; probability in the trigger): trigger || assets
- `cap.rows`: 5 rows (ECM, pipeline, DCM, M&A/SOE, sectors): update || so what
- `views.rows`: 6 rows (UST 10Y, CGB 10Y, USD/CNY, gold, oil, A-shares): view || horizon and conviction || because || wrong if
- `risk.calendar`: date || event || region || why || High/Medium/Low

Other blocks:
- `[cross.chains]`: `chain number | y, p or n | English detail | 中文`. Links for chains 1-5: 5, 4, 3, 4, 4

Numbers the fetch cannot get (optional; leave out what you did not find):
- `[quotes]`: `key | value | previous or - | YYYY-MM-DD | source`. Keys: russell dxy eurusd usdjpy gbpusd audusd
  usdkrw. A quote also overrides a fetched series with the same key.
- `[eq.us_sectors]` `[ficn.credit_spreads]`: `source: name`, then `English | 中文 | number`
- `[macro.activity]`: `source:`, then `English | 中文 | prior | latest`
- `[ficn.credit_curve]`: `source:`, `labels: 1Y, 3Y`, then `English | 中文 | 1.4, 1.6`
- `[cap.ipo]`: `source:`, `a: English | 中文`, `b: English | 中文`, then `English | 中文 | a value | b value`

Example rows (copy the shape exactly):
```
[sum.developments]
Truce extended | 贸易休战延长 || Lowers tariff risk | 降低关税风险 || HK equities up | 港股上涨 || High | 高
[risk.calendar]
Dec 31 | 12月31日 || China PMI | 中国PMI || China | 中国 || Tests demand | 检验需求 || High | 高
[cross.chains]
1 | y | Core PCE 3.4% | 核心PCE 3.4%
```

## Equity and fixed income blocks

- `fi.title`, `fi.take`, `eq.southbound`, `eq.change`, `eq.sources`: one T each
- `eq.a_sentiment`: 3 rows (turnover, up/down counts, margin balance): latest || compared with || read
- `eq.us_sentiment`: 2 rows (CNN Fear and Greed, AAII): latest || compared with || read
- `eq.etf_flows`: about 8 rows: ETF group || net flow with unit || period. Include all ETFs, equity, broad index,
  sector and theme, then the largest theme inflows and outflows.
- `[eq.us_sectors]` (optional, under numbers): `source:`, then `English | 中文 | percent`
