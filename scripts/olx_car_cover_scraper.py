import requests
from bs4 import BeautifulSoup
import json
import csv
from datetime import datetime
from typing import List, Dict
import time

class OLXScraper:
    """Efficient OLX car cover scraper with error handling and multiple export formats."""
    
    def __init__(self, output_format: str = "json"):
        self.url = "https://www.olx.in/items/q-car-cover"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        self.output_format = output_format
        self.results = []
    
    def fetch_page(self) -> str:
        """Fetch the OLX page with error handling."""
        try:
            response = requests.get(self.url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"Error fetching page: {e}")
            return None
    
    def parse_listings(self, html: str) -> List[Dict]:
        """Parse HTML and extract car cover listings efficiently."""
        if not html:
            return []
        
        soup = BeautifulSoup(html, "html.parser")
        listings = []
        
        # Find all listing containers
        items = soup.find_all("div", {"data-testid": "listing"})
        
        if not items:
            print("No listings found. OLX structure may have changed.")
            return []
        
        for item in items:
            try:
                # Extract title
                title_elem = item.find("span", {"data-testid": "ad-title"})
                title = title_elem.text.strip() if title_elem else "N/A"
                
                # Extract price
                price_elem = item.find("span", {"data-testid": "ad-price"})
                price = price_elem.text.strip() if price_elem else "N/A"
                
                # Extract location
                location_elem = item.find("span", {"data-testid": "ad-location"})
                location = location_elem.text.strip() if location_elem else "N/A"
                
                # Extract listing URL
                link_elem = item.find("a", {"data-testid": "ad-link"})
                link = link_elem.get("href") if link_elem else "N/A"
                
                # Extract posted date
                date_elem = item.find("span", {"data-testid": "ad-posted-on"})
                posted_date = date_elem.text.strip() if date_elem else "N/A"
                
                listing = {
                    "title": title,
                    "price": price,
                    "location": location,
                    "url": link,
                    "posted_date": posted_date,
                    "scraped_at": datetime.now().isoformat()
                }
                
                listings.append(listing)
                
            except Exception as e:
                print(f"Error parsing listing: {e}")
                continue
        
        return listings
    
    def save_to_json(self, filename: str = "car_covers.json"):
        """Save results to JSON file."""
        try:
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(self.results, f, indent=2, ensure_ascii=False)
            print(f"✓ Saved {len(self.results)} listings to {filename}")
        except Exception as e:
            print(f"Error saving JSON: {e}")
    
    def save_to_csv(self, filename: str = "car_covers.csv"):
        """Save results to CSV file."""
        if not self.results:
            print("No results to save")
            return
        
        try:
            with open(filename, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=self.results[0].keys())
                writer.writeheader()
                writer.writerows(self.results)
            print(f"✓ Saved {len(self.results)} listings to {filename}")
        except Exception as e:
            print(f"Error saving CSV: {e}")
    
    def scrape(self):
        """Main scraping method."""
        print("Starting OLX car cover scraper...")
        print(f"URL: {self.url}\n")
        
        html = self.fetch_page()
        if not html:
            return False
        
        self.results = self.parse_listings(html)
        
        if self.results:
            print(f"Found {len(self.results)} listings\n")
            
            # Save in both formats for flexibility
            self.save_to_json()
            self.save_to_csv()
            
            # Print first 3 results as preview
            print("\nPreview of first 3 listings:")
            for i, listing in enumerate(self.results[:3], 1):
                print(f"\n{i}. {listing['title']}")
                print(f"   Price: {listing['price']}")
                print(f"   Location: {listing['location']}")
                print(f"   URL: {listing['url']}")
            
            return True
        else:
            print("No listings found.")
            return False


if __name__ == "__main__":
    scraper = OLXScraper()
    scraper.scrape()
