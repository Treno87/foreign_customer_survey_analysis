"""
Data processor for cleaning and preparing survey data
"""
import re
from typing import Dict, List

import pandas as pd
from loguru import logger

from src.utils.models import SurveyResponse


class DataProcessor:
    """Processes and cleans survey data"""

    def __init__(self):
        """Initialize data processor"""
        pass

    def clean_responses(self, responses: List[SurveyResponse]) -> List[SurveyResponse]:
        """
        Clean and validate survey responses

        Args:
            responses: List of raw survey responses

        Returns:
            List of cleaned survey responses
        """
        logger.info(f"Cleaning {len(responses)} responses")

        cleaned = []
        for response in responses:
            try:
                # Validate response
                if self._is_valid_response(response):
                    # Anonymize email
                    response.email = self.anonymize_email(response.email)
                    cleaned.append(response)
                else:
                    logger.warning(f"Invalid response filtered out: {response.timestamp}")

            except Exception as e:
                logger.error(f"Error cleaning response: {e}")
                continue

        logger.info(f"Cleaned responses: {len(cleaned)}/{len(responses)}")
        return cleaned

    def _is_valid_response(self, response: SurveyResponse) -> bool:
        """
        Check if response is valid

        Args:
            response: Survey response to validate

        Returns:
            True if valid, False otherwise
        """
        # Check required fields
        if not response.timestamp:
            return False

        # Check if main satisfaction question is answered
        if not response.q3_overall_satisfaction:
            return False

        # Check if timestamp is reasonable (not in future)
        from datetime import datetime
        if response.timestamp > datetime.now():
            return False

        return True

    @staticmethod
    def anonymize_email(email: str) -> str:
        """
        Anonymize email address

        Args:
            email: Original email address

        Returns:
            Anonymized email (e.g., l***@***.it)
        """
        if not email or "@" not in email:
            return "***@***.***"

        try:
            local, domain = email.split("@")

            # Anonymize local part
            if len(local) > 2:
                anonymized_local = local[0] + "*" * (len(local) - 1)
            else:
                anonymized_local = "*" * len(local)

            # Anonymize domain
            if "." in domain:
                domain_parts = domain.split(".")
                anonymized_domain = "***." + domain_parts[-1]
            else:
                anonymized_domain = "***"

            return f"{anonymized_local}@{anonymized_domain}"

        except Exception:
            return "***@***.***"

    def remove_duplicates(self, responses: List[SurveyResponse]) -> List[SurveyResponse]:
        """
        Remove duplicate responses based on timestamp and content similarity

        Args:
            responses: List of survey responses

        Returns:
            List of unique responses
        """
        logger.info(f"Checking for duplicates in {len(responses)} responses")

        # Use a set to track seen responses
        seen = set()
        unique_responses = []

        for response in responses:
            # Create a unique identifier based on timestamp and first feedback words
            feedback_key = (
                response.q11_improvement_feedback[:50]
                if response.q11_improvement_feedback
                else ""
            )
            identifier = (
                response.timestamp,
                response.q1_visiting_from,
                response.q3_overall_satisfaction,
                feedback_key,
            )

            if identifier not in seen:
                seen.add(identifier)
                unique_responses.append(response)

        duplicates_removed = len(responses) - len(unique_responses)
        if duplicates_removed > 0:
            logger.info(f"Removed {duplicates_removed} duplicate responses")

        return unique_responses

    def calculate_statistics(self, responses: List[SurveyResponse]) -> Dict:
        """
        Calculate statistics from survey responses

        Args:
            responses: List of survey responses

        Returns:
            Dictionary of statistics
        """
        if not responses:
            return {
                "total_responses": 0,
                "avg_satisfaction": 0.0,
                "language_distribution": {},
                "country_distribution": {},
                "satisfaction_distribution": {},
                "recommendation_rate": 0.0,
            }

        # Language distribution
        language_dist = {}
        for lang in ["en", "ja", "zh"]:
            count = sum(1 for r in responses if r.language == lang)
            language_dist[lang] = count

        # Country distribution (top 10)
        country_counts = {}
        for response in responses:
            country = response.q1_visiting_from
            country_counts[country] = country_counts.get(country, 0) + 1

        top_countries = dict(
            sorted(country_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        )

        # Satisfaction distribution
        satisfaction_dist = {}
        for response in responses:
            sat = response.q3_overall_satisfaction
            satisfaction_dist[sat] = satisfaction_dist.get(sat, 0) + 1

        # Average satisfaction score
        avg_satisfaction = sum(r.satisfaction_score for r in responses) / len(responses)

        # Recommendation rate
        recommend_count = sum(1 for r in responses if r.would_recommend)
        recommendation_rate = (recommend_count / len(responses)) * 100

        # How they found us
        found_us_dist = {}
        for response in responses:
            source = response.q2_how_found
            found_us_dist[source] = found_us_dist.get(source, 0) + 1

        statistics = {
            "total_responses": len(responses),
            "avg_satisfaction": round(avg_satisfaction, 2),
            "language_distribution": language_dist,
            "country_distribution": top_countries,
            "satisfaction_distribution": satisfaction_dist,
            "recommendation_rate": round(recommendation_rate, 1),
            "found_us_distribution": found_us_dist,
        }

        logger.info(f"Calculated statistics for {len(responses)} responses")
        return statistics

    def categorize_feedback(self, responses: List[SurveyResponse]) -> Dict[str, List[str]]:
        """
        Categorize feedback into positive, negative, and neutral

        Args:
            responses: List of survey responses

        Returns:
            Dictionary with categorized feedback
        """
        categorized = {
            "positive": [],
            "negative": [],
            "neutral": [],
        }

        for response in responses:
            if not response.has_feedback:
                continue

            feedback = response.q11_improvement_feedback
            score = response.satisfaction_score

            # Simple categorization based on satisfaction score
            if score >= 4:
                categorized["positive"].append(feedback)
            elif score <= 2:
                categorized["negative"].append(feedback)
            else:
                categorized["neutral"].append(feedback)

        logger.info(
            f"Categorized feedback: "
            f"{len(categorized['positive'])} positive, "
            f"{len(categorized['negative'])} negative, "
            f"{len(categorized['neutral'])} neutral"
        )

        return categorized

    def prepare_for_analysis(
        self, responses: List[SurveyResponse]
    ) -> Dict:
        """
        Prepare data for AI analysis

        Args:
            responses: List of survey responses

        Returns:
            Dictionary with prepared data for analysis
        """
        # Clean and process responses
        cleaned = self.clean_responses(responses)
        unique = self.remove_duplicates(cleaned)

        # Calculate statistics
        stats = self.calculate_statistics(unique)

        # Categorize feedback
        categorized_feedback = self.categorize_feedback(unique)

        # Prepare feedback text for AI analysis
        all_feedback = [
            {
                "language": r.language,
                "feedback": r.q11_improvement_feedback,
                "satisfaction": r.q3_overall_satisfaction,
                "country": r.q1_visiting_from,
            }
            for r in unique
            if r.has_feedback
        ]

        prepared_data = {
            "statistics": stats,
            "categorized_feedback": categorized_feedback,
            "all_feedback": all_feedback,
            "responses": unique,
        }

        logger.info("Data preparation complete")
        return prepared_data

    def to_dataframe(self, responses: List[SurveyResponse]) -> pd.DataFrame:
        """
        Convert responses to pandas DataFrame for analysis

        Args:
            responses: List of survey responses

        Returns:
            pandas DataFrame
        """
        data = [r.to_dict() for r in responses]
        df = pd.DataFrame(data)

        # Add date columns for easier filtering
        df["date"] = pd.to_datetime(df["timestamp"])
        df["year"] = df["date"].dt.year
        df["month"] = df["date"].dt.month
        df["day"] = df["date"].dt.day
        df["weekday"] = df["date"].dt.day_name()

        return df
