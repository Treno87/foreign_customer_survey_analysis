"""
Application Settings
Manages all configuration using Pydantic Settings
"""
from pathlib import Path
from typing import Dict, Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Project paths
    BASE_DIR: Path = Path(__file__).parent.parent

    # Google Sheets Configuration
    google_sheet_id: str = Field(..., description="Google Sheets ID")
    google_credentials_path: str = Field(
        default="credentials.json",
        description="Path to Google service account credentials"
    )

    # Language tabs
    tab_chinese: str = Field(default="Chinese", description="Chinese language tab name")
    tab_japanese: str = Field(default="Japanese", description="Japanese language tab name")
    tab_english: str = Field(default="English", description="English language tab name")

    @property
    def language_tabs(self) -> Dict[str, str]:
        """Map language codes to tab names"""
        return {
            "zh": self.tab_chinese,
            "ja": self.tab_japanese,
            "en": self.tab_english,
        }

    # Gemini API Configuration
    gemini_api_key: str = Field(..., description="Google Gemini API key")
    gemini_model: str = Field(
        default="gemini-1.5-flash",
        description="Gemini model to use (gemini-1.5-pro or gemini-1.5-flash)"
    )
    max_tokens: int = Field(default=8192, description="Max tokens for Gemini responses")

    # Scheduling Configuration
    analysis_day: int = Field(
        default=-1,
        description="Day of month to run analysis (-1 for last day)"
    )
    analysis_hour: int = Field(default=23, description="Hour to run analysis (0-23)")
    analysis_minute: int = Field(default=0, description="Minute to run analysis (0-59)")

    # Report Configuration
    report_output_dir: str = Field(default="outputs", description="Directory for reports")
    report_format: str = Field(default="pdf", description="Report format (pdf/html)")
    report_language: str = Field(default="ko", description="Report language code")

    @property
    def report_output_path(self) -> Path:
        """Get full path to report output directory"""
        path = self.BASE_DIR / self.report_output_dir
        path.mkdir(parents=True, exist_ok=True)
        return path

    # Slack Configuration
    slack_webhook_url: str = Field(..., description="Slack webhook URL")
    slack_channel: str = Field(
        default="#customer-satisfaction",
        description="Slack channel to send reports"
    )

    # Sentry Configuration (Optional)
    sentry_dsn: Optional[str] = Field(default=None, description="Sentry DSN for error tracking")

    # Logging Configuration
    log_level: str = Field(default="INFO", description="Logging level")
    log_dir: str = Field(default="logs", description="Directory for log files")

    @property
    def log_path(self) -> Path:
        """Get full path to log directory"""
        path = self.BASE_DIR / self.log_dir
        path.mkdir(parents=True, exist_ok=True)
        return path

    # Database Configuration (Optional - for future use)
    database_url: str = Field(
        default="sqlite:///data/survey_analysis.db",
        description="Database connection URL"
    )

    # Model configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


# Create global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get application settings instance"""
    return settings
