import argparse

from .scraper import scrape_listings, write_csv


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="Scrape Avito daily rentals (посуточно) for a city.")
	parser.add_argument("--city", default="volgograd", help="City slug on Avito, e.g., volgograd")
	parser.add_argument("--max-pages", type=int, default=3, help="Max number of pages to crawl")
	parser.add_argument("--delay", type=float, default=1.5, help="Delay between requests in seconds")
	parser.add_argument("--output", default="avito_listings.csv", help="Path to output CSV file")
	return parser.parse_args()


def main() -> None:
	args = parse_args()
	rows = scrape_listings(city_slug=args.city, max_pages=args.max_pages, delay_seconds=args.delay)
	write_csv(rows, args.output)
	print(f"Saved {len(rows)} rows to {args.output}")


if __name__ == "__main__":
	main()
