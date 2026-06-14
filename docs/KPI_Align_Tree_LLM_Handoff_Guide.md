# KPI Align Tree - 개발 및 인수인계 안내서

## 1. 프로젝트 목적

KPI Align Tree는 팀 KPI가 상위 조직 KPI와 어떻게 연결되는지 한 화면에서
확인하고, KPI 진척도와 Weekly Report를 관리하기 위한 사내 웹 애플리케이션이다.

현재 개발 우선순위는 다음과 같다.

1. 팀 KPI와 상위 KPI의 정확한 연결 관계 표시
2. 개인, 팀장, Level Leader, 관리자별 Work Space
3. Weekly Report 업로드와 Summary 관리
4. 사용자 활동 기록 및 관리자 분석
5. 향후 사내 LLM과 업무 데이터 기반 Working Assistant 확장

## 2. 사내 클라우드 적용 기술

### Frontend

- Application type: Front End React.js
- React: 18.3.1
- Node.js: 20
- Build tool: Vite 6
- Package manager: pnpm 10.33.4
- Production server: Nginx

### Backend

- Application type: Standard FastAPI
- Python: 3.10 또는 3.11
- FastAPI: 0.115.12
- ASGI server: Uvicorn
- Database: SQLite (MVP)
- File upload: FastAPI UploadFile

두 프로젝트는 `frontend`와 `backend` 폴더로 완전히 구분되어 있다. 사내
클라우드에서도 각각 별도 애플리케이션으로 등록하고 빌드할 수 있다.

## 3. 프로젝트 구조

```text
KPI-Align-Tree/
├── frontend/
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx
│   │   ├── styles.css
│   │   ├── legacy-shell.html
│   │   └── legacy/
│   │       └── app.js
│   ├── index.html
│   ├── package.json
│   ├── pnpm-lock.yaml
│   ├── vite.config.js
│   ├── nginx.conf
│   ├── Dockerfile
│   └── README.md
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── router.py
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── main.py
│   │   ├── schemas.py
│   │   ├── database.py
│   │   ├── repository.py
│   │   ├── seed.py
│   │   └── summarizer.py
│   ├── tests/
│   ├── requirements.txt
│   ├── pyproject.toml
│   ├── start.sh
│   ├── Dockerfile
│   └── README.md
├── scripts/
│   ├── setup-windows.cmd
│   ├── start-windows.cmd
│   ├── run-frontend-windows.cmd
│   └── run-backend-windows.cmd
├── docker-compose.yml
├── bitbucket-pipelines.yml
├── CLOUD_DEPLOYMENT.md
└── README.md
```

## 4. 초보자를 위한 동작 설명

브라우저에서 React 프론트엔드가 실행된다. 프론트엔드는 `/api` 주소로 FastAPI에
데이터를 요청한다. 개발 환경에서는 Vite가 `/api` 요청을 FastAPI 서버로
전달하고, 운영 환경에서는 Nginx 또는 사내 Ingress가 전달한다.

FastAPI는 요청을 받은 뒤 `repository.py`를 통해 SQLite 데이터를 읽고 JSON으로
반환한다. 프론트엔드는 받은 JSON으로 조직 KPI, 팀 목록, 팀 KPI, Work Space,
관리자 화면을 그린다.

Weekly Report를 업로드하면 FastAPI가 DOCX/TXT/MD 파일을 읽고 현재의 로컬 요약
함수로 Summary를 만든 뒤 원문, 요약, 파일 정보를 저장한다.

## 5. Frontend 설명

### 주요 파일

- `src/main.jsx`: React 애플리케이션 시작점
- `src/App.jsx`: 최상위 React 컴포넌트와 기존 화면 초기화
- `src/styles.css`: 전체 레이아웃, 카드, 색상, 반응형 스타일
- `src/legacy-shell.html`: 현재 KPI 화면의 HTML 구조
- `src/legacy/app.js`: API 호출, 상태, 렌더링, 이벤트 처리
- `vite.config.js`: React 플러그인과 개발 API 프록시 설정
- `package.json`: Node/pnpm 버전, 의존성, 실행 명령

