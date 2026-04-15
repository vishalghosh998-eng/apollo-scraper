import os
import pandas as pd
from playwright.sync_api import sync_playwright
from datetime import datetime

# Config
EMAIL = os.getenv('APOLLO_EMAIL')
PASSWORD = os.getenv('APOLLO_PASSWORD')
OUTPUT_PATH = '/opt/render/project/leads.csv'  # Render persistent disk

def scrape_apollo():
    print("🚀 Starting Apollo scrape...")
    leads = []
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64)')
        page = context.new_page()
        
        # Login
        print("🔐 Logging in...")
        page.goto('https://app.apollo.io/login')
        page.fill('input[name="email"]', EMAIL)
        page.fill('input[name="password"]', PASSWORD)
        page.click('button[type="submit"]')
        page.wait_for_url('**/dashboard', timeout=30000)
        
        # Netherlands leads
        print("🔍 Scraping Netherlands leads...")
        page.goto('https://app.apollo.io/#/people?country=NL')
        page.wait_for_selector('[data-testid="lead-card"]', timeout=30000)
        
        page_count = 1
        while True:
            print(f"📄 Page {page_count}...")
            cards = page.query_selector_all('[data-testid="lead-card"]')
            
            for card in cards:
                try:
                    leads.append({
                        'name': card.query_selector('[data-testid="person-name"]').inner_text().strip(),
                        'email': card.query_selector('[data-testid="email"]').inner_text().strip(),
                        'company': card.query_selector('[data-testid="organization-name"]').inner_text().strip()
                    })
                except Exception as e:
                    print(f"⚠️ Skip card: {e}")
                    continue
            
            next_btn = page.query_selector('[data-testid="next-page"]')
            if not next_btn or not next_btn.is_enabled():
                break
            next_btn.click()
            page.wait_for_timeout(3000)
            page_count += 1
        
        browser.close()
    
    # Save CSV
    df = pd.DataFrame(leads)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"✅ Scraped {len(leads)} leads → {OUTPUT_PATH}")
    return len(leads)

if __name__ == "__main__":
    if not EMAIL or not PASSWORD:
        print("❌ Set APOLLO_EMAIL & APOLLO_PASSWORD env vars")
        exit(1)
    scrape_apollo()