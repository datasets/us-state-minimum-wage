The federal minimum wage has been $7.25 an hour since July 2009, but most states have moved on. On 1 January 2026, 30 states and Washington DC set a higher minimum wage, against 2 states in 1975, and 17 states and DC paid $15 or more. This dataset gives the minimum wage in force in every state and DC on 1 January of each year from 1975 to 2026, with the federal rate and values in 2026 dollars.

## What stands out

- **The federal minimum is worth less than at any time since 1975, where this series starts.** In 2026 dollars it was $13.81 in 1979 and $10.88 in 2010; inflation has since cut the unchanged $7.25 by a third.
- **States have taken over.** The number of states (and DC) above the federal rate rose from 2 in 1975 to 17 in 1990, 15 in 2010 and 31 in 2026. The count falls whenever the federal rate catches up: it peaked at 33 in 2008, then fell to 15 in 2010 after the federal rate rose to $7.25. The median minimum wage across the states and DC is now $11.85.
- **The highest are DC ($17.95), Washington ($17.13), Connecticut ($16.94) and California ($16.90).**
- **20 states still pay the federal $7.25**, mostly in the South and Midwest, among them Texas, North Carolina, Georgia and Indiana. Georgia and Wyoming have state minimums of $5.15, but the federal rate applies to most jobs there.

## Data

- `data/summary.csv`: one row per year, 1975 to 2026: the federal minimum wage (and in 2026 dollars), how many states and DC were above it, and the median and highest state minimum.
- `data/state-minimum-wage.csv`: one row per state (and DC) and year (2,652 rows): the minimum wage in force on 1 January, the federal rate, whether the state was above it, the value in 2026 dollars, and the source.

The minimum wage here is the higher of the state's general rate and the federal rate, as it applies to most workers. Where a state sets different rates by employer size, this is the rate for the largest employers; Nevada's is its higher rate (for jobs without health benefits, while it had two tiers, to mid-2024); Oregon's is its standard rate (Portland's was $16.30 in 2026); New York's is the rate outside New York City and its suburbs ($17 there in 2026, against $16 elsewhere); city and county minimums, tipped wages and youth rates are left out. Rates that rose during a year appear the following January: Alaska ($14), Florida ($15), Oregon ($15.55) and DC ($18.40) all went up later in 2026, which takes the states at $15 or more to 18. Values in 2026 dollars use the January consumer price index (CPI-U) of each year.

1975-2022 come from Vaghul and Zipperer's monthly series (the January value); 2023-2026 from the Department of Labor's state minimum wage page in its 1 January edition of each year, as archived by the Internet Archive. The two agree for every state on 1 January 2022, the one year both cover.

## Source and licence

Kavya Vaghul and Ben Zipperer, [Historical State and Sub-state Minimum Wages](https://github.com/benzipperer/historicalminwage), v1.4.0, Washington Center for Equitable Growth, released under CC0. US Department of Labor, Wage and Hour Division, [State Minimum Wage Laws](https://www.dol.gov/agencies/whd/minimum-wage/state), 1 January editions of 2022 to 2026 (Internet Archive copies in `archive/`), a US federal work in the public domain. Consumer prices: US Bureau of Labor Statistics CPI-U, as published in [/core/us-federal-minimum-wage-history-real](https://datahub.io/core/us-federal-minimum-wage-history-real). The package is released under CC0. Please credit Vaghul and Zipperer and the US Department of Labor.

## Upkeep

Frozen snapshot, built on 19 December 2026. Each January the Department of Labor updates its page with the new rates; adding a year means archiving that edition and adding it to `scripts/build.py`. The source files are in `archive/`; `python3 scripts/build.py` rebuilds both CSVs (it needs openpyxl).
