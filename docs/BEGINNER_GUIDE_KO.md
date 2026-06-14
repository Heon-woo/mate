# KPI Align Tree 완전 초보자 시작 안내서

이 문서는 웹 개발과 Git을 처음 사용하는 사람을 위한 안내서입니다.
Windows 10/11과 VS Code를 기준으로 설명합니다.

처음에는 모든 내용을 이해하려고 하지 않아도 됩니다. 아래 순서대로 진행해
웹 화면을 실행하는 것이 첫 번째 목표입니다.

## 1. 가장 먼저 알아둘 것

이 프로젝트는 두 프로그램을 동시에 실행합니다.

- Frontend: 브라우저에 보이는 화면입니다. React, Node.js, Vite를 사용합니다.
- Backend: 데이터, 권한, 파일 업로드를 처리합니다. Python과 FastAPI를 사용합니다.

Frontend만 실행하거나 Backend만 실행하면 전체 기능이 동작하지 않습니다.

실행 후 사용하는 주소:

- 웹 화면: `http://localhost:5173`
- Backend API 설명서: `http://localhost:8000/docs`
- Backend 상태 확인: `http://localhost:8000/api/health`

`localhost`는 인터넷 주소가 아니라 현재 내 컴퓨터를 의미합니다.

## 2. 최초 1회 설치할 프로그램

다음 프로그램을 Windows에 설치합니다.

1. VS Code
2. Git for Windows
3. Node.js 20 LTS
4. Python 3.11

### Python 설치 시 중요

Python 설치 첫 화면에서 `Add python.exe to PATH`를 반드시 선택합니다.

### 설치 확인

VS Code를 실행하고 상단 메뉴에서 `Terminal > New Terminal`을 누릅니다.
터미널 오른쪽의 `+` 옆 화살표에서 `Command Prompt`를 선택하는 것이 가장
간단합니다.

아래 명령을 한 줄씩 실행합니다.

```bat
git --version
node --version
python --version
py -3.11 --version
```

정상적인 예:

```text
git version 2.x.x
v20.x.x
Python 3.11.x
Python 3.11.x
```

Node.js가 `v18`, `v21`, `v22` 등으로 나오면 Node.js 20을 다시 설치합니다.

## 3. GitHub에서 프로젝트 받기

저장소 주소:

```text
https://github.com/Heon-woo/mate.git
```

### 권장 방법: VS Code에서 Clone

1. VS Code를 실행합니다.
2. `Ctrl + Shift + P`를 누릅니다.
3. `Git: Clone`을 입력하고 선택합니다.
4. 저장소 주소를 붙여넣습니다.
5. 저장 위치로 `C:\work` 같은 짧은 폴더를 선택합니다.
6. Clone이 끝나면 `Open`을 누릅니다.
7. 신뢰 여부가 나오면 본인이 받은 프로젝트가 맞는지 확인하고 신뢰합니다.

최종 폴더 예:

```text
C:\work\mate
```

회사 OneDrive, 네트워크 공유 폴더, 한글과 공백이 매우 많은 긴 경로는 피하는
것이 좋습니다.

### Git을 사용할 수 없을 때: ZIP 다운로드

GitHub 페이지에서 `Code > Download ZIP`을 누르고 압축을 해제할 수 있습니다.
하지만 ZIP 방식은 `git pull`, `commit`, `push`를 바로 사용할 수 없습니다.
개발을 계속할 계획이면 Clone 방식을 권장합니다.

## 4. VS Code로 프로젝트 열기

이미 Clone했다면 프로젝트가 열려 있을 수 있습니다. 다시 열려면:

1. VS Code에서 `File > Open Folder`를 선택합니다.
2. `C:\work\mate`를 선택합니다.
3. 왼쪽 Explorer에 `frontend`, `backend`, `scripts`, `docs`가 보이는지 확인합니다.

중요: `frontend` 폴더만 열거나 `backend` 폴더만 열지 말고 `mate` 전체 폴더를
열어야 Windows 실행 스크립트를 쉽게 사용할 수 있습니다.

## 5. Windows에서 가장 쉬운 최초 실행

### 5.1 최초 설치 스크립트

VS Code에서 `Terminal > New Terminal`을 열고 프로젝트 루트인지 확인합니다.

```bat
cd
```

결과 마지막이 `\mate`여야 합니다. 그 다음:

```bat
.\scripts\setup-windows.cmd
```

이 명령은 다음 작업을 자동으로 수행합니다.

1. Node.js 20 확인
2. pnpm 준비
3. Frontend 패키지 설치
4. Backend Python 가상환경 생성
5. FastAPI 패키지 설치

