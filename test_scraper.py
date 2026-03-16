import pytest
import asyncio
from scraper import LeadScraper, sanitize_filename

def test_sanitize_filename():
    assert sanitize_filename("test.com/path") == "test.com_path"
    assert sanitize_filename("../../etc/passwd") == "......etc_passwd"
    assert sanitize_filename("normal_file") == "normal_file"

def test_junk_filtering():
    scraper = LeadScraper()
    assert scraper._is_valid_lead("About Us", "/about") is False
    assert scraper._is_valid_lead("Privacy Policy", "/privacy") is False
    assert scraper._is_valid_lead("Y Combinator", "/companies/yc") is True

@pytest.mark.asyncio
async def test_scraper_init():
    scraper = LeadScraper(headless=True)
    assert scraper.headless is True
