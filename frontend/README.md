# KPI Align Tree Frontend

React 18, Node.js 20, Vite 6, pnpm 10 기반의 독립 프론트엔드 프로젝트입니다.

## 실행

```bash
corepack enable
corepack prepare pnpm@10.33.4 --activate
pnpm install --frozen-lockfile
pnpm dev
```

프로덕션 빌드:

```bash
pnpm check
pnpm build
```

정적 배포 폴더는 `dist/`입니다.

## 구조

```text
frontend/
├── src/
│   ├── main.jsx
│   ├── App.jsx
│   ├── styles.css
│   ├── legacy-shell.html
│   └── legacy/app.js
├── index.html
├── package.json
├── pnpm-lock.yaml
├── vite.config.js
├── nginx.conf
└── Dockerfile
```

`App.jsx`가 React 생명주기를 담당하고 기존 KPI 화면은 `src/legacy` 모듈로
편입되어 있습니다. 이 방식은 기존 기능을 유지하면서 사내 React 템플릿으로
이전하기 위한 1차 구조입니다. 신규 화면은 React 컴포넌트로 작성하고, 기존 화면도
다음 순서로 점진적으로 분리하는 것을 권장합니다.

1. API 요청을 `src/api/` 모듈로 이동
2. KPI Tree, Work Space, 관리자 화면을 각각 React 컴포넌트로 분리
3. Drawer와 검색을 공통 컴포넌트로 분리
4. 마지막으로 `src/legacy` 제거

## 환경변수

`.env.example`을 참고합니다.

- `VITE_API_BASE_URL`: 백엔드 전체 API URL. 동일 도메인의 `/api` 프록시를
  사용하면 비워 둡니다.
- `VITE_DEV_API_PROXY_TARGET`: 로컬 Vite 프록시 대상
- `VITE_ENABLE_DEMO_IDENTITY`: 운영에서는 `false`

Vite 환경변수는 빌드 시점에 포함됩니다. 사내 클라우드에서 API 주소가 환경마다
다르면 환경별로 프론트엔드를 다시 빌드하거나 동일 도메인 `/api` 프록시 방식을
사용합니다.

## Node/pnpm 버전

`package.json`에서 Node 20과 pnpm 10을 강제합니다. `packageManager`는
`pnpm@10.33.4`로 고정되어 있으므로 CI에서도 Corepack을 사용합니다.

## 운영 보안

운영 빌드는 사용자 정보를 브라우저 헤더로 만들지 않습니다. 사내 SSO를 검증한
Ingress/Reverse Proxy가 백엔드 요청에 `X-User-*` 헤더를 추가해야 합니다.
