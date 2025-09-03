# Avito Daily Rentals Scraper (Volgograd)

A simple Python scraper that collects daily rental (посуточно) listings in the city of Volgograd from Avito and exports them to CSV.

## Setup

1. Ensure Python 3.9+
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

```bash
python -m avito_scraper.cli --city volgograd --max-pages 3 --output listings.csv
```

Arguments:
- `--city`: Avito city slug (default: `volgograd`).
- `--max-pages`: How many pages to crawl (default: 3).
- `--output`: CSV file path to write results (default: `avito_listings.csv`).
- `--delay`: Delay between page requests in seconds (default: 1.5).

## Notes and limitations

- Uses BeautifulSoup with Python's built-in `html.parser` (no C build needed).
- Avito may change markup or block automated access. Use reasonable delays and do not overload the site.
- The scraper uses simple HTML parsing and may miss some fields if Avito changes HTML structure.
- Only publicly-available listing data is parsed from search result pages.
- Respect Avito's terms of service and robots.txt. This tool is for educational/demo purposes.
