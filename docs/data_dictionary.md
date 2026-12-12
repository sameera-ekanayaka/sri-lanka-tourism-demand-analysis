# Data Dictionary

_Update this file as the schema is finalized._

## monthly_totals
One row per month.

| Column | Type | Description |
|---|---|---|
| date | date | First day of the month (YYYY-MM-01) |
| year | integer | Calendar year |
| month | integer | Month number (1–12) |
| arrivals | integer | International tourist arrivals in that month |
| prev_year_arrivals | integer | Same month previous year as stated in the report (used for validation) |
| source_file | text | Name of the PDF the value came from |

## market_arrivals
One row per country per month per report section.

| Column | Type | Description |
|---|---|---|
| date | date | First day of the report month |
| country | text | Standardized country name |
| arrivals | integer | Arrivals from that country in the month |
| share_pct | real | Share of total arrivals for the month, as stated in the report |
| section | text | Report section (top primary markets, top potential markets, top ten source markets) |
| source_file | text | Name of the PDF the value came from |

## Cleaning decisions
_Log every decision here (country name standardization, manual corrections, excluded rows)._

| Date | Decision | Reason |
|---|---|---|
| | | |
