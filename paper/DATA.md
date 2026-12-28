# Data manifest

Source: World Bank, World Development Indicators. The broadband and mobile series originate with ITU. We accessed the [datasets/world-development-indicators mirror](https://github.com/datasets/world-development-indicators/tree/4ebec5a2273f531ba238a34dbe440394dc5a6c4b/indicators) at commit `4ebec5a2273f531ba238a34dbe440394dc5a6c4b`. Each source path is indicators/lowercase-code/data.csv. The downloader verifies [SHA-256 checksums](../research/checksums.txt) before use. Keep the raw bytes unchanged, including line endings.

| Code and metadata | Variable | Processing |
|---|---|---|
| [IT.NET.BBND.P2](https://data.worldbank.org/indicator/IT.NET.BBND.P2) | Fixed subscriptions per 100 people | Outcome, current level, growth features |
| [IT.CEL.SETS.P2](https://data.worldbank.org/indicator/IT.CEL.SETS.P2) | Mobile cellular subscriptions per 100 | Level |
| [NY.GDP.PCAP.CD](https://data.worldbank.org/indicator/NY.GDP.PCAP.CD) | GDP per person, current USD | Natural log of one plus value |
| [SP.URB.TOTL.IN.ZS](https://data.worldbank.org/indicator/SP.URB.TOTL.IN.ZS) | Urban population, percent | Level |
| [EG.ELC.ACCS.ZS](https://data.worldbank.org/indicator/EG.ELC.ACCS.ZS) | Electricity access, percent of population | Level |
| [SP.POP.TOTL](https://data.worldbank.org/indicator/SP.POP.TOTL) | Total population | Natural log of one plus value |

The [target series package](https://github.com/datasets/world-development-indicators/blob/4ebec5a2273f531ba238a34dbe440394dc5a6c4b/indicators/it.net.bbnd.p2/datapackage.json) specifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The ledgers contain filtered, aligned, rounded observations and newly calculated forecasts. Data providers do not endorse this analysis. Review individual indicator metadata and third-party rights before redistributing source files.

## Reading the results

- [Main](../results/main.csv), [lagged](../results/lagged.csv) and [transfer](../results/transfer.csv) use the same economy code and target year keys. The field date is the target year, bb is the previous level, target is the observation and weight is the share assigned to full in the blend. Predictions are in subscriptions per 100 people. The source may include territories with their own reporting codes.
- [Coverage](../results/coverage.csv) counts reporting and eligibility by target year. Its missing fields describe origin-year auxiliary inputs among eligible pairs. Economies without reported outcomes cannot be scored.
- [Metrics](../results/metrics.csv), [annual MAE](../results/annual.csv), [paired differences](../results/contrasts.csv), [ablation](../results/ablation.csv) and [largest absolute misses](../results/largest_errors.csv) support the manuscript. The latter includes signed error.
- [Data preparation](../research/data.py) records the aggregate exclusion list for this snapshot. Recheck membership and code changes before updating the pinned version. The label iso denotes a World Bank reporting code.

A mirror commit fixes bytes for replication. It does not identify historical release dates. For a real-time study, archive each vintage separately with retrieval and release dates and reconstruct the information available on each forecast date.
