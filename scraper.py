import asyncio
import argparse
import logging
import re
import os
import sys
import playwright
from urllib.parse import urljoin, urlparse
from datetime import datetime
from typing import List, Dict, Any, Optional

from playwright.async_api import async_playwright, Page, BrowserContext
try:
    from playwright_stealth import stealth_async
    HAS_STEALTH = True
except ImportError:
    HAS_STEALTH = False

from export import save_to_csv, save_to_json

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("LeadScraper")

class LeadScraper:
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.junk_keywords = {
            'terms', 'privacy', 'login', 'signup', 'careers', 'help', 'faq', 
            'about', 'contact', 'press', 'legal', 'cookie', 'blog', 'subscribe'
        }

    def _is_valid_lead(self, name: str, href: str) -> bool:
        """Heuristic check if a link is likely a lead/profile vs navigation."""
        name_lower = name.lower()
        href_lower = href.lower()
        
        if len(name) < 2:
            return False
        
        # Check against junk keywords
        if any(kw in name_lower for kw in self.junk_keywords):
            return False
        if any(kw in href_lower for kw in self.junk_keywords):
            return False
            
        # Avoid hash links or external social media links in the main list
        if href.startswith('#') or any(social in href_lower for social in ['twitter.com', 'facebook.com', 'linkedin.com']):
            return False
            
        return True

    async def _extract_details(self, page: Page, lead: Dict[str, str]) -> Dict[str, str]:
        """Deep scrape: Visit the profile page to find founder and email."""
        try:
            logger.info(f"Extracting details from {lead['link']}...")
            await page.goto(lead['link'], wait_until="domcontentloaded", timeout=15000)
            
            content = await page.content()
            
            # Simple Email Regex
            email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', content)
            lead['email'] = email_match.group(0) if email_match else "Not found"
            
            # Heuristic for Founder: look for text near "Founder" or "CEO"
            founder_match = await page.evaluate("""() => {
                const terms = ['founder', 'ceo', 'co-founder'];
                for (let term of terms) {
                    const el = Array.from(document.querySelectorAll('div, p, span, h1, h2, h3'))
                        .find(e => e.innerText.toLowerCase().includes(term));
                    if (el && el.innerText.length < 100) return el.innerText;
                }
                return "Not found";
            }""")
            lead['founder'] = founder_match.strip()
            
        except Exception as e:
            logger.warning(f"Failed to extract details for {lead['link']}: {e}")
            lead['email'] = "Error"
            lead['founder'] = "Error"
        
        return lead

    async def adaptive_scrape(self, page: Page, base_url: str, deep: bool = False) -> List[Dict[str, str]]:
        """Finds leads using heuristic patterns and optionally extracts details."""
        logger.info(f"Analyzing structure of {base_url}...")
        leads: List[Dict[str, str]] = []

        # Find potential elements
        elements = await page.query_selector_all('a, div.item, .card, .profile')

        for el in elements:
            try:
                name_text = (await el.inner_text()).strip().split('\n')[0]
                href = await el.get_attribute("href")
                
                if href and self._is_valid_lead(name_text, href):
                    full_link = urljoin(base_url, href)
                    leads.append({
                        "name": name_text[:100],
                        "link": full_link,
                        "source": base_url
                    })
            except Exception:
                continue
        
        # Deduplicate
        seen = set()
        unique_leads = []
        for l in leads:
            if l['link'] not in seen:
                unique_leads.append(l)
                seen.add(l['link'])

        # Limit to avoid overloading during initial audit run
        unique_leads = unique_leads[:20]

        if deep:
            logger.info(f"Starting deep extraction for {len(unique_leads)} leads...")
            for i, lead in enumerate(unique_leads):
                # Reuse the same page to save resources
                await self._extract_details(page, lead)
        
        return unique_leads

    async def scrape(self, url: str, deep: bool = False) -> List[Dict[str, Any]]:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
            )
            page = await context.new_page()
            
            if HAS_STEALTH:
                await stealth_async(page)
            
            logger.info(f"Navigating to {url}...")
            await page.goto(url, wait_until="networkidle", timeout=60000)

            # Targeted scroll
            for _ in range(2):
                await page.mouse.wheel(0, 1000)
                await asyncio.sleep(1)

            leads = await self.adaptive_scrape(page, url, deep=deep)

            await browser.close()
            return leads
        return []

def sanitize_filename(filename: str) -> str:
    """Sanitizes filename to prevent path traversal and illegal chars."""
    return re.sub(r'[^\w\s\.-]', '_', filename).strip()

async def main():
    parser = argparse.ArgumentParser(description="Professional Lead Scraper")
    parser.add_argument("--site", type=str, required=True, help="URL to scrape")
    parser.add_argument("--format", type=str, choices=["csv", "json"], default="csv")
    parser.add_argument("--output", type=str, help="Output filename")
    parser.add_argument("--deep", action="store_true", help="Extract emails and founders (slower)")
    args = parser.parse_args()

    # URL Validation
    parsed_site = urlparse(args.site)
    if not parsed_site.scheme or not parsed_site.netloc:
        logger.error(f"Invalid URL: {args.site}")
        sys.exit(1)

    scraper = LeadScraper(headless=True)
    data = await scraper.scrape(args.site, deep=args.deep)

    if not args.output:
        domain = parsed_site.netloc.replace('.', '_')
        date_str = datetime.now().strftime("%Y%m%d")
        output_file = os.path.join("output", f"leads_{domain}_{date_str}.{args.format}")
    else:
        # If user provides a custom name, still ensure it goes into 'output'
        output_file = os.path.join("output", sanitize_filename(args.output))

    if args.format == "csv":
        save_to_csv(data, output_file)
    else:
        save_to_json(data, output_file)

    logger.info(f"Completed. Found {len(data)} leads saved to {output_file}")

if __name__ == "__main__":
    asyncio.run(main())
