# KPI Align Tree Backend

Python 3.10/3.11과 FastAPI 기반의 독립 백엔드 프로젝트입니다.

## 실행

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Windows:

```bat
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

- API docs: <http://localhost:8000/docs>
- Health check: <http://localhost:8000/api/health>

## 표준 구조

```text
backend/
├── app/
│   ├── main.py          앱 생성, lifespan, CORS, router 등록
│   ├── api/router.py    API 엔드포인트와 권한 dependency
│   ├── core/config.py   환경변수 설정
│   ├── schemas.py       Pydantic 요청 모델
│   ├── database.py      SQLite 연결과 스키마
│   ├── repository.py    데이터 조회와 저장
│   ├── seed.py          KPI와 관리 역할 초기 데이터
│   └── summarizer.py    DOCX/TXT/MD 추출과 요약
├── tests/
├── requirements.txt
├── pyproject.toml
├── start.sh
└── Dockerfile
```

## 환경변수

- `FRONTEND_ORIGINS`: CORS 허용 URL을 쉼표로 구분
- `ALLOW_DEMO_IDENTITY`: 운영에서는 반드시 `false`

`X-User-Id`는 `ALLOW_DEMO_IDENTITY=true`인 로컬 데모 환경에서만 허용됩니다.
Weekly Report 업로드는 관리자, 해당 팀장 또는 해당 그룹 Level Leader만
가능하며 API 라우터에서 권한을 다시 검사합니다.
- `KPI_DATA_DIR`: DB와 업로드 파일이 저장되는 영구 볼륨 경로
- `MAX_UPLOAD_BYTES`: 업로드 최대 크기
- `PORT`: `start.sh`에서 사용하는 클라우드 포트

## 테스트

```bash
python -m unittest discover -s tests -v
python -m compileall -q app tests
```

## 역할 설정

`app/seed.py`의 `MANAGED_USERS`에서 관리자, 팀장, Level Leader의 역할과 관리
범위를 설정합니다. 일반 사용자는 SSO 헤더로 최초 접속 시 자동 등록됩니다.

운영 환경에서는 외부 클라이언트가 보낸 `X-User-*` 헤더를 신뢰하면 안 됩니다.
Ingress가 해당 헤더를 먼저 제거하고 SSO 검증 결과로 다시 생성해야 합니다.
