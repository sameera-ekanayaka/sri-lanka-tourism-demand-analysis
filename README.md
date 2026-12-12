# Sri Lanka Tourism Demand Analysis (2018–2026)

> **Status:** 🚧 In progress. Data collection and extraction stage. Findings will be added as each phase is completed.

An end-to-end data analysis of international tourist arrivals to Sri Lanka, built from public reports published by the Sri Lanka Tourism Development Authority (SLTDA). The project turns scattered monthly PDF reports into a clean dataset, analyzes market and seasonal trends, and ends with recommendations for a simulated client planning its 2027 marketing.

## Business context

**Simulated client:** a mid-size hotel group or tour operator in Sri Lanka planning its 2027 marketing and capacity.

**Business questions**
1. Which source markets are growing, stagnating, or declining?
2. How seasonal is demand, and when should capacity and promotions be planned?
3. How far has tourism recovered compared with the pre-COVID baseline (2018–2019)?
4. Which markets should be prioritized in 2027, and why?

**KPIs:** total monthly arrivals, year-on-year (YoY) growth %, market share by source country, seasonality index, share of the top-5 markets, recovery vs 2018–2019 baseline.

## Data

| Item | Detail |
|---|---|
| Source | SLTDA monthly tourist arrivals reports (public PDFs) |
| Coverage | 2018, 2019 (pre-COVID baseline); 2023–2026 (recovery and current period) |
| Granularity | Monthly totals; arrivals and share by source country; region and purpose of visit where available |
| Format | PDF reports, so tables must be extracted and standardized |

Full source list: [`docs/data_sources.md`](docs/data_sources.md). Column definitions: [`docs/data_dictionary.md`](docs/data_dictionary.md).

> **Note:** 2020–2022 are excluded from the main analysis because pandemic disruption makes them unrepresentative of normal demand.

## Approach

1. **Frame:** define the questions, stakeholders, and KPIs ([`docs/project_brief.md`](docs/project_brief.md)).
2. **Extract:** parse the PDFs with Python (`pdfplumber`) into raw CSVs; log every file that needs manual review.
3. **Clean and validate:** standardize country names, reconcile totals across reports, and document every decision.
4. **Store:** load into SQLite for analysis with SQL.
5. **Analyze:** YoY growth, market mix, seasonality, and recovery vs baseline (SQL and pandas).
6. **Visualize:** Power BI dashboard (overview, markets, seasonality).
7. **Recommend:** business requirements document, process map, and 2027 recommendations.

## Tools

Python (pandas, pdfplumber) · SQL (SQLite) · Power BI · draw.io (BPMN) · Git/GitHub

## Repository structure

```
├── README.md
├── requirements.txt
├── data/
│   ├── raw/reports/      # source PDFs (not committed; see docs/data_sources.md)
│   ├── interim/          # raw extracted CSVs and extraction log
│   └── processed/        # clean, validated datasets
├── docs/                 # project brief, data sources, data dictionary
├── scripts/              # extraction script
├── sql/                  # table design and analysis queries
├── notebooks/            # exploration and cleaning notebooks
├── dashboard/            # Power BI file and screenshots
└── deliverables/         # BRD, process maps, recommendation pack
```

## How to reproduce

```bash
git clone https://github.com/<your-username>/sri-lanka-tourism-demand-analysis.git
cd sri-lanka-tourism-demand-analysis
pip install -r requirements.txt

# 1. Download the reports listed in docs/data_sources.md into data/raw/reports/
# 2. Extract
python scripts/extract_sltda.py --dump
# 3. Review data/interim/extraction_log.csv, then continue with the notebooks and SQL
```

## Key findings

_To be completed after the analysis phase._

- Finding 1: _…_
- Finding 2: _…_
- Finding 3: _…_

## Recommendations

_To be completed._

## Limitations

- Source data are PDF reports, so extraction may contain errors; validation steps are documented in the repository.
- Country-level data covers the top and potential markets listed in each report, not every country.
- No revenue, occupancy, or spending data, so this is a demand analysis, not a revenue analysis.
- Four years of recovery-period data supports descriptive analysis and simple seasonal forecasting only.

## Progress

- [x] Repository created
- [ ] Reports collected (2018, 2019, 2023–2026)
- [ ] Data extracted and logged
- [ ] Data cleaned and validated
- [ ] SQL database and queries
- [ ] Exploratory analysis
- [ ] Power BI dashboard
- [ ] Business requirements document and process map
- [ ] Recommendations and final write-up

## Author

**Sameera Ekanayaka** · Undergraduate, B.Sc. (Hons) Management and Information Technology, University of Kelaniya
LinkedIn: https://www.linkedin.com/in/sameera-ekanayaka/ · Portfolio: _add link_ · Email: sameeraekanayaka882@gmail.com

## Data attribution

Source data © Sri Lanka Tourism Development Authority. This repository contains analysis code and derived datasets for educational and portfolio purposes.
