import requests
from bs4 import BeautifulSoup
import csv
import json
import time
import argparse
import logging

# Logging Setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# Headers
HEADERS = {
    "User-Agent": "Mozilla/5.0"
}


# BBC Scraper (Fixed)
def scrape_bbc():
    url = "https://www.bbc.com/news"
    headlines = []

    try:
        res = requests.get(url, headers=HEADERS, timeout=10)
        res.raise_for_status()

        soup = BeautifulSoup(res.text, "html.parser")

        articles = soup.select("a.gs-c-promo-heading")

        for article in articles[:15]:
            title = article.get_text(strip=True)
            link = article.get("href")

            if link and link.startswith("/"):
                link = "https://www.bbc.com" + link

            headlines.append({
                "title": title,
                "url": link if link else "N/A",
                "time": "N/A"
            })

    except Exception as e:
        logging.error(f"Error scraping BBC: {e}")

    return headlines



# Hacker News Scraper (SAFE)
def scrape_hackernews():
    url = "https://news.ycombinator.com/"
    headlines = []

    try:
        res = requests.get(url, headers=HEADERS, timeout=10)
        res.raise_for_status()

        soup = BeautifulSoup(res.text, "html.parser")

        articles = soup.select("span.titleline > a")

        for article in articles[:15]:
            title = article.get_text(strip=True)
            link = article.get("href")

            headlines.append({
                "title": title,
                "url": link,
                "time": "N/A"
            })

    except Exception as e:
        logging.error(f"Error scraping HackerNews: {e}")

    return headlines



# Filter Function
def filter_headlines(data, keyword):
    if not keyword:
        return data

    return [
        item for item in data
        if keyword.lower() in item["title"].lower()
    ]



# Save Functions
def save_csv(data, filename):
    keys = ["title", "url", "time"]

    with open(filename, "w", newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(data)

    logging.info(f"Saved to {filename}")


def save_json(data, filename):
    with open(filename, "w", encoding='utf-8') as f:
        json.dump(data, f, indent=4)

    logging.info(f"Saved to {filename}")



# Main Function
def main():
    parser = argparse.ArgumentParser(description="News Headlines Scraper")

    parser.add_argument(
        "-s", "--source",
        choices=["bbc", "hn", "all"],
        default="all",
        help="Select news source"
    )

    parser.add_argument(
        "-k", "--keyword",
        help="Filter headlines by keyword"
    )

    parser.add_argument(
        "-o", "--output",
        default="headlines",
        help="Output filename"
    )

    parser.add_argument(
        "-f", "--format",
        choices=["csv", "json"],
        default="csv",
        help="Output format"
    )

    args = parser.parse_args()

    all_data = []

    # BBC
    if args.source in ["bbc", "all"]:
        logging.info("Scraping BBC...")
        all_data.extend(scrape_bbc())
        time.sleep(2)

    # Hacker News
    if args.source in ["hn", "all"]:
        logging.info("Scraping Hacker News...")
        all_data.extend(scrape_hackernews())
        time.sleep(2)

    # Filter
    all_data = filter_headlines(all_data, args.keyword)

    # Save
    filename = f"{args.output}.{args.format}"

    if args.format == "csv":
        save_csv(all_data, filename)
    else:
        save_json(all_data, filename)

    # Display
    print("\nTop Headlines:\n")
    for i, item in enumerate(all_data[:10], 1):
        print(f"{i}. {item['title']}")
        print(f"   {item['url']}\n")


if __name__ == "__main__":
    main()