# Gemini API 사용 가이드

## Gemini 선택 이유

### Claude 대신 Gemini를 사용하는 이유

1. **비용 효율성**
   - Gemini 1.5 Flash: 무료 티어 제공
   - Gemini 1.5 Pro: Claude 대비 저렴

2. **한국어 지원**
   - Google의 우수한 다국어 모델
   - 한중일 언어 처리 특화

3. **통합 편의성**
   - 이미 Google Sheets API 사용 중
   - Google 생태계 통합

4. **성능**
   - 긴 컨텍스트 윈도우 (최대 2M 토큰)
   - 빠른 응답 속도

## API 키 발급

### 1단계: Google AI Studio 접속

1. [Google AI Studio](https://makersuite.google.com/app/apikey) 접속
2. Google 계정으로 로그인

### 2단계: API 키 생성

1. 좌측 메뉴에서 **"Get API key"** 클릭
2. **"Create API key"** 버튼 클릭
3. 프로젝트 선택 또는 새 프로젝트 생성
4. API 키 복사

### 3단계: API 키 설정

`.env` 파일에 API 키 입력:

```env
GEMINI_API_KEY=your-api-key-here
```

## 모델 선택

### Gemini 1.5 Flash (권장)
- **용도**: 일반적인 분석 작업
- **특징**: 빠르고 비용 효율적
- **무료 티어**: 분당 15 요청
- **가격**: 매우 저렴

```env
GEMINI_MODEL=gemini-1.5-flash
```

### Gemini 1.5 Pro
- **용도**: 복잡한 분석, 긴 문서
- **특징**: 더 높은 품질
- **무료 티어**: 분당 2 요청
- **가격**: Flash 대비 약간 비쌈

```env
GEMINI_MODEL=gemini-1.5-pro
```

## AI 분석 기능

### 1. 감정 분석
```python
from src.analyzers.gemini_analyzer import GeminiAnalyzer

analyzer = GeminiAnalyzer()

result = analyzer.analyze_sentiment(
    feedback="Great service! Very professional staff.",
    language="en"
)

# 결과:
# {
#   "sentiment": "positive",
#   "confidence": 0.95,
#   "key_points": ["great service", "professional staff"],
#   "emotions": ["satisfaction", "happiness"]
# }
```

### 2. 주제 추출
```python
feedbacks = [
    "Staff was very friendly",
    "Clean salon, great atmosphere",
    "Excellent haircut result"
]

topics = analyzer.extract_topics(feedbacks)

# 결과:
# {
#   "main_topics": [
#     {"topic": "Staff friendliness", "frequency": 1},
#     {"topic": "Cleanliness", "frequency": 1}
#   ]
# }
```

### 3. 인사이트 생성
```python
insights = analyzer.generate_insights(prepared_data)

# 결과:
# {
#   "executive_summary": "전반적으로 높은 만족도...",
#   "key_findings": [...],
#   "action_items": [...]
# }
```

### 4. 월간 보고서 요약
```python
summary = analyzer.create_summary(
    year=2025,
    month=11,
    analysis_data=complete_data
)
```

## 비용 안내

### 무료 티어
- **Gemini 1.5 Flash**: 분당 15 요청
- **Gemini 1.5 Pro**: 분당 2 요청
- **제한**: 일일 1,500 요청

### 예상 비용 (유료 전환 시)
응답 1000개 기준:
- **Gemini 1.5 Flash**: $1-2/월
- **Gemini 1.5 Pro**: $5-10/월

Claude 3.5 Sonnet 대비 50-70% 저렴

## 사용 제한

### 무료 티어 제한
1. **속도 제한**
   - Flash: 분당 15 요청
   - Pro: 분당 2 요청

2. **대응 방법**
   - 코드에 자동 재시도 로직 포함
   - 요청 간 지연 추가 (0.5초)

### 토큰 제한
- **입력**: 최대 2M 토큰
- **출력**: 최대 8K 토큰

## 프롬프트 템플릿

프롬프트는 `config/prompts/` 폴더에 저장됩니다:

- `sentiment_analysis.txt` - 감정 분석
- `topic_extraction.txt` - 주제 추출
- `insight_generation.txt` - 인사이트 생성
- `report_summary.txt` - 보고서 요약

### 커스터마이징

프롬프트를 수정하여 분석 결과를 조정할 수 있습니다:

```txt
# config/prompts/sentiment_analysis.txt

당신은 고객 피드백 분석 전문가입니다.
다음 고객 피드백을 분석하여 JSON 형식으로 반환해주세요.

언어: {language}
피드백: {feedback}

...
```

## 테스트

### Gemini API 연결 테스트

```bash
python -c "from src.analyzers.gemini_analyzer import GeminiAnalyzer; analyzer = GeminiAnalyzer(); print('Gemini API 연결 성공!')"
```

### 간단한 분석 테스트

```python
from src.analyzers.gemini_analyzer import GeminiAnalyzer

analyzer = GeminiAnalyzer()

result = analyzer.analyze_sentiment(
    "정말 훌륭한 서비스였습니다!",
    "ko"
)

print(result)
```

## 문제 해결

### API 키 오류
```
Error: Invalid API key
```
**해결**: `.env` 파일의 `GEMINI_API_KEY` 확인

### 속도 제한 오류
```
Error: Resource exhausted
```
**해결**:
- 무료 티어 제한 초과
- 잠시 기다린 후 재시도
- 또는 유료 플랜 전환

### JSON 파싱 오류
```
Error: Could not parse JSON
```
**해결**: 프롬프트 템플릿 수정하여 더 명확한 JSON 형식 요청

## 참고 자료

- [Gemini API 문서](https://ai.google.dev/docs)
- [Google AI Studio](https://makersuite.google.com/)
- [가격 정보](https://ai.google.dev/pricing)
- [Python SDK](https://github.com/google/generative-ai-python)
