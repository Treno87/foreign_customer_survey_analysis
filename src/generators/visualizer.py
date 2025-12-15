"""
Data Visualizer
Creates charts and graphs for survey analysis
"""
import base64
from io import BytesIO
from pathlib import Path
from typing import Dict, List, Optional

from loguru import logger

try:
    import matplotlib
    matplotlib.use('Agg')  # Non-interactive backend
    import matplotlib.pyplot as plt
    import matplotlib.font_manager as fm
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    logger.warning("matplotlib not available, some visualizations will be skipped")


class Visualizer:
    """Creates visualizations for survey data"""

    def __init__(self, output_dir: Optional[Path] = None):
        """
        Initialize visualizer

        Args:
            output_dir: Directory to save charts (optional)
        """
        self.output_dir = output_dir
        if self.output_dir:
            self.output_dir.mkdir(parents=True, exist_ok=True)

        # Configure matplotlib if available
        if MATPLOTLIB_AVAILABLE:
            self._setup_matplotlib()

    def _setup_matplotlib(self):
        """Setup matplotlib with Korean fonts"""
        try:
            # Try to find Korean font
            # Windows: Malgun Gothic, Mac: AppleGothic, Linux: Noto Sans CJK
            korean_fonts = ['Malgun Gothic', 'AppleGothic', 'Noto Sans CJK KR', 'DejaVu Sans']

            for font_name in korean_fonts:
                try:
                    plt.rc('font', family=font_name)
                    logger.info(f"Using font: {font_name}")
                    break
                except:
                    continue

            # Fallback to default
            plt.rcParams['axes.unicode_minus'] = False  # Fix minus sign display

        except Exception as e:
            logger.warning(f"Could not setup Korean font: {e}")

    def create_satisfaction_chart(
        self, satisfaction_data: Dict[str, int], filename: str = "satisfaction.png"
    ) -> Optional[str]:
        """
        Create satisfaction distribution pie chart

        Args:
            satisfaction_data: Dict of satisfaction levels and counts
            filename: Output filename

        Returns:
            Path to saved chart or None
        """
        if not MATPLOTLIB_AVAILABLE or not satisfaction_data:
            return None

        try:
            fig, ax = plt.subplots(figsize=(10, 6))

            # Prepare data
            labels = list(satisfaction_data.keys())
            sizes = list(satisfaction_data.values())

            # Colors
            colors = ['#4CAF50', '#8BC34A', '#FFC107', '#FF9800', '#F44336']

            # Create pie chart
            ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, colors=colors)
            ax.set_title('Overall Satisfaction Distribution', fontsize=16, pad=20)

            plt.tight_layout()

            # Save
            if self.output_dir:
                filepath = self.output_dir / filename
                plt.savefig(filepath, dpi=300, bbox_inches='tight')
                plt.close()
                logger.info(f"Satisfaction chart saved: {filepath}")
                return str(filepath)

            plt.close()
            return None

        except Exception as e:
            logger.error(f"Error creating satisfaction chart: {e}")
            return None

    def create_language_distribution_chart(
        self, language_data: Dict[str, int], filename: str = "language_dist.png"
    ) -> Optional[str]:
        """
        Create language distribution bar chart

        Args:
            language_data: Dict of language codes and counts
            filename: Output filename

        Returns:
            Path to saved chart or None
        """
        if not MATPLOTLIB_AVAILABLE or not language_data:
            return None

        try:
            fig, ax = plt.subplots(figsize=(10, 6))

            # Prepare data
            language_names = {
                'en': 'English',
                'ja': 'Japanese (日本語)',
                'zh': 'Chinese (中文)'
            }

            labels = [language_names.get(code, code) for code in language_data.keys()]
            counts = list(language_data.values())

            # Create bar chart
            bars = ax.bar(labels, counts, color=['#2196F3', '#FF5722', '#FFC107'])

            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(height)}',
                       ha='center', va='bottom', fontsize=12)

            ax.set_title('Response Distribution by Language', fontsize=16, pad=20)
            ax.set_xlabel('Language', fontsize=12)
            ax.set_ylabel('Number of Responses', fontsize=12)
            ax.grid(axis='y', alpha=0.3)

            plt.tight_layout()

            # Save
            if self.output_dir:
                filepath = self.output_dir / filename
                plt.savefig(filepath, dpi=300, bbox_inches='tight')
                plt.close()
                logger.info(f"Language distribution chart saved: {filepath}")
                return str(filepath)

            plt.close()
            return None

        except Exception as e:
            logger.error(f"Error creating language distribution chart: {e}")
            return None

    def create_country_distribution_chart(
        self, country_data: Dict[str, int], top_n: int = 10, filename: str = "country_dist.png"
    ) -> Optional[str]:
        """
        Create top countries bar chart

        Args:
            country_data: Dict of countries and counts
            top_n: Number of top countries to show
            filename: Output filename

        Returns:
            Path to saved chart or None
        """
        if not MATPLOTLIB_AVAILABLE or not country_data:
            return None

        try:
            fig, ax = plt.subplots(figsize=(12, 8))

            # Get top N countries
            sorted_data = sorted(country_data.items(), key=lambda x: x[1], reverse=True)[:top_n]
            countries = [item[0] for item in sorted_data]
            counts = [item[1] for item in sorted_data]

            # Create horizontal bar chart
            bars = ax.barh(countries, counts, color='#4CAF50')

            # Add value labels
            for i, (bar, count) in enumerate(zip(bars, counts)):
                ax.text(count + max(counts)*0.01, i, f'{int(count)}',
                       va='center', fontsize=10)

            ax.set_title(f'Top {top_n} Countries by Response Count', fontsize=16, pad=20)
            ax.set_xlabel('Number of Responses', fontsize=12)
            ax.invert_yaxis()  # Highest on top
            ax.grid(axis='x', alpha=0.3)

            plt.tight_layout()

            # Save
            if self.output_dir:
                filepath = self.output_dir / filename
                plt.savefig(filepath, dpi=300, bbox_inches='tight')
                plt.close()
                logger.info(f"Country distribution chart saved: {filepath}")
                return str(filepath)

            plt.close()
            return None

        except Exception as e:
            logger.error(f"Error creating country distribution chart: {e}")
            return None

    def create_recommendation_chart(
        self, recommendation_rate: float, filename: str = "recommendation.png"
    ) -> Optional[str]:
        """
        Create recommendation rate gauge chart

        Args:
            recommendation_rate: Percentage (0-100)
            filename: Output filename

        Returns:
            Path to saved chart or None
        """
        if not MATPLOTLIB_AVAILABLE:
            return None

        try:
            fig, ax = plt.subplots(figsize=(8, 6))

            # Create gauge
            size = 0.3
            vals = [recommendation_rate, 100 - recommendation_rate]
            colors = ['#4CAF50', '#E0E0E0']

            wedges, texts = ax.pie(vals, colors=colors, startangle=90,
                                    counterclock=False, wedgeprops=dict(width=size))

            # Add center text
            ax.text(0, 0, f'{recommendation_rate:.1f}%',
                   ha='center', va='center', fontsize=36, fontweight='bold')
            ax.text(0, -0.2, 'Would Recommend',
                   ha='center', va='center', fontsize=14)

            ax.set_title('Customer Recommendation Rate', fontsize=16, pad=20)

            plt.tight_layout()

            # Save
            if self.output_dir:
                filepath = self.output_dir / filename
                plt.savefig(filepath, dpi=300, bbox_inches='tight')
                plt.close()
                logger.info(f"Recommendation chart saved: {filepath}")
                return str(filepath)

            plt.close()
            return None

        except Exception as e:
            logger.error(f"Error creating recommendation chart: {e}")
            return None

    def create_all_charts(self, stats: Dict, output_dir: Optional[Path] = None) -> Dict[str, str]:
        """
        Create all charts from statistics

        Args:
            stats: Statistics dictionary
            output_dir: Output directory (overrides instance output_dir)

        Returns:
            Dict of chart names and file paths
        """
        if output_dir:
            self.output_dir = output_dir
            self.output_dir.mkdir(parents=True, exist_ok=True)

        charts = {}

        logger.info("Creating visualizations...")

        # 1. Satisfaction distribution
        satisfaction_dist = stats.get('satisfaction_distribution', {})
        if satisfaction_dist:
            path = self.create_satisfaction_chart(satisfaction_dist)
            if path:
                charts['satisfaction'] = path

        # 2. Language distribution
        language_dist = stats.get('language_distribution', {})
        if language_dist:
            path = self.create_language_distribution_chart(language_dist)
            if path:
                charts['language'] = path

        # 3. Country distribution
        country_dist = stats.get('country_distribution', {})
        if country_dist:
            path = self.create_country_distribution_chart(country_dist)
            if path:
                charts['country'] = path

        # 4. Recommendation rate
        recommendation_rate = stats.get('recommendation_rate', 0)
        if recommendation_rate > 0:
            path = self.create_recommendation_chart(recommendation_rate)
            if path:
                charts['recommendation'] = path

        logger.info(f"Created {len(charts)} charts")
        return charts

    def charts_to_base64(self, chart_paths: Dict[str, str]) -> Dict[str, str]:
        """
        Convert chart images to base64 for embedding in HTML

        Args:
            chart_paths: Dict of chart names and file paths

        Returns:
            Dict of chart names and base64 strings
        """
        base64_charts = {}

        for name, path in chart_paths.items():
            try:
                with open(path, 'rb') as f:
                    img_data = f.read()
                    base64_str = base64.b64encode(img_data).decode('utf-8')
                    base64_charts[name] = f"data:image/png;base64,{base64_str}"
            except Exception as e:
                logger.error(f"Error converting {name} chart to base64: {e}")

        return base64_charts
