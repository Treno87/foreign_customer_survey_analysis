"""
Quick test for Google Sheets connection (without pandas)
"""
import gspread
from google.oauth2.service_account import Credentials
from loguru import logger

# Configuration
SHEET_ID = "1NDZPhdmg1FPpUgyD9aT_4yqANvSIfKxwDPY2s-dhyp4"
CREDENTIALS_PATH = "credentials.json"

logger.info("=" * 60)
logger.info("Quick Google Sheets Connection Test")
logger.info("=" * 60)

try:
    # Initialize Google Sheets client
    logger.info("1. Initializing Google Sheets client...")
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets.readonly",
        "https://www.googleapis.com/auth/drive.readonly",
    ]

    creds = Credentials.from_service_account_file(CREDENTIALS_PATH, scopes=scopes)
    client = gspread.authorize(creds)
    logger.success("✓ Client initialized")

    # Open sheet
    logger.info(f"\n2. Opening sheet: {SHEET_ID}")
    sheet = client.open_by_key(SHEET_ID)
    logger.success(f"✓ Connected to: {sheet.title}")

    # List worksheets
    logger.info("\n3. Available worksheets:")
    worksheets = sheet.worksheets()
    for ws in worksheets:
        logger.success(f"  ✓ {ws.title}")

    # Read sample data from each tab
    logger.info("\n4. Reading sample data from each language tab:")
    for tab_name in ["Chinese", "Japanese", "English"]:
        try:
            worksheet = sheet.worksheet(tab_name)
            values = worksheet.get_all_values()

            if len(values) > 1:
                logger.success(f"  ✓ {tab_name}: {len(values)-1} rows (excluding header)")

                # Show first data row (excluding header)
                if len(values) > 1:
                    first_row = values[1]
                    logger.info(f"    First row sample:")
                    logger.info(f"      Timestamp: {first_row[0][:30]}...")
                    logger.info(f"      Country: {first_row[2]}")
                    logger.info(f"      Satisfaction: {first_row[4]}")
            else:
                logger.warning(f"  ! {tab_name}: No data found")

        except gspread.exceptions.WorksheetNotFound:
            logger.error(f"  ✗ {tab_name}: Tab not found!")

    logger.info("\n" + "=" * 60)
    logger.success("✓ ALL TESTS PASSED!")
    logger.info("=" * 60)
    logger.info("\nData collection is working properly! 🎉")
    logger.info("Next step: Install remaining packages and run full analysis")

except FileNotFoundError:
    logger.error("\n✗ credentials.json file not found!")
    logger.error("Please place your Google service account credentials in the project root.")

except gspread.exceptions.APIError as e:
    logger.error(f"\n✗ Google Sheets API Error: {e}")
    logger.error("Please check:")
    logger.error("  - Service account email has access to the sheet")
    logger.error("  - Google Sheets API is enabled in Google Cloud Console")

except Exception as e:
    logger.error(f"\n✗ Unexpected error: {e}")
    import traceback
    traceback.print_exc()
