# KPI Align Tree

팀 KPI와 상위 조직 KPI 연결 관계, Weekly Summary, 역할별 Work Space를 제공하는
사내 웹 애플리케이션입니다.

> 웹 개발과 Git이 처음이라면
> [완전 초보자 시작 안내서](docs/BEGINNER_GUIDE_KO.md)부터 읽으세요.
> GitHub에서 프로젝트 받기, VS Code 실행, 폴더와 파일 역할, Commit과 Push까지
> 순서대로 설명합니다. 같은 내용의 Word 문서도 `docs/BEGINNER_GUIDE_KO.docx`에
> 있습니다.

## 사내 클라우드 기준

프론트엔드와 백엔드는 서로 독립된 프로젝트 폴더입니다.

| 프로젝트 | 폴더 | 런타임 |
| --- | --- | --- |
| Frontend | `frontend/` | React 18, Node.js 20, Vite 6, pnpm 10 |
| Backend | `backend/` | Python 3.10/3.11, FastAPI |

각 폴더를 사내 클라우드의 별도 애플리케이션으로 등록할 수 있습니다. 구체적인
빌드 명령과 환경변수는 [CLOUD_DEPLOYMENT.md](CLOUD_DEPLOYMENT.md)를 확인합니다.

## 프로젝트 구조

```text
.
├── frontend/                   # 독립 React 애플리케이션
│   ├── src/
│   │   ├── App.jsx             # React 진입 컴포넌트
│   │   ├── main.jsx            # createRoot
│   │   ├── styles.css
│   │   ├── legacy-shell.html   # 기존 화면 마크업
│   │   └── legacy/app.js       # 검증된 KPI 화면 로직
│   ├── package.json
│   ├── pnpm-lock.yaml
│   ├── vite.config.js
│   └── Dockerfile
├── backend/                    # 독립 FastAPI 애플리케이션
│   ├── app/
│   │   ├── main.py             # 앱 생성, lifespan, CORS
│   │   ├── api/router.py       # API 엔드포인트
│   │   ├── core/config.py      # 환경변수
│   │   ├── schemas.py          # 요청 모델
│   │   ├── database.py
│   │   ├── repository.py
│   │   ├── seed.py
│   │   └── summarizer.py
│   ├── requirements.txt
│   ├── pyproject.toml
│   ├── start.sh
│   └── Dockerfile
├── scripts/                    # Windows 개발용 실행 파일
├── docker-compose.yml
└── bitbucket-pipelines.yml
```

## 주요 기능

- KPI 이름과 진척도를 기본 표시하고 선택 시 설명과 연결 경로 표시
- Level3 그룹 선택 및 최대 10개 팀 가로 탐색
- 선택 팀 Summary와 카테고리별 KPI 보드
- KPI 카테고리·이름·담당자 검색
- 접속자에게 할당된 `내 KPI`
- 팀원·팀장·Level Leader·관리자별 Work Space
- Weekly Report DOCX/TXT/MD 업로드와 요약
- 관리자 전용 사용자 활동 분석

Weekly Report 업로드는 백엔드에서 권한을 재검증합니다. 관리자, 해당 팀의
Team Leader, 해당 팀이 속한 그룹의 Level Leader만 업로드할 수 있으며 일반
Member는 기존 Summary와 History를 조회할 수 있습니다.

## Windows 개발 환경

필수 설치:

1. Node.js 20
2. Python 3.10 또는 3.11
3. VS Code
4. Git for Windows

최초 설치:

```bat
scripts\setup-windows.cmd
```

실행:

```bat
scripts\start-windows.cmd
```

- Frontend: <http://localhost:5173>
- API docs: <http://localhost:8000/docs>
- Health check: <http://localhost:8000/api/health>

## macOS/Linux 개발 환경

Backend:

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
corepack enable
corepack prepare pnpm@10.33.4 --activate
pnpm install --frozen-lockfile
pnpm dev
```

Vite 개발 서버는 `/api` 요청을 기본적으로 `http://127.0.0.1:8000`으로
프록시합니다.

## 테스트와 빌드

```bash
cd backend
python -m unittest discover -s tests -v
python -m compileall -q app tests
```

```bash
cd frontend
pnpm check
pnpm build
```

프론트엔드 빌드 결과는 `frontend/dist/`에 생성됩니다.

## Docker

```bash
docker compose up --build
```

브라우저에서 <http://localhost:8080>을 엽니다. Docker Compose는 로컬 데모를 위해
`ALLOW_DEMO_IDENTITY=true`를 사용합니다. 사내 클라우드에서는 반드시 `false`로
설정하고 SSO 프록시를 사용합니다.

## 사용자 권한

`backend/app/seed.py`의 `MANAGED_USERS`에서 관리자, 팀장, Level Leader를
설정합니다.

- 팀장: `workspace_role="team_leader"`, `managed_team_id`
- Level Leader: `workspace_role="level_leader"`, `managed_group_id`
- 관리자: `role="admin"`, `workspace_role="admin"`

일반 팀원은 사내 SSO가 전달한 사용자 정보로 최초 접속 시 자동 등록됩니다.

## 운영 전 필수 보강

1. SSO/Reverse Proxy에서 외부 `X-User-*` 헤더 제거 후 검증된 값만 재설정
2. `ALLOW_DEMO_IDENTITY=false`
3. SQLite를 PostgreSQL과 마이그레이션 도구로 교체
4. 업로드 파일을 승인된 Object Storage에 저장하고 악성코드 검사
5. 사내 승인 AI 모델과 데이터 보존 정책 적용

DRM 문서는 서버가 직접 해제하거나 우회하면 안 됩니다. 사내 DRM 시스템의 승인된
API 또는 보안 구역 내 문서 변환 절차를 사용해야 합니다.

## 인수인계 문서와 화면 예시

GitHub 배포본에는 다음 자료를 함께 제공합니다.

- `CLAUDE_START_HERE.txt`: AI 또는 후속 개발자가 처음 읽을 안내
- `docs/BEGINNER_GUIDE_KO.md`: VS Code, Git, 실행, 파일 역할을 설명하는 초보자 안내
- `docs/BEGINNER_GUIDE_KO.docx`: 초보자 안내의 Word 버전
- `docs/KPI_Align_Tree_LLM_Handoff_Guide.md`: 구조, API, 개발 원칙
- `docs/KPI_Align_Tree_Project_Guide.docx`: 초보자용 프로젝트 안내서
- `screenshots/`: 1920×1080 기준 주요 화면 예시

기존 구현을 고도화할 때는 새로 작성하기 전에 위 문서와 현재 API 계약을 먼저
확인합니다. 팀 KPI와 상위 KPI 연결은 `linkedKpiIds`를 기준으로 유지해야 합니다.
