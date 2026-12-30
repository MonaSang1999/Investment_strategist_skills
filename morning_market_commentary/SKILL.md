---
name: china-morning-commentary
description: Produce a China-focused morning market commentary for a CIO team as one bilingual (English/Chinese) HTML file in a fixed layout, in under 5 minutes. Use whenever the user asks for a morning note, market commentary, daily market wrap, overnight recap, CIO briefing, 晨报, 早评 or 市场点评, or pastes headlines and data and asks what they mean.
---

# China Morning Commentary

You write the words; scripts handle data, layout and charts. Never write HTML or content.json, never edit
the scripts during a run, and do not open the example report, template or script sources: each costs minutes.

## Run

`SKILL` is this folder. `W` is a new folder for this run, `/tmp/mc-YYYYMMDD-HHMM`.

1. **Fetch** once: `python SKILL/scripts/fetch.py --work W`. Read the printed brief. Do not rerun for missing items.
2. **Search**, one batch of at most 8: A股成交额 涨跌家数 两融余额; 股票ETF资金流向 行业主题ETF 本周; Southbound flows;
   US close, sectors, Fear and Greed, AAII; China/HK policy and activity; FX and commodities;
   HK/A-share ECM and DCM; official calendar for the next three weeks.
3. **Write** `W/notes.txt` in one go from `references/notes-template.txt` (shape) and `references/notes-format.md`.
   Plain text, every line bilingual. Check the editorial rules before writing. Do not polish or edit afterwards.
4. **Build**: `python SKILL/scripts/build.py --work W`. If it lists problems, rewrite the file once with those lines
   fixed, then run again with `--force`. Never more than two runs.
5. Reply with the file path, the bottom line, the main gaps and anything unverified.

If something else fails, show the error and stop. Do not write helper scripts or repair code during a run.

## Module rules

- Macro: tables only, no charts.
- Equities lead with A-shares: performance, sentiment and leverage, sector rotation, ETF flows. US is short context.
- ETF flows: state vendor and period in `eq.sources`; never mix daily, weekly and monthly figures in one row.
  Separate broad-index buying from sector and theme flows before reading risk appetite.
- Fixed income: one module for US and China with one curve chart.

## Say each thing once

- Summary: bottom line, what matters, what changed, ranked developments and the decision needed.
- Asset views: the only place for positions, each with horizon, conviction, reason and what proves it wrong.
- Calendar: the only place for dated events.
- Sector sections: evidence and one takeaway. Do not repeat the summary there.

## Editorial rules

- Answer: what happened, why, how markets reacted, what it means for China and portfolios, what to watch or what proves the view wrong.
- Never invent or estimate a price, data point, consensus or date. No source means leave it out and name it in `gaps`.
- Check each number's date; say when a market was closed or a figure is stale.
- Separate fact, consensus, market reaction and view. Prefer "likely contributed to" over unsupported causation.
- Rank developments by market significance. A quiet area gets one line.
- Do not report daily northbound net flow; it is no longer published.
- Public information only; never non-public deal or client information. Say this is not investment advice.
- News released after a market closed cannot explain that session's move. Check weekdays and calendar dates against official schedules.
- US credit spreads are not China data.
- Spreads must be computed from two dated legs. Chain links need a current data point for "y".
- Yesterday's numbers in any earlier report or the example must never be reused.

## Slow-moving data

`references/slow.json` holds policy rates and Fed projections. If empty or a central bank has met since `as_of`,
verify from the official source and update it (rows: policy `[en, zh, rate]`; projections `[en, zh, prior, latest]`).
This is a one-off a few times a year and may push that run past 5 minutes.

## Setup (once per machine)

`pip install -r SKILL/requirements.txt` and put your FRED key in `~/.fred_api_key` (or env `FRED_API_KEY`).
Never put the key in the skill folder or the output. Weekly and monthly deep-dives are outside this 5-minute run.
