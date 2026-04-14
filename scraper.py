import requests
from bs4 import BeautifulSoup
import sys
import csv
import time 
from pathlib import Path
import argparse

parser = argparse.ArgumentParser(usage="python scraper.py <csvfile>")

parser.add_argument("filename", type=str)

args = parser.parse_args()

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output" / args.filename
OUTPUT_DIR.parent.mkdir(parents=True, exist_ok=True)

def create_session():
    session = requests.Session()
    session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    })

    return session

session = create_session()

def scrape(url: str, attempts: int=3) -> BeautifulSoup:
    running = True
    next_url = url
    soup_list = []
    while running:
        for attempt in range(1, attempts + 1):
            try:
                print("Requesting connection...")
                r = session.get(url=next_url, timeout=1)
                r.raise_for_status()

                soup = BeautifulSoup(r.text, "lxml")
                soup_list.append(soup)
                next_button = soup.find("li", class_="next")

                if next_button:
                    next_url = url + "/" + next_button.find("a").get("href")
                    url = "https://books.toscrape.com/catalogue"
                else:
                    next_url = None

                if not next_url or not r:
                    running = False
                    break

                break
            except requests.exceptions.HTTPError as e:
                print(f"HTTP ERROR ENCOUNTERD: {e.response.status_code}")
                sys.exit(1)

            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
                if attempt == attempts:
                    raise
                wait = attempt * 1.5
                print(f"Attempt {attempt} failed. Retrying in {wait} seconds...")
                time.sleep(wait)

            except requests.exceptions.RequestException as e:
                print(f"Something went wrong: {e}")
                raise

    return soup_list

def processscrape(soup_list) -> dict:
    print("Processing scraped data...")
    booktitles = []
    ratings = []
    pricelist = []
    for soup in soup_list:
        titlescrap = soup.find_all("a", title=True)

        for title in titlescrap:
            booktitles.append(title.get("title"))
        ratingscrap = soup.find_all("p", class_="star-rating")
        for p in ratingscrap:
            ratings.append(p["class"][1])
        pricescrap = soup.find_all("p", class_="price_color")
        for price in pricescrap:
            pricelist.append(price.get_text(strip=True))

    finaldict = []

    ratinglist = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five" : 5}

    for title, rating, price in zip(booktitles, ratings, pricelist):
        finaldict.append({"title": title, "rating": ratinglist.get(rating), "price": price})

    return finaldict

def processcsv(bookdict: dict):
    print("Processing CSV file...")
    with open(OUTPUT_DIR, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "rating", "price"])
        writer.writeheader()
        writer.writerows(bookdict)

processcsv(processscrape(scrape("https://books.toscrape.com")))