"""
Test script to verify Google Sheets connection and data collection
"""
import sys
from pathlib import Path

from loguru import logger

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from config import settings
from src.collectors.sheet_collector import SheetCollector
from src.processors.data_processor import DataProcessor


def main():
    """Test connection and data collection"""

    logger.info("=" * 60)
    logger.info("Testing Customer Satisfaction Survey Data Collector")
    logger.info("=" * 60)

    # Initialize collector
    try:
        collector = SheetCollector(
            sheet_id=settings.google_sheet_id,
            credentials_path=settings.google_credentials_path,
        )
        logger.info("✓ SheetCollector initialized")
    except Exception as e:
        logger.error(f"✗ Failed to initialize SheetCollector: {e}")
        return False

    # Test connection
    logger.info("\n1. Testing Google Sheets connection...")
    if not collector.test_connection():
        logger.error("✗ Connection test failed")
        logger.error(
            "Please check:\n"
            "  - credentials.json file exists\n"
            "  - Service account has access to the sheet\n"
            "  - GOOGLE_SHEET_ID in .env is correct"
        )
        return False

    logger.info("✓ Connection test successful")

    # Fetch sample data
    logger.info("\n2. Fetching sample data from each language tab...")
    try:
        for lang_code, tab_name in settings.language_tabs.items():
            responses = collector.fetch_tab_data(tab_name, lang_code)
            logger.info(f"✓ {tab_name} tab: {len(responses)} responses")

            # Show first response if available
            if responses:
                first = responses[0]
                logger.info(f"  Sample from {tab_name}:")
                logger.info(f"    Timestamp: {first.timestamp}")
                logger.info(f"    Country: {first.q1_visiting_from}")
                logger.info(f"    Satisfaction: {first.q3_overall_satisfaction}")
                logger.info(f"    Score: {first.satisfaction_score}/5")

    except Exception as e:
        logger.error(f"✗ Failed to fetch data: {e}")
        return False

    # Test data processing
    logger.info("\n3. Testing data processing...")
    try:
        processor = DataProcessor()

        # Collect all data
        all_responses = collector.collect_all_languages(settings.language_tabs)
        logger.info(f"✓ Total responses collected: {len(all_responses)}")

        # Process data
        prepared_data = processor.prepare_for_analysis(all_responses)
        stats = prepared_data["statistics"]

        logger.info("\n4. Statistics:")
        logger.info(f"  Total responses: {stats['total_responses']}")
        logger.info(f"  Average satisfaction: {stats['avg_satisfaction']}/5")
        logger.info(f"  Recommendation rate: {stats['recommendation_rate']}%")
        logger.info(f"  Language distribution: {stats['language_distribution']}")
        logger.info(f"  Top countries: {list(stats['country_distribution'].keys())[:5]}")

        # Check feedback
        categorized = prepared_data["categorized_feedback"]
        logger.info(f"\n5. Feedback analysis:")
        logger.info(f"  Positive feedback: {len(categorized['positive'])}")
        logger.info(f"  Negative feedback: {len(categorized['negative'])}")
        logger.info(f"  Neutral feedback: {len(categorized['neutral'])}")

        # Show sample feedback
        if categorized["positive"]:
            logger.info(f"\n  Sample positive feedback:")
            for i, feedback in enumerate(categorized["positive"][:2], 1):
                logger.info(f"    {i}. {feedback[:100]}...")

        if categorized["negative"]:
            logger.info(f"\n  Sample negative feedback:")
            for i, feedback in enumerate(categorized["negative"][:2], 1):
                logger.info(f"    {i}. {feedback[:100]}...")

    except Exception as e:
        logger.error(f"✗ Data processing failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    logger.info("\n" + "=" * 60)
    logger.info("✓ All tests passed!")
    logger.info("=" * 60)
    logger.info("\nNext steps:")
    logger.info("1. Set up Claude API key in .env")
    logger.info("2. Set up Slack webhook URL in .env")
    logger.info("3. Run 'python main.py --month 11 --year 2025' to generate a report")
    logger.info("=" * 60)

    return True


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        logger.info("\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