인터넷 속도에 따라 몇 분 걸릴 수 있습니다. 마지막에
`KPI Align setup completed.`가 나오면 성공입니다.

이 스크립트는 처음 Clone한 뒤 한 번만 실행하면 됩니다. `package.json`이나
`requirements.txt`가 변경되면 다시 실행해도 됩니다.

### 5.2 애플리케이션 실행

```bat
.\scripts\start-windows.cmd
```

Backend와 Frontend용 Command Prompt 창이 각각 열립니다. 이 두 창을 닫지
않아야 웹 애플리케이션이 계속 실행됩니다.

잠시 후 브라우저에서 다음 주소가 열립니다.

```text
http://localhost:5173
```

자동으로 열리지 않으면 주소를 브라우저에 직접 입력합니다.

### 5.3 애플리케이션 종료

다음 중 한 가지 방법을 사용합니다.

- 새로 열린 Backend와 Frontend 창에서 각각 `Ctrl + C`
- 두 서버 창을 모두 닫기

브라우저 탭만 닫아도 서버는 계속 실행됩니다.

## 6. 스크립트가 실패할 때 수동 실행

VS Code에서 터미널 두 개를 만듭니다. 터미널 패널 오른쪽의 `+` 버튼을 누르면
새 터미널을 추가할 수 있습니다.

### 터미널 1: Backend

프로젝트 루트에서:

```bat
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

정상이라면 다음과 비슷한 문구가 표시됩니다.

```text
Uvicorn running on http://127.0.0.1:8000
```

### 터미널 2: Frontend

프로젝트 루트에서:

```bat
cd frontend
corepack enable
corepack prepare pnpm@10.33.4 --activate
pnpm install --frozen-lockfile
pnpm dev
```

정상이라면 다음 주소가 표시됩니다.

```text
http://localhost:5173
```

## 7. 폴더 구조 한눈에 보기

```text
mate/
├── frontend/              브라우저 화면
├── backend/               API, DB, 권한, 파일 처리
├── scripts/               Windows 설치 및 실행 명령
├── docs/                  초보자·개발자용 문서
├── screenshots/           주요 화면 예시
├── README.md              프로젝트 전체 요약
├── CLOUD_DEPLOYMENT.md     사내 클라우드 배포 안내
├── docker-compose.yml      Docker 로컬 실행 구성
└── bitbucket-pipelines.yml Bitbucket 자동 테스트·빌드
```

## 8. Frontend 파일의 역할

### `frontend/package.json`

Frontend에 필요한 패키지와 실행 명령이 적혀 있습니다.

- `pnpm dev`: 개발 서버 실행
- `pnpm build`: 배포용 파일 생성
- `pnpm check`: JavaScript 문법 검사

처음에는 직접 수정하지 않는 것이 좋습니다.

### `frontend/pnpm-lock.yaml`

설치되는 패키지의 정확한 버전을 고정합니다. 매우 길지만 정상입니다.
직접 편집하지 않습니다.

### `frontend/src/main.jsx`

React 애플리케이션을 시작하는 가장 첫 파일입니다.

### `frontend/src/App.jsx`

최상위 React 컴포넌트입니다. 현재 기존 KPI 화면을 React 안에서 불러옵니다.

### `frontend/src/legacy-shell.html`

메뉴, KPI 영역, 상세 Drawer 등 화면의 기본 HTML 구조입니다.

### `frontend/src/legacy/app.js`

현재 Frontend의 주요 동작이 들어 있습니다.

- Backend API 호출
- 그룹과 팀 선택
- KPI 카드 표시
- 검색
- Work Space와 관리자 화면
- Weekly Report 업로드

파일이 크므로 작은 수정 후 반드시 화면과 빌드를 확인합니다.

### `frontend/src/styles.css`

화면의 색상, 글자 크기, 카드 간격, 1920×1080 레이아웃을 담당합니다.
화면 디자인을 바꿀 때 주로 확인하는 파일입니다.

### `frontend/vite.config.js`

Vite 개발 서버 설정입니다. `/api` 요청을 Backend의 8000번 포트로 전달합니다.

### `frontend/.env.example`

Frontend 환경변수의 예시입니다. 실제 설정이 필요하면 `.env.example`을 복사해
`.env`를 만들 수 있습니다. `.env`는 Git에 올리지 않습니다.

### `frontend/Dockerfile`, `frontend/nginx.conf`

사내 클라우드나 Docker 배포에 사용합니다. 로컬 초보 개발 단계에서는 자주
수정하지 않습니다.

## 9. Backend 파일의 역할

### `backend/app/main.py`

FastAPI 애플리케이션의 시작점입니다. 서버 시작 시 DB 초기화, CORS, API Router
연결을 처리합니다.

### `backend/app/api/router.py`

브라우저가 호출하는 API 주소가 정의되어 있습니다.

예:

- `/api/tree`
- `/api/session`
- `/api/workspace`
- `/api/teams/{team_id}/reports`

### `backend/app/core/config.py`

환경변수와 기본 설정을 읽습니다. 허용 Frontend 주소, 데이터 폴더, 업로드 크기,
데모 사용자 허용 여부 등을 관리합니다.

### `backend/app/database.py`

SQLite DB 연결과 테이블 구조를 관리합니다.

### `backend/app/repository.py`

DB에서 데이터를 읽고 저장하는 함수가 있습니다. 조직 트리, KPI, 사용자,
Work Space, 관리자 로그 데이터를 조립합니다.

### `backend/app/seed.py`

개발용 초기 데이터를 정의합니다.

- 조직과 팀
- 그룹 KPI와 팀 KPI
- KPI 연결 관계
- 관리자, Team Leader, Level Leader
- 샘플 Weekly Summary

조직명이나 샘플 KPI를 수정할 때 가장 먼저 확인할 파일입니다.

### `backend/app/permissions.py`

관리자, Team Leader, Level Leader의 서버 권한을 판단합니다.
Frontend에서 버튼을 숨기는 것과 별개로 Backend가 실제 권한을 검사합니다.

### `backend/app/summarizer.py`

DOCX/TXT/MD 파일의 글을 읽고 Summary를 만드는 기능입니다. 현재는 로컬 요약
방식이며, 추후 사내 LLM 연결 시 교체할 핵심 파일입니다.

### `backend/app/schemas.py`

API 요청 데이터 형식을 정의합니다.

### `backend/tests/`

Backend 자동 테스트입니다. 코드 변경 후 기존 기능이 깨지지 않았는지 확인합니다.

```bat
cd backend
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

