# Professional Lead Scraper

A high-performance, adaptive lead extraction tool built with Python and Playwright.

## 🚀 Overview

This tool is designed to crawl startup directories, job boards, and listicles to extract potential leads. Unlike static scrapers, it uses heuristic analysis to identify profile links and can perform "Deep Scrapes" to find contact information directly from sub-pages.

## ✨ Key Features

- **Adaptive Heuristics**: Filters out navigation links (Terms, FAQ, Policy) to locate actual lead profiles.
- **Deep Scrape**: Visits discovered links to extract **Emails** and **Founder names** automatically.
- **Stealth Mode**: Integrated evasion techniques to bypass basic anti-bot protections.
- **Security-First**: sanitizes all file outputs and validates input URLs.
- **Robust IO**: Automatically manages output directories and provides clean CSV/JSON exports.

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- [recommended] A virtual environment

```bash
# Clone the repository
git clone https://github.com/your-username/lead-scraper.git
cd lead-scraper

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

## 📖 Usage

All results are saved to the `output/` directory with a datestamped filename (`YYYYMMDD`).

### Basic Extraction
Quickly gather names and links from a list.
```bash
python scraper.py --site https://www.ycombinator.com/companies
```

### Deep Extraction
Extract names, links, emails, and founders (slower but more comprehensive).
```bash
python scraper.py --site https://www.ycombinator.com/companies --deep
```

### Custom Export
```bash
python scraper.py --site https://example.com/startups --format json --output my_search.json
```

## 📂 Structure

- `scraper.py`: Primary engine and CLI logic.
- `export.py`: Thread-safe and directory-aware export utilities.
- `output/`: Automatically generated directory for results.
- `test_scraper.py`: Unit tests for core heuristics.
- `requirements.txt`: Python dependencies.

## 🧪 Testing

Run the test suite using `pytest`:
```bash
pytest test_scraper.py
```

## ⚖️ License
This project is for educational purposes. Ensure you comply with the target website's `robots.txt` and Terms of Service.
