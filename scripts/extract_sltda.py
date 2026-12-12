"""
Extract data from SLTDA monthly tourist arrival report PDFs.

Setup:   pip install pdfplumber pandas
Folder:  put all PDFs in data/raw/reports  (any file names); run from the repo root
Run:     python scripts/extract_sltda.py            -> writes CSVs to data/interim
Debug:   python scripts/extract_sltda.py --dump     -> also writes raw text per PDF to data/interim/text_dumps

Outputs (data/interim):
  monthly_table_raw.csv  every row of the "Monthly tourist arrivals" table in each report
  monthly_totals.csv     one clean row per report month (arrivals for that month)
  markets_raw.csv        country cards ("Arrivals: N / % Share: X") with their section label
  extraction_log.csv     per-file status -> check this first, fix failures manually
"""
import re
import sys
from pathlib import Path

import pandas as pd
import pdfplumber

REPORT_DIR = Path("data/raw/reports")
OUT_DIR = Path("data/interim")
DUMP_DIR = OUT_DIR / "text_dumps"

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
MONTH_NUM = {m: i + 1 for i, m in enumerate(MONTHS)}
MONTH_RE = "|".join(MONTHS)

# "Monthly Tourist Arrivals Report [-] October 2026" (also handles the common 'Tourits' typo)
TITLE_RE = re.compile(
    rf"Monthly\s+Tour\w+\s+Arrivals\s+Report\s*[–-]?\s*({MONTH_RE})\s+(20\d{{2}})", re.I)
# Table row: "October 42,026 109,199 159.8"  or  "November 212,906"  or  "September 158,971 158,557 (0.3)"
ROW_RE = re.compile(
    rf"^\s*({MONTH_RE})\s+([\d,]{{4,}})(?:\s+([\d,]{{4,}}))?(?:\s+(\(?-?[\d.]+\)?))?\s*$", re.I)
# "India Arrivals: 52,881 / % Share: 21.3"  (separator may be / or |)
CARD_RE = re.compile(
    r"([A-Z][A-Za-z .&'()\-]{1,40}?)\s*[\n ]\s*Arrivals\s*:\s*([\d,]+)\s*[/|]\s*%\s*Share\s*:\s*([\d.]+)")
SECTION_RE = re.compile(r"Top\s+(primary|potential)\s+markets|Top\s+ten\s+source\s+markets", re.I)


def to_int(s):
    return int(s.replace(",", "")) if s else None


def to_pct(s):
    if not s:
        return None
    neg = s.startswith("(") or s.startswith("-")
    val = float(re.sub(r"[()\-]", "", s))
    return -val if neg else val


def report_period(text, filename):
    m = TITLE_RE.search(text)
    if m:
        return m.group(1).capitalize(), int(m.group(2))
    m = re.search(rf"({MONTH_RE})\D{{0,6}}(20\d{{2}})", filename, re.I)
    return (m.group(1).capitalize(), int(m.group(2))) if m else (None, None)


def parse_monthly_rows(text):
    rows = []
    for line in text.splitlines():
        m = ROW_RE.match(line)
        if m:
            rows.append({"row_month": m.group(1).capitalize(),
                         "first_value": to_int(m.group(2)),
                         "second_value": to_int(m.group(3)),
                         "pct_change": to_pct(m.group(4))})
        elif re.match(r"^\s*TOTAL\s", line, re.I):
            nums = re.findall(r"[\d,]{5,}", line)
            if nums:
                rows.append({"row_month": "TOTAL",
                             "first_value": to_int(nums[0]),
                             "second_value": to_int(nums[1]) if len(nums) > 1 else None,
                             "pct_change": None})
    return rows


def parse_markets(text):
    results = []
    heads = [(m.start(), m.group(0).strip().lower()) for m in SECTION_RE.finditer(text)]
    for m in CARD_RE.finditer(text):
        label = "unlabelled"
        for pos, name in heads:  # last heading that appears before this card
            if pos <= m.start():
                label = name
        results.append({"section": label,
                        "country": m.group(1).strip(),
                        "arrivals": to_int(m.group(2)),
                        "share_pct": float(m.group(3))})
    return results