### 현재 React 전환 상태

현재 코드는 React 18과 Vite로 빌드되는 정상적인 React 프로젝트다. 기존 MVP의
동작을 잃지 않도록 `App.jsx`가 기존 화면 구조와 동작 모듈을 불러오는 전환용
어댑터 방식을 사용한다.

새 기능은 React 컴포넌트로 작성하는 것을 권장한다. 다음 고도화 단계에서는
`legacy/app.js`를 한 번에 다시 만들지 말고 아래 단위로 점진 분리한다.

1. `api/client.js`: API 요청
2. `features/tree`: KPI Align Tree
3. `features/workspace`: 역할별 Work Space
4. `features/admin`: 관리자 분석
5. `components`: KPI Card, Team Navigator, Detail Drawer
6. `hooks`: 세션, 선택 상태, 데이터 로딩

API 응답 형식과 `linkedKpiIds` 동작을 유지하면서 한 화면씩 교체해야 한다.

### Frontend 환경변수

```text
VITE_API_BASE_URL=/api
VITE_DEV_API_PROXY_TARGET=http://127.0.0.1:8000
VITE_ENABLE_DEMO_IDENTITY=false
```

- `VITE_API_BASE_URL`: 브라우저가 사용할 API 기본 주소
- `VITE_DEV_API_PROXY_TARGET`: Vite 개발 서버의 FastAPI 전달 대상
- `VITE_ENABLE_DEMO_IDENTITY`: 데모 사용자 헤더 사용 여부

Vite 환경변수는 빌드 시 포함된다. 운영용 값은 사내 클라우드 빌드 설정에서
주입하거나, 같은 도메인의 `/api`를 사용해 환경별 재빌드를 줄이는 것이 좋다.

## 6. Backend 설명

### 주요 파일

- `app/main.py`: FastAPI 생성, CORS, 시작/종료 처리
- `app/api/router.py`: `/api` 엔드포인트
- `app/core/config.py`: 환경변수와 설정
- `app/schemas.py`: 요청 데이터 모델
- `app/database.py`: SQLite 연결과 테이블 초기화
- `app/repository.py`: SQL과 응답 데이터 조립
- `app/seed.py`: 샘플 데이터와 관리자/팀장/Level Leader 설정
- `app/summarizer.py`: 문서 텍스트 추출과 Summary 생성

### 사용자와 역할

`seed.py`에는 관리자, 팀장, Level Leader처럼 시스템에서 미리 관리해야 하는
계정만 둔다. 일반 사용자는 사내 인증 시스템이 전달한 사용자 정보로 최초 접속 시
DB에 생성된다.

지원 역할:

- `member`: 본인에게 할당된 KPI
- `team_leader`: 관리 팀의 KPI와 팀원 업무
- `level_leader`: 관리 그룹 아래 팀들의 KPI
- `admin`: 전체 데이터와 관리자 분석

운영에서는 브라우저가 보낸 `X-User-*` 헤더를 직접 신뢰하면 안 된다. 외부 요청의
동일 헤더를 Ingress에서 제거하고, 사내 SSO가 인증한 값만 백엔드에 전달해야 한다.

### Backend 환경변수

```text
APP_NAME=KPI Align Tree API
APP_VERSION=0.2.0
FRONTEND_ORIGINS=https://kpi.company.example
KPI_DATA_DIR=/app/data
MAX_UPLOAD_BYTES=10485760
ALLOW_DEMO_IDENTITY=false
```

- `FRONTEND_ORIGINS`: 허용할 프론트엔드 주소. 여러 개는 쉼표로 구분
- `KPI_DATA_DIR`: SQLite와 업로드 파일 저장 위치
- `MAX_UPLOAD_BYTES`: 최대 업로드 크기
- `ALLOW_DEMO_IDENTITY`: 로컬 데모만 `true`, 운영은 반드시 `false`

## 7. 주요 API

