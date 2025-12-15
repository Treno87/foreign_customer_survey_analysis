# Implementation Task Plan

## 프로젝트 단계별 작업 계획

---

## Phase 1: 프로젝트 초기 설정 (1-2일)

### Task 1.1: 개발 환경 구축
- [ ] Python 3.11+ 설치 확인
- [ ] 가상환경 생성 및 활성화
  ```bash
  python -m venv venv
  source venv/bin/activate  # Windows: venv\Scripts\activate
  ```
- [ ] requirements.txt 생성 및 기본 패키지 설치
- [ ] .gitignore 파일 설정
- [ ] 프로젝트 디렉토리 구조 생성
  ```
  customer_satisfaction_survey/
  ├── src/
  │   ├── __init__.py
  │   ├── collectors/      # 데이터 수집
  │   ├── processors/      # 데이터 처리
  │   ├── analyzers/       # AI 분석
  │   ├── generators/      # 보고서 생성
  │   ├── schedulers/      # 작업 스케줄링
  │   └── utils/           # 유틸리티
  ├── config/
  │   ├── settings.py      # 설정 관리
  │   └── prompts/         # AI 프롬프트 템플릿
  ├── templates/           # 보고서 템플릿
  ├── tests/               # 테스트 코드
  ├── data/                # 로컬 데이터
  ├── outputs/             # 생성된 보고서
  ├── logs/                # 로그 파일
  ├── .env.example
  ├── .env
  ├── requirements.txt
  └── main.py
  ```

### Task 1.2: Google Sheets API 설정
- [ ] Google Cloud Console 프로젝트 생성
- [ ] Google Sheets API 활성화
- [ ] 서비스 계정 생성 및 credentials.json 다운로드
- [ ] 구글 시트에 서비스 계정 이메일 공유 권한 부여
- [ ] gspread 연동 테스트 코드 작성
  ```python
  # test_google_sheets.py
  import gspread
  from google.oauth2.service_account import Credentials

  def test_connection():
      scopes = ['https://www.googleapis.com/auth/spreadsheets.readonly']
      creds = Credentials.from_service_account_file('credentials.json', scopes=scopes)
      client = gspread.authorize(creds)

      # 시트 ID는 URL에서 확인
      sheet = client.open_by_key('YOUR_SHEET_ID')
      print(f"Connected to: {sheet.title}")
      print(f"Worksheets: {[ws.title for ws in sheet.worksheets()]}")
  ```

### Task 1.3: Claude API 설정
- [ ] Anthropic 계정 생성 및 API 키 발급
- [ ] .env 파일에 API 키 저장
- [ ] anthropic SDK 연동 테스트
  ```python
  # test_claude_api.py
  from anthropic import Anthropic
  import os
  from dotenv import load_dotenv

  load_dotenv()

  def test_claude_connection():
      client = Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
      message = client.messages.create(
          model="claude-3-5-sonnet-20241022",
          max_tokens=100,
          messages=[{"role": "user", "content": "Hello, Claude!"}]
      )
      print(message.content)
  ```

### Task 1.4: 설정 파일 작성
- [ ] config/settings.py 작성
  ```python
  from pydantic_settings import BaseSettings

  class Settings(BaseSettings):
      # Google Sheets
      google_sheet_id: str
      google_credentials_path: str = "credentials.json"

      # Claude API
      anthropic_api_key: str
      claude_model: str = "claude-3-5-sonnet-20241022"
      max_tokens: int = 4096

      # Language tabs
      language_tabs: dict = {
          "zh": "中国语",
          "ja": "日本语",
          "en": "英어"
      }

      # Scheduling
      analysis_day: int = -1  # 월말
      analysis_hour: int = 23

      # Report
      report_output_dir: str = "outputs"

      class Config:
          env_file = ".env"
  ```

---

## Phase 2: 데이터 수집 모듈 구현 (2-3일)

### Task 2.1: DataCollector 클래스 구현
- [ ] src/collectors/sheet_collector.py 생성
  ```python
  from dataclasses import dataclass
  from datetime import datetime
  import gspread
  import pandas as pd

  @dataclass
  class SheetCollector:
      sheet_id: str
      credentials_path: str

      def collect_monthly_data(self, year: int, month: int) -> dict:
          """언어별 탭에서 월간 데이터 수집"""
          pass

      def fetch_tab_data(self, tab_name: str) -> pd.DataFrame:
          """특정 탭 데이터 가져오기"""
          pass

      def filter_by_date(self, df: pd.DataFrame, year: int, month: int) -> pd.DataFrame:
          """날짜 범위로 필터링"""
          pass
  ```

