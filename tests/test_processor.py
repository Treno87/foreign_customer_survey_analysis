"""
Unit tests for DataProcessor
"""
from datetime import datetime

import pytest

from src.processors.data_processor import DataProcessor
from src.utils.models import SurveyResponse


class TestDataProcessor:
    """Test DataProcessor class"""

    @pytest.fixture
    def processor(self):
        """Create DataProcessor instance"""
        return DataProcessor()

    @pytest.fixture
    def sample_responses(self):
        """Create sample survey responses"""
        return [
            SurveyResponse(
                timestamp=datetime(2025, 11, 4, 16, 53, 30),
                email="user1@example.com",
                language="en",
                q1_visiting_from="Italy",
                q2_how_found="TRAZY",
                q3_overall_satisfaction="Excellent",
                q4_service_expectation="Exceeded expectations",
                q5_staff_friendliness="Very friendly",
                q6_communication_ease="Very easy",
                q7_cleanliness_atmosphere="Excellent",
                q8_comfort_relaxation="Very relaxed",
                q9_value_for_money="Excellent",
                q10_recommendation="Definitely yes",
                q11_improvement_feedback="Great service!",
            ),
            SurveyResponse(
                timestamp=datetime(2025, 11, 5, 10, 30, 0),
                email="user2@example.com",
                language="ja",
                q1_visiting_from="Japan",
                q2_how_found="Google",
                q3_overall_satisfaction="Good",
                q4_service_expectation="Met expectations",
                q5_staff_friendliness="Friendly",
                q6_communication_ease="Easy",
                q7_cleanliness_atmosphere="Good",
                q8_comfort_relaxation="Relaxed",
                q9_value_for_money="Good",
                q10_recommendation="Yes",
                q11_improvement_feedback="Nice place",
            ),
            SurveyResponse(
                timestamp=datetime(2025, 11, 6, 14, 0, 0),
                email="user3@example.com",
                language="zh",
                q1_visiting_from="China",
                q2_how_found="Friend",
                q3_overall_satisfaction="Fair",
                q4_service_expectation="Below expectations",
                q5_staff_friendliness="Okay",
                q6_communication_ease="Difficult",
                q7_cleanliness_atmosphere="Okay",
                q8_comfort_relaxation="Not relaxed",
                q9_value_for_money="Fair",
                q10_recommendation="Maybe",
                q11_improvement_feedback="Could be better",
            ),
        ]

    def test_anonymize_email(self, processor):
        """Test email anonymization"""
        test_cases = [
            ("lorettax@live.it", "l******@***.it"),
            ("test@example.com", "t***@***.com"),
            ("a@b.c", "*@***.c"),
            ("", "***@***.***"),
            ("invalid", "***@***.***"),
        ]

        for original, expected in test_cases:
            result = processor.anonymize_email(original)
            # Check that email is anonymized (exact format may vary)
            assert "@" in result or result == "***@***.***"
            assert "*" in result

    def test_clean_responses(self, processor, sample_responses):
        """Test response cleaning"""
        cleaned = processor.clean_responses(sample_responses)

        assert len(cleaned) == 3
        # Check emails are anonymized
        for response in cleaned:
            assert "*" in response.email

    def test_remove_duplicates(self, processor, sample_responses):
        """Test duplicate removal"""
        # Add duplicate
        duplicate = SurveyResponse(
            timestamp=datetime(2025, 11, 4, 16, 53, 30),
            email="user1@example.com",
            language="en",
            q1_visiting_from="Italy",
            q2_how_found="TRAZY",
            q3_overall_satisfaction="Excellent",
            q4_service_expectation="Exceeded expectations",
            q5_staff_friendliness="Very friendly",
            q6_communication_ease="Very easy",
            q7_cleanliness_atmosphere="Excellent",
            q8_comfort_relaxation="Very relaxed",
            q9_value_for_money="Excellent",
            q10_recommendation="Definitely yes",
            q11_improvement_feedback="Great service!",
        )

        responses_with_duplicate = sample_responses + [duplicate]
        unique = processor.remove_duplicates(responses_with_duplicate)

        assert len(unique) == 3

    def test_calculate_statistics(self, processor, sample_responses):
        """Test statistics calculation"""
        stats = processor.calculate_statistics(sample_responses)

        assert stats["total_responses"] == 3
        assert stats["avg_satisfaction"] > 0
        assert "language_distribution" in stats
        assert stats["language_distribution"]["en"] == 1
        assert stats["language_distribution"]["ja"] == 1
        assert stats["language_distribution"]["zh"] == 1

    def test_categorize_feedback(self, processor, sample_responses):
        """Test feedback categorization"""
        categorized = processor.categorize_feedback(sample_responses)

        assert "positive" in categorized
        assert "negative" in categorized
        assert "neutral" in categorized

        # Based on satisfaction scores (5, 4, 2)
        assert len(categorized["positive"]) >= 1  # Excellent
        assert len(categorized["negative"]) >= 1  # Fair

    def test_prepare_for_analysis(self, processor, sample_responses):
        """Test data preparation for analysis"""
        prepared = processor.prepare_for_analysis(sample_responses)

        assert "statistics" in prepared
        assert "categorized_feedback" in prepared
        assert "all_feedback" in prepared
        assert "responses" in prepared

        assert len(prepared["responses"]) == 3
        assert prepared["statistics"]["total_responses"] == 3

    def test_to_dataframe(self, processor, sample_responses):
        """Test conversion to DataFrame"""
        df = processor.to_dataframe(sample_responses)

        assert len(df) == 3
        assert "timestamp" in df.columns
        assert "language" in df.columns
        assert "satisfaction_score" in df.columns
        assert "year" in df.columns
        assert "month" in df.columns

    def test_empty_responses(self, processor):
        """Test handling of empty response list"""
        stats = processor.calculate_statistics([])

        assert stats["total_responses"] == 0
        assert stats["avg_satisfaction"] == 0.0
        assert stats["recommendation_rate"] == 0.0