- `GET /api/health`: 서버 상태
- `GET /api/session`: 현재 사용자, 역할, 관리 범위
- `GET /api/tree`: 조직, 그룹 KPI, 팀, 팀 KPI, 연결 ID
- `GET /api/my/kpis`: 현재 사용자 담당 KPI
- `GET /api/workspace`: 역할별 Work Space
- `GET /api/teams/{team_id}`: 팀 상세와 KPI
- `GET /api/teams/{team_id}/reports`: Weekly Report 이력
- `POST /api/teams/{team_id}/reports`: 보고서 업로드와 Summary
- `POST /api/activity`: 사용자 활동 기록
- `GET /api/admin/analytics`: 관리자 접속/활동 분석
- `GET /api/admin/users`: 관리자용 사용자 목록
- `GET /api/admin/activity-logs`: 관리자용 활동 원본 로그

`linkedKpiIds`는 팀 KPI가 연결된 정확한 상위 KPI ID 목록이다. 같은 카테고리 안에
KPI가 여러 개 있을 수 있으므로 카테고리 이름만으로 연결을 판단하면 안 된다.

Weekly Report 업로드는 관리자, 해당 팀의 Team Leader, 해당 팀이 속한 그룹의
Level Leader만 허용한다. 일반 Member에게는 업로드 폼 대신 조회 전용 안내를
표시하며, 실제 권한은 반드시 FastAPI에서 다시 검사한다.

## 8. 로컬 실행

### Backend

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Python 3.10을 사용한다면 첫 명령만 `python3.10`으로 바꾼다.

### Frontend

```bash
cd frontend
corepack enable
corepack prepare pnpm@10.33.4 --activate
pnpm install --frozen-lockfile
pnpm dev
```

- 화면: `http://localhost:5173`
- API 문서: `http://localhost:8000/docs`

## 9. Windows 실행

필수 설치:

1. Node.js 20 LTS
2. Python 3.10 또는 3.11
3. VS Code
4. Git

최초 한 번:

```bat
scripts\setup-windows.cmd
```

매번 실행:

```bat
scripts\start-windows.cmd
```

`setup-windows.cmd`는 Node 20을 확인하고 Corepack으로 pnpm 10.33.4를 준비한다.
그 후 프론트엔드 패키지와 Python 가상환경 및 백엔드 패키지를 설치한다.

### Windows 주의사항

- Python 설치 시 `Add Python to PATH`를 선택한다.
- Node.js는 반드시 20 버전을 사용한다.
- 프로젝트는 `C:\work\kpi-align-tree` 같은 짧은 로컬 경로에 둔다.
- SQLite 운영 파일을 OneDrive나 네트워크 공유 폴더에 두지 않는다.
- 5173 또는 8000 포트 충돌 시 기존 프로세스를 확인한다.
- 회사 보안 프로그램이 `.cmd` 실행을 막으면 README의 명령을 직접 실행한다.
- Windows 탐색기에서 파일 확장명 표시를 켠다.
- 운영 서버에서는 `--reload`를 사용하지 않는다.
- DOCX는 지원하지만 구형 `.doc`, 암호화 파일, DRM 파일은 현재 처리하지 못한다.

## 10. 사내 클라우드 배포

자세한 값과 순서는 루트의 `CLOUD_DEPLOYMENT.md`를 참고한다.

### Frontend 빌드

```bash
corepack enable
corepack prepare pnpm@10.33.4 --activate
pnpm install --frozen-lockfile
pnpm check
pnpm build
```

결과물은 `frontend/dist`다. 정적 웹 호스팅 또는 제공된 Nginx Docker 이미지로
배포할 수 있다.

### Backend 실행

```bash
python -m pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
```

운영 필수 항목:

1. HTTPS와 사내 SSO
2. 신뢰된 프록시의 사용자 헤더 주입
3. `ALLOW_DEMO_IDENTITY=false`
4. 실제 프론트엔드 도메인만 CORS 허용
5. 영구 볼륨 또는 승인된 DB/파일 저장소
6. Secret을 소스가 아닌 클라우드 Secret 기능에 저장
7. Health check와 로그 수집

`docker-compose.yml`은 로컬 검증용이다. 사내 클라우드에서는 각 프로젝트의
Dockerfile을 개별 빌드하거나 회사 표준 Buildpack을 사용할 수 있다.

