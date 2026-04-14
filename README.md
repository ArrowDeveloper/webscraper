# Simple Web Scraper

This repository contains a simple web scraper that scrapes from https://books.toscrape.com:

This project was created for learning basic automation, web scraping and file handling.

---

### Features

* Simple to understand and learn
* Saves the output to a csv file and creates the directory
* Basic session management, pagination, retry logic, and error handling

### Requirements

```bash
pip install requests beautifulsoup4 lxml
```
### Usage

```bash
python scraper.py <csvfilename>
```