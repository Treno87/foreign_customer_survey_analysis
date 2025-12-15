"""
Data models for survey responses
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class SurveyResponse:
    """Represents a single survey response"""

    # Metadata
    timestamp: datetime
    email: str
    language: str  # 'en', 'ja', 'zh'

    # Survey questions
    q1_visiting_from: str  # Where are you visiting from?
    q2_how_found: str  # How did you find out about us?
    q3_overall_satisfaction: str  # Overall experience satisfaction
    q4_service_expectation: str  # Service result vs expectations
    q5_staff_friendliness: str  # Staff friendliness/professionalism
    q6_communication_ease: str  # Communication ease
    q7_cleanliness_atmosphere: str  # Cleanliness and atmosphere
    q8_comfort_relaxation: str  # Comfort and relaxation
    q9_value_for_money: str  # Value for money
    q10_recommendation: str  # Would recommend?
    q11_improvement_feedback: Optional[str] = None  # Optional feedback

    def __post_init__(self):
        """Validate and convert data types after initialization"""
        if isinstance(self.timestamp, str):
            self.timestamp = self._parse_timestamp(self.timestamp)

    @staticmethod
    def _parse_timestamp(ts_string: str) -> datetime:
        """Parse Korean timestamp format"""
        # Format: "2025. 11. 4 오후 4:53:30"
        try:
            # Try standard formats first
            for fmt in [
                "%Y. %m. %d 오후 %I:%M:%S",
                "%Y. %m. %d 오전 %I:%M:%S",
                "%Y-%m-%d %H:%M:%S",
                "%m/%d/%Y %H:%M:%S",
            ]:
                try:
                    return datetime.strptime(ts_string, fmt)
                except ValueError:
                    continue

            # If standard formats fail, try parsing manually
            import re
            match = re.match(r"(\d{4})\.\s*(\d{1,2})\.\s*(\d{1,2})\s+(오전|오후)\s+(\d{1,2}):(\d{1,2}):(\d{1,2})", ts_string)
            if match:
                year, month, day, period, hour, minute, second = match.groups()
                hour = int(hour)
                if period == "오후" and hour != 12:
                    hour += 12
                elif period == "오전" and hour == 12:
                    hour = 0
                return datetime(int(year), int(month), int(day), hour, int(minute), int(second))

            raise ValueError(f"Unable to parse timestamp: {ts_string}")
        except Exception as e:
            raise ValueError(f"Error parsing timestamp '{ts_string}': {e}")

    @property
    def satisfaction_score(self) -> int:
        """Convert overall satisfaction to numeric score (1-5)"""
        satisfaction_map = {
            "Excellent": 5,
            "Good": 4,
            "Okay": 3,
            "Fair": 2,
            "Poor": 1,
            # Add other language variations if needed
        }
        return satisfaction_map.get(self.q3_overall_satisfaction, 0)

    @property
    def would_recommend(self) -> bool:
        """Convert recommendation to boolean"""
        return "yes" in self.q10_recommendation.lower()

    @property
    def has_feedback(self) -> bool:
        """Check if optional feedback is provided"""
        return bool(self.q11_improvement_feedback and self.q11_improvement_feedback.strip())

    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "timestamp": self.timestamp.isoformat(),
            "email": self.email,
            "language": self.language,
            "q1_visiting_from": self.q1_visiting_from,
            "q2_how_found": self.q2_how_found,
            "q3_overall_satisfaction": self.q3_overall_satisfaction,
            "q4_service_expectation": self.q4_service_expectation,
            "q5_staff_friendliness": self.q5_staff_friendliness,
            "q6_communication_ease": self.q6_communication_ease,
            "q7_cleanliness_atmosphere": self.q7_cleanliness_atmosphere,
            "q8_comfort_relaxation": self.q8_comfort_relaxation,
            "q9_value_for_money": self.q9_value_for_money,
            "q10_recommendation": self.q10_recommendation,
            "q11_improvement_feedback": self.q11_improvement_feedback,
            "satisfaction_score": self.satisfaction_score,
            "would_recommend": self.would_recommend,
        }


@dataclass
class MonthlyAnalysisData:
    """Aggregated data for monthly analysis"""

    year: int
    month: int
    total_responses: int
    language_distribution: dict  # {'en': 10, 'ja': 5, 'zh': 8}
    avg_satisfaction: float
    responses: list  # List of SurveyResponse objects

    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "year": self.year,
            "month": self.month,
            "total_responses": self.total_responses,
            "language_distribution": self.language_distribution,
            "avg_satisfaction": self.avg_satisfaction,
            "responses": [r.to_dict() for r in self.responses],
        }