## 11. Bitbucket

`bitbucket-pipelines.yml`은 다음을 수행한다.

1. Python 3.11 백엔드 설치, 문법 검사, 단위 테스트
2. Node 20과 pnpm을 사용한 프론트엔드 검사 및 Vite 빌드
3. 프론트엔드와 백엔드 Docker 이미지 빌드

실제 Registry push와 배포 단계는 회사 Registry 주소, 프로젝트 키, 배포 권한에
맞게 추가해야 한다. 계정과 토큰을 YAML 파일에 직접 적지 않는다.

## 12. 테스트

### Backend

```bash
cd backend
python -m unittest discover -s tests -v
python -m compileall -q app tests
```

### Frontend

```bash
cd frontend
pnpm check
pnpm build
```

현재 확인 결과:

- Python 3.11 단위 테스트 6개 통과
- Node.js 20.20.2에서 Vite production build 통과
- 1920×1080 브라우저에서 API 연결, DRAM PTE 선택, A Team KPI 6개,
  KPI 담당자/상위 연결 설명, 역할별 Work Space 확인
- 1920×1080에서 페이지 전체 세로 스크롤 없음

향후 Vitest와 Playwright E2E 테스트를 추가하는 것이 좋다.

## 13. 현재 기능

- M&T, SYLD, DRAM PTE, WUXI 그룹 KPI
- Growth, Quality, Innovation 카테고리 색상
- 그룹 재클릭 선택 해제
- 최대 10개 팀을 지원하는 가로 Team Navigator
- 선택 팀 Summary와 카테고리별 KPI 개수
- 팀당 3~6개 이상 KPI와 같은 카테고리 내 복수 KPI
- KPI 기본 상태에서는 이름과 진척도만 표시
- KPI 선택 시 설명, 담당자, 실제 연결된 상위 KPI 설명 표시
- Level별 진척도 표시/숨김
- KPI 이름, 카테고리, 담당자 검색
- 접속자의 `내 KPI`
- 접이식 가이드 메뉴
- KPI Tree와 Work Space 분리
- 팀원, 팀장, Level Leader, 관리자별 Work Space
- 관리자 전용 사용자 및 활동 분석
- Weekly Report 업로드, Summary, History

## 14. 현재 한계와 보완 사항

- React 프로젝트지만 기존 화면 로직이 아직 `legacy/app.js`에 집중되어 있다.
- 실제 사내 SSO 연결이 필요하다.
- SQLite는 다중 사용자 운영에 한계가 있어 PostgreSQL 전환이 필요하다.
- DB 스키마 변경을 위한 Alembic이 아직 없다.
- 현재 Summary는 생성형 AI가 아닌 로컬 추출 방식이다.
- 파일 악성코드 검사, 개인정보 검사, 보존 정책이 없다.
- KPI 등록/수정 UI와 진척도 변경 이력 기능이 없다.
- DRM 문서는 회사 보안 정책 및 승인된 DRM 연동 방식이 필요하다.
- API 응답 Pydantic 모델을 더 세분화할 필요가 있다.

## 15. 권장 고도화 순서

### 1단계: 운영 기반

1. SSO와 역할 권한
2. PostgreSQL과 Alembic
3. Object Storage와 파일 보안 검사
4. 환경별 Secret, 로그, 백업, 모니터링

### 2단계: React 구조 개선

1. API client 분리
2. KPI Tree 컴포넌트 분리
3. Work Space 컴포넌트 분리
4. 관리자 화면 분리
5. TypeScript와 자동 테스트 도입

### 3단계: 업무 관리

1. 개인 KPI와 업무 수정
2. 주/월 목표 및 실적
3. Trend Dashboard
4. 업무 일지와 파일 아카이빙
5. 팀장 코멘트와 알림

### 4단계: AI 및 Working Assistant

1. 사내 승인 LLM 연동
2. 개인/팀/그룹 Weekly 및 Monthly Summary
3. KPI 근거와 원문 문서 출처
4. 지연 위험과 다음 행동 추천
5. 역할별 권한이 적용된 RAG Assistant

