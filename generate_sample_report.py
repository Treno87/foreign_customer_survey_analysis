"""
Generate sample report for demonstration
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from datetime import datetime
from src.generators.report_generator import ReportGenerator

# Sample data
sample_data = {
    "report_title": "2025년 11월 고객만족도 분석 보고서",
    "period": "2025년 11월",
    "generated_at": datetime.now().strftime("%Y년 %m월 %d일 %H:%M"),

    # Key metrics
    "total_responses": 33,
    "avg_satisfaction": 4.5,
    "recommendation_rate": 87.9,

    # Executive summary
    "executive_summary": """
    2025년 11월 고객만족도 조사 결과, 총 33명의 고객이 응답해주셨습니다.
    평균 만족도는 4.5/5점으로 매우 우수한 수준을 기록했으며, 추천 의향률도 87.9%로 높게 나타났습니다.
    특히 영어권 고객들의 만족도가 높았으며, 스태프의 친절함과 전문성에 대한 긍정적인 피드백이 다수 확인되었습니다.
    다만 일부 고객들이 언어 소통의 어려움을 지적하여, 다국어 지원 강화가 필요한 것으로 판단됩니다.
    """,

    # Highlights
    "highlights": [
        "평균 만족도 4.5/5 달성 (전월 대비 0.3점 상승)",
        "추천 의향률 87.9%로 목표치(85%) 초과 달성",
        "영어권 고객 25명 응답으로 가장 높은 비율 차지",
        "스태프 친절도 및 전문성에 대한 긍정 피드백 다수",
        "청결도와 분위기에 대한 높은 평가"
    ],

    # Concerns
    "concerns": [
        "일본어권 고객 응답 없음 - 마케팅 강화 필요",
        "일부 고객의 언어 소통 어려움 지적",
        "가격 대비 가치에 대한 개선 요청 있음"
    ],

    # Action items
    "action_items": [
        {
            "priority": "high",
            "action": "다국어 의사소통 지원 시스템 구축 (번역 앱, 다국어 메뉴)",
            "expected_impact": "언어 장벽 해소 및 고객 만족도 0.2-0.3점 향상 예상"
        },
        {
            "priority": "high",
            "action": "일본 관광객 타겟 마케팅 강화 (일본 여행 플랫폼 등록)",
            "expected_impact": "일본어권 고객 20% 증가 예상"
        },
        {
            "priority": "medium",
            "action": "가격 정책 재검토 및 패키지 상품 개발",
            "expected_impact": "가성비 만족도 향상 및 재방문율 10% 증가"
        },
        {
            "priority": "low",
            "action": "온라인 예약 시스템 개선",
            "expected_impact": "예약 편의성 향상 및 노쇼율 5% 감소"
        }
    ],

    # Language insights
    "language_insights": {
        "en": "영어권 고객들은 스태프의 친절함과 전문성을 가장 높이 평가했습니다. 특히 이탈리아와 벨기에 고객들의 만족도가 매우 높았으며, '편안한 분위기'와 '깨끗한 환경'에 대한 언급이 많았습니다.",
        "ja": "일본어권 고객 응답이 없어 정확한 분석이 어렵습니다. 일본 관광객을 대상으로 한 적극적인 마케팅이 필요합니다.",
        "zh": "중국어권 고객들은 서비스 품질에 만족했으나, 가격 대비 가치에 대한 기대가 높은 편입니다. 프로모션 및 패키지 상품 개발을 통한 접근이 효과적일 것으로 판단됩니다."
    },

    # Customer voice
    "customer_voice": {
        "best_feedback": "I like the staff, very polite and very easy talk with them, very beautiful place and very professional",
        "improvement_feedback": "언어 소통이 조금 어려웠지만, 직원분들이 친절하게 노력해주셔서 감사했습니다. 다국어 메뉴가 있으면 더 좋을 것 같아요."
    },

    # Charts (using placeholder - in real scenario these would be base64 images)
    "charts": {}
}

# Generate report
print("Generating sample report...")
report_gen = ReportGenerator()

html = report_gen.render_html(sample_data)

# Save
output_path = Path("outputs/sample_report.html")
output_path.parent.mkdir(parents=True, exist_ok=True)
output_path.write_text(html, encoding="utf-8")

print(f"✓ Sample report generated: {output_path}")
print(f"\nOpen in browser: file:///{output_path.absolute()}")
