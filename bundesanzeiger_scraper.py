#!/usr/bin/env python3
"""
Bundesanzeiger Web Scraper
Scrapes the latest 100 entries from bundesanzeiger.de and uploads them to Google Sheets.
Designed to be automated with n8n.
"""

import os
import sys
import json
import time
from datetime import datetime
from typing import List, Dict, Optional
import logging

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
    import gspread
    from google.oauth2.service_account import Credentials
except ImportError as e:
    print(f"Error: Missing required package. Please run: pip install -r requirements.txt")
    print(f"Details: {e}")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class BundesanzeigerScraper:
    """Scraper for bundesanzeiger.de publication table"""

    def __init__(self, max_entries: int = 100):
        self.url = "https://www.bundesanzeiger.de/pub/de/to_nlp_start"
        self.max_entries = max_entries

    def scrape(self) -> List[Dict[str, str]]:
        """
        Scrape the latest entries from Bundesanzeiger

        Returns:
            List of dictionaries containing the scraped data
        """
        logger.info(f"Starting scraper for {self.url}")
        entries = []

        with sync_playwright() as p:
            # Launch browser with user agent
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
            page = context.new_page()

            try:
                logger.info("Loading page...")
                # Navigate to the page with increased timeout
                page.goto(self.url, wait_until='networkidle', timeout=60000)

                # Wait for table to load
                logger.info("Waiting for table to load...")
                page.wait_for_selector('table', timeout=30000)

                # Give additional time for dynamic content
                time.sleep(2)

                # Extract table data
                logger.info("Extracting table data...")

                # Try to find all table rows
                rows = page.query_selector_all('table tbody tr')

                if not rows:
                    # Try alternative selector
                    rows = page.query_selector_all('table tr')
                    # Remove header row if present
                    if rows and self._is_header_row(rows[0]):
                        rows = rows[1:]

                logger.info(f"Found {len(rows)} rows")

                # Extract data from each row (limit to max_entries)
                for i, row in enumerate(rows[:self.max_entries]):
                    try:
                        cells = row.query_selector_all('td')

                        if len(cells) >= 3:  # Ensure we have enough cells
                            entry = {
                                'scraped_at': datetime.now().isoformat(),
                                'row_number': i + 1
                            }

                            # Extract cell data - adjust indices based on actual table structure
                            for idx, cell in enumerate(cells):
                                text = cell.inner_text().strip()
                                entry[f'column_{idx + 1}'] = text

                            entries.append(entry)
                    except Exception as e:
                        logger.warning(f"Error extracting row {i}: {e}")
                        continue

                logger.info(f"Successfully scraped {len(entries)} entries")

            except PlaywrightTimeoutError:
                logger.error("Timeout while loading page or waiting for table")
                raise
            except Exception as e:
                logger.error(f"Error during scraping: {e}")
                raise
            finally:
                browser.close()

        return entries

    def _is_header_row(self, row) -> bool:
        """Check if row is a header row by looking for th elements"""
        return len(row.query_selector_all('th')) > 0


class GoogleSheetsUploader:
    """Handle Google Sheets uploads"""

    def __init__(self, credentials_path: str, spreadsheet_id: str, worksheet_name: str = "Bundesanzeiger Data"):
        self.credentials_path = credentials_path
        self.spreadsheet_id = spreadsheet_id
        self.worksheet_name = worksheet_name

    def upload(self, data: List[Dict[str, str]]) -> bool:
        """
        Upload data to Google Sheets

        Args:
            data: List of dictionaries to upload

        Returns:
            True if successful, False otherwise
        """
        if not data:
            logger.warning("No data to upload")
            return False

        try:
            logger.info("Connecting to Google Sheets...")

            # Define the scope
            scope = [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]

            # Authenticate
            creds = Credentials.from_service_account_file(
                self.credentials_path,
                scopes=scope
            )
            client = gspread.authorize(creds)

            # Open spreadsheet
            spreadsheet = client.open_by_key(self.spreadsheet_id)

            # Get or create worksheet
            try:
                worksheet = spreadsheet.worksheet(self.worksheet_name)
            except gspread.exceptions.WorksheetNotFound:
                logger.info(f"Creating new worksheet: {self.worksheet_name}")
                worksheet = spreadsheet.add_worksheet(
                    title=self.worksheet_name,
                    rows=1000,
                    cols=20
                )

            # Prepare data for upload
            headers = list(data[0].keys())
            rows = [[entry.get(header, '') for header in headers] for entry in data]

            # Check if we need to add headers
            existing_data = worksheet.get_all_values()

            if not existing_data or existing_data[0] != headers:
                # Clear and add headers
                worksheet.clear()
                worksheet.append_row(headers)

            # Append data rows
            logger.info(f"Uploading {len(rows)} rows to Google Sheets...")
            for row in rows:
                worksheet.append_row(row)

            logger.info("Successfully uploaded data to Google Sheets")
            return True

        except Exception as e:
            logger.error(f"Error uploading to Google Sheets: {e}")
            return False


def main():
    """Main execution function"""

    # Load configuration from environment variables
    max_entries = int(os.getenv('MAX_ENTRIES', '100'))
    credentials_path = os.getenv('GOOGLE_CREDENTIALS_PATH', 'credentials.json')
    spreadsheet_id = os.getenv('GOOGLE_SPREADSHEET_ID', '')
    worksheet_name = os.getenv('WORKSHEET_NAME', 'Bundesanzeiger Data')

    # Validate required environment variables
    if not spreadsheet_id:
        logger.error("GOOGLE_SPREADSHEET_ID environment variable is required")
        sys.exit(1)

    if not os.path.exists(credentials_path):
        logger.error(f"Google credentials file not found: {credentials_path}")
        sys.exit(1)

    try:
        # Scrape data
        scraper = BundesanzeigerScraper(max_entries=max_entries)
        entries = scraper.scrape()

        if not entries:
            logger.warning("No entries scraped")
            sys.exit(0)

        # Save to JSON for debugging/backup
        output_file = f"bundesanzeiger_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(entries, f, ensure_ascii=False, indent=2)
        logger.info(f"Data saved to {output_file}")

        # Upload to Google Sheets
        uploader = GoogleSheetsUploader(
            credentials_path=credentials_path,
            spreadsheet_id=spreadsheet_id,
            worksheet_name=worksheet_name
        )

        success = uploader.upload(entries)

        if success:
            logger.info("Process completed successfully")
            sys.exit(0)
        else:
            logger.error("Failed to upload data")
            sys.exit(1)

    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
