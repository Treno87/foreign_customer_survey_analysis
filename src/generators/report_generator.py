"""
Report Generator
Generates HTML and PDF reports from analysis results
"""
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

from jinja2 import Environment, FileSystemLoader
from loguru import logger

from config import settings
from src.generators.visualizer import Visualizer


class ReportGenerator:
    """Generates reports from analysis data"""

    def __init__(self, template_dir: Optional[Path] = None):
        """
        Initialize report generator

        Args:
            template_dir: Directory containing templates (optional)
        """
        self.template_dir = template_dir or (settings.BASE_DIR / "templates")

        # Initialize Jinja2 environment
        self.env = Environment(loader=FileSystemLoader(str(self.template_dir)))

        # Initialize visualizer
        self.visualizer = Visualizer()

        logger.info("ReportGenerator initialized")

    def prepare_report_data(
        self,
        year: int,
        month: int,
        statistics: Dict,
        ai_analysis: Optional[Dict] = None,
        charts: Optional[Dict[str, str]] = None,
    ) -> Dict:
        """
        Prepare data for report template

        Args:
            year: Year
            month: Month
            statistics: Statistics from DataProcessor
            ai_analysis: AI analysis results (optional)
            charts: Chart file paths or base64 data (optional)

        Returns:
            Dictionary with all report data
        """
        # Basic info
        report_data = {
            "report_title": f"{year}년 {month}월 고객만족도 분석 보고서",
            "period": f"{year}년 {month}월",
            "generated_at": datetime.now().strftime("%Y년 %m월 %d일 %H:%M"),
        }

        # Statistics
        report_data.update({
            "total_responses": statistics.get("total_responses", 0),
            "avg_satisfaction": statistics.get("avg_satisfaction", 0),
            "recommendation_rate": statistics.get("recommendation_rate", 0),
        })

        # Charts
        if charts:
            report_data["charts"] = charts
        else:
            report_data["charts"] = {}

        # AI Analysis results
        if ai_analysis:
            summary = ai_analysis.get("summary", {})
            insights = ai_analysis.get("insights", {})

            report_data.update({
                "executive_summary": summary.get("executive_summary", ""),
                "highlights": summary.get("highlights", []),
                "concerns": summary.get("concerns", []),
                "monthly_trend": summary.get("monthly_trend", ""),
                "recommendations": summary.get("recommendations", []),
                "customer_voice": summary.get("customer_voice", {}),
                "action_items": insights.get("action_items", []),
                "language_insights": insights.get("language_insights", {}),
            })
        else:
            # Default empty values
            report_data.update({
                "executive_summary": "AI 분석 결과가 없습니다.",
                "highlights": [],
                "concerns": [],
                "monthly_trend": "",
                "recommendations": [],
                "customer_voice": {},
                "action_items": [],
                "language_insights": {},
            })

        return report_data

    def render_html(
        self,
        report_data: Dict,
        template_name: str = "report_template.html"
    ) -> str:
        """
        Render HTML report

        Args:
            report_data: Report data dictionary
            template_name: Template filename

        Returns:
            Rendered HTML string
        """
        try:
            template = self.env.get_template(template_name)
            html = template.render(**report_data)
            logger.info("HTML report rendered successfully")
            return html

        except Exception as e:
            logger.error(f"Error rendering HTML report: {e}")
            raise

    def generate_html_report(
        self,
        year: int,
        month: int,
        statistics: Dict,
        ai_analysis: Optional[Dict] = None,
        output_path: Optional[Path] = None,
    ) -> str:
        """
        Generate complete HTML report

        Args:
            year: Year
            month: Month
            statistics: Statistics from DataProcessor
            ai_analysis: AI analysis results (optional)
            output_path: Output file path (optional)

        Returns:
            Path to generated HTML file
        """
        logger.info(f"Generating HTML report for {year}-{month:02d}")

        # Create charts
        charts_dir = settings.report_output_path / f"{year}_{month:02d}_charts"
        charts_dir.mkdir(parents=True, exist_ok=True)

        chart_paths = self.visualizer.create_all_charts(statistics, charts_dir)

        # Convert charts to base64 for embedding
        charts_base64 = self.visualizer.charts_to_base64(chart_paths)

        # Prepare report data
        report_data = self.prepare_report_data(
            year=year,
            month=month,
            statistics=statistics,
            ai_analysis=ai_analysis,
            charts=charts_base64,
        )

        # Render HTML
        html = self.render_html(report_data)

        # Save to file
        if not output_path:
            output_path = (
                settings.report_output_path / f"report_{year}_{month:02d}.html"
            )

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")

        logger.info(f"HTML report saved: {output_path}")
        return str(output_path)

    def generate_pdf_report(
        self,
        html_path: str,
        output_path: Optional[Path] = None,
    ) -> Optional[str]:
        """
        Generate PDF from HTML report (requires weasyprint)

        Args:
            html_path: Path to HTML report
            output_path: Output PDF path (optional)

        Returns:
            Path to generated PDF or None if failed
        """
        try:
            from weasyprint import HTML

            logger.info("Generating PDF report...")

            if not output_path:
                output_path = Path(html_path).with_suffix('.pdf')

            HTML(filename=html_path).write_pdf(output_path)

            logger.info(f"PDF report saved: {output_path}")
            return str(output_path)

        except ImportError:
            logger.warning(
                "weasyprint not installed. PDF generation skipped. "
                "Install with: pip install weasyprint"
            )
            return None

        except Exception as e:
            logger.error(f"Error generating PDF: {e}")
            return None

    def generate_complete_report(
        self,
        year: int,
        month: int,
        statistics: Dict,
        ai_analysis: Optional[Dict] = None,
        format: str = "html",
    ) -> Dict[str, str]:
        """
        Generate complete report in specified format(s)

        Args:
            year: Year
            month: Month
            statistics: Statistics from DataProcessor
            ai_analysis: AI analysis results (optional)
            format: Output format ('html', 'pdf', or 'both')

        Returns:
            Dictionary with generated file paths
        """
        logger.info(f"Generating complete report for {year}-{month:02d}")

        results = {}

        # Generate HTML
        html_path = self.generate_html_report(
            year=year,
            month=month,
            statistics=statistics,
            ai_analysis=ai_analysis,
        )
        results["html"] = html_path

        # Generate PDF if requested
        if format in ["pdf", "both"]:
            pdf_path = self.generate_pdf_report(html_path)
            if pdf_path:
                results["pdf"] = pdf_path

        logger.info(
            f"Report generation complete. Generated: {', '.join(results.keys())}"
        )

        return results