### Task 2.2: 데이터 수집 로직 구현
- [ ] 구글 시트 연결 및 인증
- [ ] 언어별 탭(중국어, 일본어, 영어) 데이터 읽기
- [ ] 타임스탬프 기준 월간 데이터 필터링
- [ ] 데이터 검증 (필수 컬럼 확인)
- [ ] 에러 핸들링 (네트워크 오류, 권한 오류 등)

### Task 2.3: 단위 테스트 작성
- [ ] tests/test_collector.py 작성
- [ ] 모의 데이터로 테스트
- [ ] 예외 상황 테스트

---

## Phase 3: 데이터 처리 모듈 구현 (2-3일)

### Task 3.1: DataProcessor 클래스 구현
- [ ] src/processors/data_processor.py 생성
  ```python
  import pandas as pd
  from typing import List

  class DataProcessor:
      def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
          """데이터 정제"""
          # 결측치 처리
          # 중복 제거
          # 데이터 타입 변환
          pass

      def merge_multilingual_data(self, datasets: dict) -> pd.DataFrame:
          """언어별 데이터 병합"""
          pass

      def anonymize_pii(self, df: pd.DataFrame) -> pd.DataFrame:
          """개인정보 마스킹"""
          pass

      def prepare_for_analysis(self, df: pd.DataFrame) -> dict:
          """AI 분석용 데이터 준비"""
          pass
  ```

### Task 3.2: 데이터 정제 로직
- [ ] 결측치 처리 (빈 응답, null 값)
- [ ] 중복 응답 제거 (타임스탬프 + 내용 기준)
- [ ] 텍스트 정규화 (공백, 특수문자 처리)
- [ ] 만족도 점수 검증 (범위 확인)

### Task 3.3: 다국어 데이터 통합
- [ ] 언어별 DataFrame 병합
- [ ] 언어 컬럼 추가
- [ ] 인덱스 재설정

### Task 3.4: 개인정보 보호
- [ ] 이메일, 전화번호 등 PII 탐지
- [ ] 자동 마스킹 (예: email@example.com → ***@***.com)
- [ ] 로깅 시 민감정보 제외

### Task 3.5: 통계 계산
- [ ] 기본 통계 (평균, 중앙값, 표준편차)
- [ ] 언어별 분포
- [ ] 카테고리별 집계
- [ ] 시간별 추세

---

## Phase 4: AI 분석 모듈 구현 (3-4일)

### Task 4.1: 프롬프트 템플릿 작성
- [ ] config/prompts/sentiment_analysis.txt
  ```
  다음 고객 피드백을 분석하여 JSON 형식으로 반환해주세요.

  언어: {language}
  피드백: {feedback}

  다음 항목을 포함해주세요:
  1. sentiment: "positive", "negative", "neutral" 중 하나
  2. confidence: 0.0-1.0 사이의 확신도
  3. key_points: 주요 포인트 리스트
  4. emotion: 감정 (기쁨, 실망, 분노, 만족 등)

  출력 형식:
  {
    "sentiment": "...",
    "confidence": 0.0,
    "key_points": ["...", "..."],
    "emotion": "..."
  }
  ```

- [ ] config/prompts/topic_extraction.txt
- [ ] config/prompts/insight_generation.txt
- [ ] config/prompts/report_summary.txt

### Task 4.2: AIAnalyzer 클래스 구현
- [ ] src/analyzers/claude_analyzer.py 생성
  ```python
  from anthropic import Anthropic
  import json
  from typing import List, Dict

  class ClaudeAnalyzer:
      def __init__(self, api_key: str, model: str):
          self.client = Anthropic(api_key=api_key)
          self.model = model

      def analyze_sentiment(self, feedback: str, language: str) -> dict:
          """감정 분석"""
          pass

      def extract_topics(self, feedbacks: List[str]) -> List[str]:
          """주제 추출"""
          pass

      def generate_insights(self, analysis_data: dict) -> dict:
          """인사이트 생성"""
          pass

      def create_summary(self, monthly_data: dict) -> str:
          """월간 요약 생성"""
          pass
  ```

### Task 4.3: 감정 분석 구현
- [ ] 개별 피드백 감정 분석
- [ ] 배치 처리 (여러 피드백 동시 분석)
- [ ] 응답 파싱 및 검증
- [ ] 재시도 로직 (API 오류 시)

### Task 4.4: 주제 추출 구현
- [ ] 전체 피드백에서 주요 주제 추출
- [ ] 언어별 주제 비교
- [ ] 빈도수 기반 우선순위 결정

