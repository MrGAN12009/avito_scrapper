import csv
import time
from dataclasses import dataclass, asdict
from typing import Iterable, List, Optional, Dict

import requests
from bs4 import BeautifulSoup


DEFAULT_HEADERS = {
	"User-Agent": (
		"Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
		"AppleWebKit/537.36 (KHTML, like Gecko) "
		"Chrome/124.0.0.0 Safari/537.36"
	),
	"Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
}


@dataclass
class Listing:
	id: str
	title: str
	url: str
	price: Optional[str]
	address: Optional[str]
	posted_at: Optional[str]
	params: Optional[str]


class AvitoScraper:
	def __init__(
		self,
		city_slug: str = "volgograd",
		max_pages: int = 3,
		delay_seconds: float = 1.5,
		headers: Optional[Dict[str, str]] = None,
	):
		self.city_slug = city_slug
		self.max_pages = max_pages
		self.delay_seconds = delay_seconds
		self.session = requests.Session()
		self.session.headers.update(headers or DEFAULT_HEADERS)

	def build_search_url(self, page: int) -> str:
		base = f"https://www.avito.ru/{self.city_slug}/kvartiry/sdam/posutochno"
		if page > 1:
			return f"{base}?p={page}"
		return base

	def fetch_html(self, url: str) -> Optional[str]:
		try:
			resp = self.session.get(url, timeout=20)
			if resp.status_code == 200:
				return resp.text
			return None
		except requests.RequestException:
			return None

	def parse_listings(self, html: str) -> List[Listing]:
		soup = BeautifulSoup(html, "html.parser")
		items: List[Listing] = []

		card_selectors = [
			{"name": "div", "attrs": {"data-marker": "item"}},
			{"name": "div", "attrs": {"data-marker": "catalog-serp"}},
		]

		cards = []
		for spec in card_selectors:
			cards = soup.find_all(spec["name"], spec["attrs"])
			if cards:
				break

		if not cards:
			cards = soup.select("div.iva-item-root-_lk9K")

		for card in cards:
			link = card.find("a", href=True)
			if not link:
				continue
			url = link["href"]
			if url.startswith("/"):
				url = f"https://www.avito.ru{url}"

			listing_id = card.get("data-item-id") or card.get("data-item-idv2") or ""

			title_el = card.find(attrs={"itemprop": "name"}) or card.find("h3") or link
			title = title_el.get_text(strip=True) if title_el else ""

			price_el = card.find(attrs={"data-marker": "item-price"}) or card.find("meta", attrs={"itemprop": "price"})
			price = None
			if price_el:
				if price_el.name == "meta":
					price = price_el.get("content")
				else:
					price = price_el.get_text(strip=True)

			address_el = card.find(attrs={"data-marker": "item-address"}) or card.find("span", attrs={"class": "geo-address"})
			address = address_el.get_text(strip=True) if address_el else None

			posted_el = card.find(attrs={"data-marker": "item-date"}) or card.find("time")
			posted_at = posted_el.get("datetime") if posted_el and posted_el.name == "time" else (posted_el.get_text(strip=True) if posted_el else None)

			params_el = card.find("ul", attrs={"class": "params"})
			params = params_el.get_text(" | ", strip=True) if params_el else None

			items.append(Listing(
				id=listing_id,
				title=title,
				url=url,
				price=price,
				address=address,
				posted_at=posted_at,
				params=params,
			))

		return items

	def crawl(self) -> Iterable[Listing]:
		for page in range(1, self.max_pages + 1):
			url = self.build_search_url(page)
			html = self.fetch_html(url)
			if not html:
				break
			page_items = self.parse_listings(html)
			if not page_items:
				break
			for item in page_items:
				yield item
			time.sleep(self.delay_seconds)


def scrape_listings(city_slug: str = "volgograd", max_pages: int = 3, delay_seconds: float = 1.5) -> List[Dict[str, Optional[str]]]:
	"""Convenience function to return list of dictionaries for CSV/printing."""
	scraper = AvitoScraper(city_slug=city_slug, max_pages=max_pages, delay_seconds=delay_seconds)
	return [asdict(item) for item in scraper.crawl()]


def write_csv(rows: List[Dict[str, Optional[str]]], output_path: str) -> None:
	if not rows:
		return
	fieldnames = list(rows[0].keys())
	with open(output_path, "w", newline="", encoding="utf-8") as f:
		writer = csv.DictWriter(f, fieldnames=fieldnames)
		writer.writeheader()
		writer.writerows(rows)