### `backend/.env.example`

Backend 환경변수 예시입니다. 실제 `.env`나 비밀번호는 Git에 올리지 않습니다.

## 10. 자동 생성되므로 수정하지 않을 폴더

다음 폴더는 설치나 실행 과정에서 자동 생성됩니다.

- `frontend/node_modules/`: Frontend 패키지
- `frontend/dist/`: 배포용 Frontend 결과
- `backend/.venv/`: Python 가상환경
- `backend/data/*.db`: 로컬 SQLite 데이터
- `__pycache__/`: Python 임시 파일

문제가 생기지 않았다면 직접 수정하거나 Git에 올리지 않습니다.

## 11. 처음 수정해 보기 좋은 곳

### 샘플 조직, KPI, 사용자 역할 변경

```text
backend/app/seed.py
```

주의: 이미 생성된 로컬 DB에는 기존 데이터가 남아 있을 수 있습니다. 개발용
DB를 초기화해야 할 때는 중요한 데이터가 없는지 먼저 확인해야 합니다.

### 화면 색상, 글자, 간격 변경

```text
frontend/src/styles.css
```

### 화면 문구와 동작 변경

```text
frontend/src/legacy-shell.html
frontend/src/legacy/app.js
```

### API 추가 또는 변경

```text
backend/app/api/router.py
backend/app/repository.py
```

API 응답 필드를 바꾸면 Frontend가 같은 필드를 사용하는지도 함께 확인합니다.

## 12. Git의 기본 개념

- Save: 현재 컴퓨터의 파일을 저장합니다.
- Commit: 변경 내용을 이름과 설명을 붙여 Git 기록으로 남깁니다.
- Push: 내 컴퓨터의 Commit을 GitHub로 올립니다.
- Pull: GitHub의 최신 Commit을 내 컴퓨터로 받습니다.
- Clone: GitHub 저장소를 처음으로 내 컴퓨터에 복제합니다.

파일을 저장했다고 GitHub에 올라가는 것은 아닙니다. Commit과 Push가 필요합니다.

## 13. 작업 시작 전 최신 코드 받기

VS Code 터미널에서 프로젝트 루트로 이동합니다.

```bat
cd C:\work\mate
git status
git pull origin main
```

`git status`에 내가 수정한 파일이 많이 보이면 바로 Pull하지 말고 먼저 변경
내용을 확인합니다.

## 14. 변경 내용을 GitHub에 올리기

### 터미널 방식

```bat
git status
git add .
git status
git commit -m "변경 내용을 짧게 설명"
git push origin main
```

예:

```bat
git commit -m "Update KPI sample data"
```

`git add .` 전에 `.env`, DB, 회사 실제 데이터, 비밀번호, API Key가 포함되지
않았는지 확인합니다.

### VS Code 화면 방식