DRM을 우회하거나 임의 복호화하면 안 된다. 승인된 DRM API, 보안 구역의 변환
서비스 또는 정책상 허용된 비보호 사본만 처리한다.

## 16. 다른 LLM이 작업할 때 지침

1. `README.md`, `CLOUD_DEPLOYMENT.md`, 이 문서를 먼저 읽는다.
2. `frontend/package.json`, `frontend/src/App.jsx`,
   `frontend/src/legacy/app.js`를 확인한다.
3. `backend/app/main.py`, `api/router.py`, `repository.py`, `seed.py`를 확인한다.
4. 기존 UI와 API 응답 계약을 임의로 바꾸지 않는다.
5. 연결 강조에는 반드시 `linkedKpiIds`를 사용한다.
6. 관리자 보안은 프론트엔드 숨김이 아니라 백엔드 권한 검사로 보장한다.
7. 운영에서 브라우저의 사용자 헤더를 직접 신뢰하지 않는다.
8. React 신규 코드는 컴포넌트로 만들고 legacy 코드는 점진적으로 줄인다.
9. DB 변경 시 마이그레이션과 기존 데이터 보존을 함께 설계한다.
10. 변경 후 Python 3.10/3.11 테스트, Node 20 빌드, 실제 브라우저를 검증한다.
11. Windows와 Linux 컨테이너의 경로 및 줄바꿈 차이를 확인한다.
12. 인증, AI 외부 전송, 업로드 파일은 보안 검토 없이 운영 배포하지 않는다.

## 17. 다른 LLM에 전달할 시작 프롬프트

```text
당신은 KPI Align Tree 프로젝트를 인수받은 시니어 풀스택 개발자다.

Frontend는 React 18, Node.js 20, Vite, pnpm 기반이고 backend는 Python
3.10/3.11 FastAPI 기반이다. 두 프로젝트는 frontend와 backend 폴더로 분리되어
있으며 사내 클라우드에 각각 배포한다.

먼저 README.md, CLOUD_DEPLOYMENT.md,
outputs/KPI_Align_Tree_LLM_Handoff_Guide.md를 읽어라. 그 다음
frontend/src/App.jsx, frontend/src/legacy/app.js,
backend/app/main.py, backend/app/api/router.py,
backend/app/repository.py, backend/app/seed.py를 분석하라.

기존 KPI 연결 계약인 linkedKpiIds, 역할별 권한, Windows 실행 방식과 사용자의
기존 수정사항을 유지하라. 새 프론트엔드 기능은 React 컴포넌트로 작성하고 기존
legacy 로직을 점진적으로 분리하라. 구현 후 Python 테스트, pnpm build, 1920x1080
브라우저 검증 결과를 보고하라.

이번 작업 요청:
[여기에 원하는 추가 기능 또는 수정사항을 작성]
```

## 18. 초보 개발자가 기억할 내용

- React는 화면을 컴포넌트로 나누어 관리한다.
- Vite는 개발 서버와 production build를 담당한다.
- pnpm은 프론트엔드 패키지를 설치한다.
- FastAPI는 브라우저 요청과 Python 로직을 연결한다.
- API 필드를 바꾸면 프론트엔드와 백엔드를 함께 확인해야 한다.
- `.env`와 Secret은 Git에 올리지 않는다.
- 작은 변경 후 테스트하는 방식이 가장 이해하기 쉽고 안전하다.

## 19. Gmail 첨부 패키지

Gmail은 ZIP 내부의 `.js`, `.jsx`, `.cmd` 파일을 차단할 수 있다. Gmail용 단일
ZIP에서는 해당 파일 이름 끝에 `.txt`를 추가한다. 압축 해제 후
`GMAIL_PACKAGE_WINDOWS_RESTORE_GUIDE.txt`의 명령으로 원래 이름을 복원한다.

회사 보안 정책이 소스 ZIP 자체를 차단하면 사내 승인 파일 전송 시스템이나
Google Drive 링크를 사용해야 한다.
