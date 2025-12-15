"""
Google Sheets data collector
Fetches survey data from Google Sheets
"""
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import gspread
import pandas as pd
from google.oauth2.service_account import Credentials
from loguru import logger

from src.utils.models import MonthlyAnalysisData, SurveyResponse


class SheetCollector:
    """Collects survey data from Google Sheets"""

    # Column mapping (0-indexed)
    COLUMN_MAP = {
        "timestamp": 0,
        "email": 1,
        "q1": 2,
        "q2": 3,
        "q3": 4,
        "q4": 5,
        "q5": 6,
        "q6": 7,
        "q7": 8,
        "q8": 9,
        "q9": 10,
        "q10": 11,
        "q11": 12,
    }

    def __init__(self, sheet_id: str, credentials_path: str):
        """
        Initialize sheet collector

        Args:
            sheet_id: Google Sheets ID
            credentials_path: Path to service account credentials JSON
        """
        self.sheet_id = sheet_id
        self.credentials_path = credentials_path
        self._client = None

    @property
    def client(self) -> gspread.Client:
        """Get or create Google Sheets client"""
        if self._client is None:
            scopes = [
                "https://www.googleapis.com/auth/spreadsheets.readonly",
                "https://www.googleapis.com/auth/drive.readonly",
            ]

            creds = Credentials.from_service_account_file(
                self.credentials_path, scopes=scopes
            )
            self._client = gspread.authorize(creds)
            logger.info("Google Sheets client initialized")

        return self._client

    def fetch_tab_data(self, tab_name: str, language_code: str) -> List[SurveyResponse]:
        """
        Fetch all data from a specific tab

        Args:
            tab_name: Name of the sheet tab (e.g., "English", "Chinese", "Japanese")
            language_code: Language code ('en', 'zh', 'ja')

        Returns:
            List of SurveyResponse objects
        """
        try:
            logger.info(f"Fetching data from tab: {tab_name}")
            sheet = self.client.open_by_key(self.sheet_id)
            worksheet = sheet.worksheet(tab_name)

            # Get all values (including header)
            all_values = worksheet.get_all_values()

            if len(all_values) <= 1:
                logger.warning(f"No data found in tab: {tab_name}")
                return []

            # Skip header row
            data_rows = all_values[1:]

            responses = []
            for idx, row in enumerate(data_rows, start=2):  # Start at 2 (after header)
                try:
                    # Skip empty rows
                    if not any(row):
                        continue

                    response = self._parse_row(row, language_code)
                    responses.append(response)

                except Exception as e:
                    logger.error(f"Error parsing row {idx} in {tab_name}: {e}")
                    continue

            logger.info(f"Successfully fetched {len(responses)} responses from {tab_name}")
            return responses

        except gspread.exceptions.WorksheetNotFound:
            logger.error(f"Worksheet '{tab_name}' not found")
            return []
        except Exception as e:
            logger.error(f"Error fetching data from {tab_name}: {e}")
            raise

    def _parse_row(self, row: List[str], language_code: str) -> SurveyResponse:
        """
        Parse a single row into SurveyResponse object

        Args:
            row: List of cell values
            language_code: Language code

        Returns:
            SurveyResponse object
        """
        # Ensure row has enough columns
        while len(row) < 13:
            row.append("")

        return SurveyResponse(
            timestamp=row[self.COLUMN_MAP["timestamp"]],
            email=row[self.COLUMN_MAP["email"]],
            language=language_code,
            q1_visiting_from=row[self.COLUMN_MAP["q1"]],
            q2_how_found=row[self.COLUMN_MAP["q2"]],
            q3_overall_satisfaction=row[self.COLUMN_MAP["q3"]],
            q4_service_expectation=row[self.COLUMN_MAP["q4"]],
            q5_staff_friendliness=row[self.COLUMN_MAP["q5"]],
            q6_communication_ease=row[self.COLUMN_MAP["q6"]],
            q7_cleanliness_atmosphere=row[self.COLUMN_MAP["q7"]],
            q8_comfort_relaxation=row[self.COLUMN_MAP["q8"]],
            q9_value_for_money=row[self.COLUMN_MAP["q9"]],
            q10_recommendation=row[self.COLUMN_MAP["q10"]],
            q11_improvement_feedback=row[self.COLUMN_MAP["q11"]] or None,
        )

    def collect_all_languages(
        self, tab_names: dict
    ) -> List[SurveyResponse]:
        """
        Collect data from all language tabs

        Args:
            tab_names: Dictionary mapping language codes to tab names
                      e.g., {'en': 'English', 'ja': 'Japanese', 'zh': 'Chinese'}

        Returns:
            List of all SurveyResponse objects from all languages
        """
        all_responses = []

        for lang_code, tab_name in tab_names.items():
            responses = self.fetch_tab_data(tab_name, lang_code)
            all_responses.extend(responses)

        logger.info(f"Total responses collected: {len(all_responses)}")
        return all_responses

    def collect_monthly_data(
        self, year: int, month: int, tab_names: dict
    ) -> MonthlyAnalysisData:
        """
        Collect data for a specific month from all language tabs

        Args:
            year: Year (e.g., 2024)
            month: Month (1-12)
            tab_names: Dictionary mapping language codes to tab names

        Returns:
            MonthlyAnalysisData object
        """
        logger.info(f"Collecting data for {year}-{month:02d}")

        # Collect all responses
        all_responses = self.collect_all_languages(tab_names)

        # Filter by month
        monthly_responses = [
            r
            for r in all_responses
            if r.timestamp.year == year and r.timestamp.month == month
        ]

        if not monthly_responses:
            logger.warning(f"No responses found for {year}-{month:02d}")

        # Calculate statistics
        language_distribution = {}
        for lang in tab_names.keys():
            count = sum(1 for r in monthly_responses if r.language == lang)
            language_distribution[lang] = count

        avg_satisfaction = (
            sum(r.satisfaction_score for r in monthly_responses) / len(monthly_responses)
            if monthly_responses
            else 0.0
        )

        return MonthlyAnalysisData(
            year=year,
            month=month,
            total_responses=len(monthly_responses),
            language_distribution=language_distribution,
            avg_satisfaction=avg_satisfaction,
            responses=monthly_responses,
        )

    def export_to_dataframe(self, responses: List[SurveyResponse]) -> pd.DataFrame:
        """
        Convert responses to pandas DataFrame

        Args:
            responses: List of SurveyResponse objects

        Returns:
            pandas DataFrame
        """
        data = [r.to_dict() for r in responses]
        return pd.DataFrame(data)

    def test_connection(self) -> bool:
        """
        Test connection to Google Sheets

        Returns:
            True if connection successful, False otherwise
        """
        try:
            sheet = self.client.open_by_key(self.sheet_id)
            logger.info(f"Successfully connected to sheet: {sheet.title}")
            worksheets = sheet.worksheets()
            logger.info(f"Available worksheets: {[ws.title for ws in worksheets]}")
            return True
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
