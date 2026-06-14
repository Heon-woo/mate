# 사내 클라우드 배포 안내

## 1. 애플리케이션 등록

사내 클라우드에 두 개의 애플리케이션으로 등록합니다.

### Frontend

- 프로젝트 경로: `frontend`
- Application type: Front End React.js
- Node.js: 20
- Package manager: pnpm 10.33.4
- Install: `corepack enable && corepack prepare pnpm@10.33.4 --activate && pnpm install --frozen-lockfile`
- Build: `pnpm build`
- Output directory: `dist`

정적 호스팅이 아니라 컨테이너 템플릿이면 `frontend/Dockerfile`을 사용합니다.

### Backend

- 프로젝트 경로: `backend`
- Application type: Standard FastAPI
- Python: 3.10 또는 3.11
- Install: `python -m pip install -r requirements.txt`
- Start: `./start.sh`
- Health check: `/api/health`
- API port: 환경변수 `PORT`, 기본값 `8000`

## 2. 네트워크 구성

권장 방식은 하나의 사내 도메인에서 다음과 같이 Reverse Proxy를 구성하는 것입니다.

```text
https://kpi-align.company/
├── /       -> frontend
└── /api/*  -> backend
```

이 방식에서는 `VITE_API_BASE_URL`을 비워 둡니다. 프론트엔드는 상대 경로 `/api`를
사용하므로 환경별 API URL을 코드에 넣지 않아도 됩니다.

프론트엔드와 백엔드 도메인이 다르면 빌드 시 다음 값을 설정합니다.

```text
VITE_API_BASE_URL=https://kpi-api.company/api
```

백엔드에는 프론트엔드 주소를 설정합니다.

```text
FRONTEND_ORIGINS=https://kpi-align.company
```

## 3. 필수 백엔드 환경변수

```text
ALLOW_DEMO_IDENTITY=false
KPI_DATA_DIR=/data/kpi-align
MAX_UPLOAD_BYTES=10485760
FRONTEND_ORIGINS=https://kpi-align.company
```

`KPI_DATA_DIR`에는 영구 볼륨을 연결해야 합니다. 다중 인스턴스 운영 전에는
SQLite 대신 PostgreSQL과 Object Storage로 교체합니다.

## 4. SSO 보안

백엔드는 다음 헤더로 사용자를 확인합니다.

- `X-User-Email`
- `X-User-Name`
- `X-User-Group`
- `X-User-Initials`

인터넷 또는 사내 사용자가 이 헤더를 직접 위조할 수 없도록 Ingress/Reverse
Proxy에서 외부 헤더를 제거한 뒤 SSO 검증 결과만 다시 설정해야 합니다.

## 5. 배포 전 확인

Frontend:

```bash
pnpm install --frozen-lockfile
pnpm check
pnpm build
```

Backend:

```bash
python -m unittest discover -s tests -v
python -m compileall -q app tests
```

배포 후 `/api/health`가 `{"status":"ok"}`를 반환하는지 확인합니다.
