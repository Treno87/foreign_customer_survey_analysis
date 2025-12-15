# Customer Satisfaction Survey Auto-Analysis System

구글 시트에 수집된 다국어(중국어, 일본어, 영어) 고객만족도 설문조사 데이터를 AI를 활용하여 자동으로 분석하고 월말 보고서를 생성하는 시스템입니다.

## 주요 기능

- 구글 시트에서 다국어 설문 데이터 자동 수집
- Google Gemini AI를 활용한 감정 분석 및 인사이트 생성
- 데이터 시각화 및 PDF 보고서 자동 생성
- 월말 자동 실행 및 Slack 전송

## 문서

- **[프로젝트 현황](docs/PROJECT_STATUS.md)** - 현재 구현 상태 및 진행률
- **[설치 가이드](docs/SETUP_GUIDE.md)** - 상세한 설치 및 설정 방법
- **[Gemini API 가이드](docs/GEMINI_API_GUIDE.md)** - Gemini AI 설정 및 사용법
- **[AI 전략](docs/ai_strategy.md)** - AI 활용 계획
- **[시스템 아키텍처](docs/architecture.md)** - 전체 구조 설계
- **[기술 스택](docs/stack.md)** - 사용 기술 및 라이브러리
- **[작업 계획](docs/task.md)** - 단계별 구현 계획

## 프로젝트 구조

```
customer_satisfaction_survey/
├── src/
│   ├── collectors/      # 구글 시트 데이터 수집
│   ├── processors/      # 데이터 정제 및 처리
│   ├── analyzers/       # AI 분석 (Claude API)
│   ├── generators/      # 보고서 생성 및 시각화
│   ├── schedulers/      # 작업 스케줄링
│   └── utils/           # 유틸리티 함수
├── config/
│   ├── settings.py      # 설정 관리
│   └── prompts/         # AI 프롬프트 템플릿
├── templates/           # 보고서 템플릿
├── tests/               # 테스트 코드
├── outputs/             # 생성된 보고서
├── logs/                # 로그 파일
└── main.py              # 메인 실행 파일
```

## 필수 요구사항

- Python 3.11 이상
- Google Cloud Platform 계정 (Google Sheets API 사용)
- Google AI Studio 계정 (Gemini API 사용)
- Slack Webhook URL

## 설치 방법

### 1. 저장소 클론 및 가상환경 설정

```bash
cd customer_satisfaction_survey
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 2. 의존성 설치

```bash
pip install -r requirements.txt
```

### 3. 환경 변수 설정

`.env.example` 파일을 `.env`로 복사하고 필요한 값을 입력합니다:

```bash
cp .env.example .env
```

`.env` 파일을 편집하여 다음 항목을 설정:

```env
# Google Sheets
GOOGLE_SHEET_ID=your-sheet-id-here
GOOGLE_CREDENTIALS_PATH=credentials.json

# Gemini API
GEMINI_API_KEY=your-gemini-api-key

# Slack
SLACK_WEBHOOK_URL=your-slack-webhook-url
SLACK_CHANNEL=#customer-satisfaction
```

### 4. Google Cloud 설정

1. [Google Cloud Console](https://console.cloud.google.com/)에서 새 프로젝트 생성
2. Google Sheets API 활성화
3. 서비스 계정 생성
4. 서비스 계정 키(JSON) 다운로드 → `credentials.json`으로 저장
5. 구글 시트에 서비스 계정 이메일 공유 권한 부여 (읽기 권한)

### 5. Gemini API 키 발급

1. [Google AI Studio](https://makersuite.google.com/app/apikey)에서 API 키 생성
2. API 키 복사
3. `.env` 파일에 API 키 입력

자세한 내용은 [Gemini API 가이드](docs/GEMINI_API_GUIDE.md)를 참고하세요.

### 6. Slack Webhook 설정

1. Slack 워크스페이스에서 [Incoming Webhooks](https://api.slack.com/messaging/webhooks) 설정
2. 채널 선택 후 Webhook URL 생성
3. `.env` 파일에 Webhook URL 입력

## 사용 방법

### 테스트 실행

각 모듈이 정상 작동하는지 확인:

```bash
# Google Sheets 연결 테스트
python -m pytest tests/test_collector.py

# Claude API 연결 테스트
python -m pytest tests/test_analyzer.py

# 전체 테스트 실행
pytest
```

### 연결 테스트

먼저 Google Sheets 연결을 테스트합니다:

```bash
python test_connection.py
```

### 수동 분석 실행 (구현 예정)

특정 월의 데이터를 분석하려면:

```bash
python main.py --year 2024 --month 12
```

### 자동 스케줄링 실행 (구현 예정)

월말에 자동으로 분석을 실행하려면:

```bash
python main.py --schedule
```

프로그램이 백그라운드에서 실행되며, 매월 말일에 자동으로 분석을 수행합니다.

## 구글 시트 데이터 형식

시트는 다음과 같은 구조를 가정합니다:

**탭 이름**: Chinese, Japanese, English

**컬럼 구조** (예시):
| 타임스탬프 | 만족도 점수 | 카테고리 | 피드백 내용 |
|-----------|------------|----------|------------|
| 2024-12-01 10:30:00 | 8 | 제품 품질 | 매우 만족합니다 |

필수 컬럼:
- 타임스탬프 (날짜/시간)
- 만족도 점수 (숫자)
- 피드백 내용 (텍스트)

## 보고서 내용

생성되는 보고서에는 다음 내용이 포함됩니다:

1. **Executive Summary**: 전체 요약
2. **주요 통계**:
   - 총 응답 수
   - 평균 만족도
   - 언어별 분포
3. **감정 분석**: 긍정/부정/중립 비율
4. **주제 분석**: 주요 피드백 주제
5. **언어별 인사이트**: 언어/지역별 차이점
6. **개선 권장사항**: AI가 제안하는 액션 아이템
7. **시각화**: 차트 및 그래프

## 개발

### 코드 스타일

프로젝트는 다음 도구를 사용합니다:

```bash
# 코드 포매팅
black .

# 린팅
flake8 .

# Import 정렬
isort .

# 타입 체킹
mypy src/
```

### 테스트

```bash
# 전체 테스트 실행
pytest

# 커버리지 포함
pytest --cov=src --cov-report=html
```

## 문제 해결

### Google Sheets API 오류

```
google.auth.exceptions.DefaultCredentialsError
```

**해결**: `credentials.json` 파일이 프로젝트 루트에 있는지 확인하세요.

### Claude API 오류

```
anthropic.APIError: Invalid API key
```

**해결**: `.env` 파일의 `ANTHROPIC_API_KEY`가 올바른지 확인하세요.

### 폰트 오류 (PDF 생성 시)

한중일 문자가 깨지는 경우:

**Windows**: 시스템에 설치된 폰트 사용 (자동)
**Linux**: `apt-get install fonts-noto-cjk` 설치
**Mac**: 시스템 폰트 사용 (자동)

## 비용 안내

예상 월간 비용 (응답 1000개 기준):

- Gemini API: 무료 (무료 티어) 또는 $1-2 (유료)
- Google Cloud: 무료 (할당량 내)
- Slack: 무료

**Gemini 무료 티어**: 분당 15 요청 (Flash 모델)

## 라이선스

이 프로젝트는 내부용으로 제작되었습니다.

## 지원

문제가 발생하면 프로젝트 관리자에게 문의하세요.
