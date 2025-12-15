"""
Main Analysis Pipeline
Orchestrates the entire customer satisfaction survey analysis process
"""
import argparse
import sys
from datetime import datetime
from pathlib import Path

from loguru import logger

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from config import settings
from src.collectors.sheet_collector import SheetCollector
from src.processors.data_processor import DataProcessor
from src.analyzers.gemini_analyzer import GeminiAnalyzer
from src.generators.report_generator import ReportGenerator
from src.utils.slack_notifier import SlackNotifier


def run_monthly_analysis(year: int, month: int, send_slack: bool = True) -> bool:
    """
    Run complete monthly analysis

    Args:
        year: Year to analyze
        month: Month to analyze
        send_slack: Whether to send Slack notification

    Returns:
        True if successful, False otherwise
    """
    logger.info("=" * 60)
    logger.info(f"Starting Monthly Analysis: {year}-{month:02d}")
    logger.info("=" * 60)

    try:
        # Initialize components
        logger.info("\n1. Initializing components...")

        collector = SheetCollector(
            sheet_id=settings.google_sheet_id,
            credentials_path=settings.google_credentials_path,
        )

        processor = DataProcessor()

        analyzer = GeminiAnalyzer()

        report_gen = ReportGenerator()

        slack = None
        if send_slack:
            slack = SlackNotifier()
            slack.send_start_notification(year, month)

        # Step 1: Collect data
        logger.info("\n2. Collecting data from Google Sheets...")
        monthly_data = collector.collect_monthly_data(
            year=year,
            month=month,
            tab_names=settings.language_tabs,
        )

        if monthly_data.total_responses == 0:
            logger.warning(f"No responses found for {year}-{month:02d}")
            return False

        logger.info(f"✓ Collected {monthly_data.total_responses} responses")

        # Step 2: Process data
        logger.info("\n3. Processing data...")
        prepared_data = processor.prepare_for_analysis(monthly_data.responses)
        statistics = prepared_data["statistics"]

        logger.info(f"✓ Processed {statistics['total_responses']} valid responses")
        logger.info(f"  - Average satisfaction: {statistics['avg_satisfaction']}/5")
        logger.info(f"  - Recommendation rate: {statistics['recommendation_rate']}%")

        # Step 3: AI Analysis
        logger.info("\n4. Running AI analysis...")
        ai_analysis = analyzer.analyze_all(prepared_data, year, month)

        logger.info("✓ AI analysis complete")

        # Step 4: Generate report
        logger.info("\n5. Generating report...")
        report_files = report_gen.generate_complete_report(
            year=year,
            month=month,
            statistics=statistics,
            ai_analysis=ai_analysis,
            format=settings.report_format,
        )

        logger.info(f"✓ Report generated:")
        for format_type, path in report_files.items():
            logger.info(f"  - {format_type.upper()}: {path}")

        # Step 5: Send Slack notification
        if slack:
            logger.info("\n6. Sending Slack notification...")
            main_report = report_files.get("pdf") or report_files.get("html")
            slack.send_report_notification(
                year=year,
                month=month,
                statistics=statistics,
                report_path=main_report,
            )
            logger.info("✓ Slack notification sent")

        logger.info("\n" + "=" * 60)
        logger.info("✅ ANALYSIS COMPLETE!")
        logger.info("=" * 60)

        return True

    except Exception as e:
        logger.error(f"\n❌ Analysis failed: {e}")
        import traceback
        traceback.print_exc()

        # Send error notification
        if send_slack and slack:
            slack.send_error_notification(str(e), f"{year}-{month:02d} analysis")

        return False


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Customer Satisfaction Survey Analysis"
    )

    parser.add_argument(
        "--year",
        type=int,
        default=datetime.now().year,
        help="Year to analyze (default: current year)",
    )

    parser.add_argument(
        "--month",
        type=int,
        default=datetime.now().month,
        help="Month to analyze (default: current month)",
    )

    parser.add_argument(
        "--no-slack",
        action="store_true",
        help="Do not send Slack notifications",
    )

    args = parser.parse_args()

    # Validate month
    if not 1 <= args.month <= 12:
        logger.error(f"Invalid month: {args.month}. Must be 1-12.")
        return 1

    # Run analysis
    success = run_monthly_analysis(
        year=args.year,
        month=args.month,
        send_slack=not args.no_slack,
    )

    return 0 if success else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        logger.info("\nAnalysis interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
