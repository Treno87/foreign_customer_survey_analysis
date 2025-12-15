# Technology Stack

## 개발 언어 및 프레임워크

### Primary Language: Python 3.11+

**선택 이유:**
- 데이터 분석 및 AI/ML 작업에 최적화
- 풍부한 라이브러리 생태계
- Google Sheets API, Claude API 공식 지원
- 빠른 프로토타이핑 및 유지보수 용이

### 대안 고려
- Node.js: 비동기 처리에 강점이 있으나 데이터 분석 라이브러리가 상대적으로 부족
- Go: 성능은 우수하나 데이터 분석 도구 제한적

## 핵심 라이브러리

### 1. 데이터 처리

#### pandas (2.1+)
```python
# 데이터프레임 조작 및 분석
pip install pandas
```
- 구글 시트 데이터 구조화
- 언어별 데이터 병합 및 정제
- 통계 분석 및 집계

#### numpy (1.24+)
```python
# 수치 연산
pip install numpy
```
- 수치 계산 및 통계 처리
- 배열 연산 최적화

### 2. Google Sheets 연동

#### gspread (5.12+)
```python
# Google Sheets API 클라이언트
pip install gspread google-auth
```
- 간편한 Google Sheets 접근
- OAuth 2.0 인증 지원
- 읽기/쓰기 작업 추상화

**설정 예시:**
```python
import gspread
from google.oauth2.service_account import Credentials

scopes = ['https://www.googleapis.com/auth/spreadsheets.readonly']
creds = Credentials.from_service_account_file('credentials.json', scopes=scopes)
client = gspread.authorize(creds)
```

### 3. AI/LLM 통합

#### anthropic (0.18+)
```python
# Claude API 공식 SDK
pip install anthropic
```
- Claude API 호출
- 스트리밍 응답 지원
- 재시도 및 에러 핸들링 내장

**사용 예시:**
```python
from anthropic import Anthropic

client = Anthropic(api_key="your-api-key")
response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    max_tokens=4096,
    messages=[{"role": "user", "content": prompt}]
)
```

#### tiktoken (0.5+)
```python
# 토큰 계산 및 관리
pip install tiktoken
```
- 프롬프트 토큰 수 계산
- 비용 추정
- 컨텍스트 윈도우 관리

### 4. 작업 스케줄링

#### APScheduler (3.10+)
```python
# 고급 작업 스케줄링
pip install apscheduler
```
- Cron 스타일 스케줄링
- 월말 자동 실행
- 실패 시 재시도

**설정 예시:**
```python
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

scheduler = BlockingScheduler()
# 매월 말일 23:00 실행
scheduler.add_job(
    run_monthly_analysis,
    CronTrigger(day='last', hour=23, minute=0)
)
```

### 5. 데이터 시각화

#### matplotlib (3.8+) + seaborn (0.13+)
```python
# 정적 차트 생성
pip install matplotlib seaborn
```
- 보고서용 고품질 차트
- 다양한 차트 타입 지원
- 한중일 폰트 지원

#### plotly (5.18+)
```python
# 인터랙티브 차트
pip install plotly
```
- HTML 보고서용 인터랙티브 그래프
- 다국어 지원
- 반응형 디자인

### 6. 보고서 생성

#### jinja2 (3.1+)
```python
# 템플릿 엔진
pip install jinja2
```
- HTML 보고서 템플릿
- 동적 콘텐츠 생성

#### weasyprint (60+)
```python
# HTML to PDF 변환
pip install weasyprint
```
- 고품질 PDF 생성
- CSS 스타일 지원
- 한중일 폰트 임베딩

#### python-docx (1.1+)
```python
# Word 문서 생성
pip install python-docx
```
- DOCX 형식 보고서
- 편집 가능한 문서 제공

### 7. 설정 및 환경 관리

#### python-dotenv (1.0+)
```python
# 환경 변수 관리
pip install python-dotenv
```
- API 키 및 설정 분리
- 환경별 설정 관리

#### pydantic (2.5+)
```python
# 데이터 검증 및 설정
pip install pydantic pydantic-settings
```
- 설정 검증
- 타입 안정성
- 자동 문서화

### 8. 로깅 및 모니터링

#### loguru (0.7+)
```python
# 간편한 로깅
pip install loguru
```
- 구조화된 로깅
- 자동 로테이션
- 컬러 출력

#### sentry-sdk (1.40+)
```python
# 에러 추적
pip install sentry-sdk
```
- 실시간 에러 모니터링
- 성능 추적
- 알림 통합

### 9. 테스팅

#### pytest (7.4+)
```python
# 단위 테스트
pip install pytest pytest-asyncio pytest-mock
```
- 테스트 작성 및 실행
- 모킹 지원
- 커버리지 측정

#### pytest-cov (4.1+)
```python
# 코드 커버리지
pip install pytest-cov
```
- 테스트 커버리지 측정
- HTML 리포트 생성

### 10. 유틸리티

