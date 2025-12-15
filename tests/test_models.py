"""
Unit tests for data models
"""
from datetime import datetime

import pytest

from src.utils.models import SurveyResponse


class TestSurveyResponse:
    """Test SurveyResponse model"""

    def test_create_response(self):
        """Test creating a survey response"""
        response = SurveyResponse(
            timestamp=datetime(2025, 11, 4, 16, 53, 30),
            email="test@example.com",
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

        assert response.language == "en"
        assert response.q1_visiting_from == "Italy"
        assert response.satisfaction_score == 5
        assert response.would_recommend is True
        assert response.has_feedback is True

    def test_timestamp_parsing(self):
        """Test Korean timestamp parsing"""
        response = SurveyResponse(
            timestamp="2025. 11. 4 오후 4:53:30",
            email="test@example.com",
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
        )

        assert isinstance(response.timestamp, datetime)
        assert response.timestamp.year == 2025
        assert response.timestamp.month == 11
        assert response.timestamp.day == 4

    def test_satisfaction_score_mapping(self):
        """Test satisfaction score conversion"""
        test_cases = [
            ("Excellent", 5),
            ("Good", 4),
            ("Okay", 3),
            ("Fair", 2),
            ("Poor", 1),
        ]

        for satisfaction, expected_score in test_cases:
            response = SurveyResponse(
                timestamp=datetime.now(),
                email="test@example.com",
                language="en",
                q1_visiting_from="Italy",
                q2_how_found="TRAZY",
                q3_overall_satisfaction=satisfaction,
                q4_service_expectation="Met expectations",
                q5_staff_friendliness="Friendly",
                q6_communication_ease="Easy",
                q7_cleanliness_atmosphere="Good",
                q8_comfort_relaxation="Relaxed",
                q9_value_for_money="Good",
                q10_recommendation="Yes",
            )
            assert response.satisfaction_score == expected_score

    def test_recommendation_detection(self):
        """Test recommendation detection"""
        test_cases = [
            ("Definitely yes", True),
            ("Yes", True),
            ("Maybe", False),
            ("No", False),
            ("Definitely no", False),
        ]

        for recommendation, expected in test_cases:
            response = SurveyResponse(
                timestamp=datetime.now(),
                email="test@example.com",
                language="en",
                q1_visiting_from="Italy",
                q2_how_found="TRAZY",
                q3_overall_satisfaction="Excellent",
                q4_service_expectation="Met expectations",
                q5_staff_friendliness="Friendly",
                q6_communication_ease="Easy",
                q7_cleanliness_atmosphere="Good",
                q8_comfort_relaxation="Relaxed",
                q9_value_for_money="Good",
                q10_recommendation=recommendation,
            )
            assert response.would_recommend == expected

    def test_has_feedback(self):
        """Test feedback detection"""
        # With feedback
        response1 = SurveyResponse(
            timestamp=datetime.now(),
            email="test@example.com",
            language="en",
            q1_visiting_from="Italy",
            q2_how_found="TRAZY",
            q3_overall_satisfaction="Excellent",
            q4_service_expectation="Met expectations",
            q5_staff_friendliness="Friendly",
            q6_communication_ease="Easy",
            q7_cleanliness_atmosphere="Good",
            q8_comfort_relaxation="Relaxed",
            q9_value_for_money="Good",
            q10_recommendation="Yes",
            q11_improvement_feedback="Great service!",
        )
        assert response1.has_feedback is True

        # Without feedback
        response2 = SurveyResponse(
            timestamp=datetime.now(),
            email="test@example.com",
            language="en",
            q1_visiting_from="Italy",
            q2_how_found="TRAZY",
            q3_overall_satisfaction="Excellent",
            q4_service_expectation="Met expectations",
            q5_staff_friendliness="Friendly",
            q6_communication_ease="Easy",
            q7_cleanliness_atmosphere="Good",
            q8_comfort_relaxation="Relaxed",
            q9_value_for_money="Good",
            q10_recommendation="Yes",
            q11_improvement_feedback=None,
        )
        assert response2.has_feedback is False

    def test_to_dict(self):
        """Test conversion to dictionary"""
        response = SurveyResponse(
            timestamp=datetime(2025, 11, 4, 16, 53, 30),
            email="test@example.com",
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
        )

        data = response.to_dict()
        assert isinstance(data, dict)
        assert data["language"] == "en"
        assert data["satisfaction_score"] == 5
        assert data["would_recommend"] is True