def table_fallback(pdf):
    """If text parsing finds no month rows, try pdfplumber's table detection."""
    rows = []
    for page in pdf.pages[:4]:
        for table in page.extract_tables():
            for r in table:
                cells = [c.strip() for c in r if c and c.strip()]
                if cells and cells[0].capitalize() in MONTHS and len(cells) >= 2:
                    nums = [to_int(c) for c in cells[1:] if re.fullmatch(r"[\d,]{4,}", c)]
                    if nums:
                        rows.append({"row_month": cells[0].capitalize(),
                                     "first_value": nums[0],
                                     "second_value": nums[1] if len(nums) > 1 else None,
                                     "pct_change": None})
    return rows


def main(dump=False):
    OUT_DIR.mkdir(exist_ok=True)
    if dump:
        DUMP_DIR.mkdir(parents=True, exist_ok=True)
    pdfs = sorted(REPORT_DIR.glob("*.pdf"))
    if not pdfs:
        sys.exit(f"No PDFs found in {REPORT_DIR.resolve()}")

    monthly, markets, log = [], [], []
    for path in pdfs:
        try:
            with pdfplumber.open(path) as pdf:
                text = "\n".join((p.extract_text() or "") for p in pdf.pages)
                month, year = report_period(text, path.name)
                rows = parse_monthly_rows(text)
                used_fallback = False
                if not any(r["row_month"] != "TOTAL" for r in rows):
                    rows, used_fallback = table_fallback(pdf), True
                cards = parse_markets(text)
            if dump:
                (DUMP_DIR / f"{path.stem}.txt").write_text(text, encoding="utf-8")
            for r in rows:
                monthly.append({"source_file": path.name, "report_month": month,
                                "report_year": year, **r})
            for c in cards:
                markets.append({"source_file": path.name, "report_month": month,
                                "report_year": year, **c})
            n_rows = sum(r["row_month"] != "TOTAL" for r in rows)
            status = "OK" if (month and n_rows >= 1 and cards) else "CHECK"
            log.append({"file": path.name, "period": f"{month} {year}", "status": status,
                        "month_rows": n_rows, "market_cards": len(cards),
                        "table_fallback": used_fallback})
        except Exception as e:  # keep going, report the failure
            log.append({"file": path.name, "period": None, "status": f"ERROR: {e}",
                        "month_rows": 0, "market_cards": 0, "table_fallback": False})

    mdf = pd.DataFrame(monthly)
    mdf.to_csv(OUT_DIR / "monthly_table_raw.csv", index=False)
    pd.DataFrame(markets).to_csv(OUT_DIR / "markets_raw.csv", index=False)
    pd.DataFrame(log).to_csv(OUT_DIR / "extraction_log.csv", index=False)

    # Clean totals: the report's own month, current-year column.
    # Table layout is [month | previous year | current year | % change], so
    # second_value = report year, first_value = previous year (used for cross-checks).
    if not mdf.empty:
        own = mdf[mdf["row_month"] == mdf["report_month"]].copy()
        own["arrivals"] = own["second_value"].fillna(own["first_value"])
        own["prev_year_arrivals"] = own["first_value"].where(own["second_value"].notna())
        own["date"] = pd.to_datetime(
            own["report_year"].astype(str) + "-" + own["report_month"].map(MONTH_NUM).astype(str) + "-01",
            errors="coerce")
        cols = ["date", "report_year", "report_month", "arrivals", "prev_year_arrivals", "source_file"]
        own[cols].sort_values("date").to_csv(OUT_DIR / "monthly_totals.csv", index=False)

    lg = pd.DataFrame(log)
    print(lg["status"].value_counts().to_string())
    print(f"\nWrote CSVs to {OUT_DIR.resolve()}. Open extraction_log.csv and review every CHECK/ERROR row.")


if __name__ == "__main__":
    main(dump="--dump" in sys.argv)