#### python-dateutil (2.8+)
```python
# 날짜 처리
pip install python-dateutil
```
- 월말 계산
- 시간대 처리

#### tqdm (4.66+)
```python
# 진행률 표시
pip install tqdm
```
- 데이터 처리 진행률
- 사용자 피드백 개선

## 데이터베이스 및 캐싱

### SQLite (내장)
- 분석 결과 로컬 저장
- 히스토리 추적
- 빠른 프로토타이핑

**향후 확장 옵션:**
- PostgreSQL: 프로덕션 환경
- MongoDB: 비구조화 데이터

### Redis (선택사항)
```python
pip install redis
```
- API 응답 캐싱
- 작업 큐 관리
- 세션 관리

## 클라우드 서비스

### Google Cloud Platform

#### Google Sheets API
- 데이터 소스 접근
- 서비스 계정 인증

#### Google Cloud Storage (선택사항)
- 생성된 보고서 저장
- 장기 아카이빙
- 버전 관리

### Claude API (Anthropic)
- Claude 3.5 Sonnet 모델 사용
- 대량 텍스트 분석
- 인사이트 생성

## 배포 및 실행 환경

### 개발 환경
- **OS**: Windows/Linux/macOS
- **Python**: 3.11+
- **IDE**: VS Code, PyCharm
- **가상환경**: venv 또는 conda

### 프로덕션 환경 옵션

#### 옵션 1: 로컬 서버
- **장점**: 초기 비용 없음, 간단한 설정
- **단점**: 안정성, 가용성 제한
- **적합성**: 소규모, 테스트 단계

#### 옵션 2: 클라우드 VM (GCP Compute Engine, AWS EC2)
- **장점**: 완전한 제어, 유연성
- **단점**: 관리 오버헤드
- **적합성**: 중규모, 커스터마이징 필요

#### 옵션 3: 서버리스 (Google Cloud Functions, AWS Lambda)
- **장점**: 관리 불필요, 사용량 기반 과금
- **단점**: 실행 시간 제한, 콜드 스타트
- **적합성**: 월 1회 실행, 비용 최적화

#### 옵션 4: 컨테이너 (Docker + Cloud Run)
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "scheduler.py"]
```
- **장점**: 일관된 환경, 쉬운 배포
- **단점**: 약간의 학습 곡선
- **적합성**: 모든 규모, 추천 방식

## 비용 추정

### 월간 예상 비용 (가정: 월 1000개 응답)

1. **Claude API**
   - 입력 토큰: ~500K 토큰
   - 출력 토큰: ~100K 토큰
   - 예상 비용: $10-15/월

2. **Google Cloud**
   - Sheets API: 무료 (할당량 내)
   - Cloud Storage: ~$1/월
   - Cloud Run: ~$5/월

3. **기타**
   - Sentry: 무료 플랜
   - 총 예상 비용: $16-21/월

## 개발 도구

### 코드 품질
```python
# 린터 및 포매터
pip install black flake8 isort mypy
```
- **black**: 코드 포매팅
- **flake8**: 린팅
- **isort**: import 정렬
- **mypy**: 타입 체킹

### Pre-commit Hooks
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/psf/black
    rev: 23.12.0
    hooks:
      - id: black
  - repo: https://github.com/pycqa/flake8
    rev: 7.0.0
    hooks:
      - id: flake8
```

## 의존성 관리

### requirements.txt
```txt
# Core
pandas==2.1.4
numpy==1.24.3

# Google Sheets
gspread==5.12.0
google-auth==2.25.2

# AI/LLM
anthropic==0.18.1
tiktoken==0.5.2

# Scheduling
apscheduler==3.10.4

# Visualization
matplotlib==3.8.2
seaborn==0.13.0
plotly==5.18.0

# Report Generation
jinja2==3.1.2
weasyprint==60.1
python-docx==1.1.0

# Configuration
python-dotenv==1.0.0
pydantic==2.5.3
pydantic-settings==2.1.0

# Logging
loguru==0.7.2
sentry-sdk==1.40.0

# Testing
pytest==7.4.3
pytest-cov==4.1.0
pytest-mock==3.12.0

# Utilities
python-dateutil==2.8.2
tqdm==4.66.1
```

### pyproject.toml
```toml
[tool.black]
line-length = 100
target-version = ['py311']

[tool.isort]
profile = "black"
line_length = 100

[tool.mypy]
python_version = "3.11"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
```

## 권장 개발 순서

1. **Phase 1**: 데이터 수집 및 처리
   - gspread, pandas 설정
   - 기본 ETL 파이프라인

2. **Phase 2**: AI 분석 통합
   - anthropic SDK 연동
   - 프롬프트 엔지니어링

3. **Phase 3**: 보고서 생성
   - 시각화 및 템플릿
   - PDF/HTML 내보내기

4. **Phase 4**: 자동화 및 배포
   - 스케줄러 설정
   - 클라우드 배포