### Task 4.5: 인사이트 생성
- [ ] 긍정/부정 피드백 패턴 분석
- [ ] 언어/지역별 차이점 식별
- [ ] 개선 영역 제안
- [ ] 강점 하이라이트

### Task 4.6: 토큰 사용량 최적화
- [ ] tiktoken으로 토큰 수 계산
- [ ] 긴 피드백 청킹 전략
- [ ] 비용 추적 및 로깅

---

## Phase 5: 보고서 생성 모듈 구현 (3-4일)

### Task 5.1: 데이터 시각화
- [ ] src/generators/visualizer.py 생성
  ```python
  import matplotlib.pyplot as plt
  import seaborn as sns
  import plotly.graph_objects as go

  class Visualizer:
      def create_satisfaction_trend(self, data: pd.DataFrame) -> str:
          """만족도 추세 차트"""
          pass

      def create_language_distribution(self, data: pd.DataFrame) -> str:
          """언어별 분포 차트"""
          pass

      def create_sentiment_breakdown(self, sentiments: dict) -> str:
          """감정 분석 파이 차트"""
          pass

      def create_topic_wordcloud(self, topics: List[str]) -> str:
          """주제 워드클라우드"""
          pass
  ```

### Task 5.2: 차트 생성
- [ ] 만족도 시계열 그래프
- [ ] 언어별 응답 분포 (파이 차트)
- [ ] 감정 분석 결과 (막대 그래프)
- [ ] 카테고리별 만족도 (히트맵)
- [ ] 주제 워드클라우드

### Task 5.3: HTML 보고서 템플릿
- [ ] templates/report_template.html 작성
  ```html
  <!DOCTYPE html>
  <html>
  <head>
      <meta charset="UTF-8">
      <title>{{ report_title }}</title>
      <style>
          /* CSS 스타일 */
      </style>
  </head>
  <body>
      <h1>{{ report_title }}</h1>
      <section class="executive-summary">
          <h2>Executive Summary</h2>
          {{ executive_summary }}
      </section>
      <section class="key-findings">
          <h2>주요 발견사항</h2>
          {% for finding in key_findings %}
          <div class="finding">{{ finding }}</div>
          {% endfor %}
      </section>
      <!-- 차트, 상세 분석 등 -->
  </body>
  </html>
  ```

### Task 5.4: ReportGenerator 구현
- [ ] src/generators/report_generator.py 생성
  ```python
  from jinja2 import Environment, FileSystemLoader
  from weasyprint import HTML

  class ReportGenerator:
      def __init__(self, template_dir: str):
          self.env = Environment(loader=FileSystemLoader(template_dir))

      def render_html(self, data: dict) -> str:
          """HTML 보고서 렌더링"""
          pass

      def generate_pdf(self, html: str, output_path: str):
          """PDF 생성"""
          pass

      def generate_docx(self, data: dict, output_path: str):
          """DOCX 생성"""
          pass
  ```

### Task 5.5: 다국어 폰트 설정
- [ ] 한중일 폰트 다운로드 및 설정
- [ ] matplotlib 한글 폰트 설정
- [ ] weasyprint CSS 폰트 설정

---

## Phase 6: 스케줄링 및 자동화 (2일)

### Task 6.1: Scheduler 구현
- [ ] src/schedulers/job_scheduler.py 생성
  ```python
  from apscheduler.schedulers.blocking import BlockingScheduler
  from apscheduler.triggers.cron import CronTrigger

  class JobScheduler:
      def __init__(self):
          self.scheduler = BlockingScheduler()

      def schedule_monthly_analysis(self, day: int, hour: int):
          """월간 분석 스케줄 등록"""
          pass

      def run_manual_analysis(self, year: int, month: int):
          """수동 분석 실행"""
          pass
  ```

### Task 6.2: 전체 파이프라인 통합
- [ ] main.py 작성
  ```python
  def run_analysis_pipeline(year: int, month: int):
      """전체 분석 파이프라인 실행"""
      # 1. 데이터 수집
      collector = SheetCollector(...)
      raw_data = collector.collect_monthly_data(year, month)

      # 2. 데이터 처리
      processor = DataProcessor()
      clean_data = processor.process(raw_data)

      # 3. AI 분석
      analyzer = ClaudeAnalyzer(...)
      analysis_result = analyzer.analyze(clean_data)

      # 4. 보고서 생성
      generator = ReportGenerator(...)
      report = generator.generate(analysis_result)

      # 5. 저장 및 전송
      save_report(report)
      send_notification()
  ```

