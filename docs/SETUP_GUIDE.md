# Setup Guide - 설치 가이드

이 문서는 고객만족도 설문조사 자동 분석 시스템을 처음부터 설정하는 방법을 단계별로 설명합니다.

## 목차

1. [사전 요구사항](#사전-요구사항)
2. [Google Cloud Platform 설정](#google-cloud-platform-설정)
3. [프로젝트 설치](#프로젝트-설치)
4. [Claude API 설정](#claude-api-설정)
5. [Slack 웹훅 설정](#slack-웹훅-설정)
6. [연결 테스트](#연결-테스트)
7. [문제 해결](#문제-해결)

---

## 사전 요구사항

시작하기 전에 다음이 필요합니다:

- Python 3.11 이상
- Google 계정
- Anthropic 계정 (Claude API)
- Slack 워크스페이스 관리자 권한

---

## Google Cloud Platform 설정

### 1단계: Google Cloud Console 접속

1. [Google Cloud Console](https://console.cloud.google.com/) 접속
2. 로그인 후 새 프로젝트 생성
   - 프로젝트 이름: `customer-satisfaction-survey` (또는 원하는 이름)

### 2단계: Google Sheets API 활성화

1. 좌측 메뉴에서 **"API 및 서비스"** > **"라이브러리"** 클릭
2. 검색창에 **"Google Sheets API"** 입력
3. **"Google Sheets API"** 클릭 후 **"사용"** 버튼 클릭

### 3단계: 서비스 계정 생성

1. 좌측 메뉴에서 **"API 및 서비스"** > **"사용자 인증 정보"** 클릭
2. 상단의 **"사용자 인증 정보 만들기"** > **"서비스 계정"** 클릭
3. 서비스 계정 세부정보 입력:
   - 서비스 계정 이름: `survey-collector`
   - 서비스 계정 ID: 자동 생성됨
   - 설명: `Survey data collector service account`
4. **"만들기 및 계속하기"** 클릭
5. 역할 선택: **"뷰어"** (읽기 전용)
6. **"계속"** 클릭 후 **"완료"** 클릭

### 4단계: 서비스 계정 키 생성

1. 방금 생성한 서비스 계정을 클릭
2. **"키"** 탭으로 이동
3. **"키 추가"** > **"새 키 만들기"** 클릭
4. 키 유형: **JSON** 선택
5. **"만들기"** 클릭
6. JSON 파일이 자동으로 다운로드됨

### 5단계: 인증 정보 파일 배치

1. 다운로드한 JSON 파일 이름을 `credentials.json`으로 변경
2. 프로젝트 루트 디렉토리에 배치:
   ```
   customer_satisfaction_survey/
   ├── credentials.json  ← 여기에 배치
   ├── .env
   └── ...
   ```

### 6단계: Google Sheets 공유

1. 구글 시트 열기: `https://docs.google.com/spreadsheets/d/1NDZPhdmg1FPpUgyD9aT_4yqANvSIfKxwDPY2s-dhyp4/edit`
2. 우측 상단 **"공유"** 버튼 클릭
3. `credentials.json` 파일에서 서비스 계정 이메일 확인:
   ```json
   {
     "client_email": "survey-collector@project-id.iam.gserviceaccount.com"
   }
   ```
4. 이 이메일 주소를 구글 시트에 **뷰어 권한**으로 추가
5. **"공유"** 클릭

---

## 프로젝트 설치

### 1단계: 가상환경 생성

Windows:
```bash
cd customer_satisfaction_survey
python -m venv venv
venv\Scripts\activate
```

Mac/Linux:
```bash
cd customer_satisfaction_survey
python3 -m venv venv
source venv/bin/activate
```

### 2단계: 패키지 설치

```bash
pip install -r requirements.txt
```

설치 시간: 약 2-3분

### 3단계: 환경 변수 설정

`.env` 파일이 이미 생성되어 있습니다. 다음 항목을 확인/수정하세요:

```env
# Google Sheets - 이미 설정됨
GOOGLE_SHEET_ID=1NDZPhdmg1FPpUgyD9aT_4yqANvSIfKxwDPY2s-dhyp4
GOOGLE_CREDENTIALS_PATH=credentials.json

# 탭 이름 - 이미 설정됨
TAB_CHINESE=Chinese
TAB_JAPANESE=Japanese
TAB_ENGLISH=English

# Claude API - 아래에서 설정
ANTHROPIC_API_KEY=your-api-key-here

# Slack - 아래에서 설정
SLACK_WEBHOOK_URL=your-slack-webhook-url-here
SLACK_CHANNEL=#customer-satisfaction
```

---

## Claude API 설정

### 1단계: Anthropic 계정 생성

1. [Anthropic Console](https://console.anthropic.com/) 접속
2. 계정 생성 또는 로그인
3. 결제 정보 등록 (사용량 기반 과금)

### 2단계: API 키 생성

1. 좌측 메뉴에서 **"API Keys"** 클릭
2. **"Create Key"** 버튼 클릭
3. 키 이름 입력: `survey-analyzer`
4. **"Create Key"** 클릭
5. API 키 복사 (한 번만 표시됨!)

### 3단계: API 키 설정

`.env` 파일에서 다음 라인 수정:
```env
ANTHROPIC_API_KEY=sk-ant-api03-your-actual-api-key-here
```

### 비용 안내

예상 월간 비용 (응답 1000개 기준):
- Claude 3.5 Sonnet: $10-15/월
- 첫 달 무료 크레딧 제공 ($5)

---

## Slack 웹훅 설정

### 1단계: Slack App 생성

1. [Slack API](https://api.slack.com/apps) 접속
2. **"Create New App"** 클릭
3. **"From scratch"** 선택
4. App 이름: `Survey Report Bot`
5. 워크스페이스 선택
6. **"Create App"** 클릭

### 2단계: Incoming Webhooks 활성화

1. 좌측 메뉴에서 **"Incoming Webhooks"** 클릭
2. **"Activate Incoming Webhooks"** 토글을 켜기 (On)
3. 하단의 **"Add New Webhook to Workspace"** 클릭
4. 채널 선택 (예: `#customer-satisfaction`)
5. **"허용"** 클릭

### 3단계: Webhook URL 복사

1. Webhook URL이 생성됨:
   ```
   https://hooks.slack.com/services/T00000000/B00000000/XXXXXXXXXXXXXXXXXXXX
   ```
2. 이 URL을 복사

### 4단계: Webhook URL 설정

`.env` 파일에서 다음 라인 수정:
```env
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/T00000000/B00000000/XXXXXXXXXXXXXXXXXXXX
SLACK_CHANNEL=#customer-satisfaction
```

---

## 연결 테스트

모든 설정이 완료되었으면 연결을 테스트합니다.

### 테스트 스크립트 실행

```bash
python test_connection.py
```

### 예상 출력

```
============================================================
Testing Customer Satisfaction Survey Data Collector
============================================================
✓ SheetCollector initialized

1. Testing Google Sheets connection...
✓ Connection test successful

2. Fetching sample data from each language tab...
✓ English tab: 3 responses
  Sample from English:
    Timestamp: 2025-11-04 16:53:30
    Country: Italy
    Satisfaction: Excellent
    Score: 5/5
✓ Japanese tab: 2 responses
✓ Chinese tab: 1 responses

3. Testing data processing...
✓ Total responses collected: 6

4. Statistics:
  Total responses: 6
  Average satisfaction: 4.5/5
  Recommendation rate: 83.3%
  Language distribution: {'en': 3, 'ja': 2, 'zh': 1}
  Top countries: ['Italy', 'Belgium', ...]

5. Feedback analysis:
  Positive feedback: 4
  Negative feedback: 0
  Neutral feedback: 2

============================================================
✓ All tests passed!
============================================================
```

### 문제 발생 시

아래 [문제 해결](#문제-해결) 섹션을 참고하세요.

---

## 문제 해결

### 1. Google Sheets API 오류

**오류:**
```
google.auth.exceptions.DefaultCredentialsError: Could not automatically determine credentials
```

**해결:**
- `credentials.json` 파일이 프로젝트 루트에 있는지 확인
- 파일 이름이 정확히 `credentials.json`인지 확인
- 파일 권한 확인 (읽기 가능해야 함)

---

**오류:**
```
gspread.exceptions.APIError: PERMISSION_DENIED
```

**해결:**
- 구글 시트에 서비스 계정 이메일이 공유되었는지 확인
- 최소 **뷰어** 권한이 있는지 확인
- 시트 ID가 `.env`에 올바르게 입력되었는지 확인

---

**오류:**
```
gspread.exceptions.WorksheetNotFound: Worksheet 'English' not found
```

**해결:**
- 구글 시트의 탭 이름이 정확히 `Chinese`, `Japanese`, `English`인지 확인
- 대소문자 구분됨
- `.env`의 탭 이름과 실제 탭 이름이 일치하는지 확인

---

### 2. Claude API 오류

**오류:**
```
anthropic.APIError: Invalid API key
```

**해결:**
- `.env` 파일의 `ANTHROPIC_API_KEY`가 올바른지 확인
- API 키는 `sk-ant-api03-`로 시작해야 함
- API 키를 다시 생성하고 교체

---

**오류:**
```
anthropic.APIError: Rate limit exceeded
```

**해결:**
- 요청 속도가 너무 빠름
- 잠시 기다린 후 재시도
- 프롬프트 크기를 줄여서 토큰 사용량 감소

---

### 3. Slack 웹훅 오류

**오류:**
```
slack_sdk.errors.SlackApiError: invalid_token
```

**해결:**
- Webhook URL이 올바른지 확인
- URL은 `https://hooks.slack.com/services/`로 시작해야 함
- Webhook을 다시 생성하고 교체

---

### 4. 패키지 설치 오류

**Windows에서 weasyprint 설치 실패:**

weasyprint는 GTK가 필요합니다:

1. [GTK3 다운로드](https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases)
2. 설치 후 시스템 재시작
3. `pip install weasyprint` 재시도

또는 대안으로 HTML 보고서만 사용:
```env
REPORT_FORMAT=html
```

---

### 5. 타임스탬프 파싱 오류

**오류:**
```
ValueError: Unable to parse timestamp
```

**해결:**
- 구글 시트의 타임스탬프 형식 확인
- 현재 지원 형식:
  - `2025. 11. 4 오후 4:53:30` (한국어)
  - `2025-11-04 16:53:30`
  - `11/04/2025 16:53:30`

다른 형식이 필요한 경우 `src/utils/models.py`의 `_parse_timestamp` 메서드 수정

---

## 다음 단계

모든 테스트를 통과했다면:

1. **Phase 4-5**: AI 분석 및 보고서 생성 모듈 구현
2. **Phase 6**: 월말 자동 실행 스케줄러 설정
3. **Phase 9**: 프로덕션 배포

개발을 계속하려면 `docs/task.md` 파일을 참고하세요.

---

## 추가 도움

문제가 계속 발생하면:
1. 로그 파일 확인: `logs/app_YYYY-MM-DD.log`
2. 에러 로그 확인: `logs/error_YYYY-MM-DD.log`
3. GitHub Issues에 문제 보고