1. 왼쪽의 Source Control 아이콘을 누릅니다.
2. 변경 파일을 클릭해 수정 내용을 확인합니다.
3. 올릴 파일 옆 `+`를 눌러 Stage합니다.
4. 위쪽 메시지 칸에 변경 내용을 적습니다.
5. `Commit`을 누릅니다.
6. `Sync Changes` 또는 `Push`를 누릅니다.

처음 Push할 때 GitHub 로그인을 요청할 수 있습니다. 브라우저에서 본인 GitHub
계정으로 승인합니다. GitHub 비밀번호를 터미널에 직접 입력하는 방식은 사용하지
않습니다.

## 15. 변경 후 최소 확인 사항

### Backend

```bat
cd backend
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

마지막에 `OK`가 나오면 통과입니다.

### Frontend

```bat
cd frontend
pnpm check
pnpm build
```

`built in ...` 문구가 나오면 통과입니다.

테스트와 빌드가 실패하면 바로 Push하지 말고 오류 메시지의 첫 번째 원인을
확인합니다.

## 16. 자주 발생하는 문제

### `'node' is not recognized`

Node.js 20을 설치하고 VS Code를 완전히 종료한 뒤 다시 실행합니다.

### Node 버전이 20이 아님

```bat
node --version
```

Node.js 20 LTS를 설치합니다.

### `'py' 또는 'python' is not recognized`

Python 3.11을 다시 설치하면서 `Add python.exe to PATH`를 선택합니다.

### `'pnpm' is not recognized`

```bat
corepack enable
corepack prepare pnpm@10.33.4 --activate
```

그 다음 VS Code 터미널을 새로 엽니다.

### `port 8000 is already in use`

이미 Backend가 실행 중일 수 있습니다. 기존 Backend 창을 찾아 `Ctrl + C`를
누릅니다.

### `port 5173 is already in use`

이미 Frontend가 실행 중일 수 있습니다. 기존 Frontend 창을 찾아 `Ctrl + C`를
누릅니다.

### 화면에 Backend 연결 오류가 표시됨

Backend 창이 실행 중인지 확인하고 다음 주소를 엽니다.

```text
http://localhost:8000/api/health
```

정상이면 다음 내용이 표시됩니다.

```json
{"status":"ok"}
```

### `git push` 인증 실패

VS Code 왼쪽 아래 계정 아이콘에서 GitHub에 로그인한 뒤 다시 Push합니다.
회사 보안 정책이 개인 GitHub Push를 막는다면 승인된 PC에서 Push하거나 회사의
정식 저장소와 절차를 사용합니다.

### `ModuleNotFoundError`

Backend 가상환경 패키지가 설치되지 않은 경우가 많습니다.

```bat
.\scripts\setup-windows.cmd
```

### 변경한 `seed.py` 내용이 화면에 반영되지 않음

기존 SQLite DB에 데이터가 남아 있기 때문일 수 있습니다. DB 삭제는 기존 데이터를
없애므로, 개발용 데이터인지 확인하지 않고 삭제하면 안 됩니다.

## 17. 추천하는 첫 연습 순서

1. Clone합니다.
2. `setup-windows.cmd`를 실행합니다.
3. `start-windows.cmd`로 화면을 엽니다.
4. `frontend/src/styles.css`에서 눈에 띄지 않는 작은 색상 하나를 바꿉니다.
5. 브라우저에서 변경을 확인합니다.
6. 원래대로 되돌립니다.
7. Backend 테스트와 Frontend 빌드를 실행합니다.
8. `git status`로 변경 파일을 확인합니다.

처음부터 큰 기능을 수정하지 말고 작은 변경과 확인을 반복하는 것이 좋습니다.

## 18. 운영 배포 전에 기억할 것

현재 로컬 개발 실행과 실제 사내 운영은 다릅니다.

- 운영에서는 `ALLOW_DEMO_IDENTITY=false`
- 사내 SSO와 Reverse Proxy 필요
- 외부 사용자가 보낸 `X-User-*` 헤더를 직접 신뢰하면 안 됨
- SQLite 대신 PostgreSQL 검토
- 업로드 파일 악성코드 검사와 승인된 저장소 필요
- DRM 우회 금지
- 비밀번호와 API Key를 Git에 저장하지 않음

사내 클라우드 배포는 `CLOUD_DEPLOYMENT.md`를 참고합니다.

## 19. 막혔을 때 질문하는 방법

오류를 질문할 때 다음 정보를 함께 전달하면 해결이 빨라집니다.

1. 실행한 명령
2. 오류 메시지 전체
3. 현재 터미널 경로
4. `node --version`
5. `python --version`
6. `git status`
7. 수정한 파일 이름

비밀번호, Token, 회사 기밀 데이터는 캡처나 질문에 포함하지 않습니다.
