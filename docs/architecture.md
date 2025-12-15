# System Architecture

## 전체 시스템 구조

```
┌─────────────────────────────────────────────────────────────┐
│                     Google Sheets                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                  │
│  │ 중국어 탭 │  │ 일본어 탭 │  │ 영어 탭  │                  │
│  └──────────┘  └──────────┘  └──────────┘                  │
└─────────────────────┬───────────────────────────────────────┘
                      │ Google Sheets API
                      ▼
┌─────────────────────────────────────────────────────────────┐
│               Data Collection Layer                          │
│  - 스케줄러 (월말 자동 실행)                                  │
│  - 데이터 추출 및 검증                                        │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│               Data Processing Layer                          │
│  - 데이터 정제 및 전처리                                      │
│  - 언어별 데이터 통합                                        │
│  - 개인정보 마스킹                                           │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                 AI Analysis Layer                            │
│  ┌─────────────────────────────────────────────────┐        │
│  │              Claude API                          │        │
│  │  - 감정 분석                                      │        │
│  │  - 주제 추출                                      │        │
│  │  - 트렌드 분석                                    │        │
│  │  - 인사이트 생성                                  │        │
│  └─────────────────────────────────────────────────┘        │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│               Report Generation Layer                        │
│  - 데이터 시각화                                             │
│  - 보고서 템플릿 적용                                        │
│  - PDF/HTML 생성                                            │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│               Delivery Layer                                 │
│  - 이메일 발송                                               │
│  - 클라우드 스토리지 저장                                    │
│  - 알림 전송                                                 │
└─────────────────────────────────────────────────────────────┘
```

## 주요 컴포넌트

### 1. Data Collector (데이터 수집기)

**책임:**
- 구글 시트 API를 통한 데이터 읽기
- 언어별 탭에서 데이터 추출
- 월간 데이터 범위 계산 및 필터링

**주요 기능:**
```python
class DataCollector:
    def fetch_sheet_data(sheet_id: str, tab_name: str) -> DataFrame
    def get_monthly_data(month: int, year: int) -> List[DataFrame]
    def validate_data(data: DataFrame) -> bool
```

### 2. Data Processor (데이터 처리기)

**책임:**
- 데이터 정제 및 표준화
- 다국어 텍스트 정규화
- 중복 제거 및 오류 처리
- 개인정보 마스킹

**주요 기능:**
```python
class DataProcessor:
    def clean_data(raw_data: DataFrame) -> DataFrame
    def merge_multilingual_data(datasets: List[DataFrame]) -> DataFrame
    def anonymize_pii(data: DataFrame) -> DataFrame
    def prepare_for_analysis(data: DataFrame) -> AnalysisInput
```

### 3. AI Analyzer (AI 분석기)

**책임:**
- Claude API와의 통신
- 프롬프트 관리 및 최적화
- 배치 처리 및 재시도 로직
- 응답 파싱 및 검증

**주요 기능:**
```python
class AIAnalyzer:
    def analyze_sentiment(feedback: str, language: str) -> SentimentResult
    def extract_topics(feedbacks: List[str]) -> List[Topic]
    def generate_insights(analysis_data: AnalysisData) -> Insights
    def create_summary(monthly_data: MonthlyData) -> Summary
```

### 4. Report Generator (보고서 생성기)

**책임:**
- 분석 결과 시각화
- 보고서 템플릿 렌더링
- 다양한 형식 지원 (PDF, HTML, DOCX)

**주요 기능:**
```python
class ReportGenerator:
    def create_visualizations(data: AnalysisResult) -> List[Chart]
    def render_report(template: str, data: dict) -> Report
    def export_pdf(report: Report) -> bytes
    def export_html(report: Report) -> str
```

### 5. Scheduler (스케줄러)

**책임:**
- 월말 자동 실행
- 작업 큐 관리
- 실패 시 재시도
- 로깅 및 모니터링

**주요 기능:**
```python
class Scheduler:
    def schedule_monthly_analysis(day: int, hour: int)
    def run_analysis_pipeline() -> bool
    def handle_failure(error: Exception)
    def send_notifications(status: Status)
```

## 데이터 플로우

### 월간 분석 프로세스

1. **트리거** (매월 말일 자정)
   ```
   Scheduler → Data Collector
   ```

2. **데이터 수집**
   ```
   Google Sheets API → 중국어 탭 데이터
                     → 일본어 탭 데이터
                     → 영어 탭 데이터
   ```

3. **데이터 처리**
   ```
   Raw Data → Cleaning → Merging → Anonymization → Structured Data
   ```

4. **AI 분석**
   ```
   Structured Data → Sentiment Analysis
                  → Topic Extraction
                  → Trend Analysis
                  → Insight Generation
   ```

5. **보고서 생성**
   ```
   Analysis Results → Visualization
                   → Template Rendering
                   → PDF/HTML Export
   ```

6. **배포**
   ```
   Final Report → Email Delivery
               → Cloud Storage
               → Notification
   ```

## 데이터 모델

### Survey Response
```python
@dataclass
class SurveyResponse:
    id: str
    timestamp: datetime
    language: str  # 'zh', 'ja', 'en'
    satisfaction_score: int  # 1-10
    category: str
    feedback_text: str
    metadata: dict
```

### Analysis Result
```python
@dataclass
class AnalysisResult:
    month: int
    year: int
    total_responses: int
    language_distribution: dict
    avg_satisfaction: float
    sentiment_breakdown: SentimentBreakdown
    topics: List[Topic]
    insights: List[Insight]
    recommendations: List[Recommendation]
```

### Report
```python
@dataclass
class Report:
    title: str
    period: str
    executive_summary: str
    key_findings: List[str]
    detailed_analysis: DetailedAnalysis
    visualizations: List[Chart]
    action_items: List[ActionItem]
    generated_at: datetime
```

## 보안 아키텍처

### 인증 및 권한

1. **Google Sheets API**
   - OAuth 2.0 서비스 계정
   - 읽기 전용 권한
   - IP 화이트리스트 적용

2. **Claude API**
   - API 키 암호화 저장
   - 환경 변수 관리
   - 요청 속도 제한

3. **데이터 보호**
   - 전송 중 암호화 (TLS 1.3)
   - 저장 시 암호화 (AES-256)
   - 개인정보 자동 마스킹

### 에러 처리

```python
class ErrorHandler:
    def handle_api_error(error: APIError) -> RetryStrategy
    def handle_data_error(error: DataError) -> FallbackStrategy
    def log_error(error: Exception, context: dict)
    def notify_admin(critical_error: Exception)
```

## 확장성 고려사항

### 수평 확장
- 언어별 처리 병렬화
- AI 분석 배치 처리
- 비동기 작업 큐 사용

### 수직 확장
- 캐싱 전략 (Redis)
- 데이터베이스 인덱싱
- 프롬프트 최적화로 토큰 사용량 절감

### 모니터링
- 처리 시간 추적
- API 호출 비용 모니터링
- 성공률 및 실패율 측정
- 알림 시스템 구축