### Task 6.3: 에러 핸들링 및 재시도
- [ ] 각 단계별 에러 처리
- [ ] 실패 시 재시도 로직
- [ ] 관리자 알림 (이메일/슬랙)

---

## Phase 7: 로깅 및 모니터링 (1-2일)

### Task 7.1: 로깅 설정
- [ ] src/utils/logger.py 생성
  ```python
  from loguru import logger

  logger.add(
      "logs/app_{time}.log",
      rotation="1 month",
      retention="6 months",
      level="INFO"
  )
  ```

### Task 7.2: Sentry 통합 (선택사항)
- [ ] Sentry 프로젝트 생성
- [ ] SDK 초기화
- [ ] 에러 자동 보고

### Task 7.3: 성능 모니터링
- [ ] 각 단계 실행 시간 측정
- [ ] API 호출 비용 추적
- [ ] 메모리 사용량 모니터링

---

## Phase 8: 테스트 및 검증 (2-3일)

### Task 8.1: 단위 테스트 작성
- [ ] tests/test_collector.py
- [ ] tests/test_processor.py
- [ ] tests/test_analyzer.py
- [ ] tests/test_generator.py

### Task 8.2: 통합 테스트
- [ ] 전체 파이프라인 end-to-end 테스트
- [ ] 실제 데이터로 테스트
- [ ] 다양한 시나리오 검증

### Task 8.3: 코드 품질 검증
- [ ] black으로 포매팅
- [ ] flake8으로 린팅
- [ ] mypy로 타입 체킹
- [ ] pytest-cov로 커버리지 측정 (목표: 80%+)

---

## Phase 9: 배포 및 문서화 (2일)

### Task 9.1: Docker 컨테이너화 (선택사항)
- [ ] Dockerfile 작성
- [ ] docker-compose.yml 작성
- [ ] 로컬 테스트

### Task 9.2: 클라우드 배포
- [ ] 배포 환경 선택 (Cloud Run, VM, 서버리스 등)
- [ ] 환경 변수 설정
- [ ] 스케줄러 설정
- [ ] 프로덕션 배포

### Task 9.3: 문서화
- [ ] README.md 작성
  - 프로젝트 개요
  - 설치 방법
  - 사용 방법
  - 설정 가이드
- [ ] API 문서
- [ ] 운영 가이드
- [ ] 트러블슈팅 가이드

---

## Phase 10: 운영 및 개선 (지속적)

### Task 10.1: 초기 운영
- [ ] 첫 번째 월간 보고서 생성
- [ ] 결과 검증 및 피드백 수집
- [ ] 버그 수정

### Task 10.2: 최적화
- [ ] 프롬프트 튜닝
- [ ] 성능 최적화
- [ ] 비용 최적화

### Task 10.3: 기능 확장 (향후)
- [ ] 다른 언어 지원 추가
- [ ] 실시간 대시보드
- [ ] 커스텀 보고서 템플릿
- [ ] A/B 테스트 분석

---

## 체크리스트 요약

### 필수 완료 항목
- [ ] Google Sheets API 연동 완료
- [ ] Claude API 연동 완료
- [ ] 데이터 수집 파이프라인 동작
- [ ] AI 분석 정상 작동
- [ ] 보고서 생성 (PDF/HTML)
- [ ] 월말 자동 실행 스케줄러
- [ ] 에러 핸들링 및 로깅
- [ ] 단위 테스트 통과
- [ ] 프로덕션 배포

### 선택 완료 항목
- [ ] Docker 컨테이너화
- [ ] Sentry 통합
- [ ] Redis 캐싱
- [ ] DOCX 보고서
- [ ] 실시간 대시보드

---

## 우선순위

### High Priority (필수)
1. Phase 1-3: 데이터 수집 및 처리
2. Phase 4: AI 분석
3. Phase 5: 보고서 생성
4. Phase 6: 자동화

### Medium Priority (중요)
5. Phase 7: 로깅 및 모니터링
6. Phase 8: 테스트
7. Phase 9: 배포

### Low Priority (선택)
8. Phase 10: 고급 기능
9. Docker 컨테이너화
10. 추가 보고서 포맷

---

## 예상 개발 일정

- **Phase 1-3**: 1주일
- **Phase 4-5**: 1.5주일
- **Phase 6-7**: 0.5주일
- **Phase 8-9**: 1주일
- **총 예상 기간**: 4주 (약 1개월)

실제 개발 시 병렬 작업 및 팀 규모에 따라 조정 가능합니다.
