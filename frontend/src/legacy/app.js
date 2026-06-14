const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, "") ||
  window.KPI_ALIGN_API_URL ||
  "/api";
const demoIdentityEnabled =
  import.meta.env.DEV ||
  import.meta.env.VITE_ENABLE_DEMO_IDENTITY === "true";
const CURRENT_IDENTITY =
  window.KPI_ALIGN_IDENTITY ||
  (demoIdentityEnabled
    ? {
        email:
          import.meta.env.VITE_DEMO_USER_EMAIL || "imheon.u@company.com",
        name: import.meta.env.VITE_DEMO_USER_NAME || "임현우",
        groupPath: import.meta.env.VITE_DEMO_USER_GROUP || "M&T / SYLD",
        initials: import.meta.env.VITE_DEMO_USER_INITIALS || "IH",
      }
    : null);

const defaultProgressVisibility = {
  1: true,
  2: true,
  3: true,
  team: true,
};

function loadProgressVisibility() {
  try {
    return {
      ...defaultProgressVisibility,
      ...JSON.parse(localStorage.getItem("kpiAlignProgressVisibility") || "{}"),
    };
  } catch {
    return { ...defaultProgressVisibility };
  }
}

const state = {
  session: null,
  currentView: "kpi",
  analyticsPeriod: "daily",
  workspace: null,
  tree: null,
  selectedGroupId: null,
  selectedTeam: null,
  selectedKpiId: null,
  selectedGroupKpiId: null,
  selectedKpi: null,
  selectedLinkedKpiIds: [],
  relatedTeamKpiIds: [],
  myKpis: [],
  progressVisibility: loadProgressVisibility(),
  teamDetail: null,
  reports: [],
  historyExpanded: false,
};

const elements = {
  sidebar: document.querySelector("#guideSidebar"),
  sidebarBackdrop: document.querySelector("#guideBackdrop"),
  sidebarOpenButton: document.querySelector("#sidebarOpenButton"),
  sidebarCloseButton: document.querySelector("#sidebarCloseButton"),
  kpiTreeNav: document.querySelector("#kpiTreeNav"),
  workspaceNav: document.querySelector("#workspaceNav"),
  adminAnalyticsNav: document.querySelector("#adminAnalyticsNav"),
  pageEyebrow: document.querySelector("#pageEyebrow"),
  pageTitle: document.querySelector("#pageTitle"),
  pageDescription: document.querySelector("#pageDescription"),
  kpiView: document.querySelector("#kpiView"),
  workspaceView: document.querySelector("#workspaceView"),
  workspaceLoading: document.querySelector("#workspaceLoading"),
  workspaceContent: document.querySelector("#workspaceContent"),
  workspaceTitle: document.querySelector("#workspaceTitle"),
  workspaceDescription: document.querySelector("#workspaceDescription"),
  workspaceRoleBadge: document.querySelector("#workspaceRoleBadge"),
  workspaceRolePill: document.querySelector("#workspaceRolePill"),
  analyticsView: document.querySelector("#analyticsView"),
  analyticsLoading: document.querySelector("#analyticsLoading"),
  analyticsContent: document.querySelector("#analyticsContent"),
  userAvatar: document.querySelector("#userAvatar"),
  userName: document.querySelector("#userName"),
  userMeta: document.querySelector("#userMeta"),
  loading: document.querySelector("#loadingState"),
  error: document.querySelector("#errorState"),
  tree: document.querySelector("#treeContainer"),
  selectionGuide: document.querySelector("#selectionGuide"),
  progressSettings: document.querySelector(".progress-settings"),
  progressSettingsButton: document.querySelector("#progressSettingsButton"),
  progressSettingsPanel: document.querySelector("#progressSettingsPanel"),
  searchInput: document.querySelector("#kpiSearchInput"),
  searchResults: document.querySelector("#searchResults"),
  searchClearButton: document.querySelector("#searchClearButton"),
  myKpiButton: document.querySelector("#myKpiButton"),
  myKpiCount: document.querySelector("#myKpiCount"),
  updatedAt: document.querySelector("#updatedAt"),
  drawer: document.querySelector("#detailDrawer"),
  drawerBackdrop: document.querySelector("#drawerBackdrop"),
  drawerTitle: document.querySelector("#drawerTitle"),
  drawerBody: document.querySelector("#drawerBody"),
  toast: document.querySelector("#toast"),
};

document.querySelector("#refreshButton").addEventListener("click", () => {
  if (state.currentView === "analytics") {
    loadAnalytics();
  } else if (state.currentView === "workspace") {
    loadWorkspace();
  } else {
    loadTree();
  }
});
document.querySelector("#retryButton").addEventListener("click", loadTree);
document.querySelector("#closeDrawerButton").addEventListener("click", closeDrawer);
elements.drawerBackdrop.addEventListener("click", closeDrawer);
elements.sidebarOpenButton.addEventListener("click", openSidebar);
elements.sidebarCloseButton.addEventListener("click", closeSidebar);
elements.sidebarBackdrop.addEventListener("click", closeSidebar);
elements.kpiTreeNav.addEventListener("click", () => showView("kpi"));
elements.workspaceNav.addEventListener("click", () => showView("workspace"));
elements.adminAnalyticsNav.addEventListener("click", () => showView("analytics"));
elements.searchInput.addEventListener("input", renderSearchResults);
elements.searchInput.addEventListener("focus", renderSearchResults);
elements.searchClearButton.addEventListener("click", clearKpiFocus);
elements.myKpiButton.addEventListener("click", renderMyKpiResults);
document.querySelectorAll("[data-analytics-period]").forEach((button) => {
  button.addEventListener("click", () => {
    state.analyticsPeriod = button.dataset.analyticsPeriod;
    document.querySelectorAll("[data-analytics-period]").forEach((item) => {
      item.classList.toggle("active", item === button);
    });
    loadAnalytics();
  });
});
elements.progressSettingsButton.addEventListener("click", () => {
  const willOpen = elements.progressSettingsPanel.classList.contains("hidden");
  elements.progressSettingsPanel.classList.toggle("hidden", !willOpen);
  elements.progressSettingsButton.setAttribute("aria-expanded", String(willOpen));
});
elements.progressSettingsPanel
  .querySelectorAll("[data-progress-scope]")
  .forEach((checkbox) => {
    checkbox.checked = state.progressVisibility[checkbox.dataset.progressScope];
    checkbox.addEventListener("change", () => {
      state.progressVisibility[checkbox.dataset.progressScope] = checkbox.checked;
      try {
        localStorage.setItem(
          "kpiAlignProgressVisibility",
          JSON.stringify(state.progressVisibility),
        );
      } catch {
        // The UI still works when browser storage is disabled.
      }
      if (state.tree) renderTree();
    });
  });
document.addEventListener("click", (event) => {
  if (!elements.progressSettings.contains(event.target)) closeProgressSettings();
  if (!event.target.closest(".kpi-search") && !event.target.closest("#myKpiButton")) {
    elements.searchResults.classList.add("hidden");
  }
});
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    closeDrawer();
    closeProgressSettings();
    closeSidebar();
  }
});

function openSidebar() {
  elements.sidebar.classList.add("open");
  elements.sidebar.setAttribute("aria-hidden", "false");
  elements.sidebarBackdrop.classList.remove("hidden");
}

function closeSidebar() {
  elements.sidebar.classList.remove("open");
  elements.sidebar.setAttribute("aria-hidden", "true");
  elements.sidebarBackdrop.classList.add("hidden");
}

function closeProgressSettings() {
  elements.progressSettingsPanel.classList.add("hidden");
  elements.progressSettingsButton.setAttribute("aria-expanded", "false");
}

function escapeHtml(value = "") {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function formatDate(value) {
  if (!value) return "-";
  return new Intl.DateTimeFormat("ko-KR", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  }).format(new Date(value));
}

function getCurrentWeek() {
  const date = new Date();
  const target = new Date(Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()));
  const dayNumber = target.getUTCDay() || 7;
  target.setUTCDate(target.getUTCDate() + 4 - dayNumber);
  const yearStart = new Date(Date.UTC(target.getUTCFullYear(), 0, 1));
  const weekNumber = Math.ceil(((target - yearStart) / 86400000 + 1) / 7);
  return `${target.getUTCFullYear()}-W${String(weekNumber).padStart(2, "0")}`;
}

function canUploadTeamReport(team) {
  const user = state.session;
  if (!user || !team) return false;
  if (user.isAdmin || user.role === "admin") return true;
  if (user.workspaceRole === "team_leader") {
    return user.managedTeamId === team.id;
  }
  if (user.workspaceRole === "level_leader") {
    return user.managedGroupId === team.groupId;
  }
  return false;
}

async function fetchJson(path, options) {
  const headers = new Headers(options?.headers || {});
  if (CURRENT_IDENTITY) {
    headers.set("X-User-Email", CURRENT_IDENTITY.email);
    headers.set("X-User-Name", encodeURIComponent(CURRENT_IDENTITY.name));
    headers.set("X-User-Group", encodeURIComponent(CURRENT_IDENTITY.groupPath));
    headers.set("X-User-Initials", CURRENT_IDENTITY.initials);
  }
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });
  if (!response.ok) {
    let message = "요청을 처리하지 못했습니다.";
    try {
      const body = await response.json();
      message = body.detail || message;
    } catch {
      // Keep the generic message for non-JSON server errors.
    }
    throw new Error(message);
  }
  if (response.status === 204) return null;
  return response.json();
}

async function loadSession() {
  const data = await fetchJson("/session");
  state.session = data.user;
  elements.userAvatar.textContent = data.user.initials;
  elements.userName.textContent = data.user.name;
  const workspaceRole = workspaceRoleLabel(data.user.workspaceRole);
  elements.userMeta.textContent = `${data.user.groupPath} · ${workspaceRole}`;
  elements.workspaceRoleBadge.textContent = workspaceRole.toUpperCase();
  elements.workspaceRolePill.textContent = workspaceRole.toUpperCase();
  elements.adminAnalyticsNav.classList.toggle("hidden", !data.user.isAdmin);
}

async function loadMyKpis() {
  const data = await fetchJson("/my/kpis");
  state.myKpis = data.kpis;
  elements.myKpiCount.textContent = String(data.kpis.length);
}

async function logActivity(action, detail) {
  if (!state.session) return;
  try {
    await fetchJson("/activity", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action, detail }),
    });
  } catch (error) {
    console.debug("Activity log skipped", error);
  }
}

function showView(view) {
  if (view === "analytics" && !state.session?.isAdmin) {
    showToast("관리자 권한이 필요합니다.");
    closeSidebar();
    return;
  }

  state.currentView = view;
  const isAnalytics = view === "analytics";
  const isWorkspace = view === "workspace";
  elements.kpiView.classList.toggle("hidden", isAnalytics || isWorkspace);
  elements.workspaceView.classList.toggle("hidden", !isWorkspace);
  elements.analyticsView.classList.toggle("hidden", !isAnalytics);
  elements.kpiTreeNav.classList.toggle("active", view === "kpi");
  elements.workspaceNav.classList.toggle("active", isWorkspace);
  elements.adminAnalyticsNav.classList.toggle("active", isAnalytics);
  elements.pageEyebrow.textContent = isAnalytics
    ? "ADMIN ANALYTICS"
    : isWorkspace
      ? "PERSONAL PRODUCTIVITY"
      : "M&T PERFORMANCE";
  elements.pageTitle.textContent = isAnalytics
    ? "Usage Analytics"
    : isWorkspace
      ? "Work Space"
      : "KPI Alignment Tree";
  elements.pageDescription.textContent = isAnalytics
    ? "지정된 관리자만 접속 추세와 사용자 활동 로그를 확인할 수 있습니다."
    : isWorkspace
      ? "역할에 필요한 업무와 KPI 관리 기능만 간결하게 제공합니다."
      : "우리 팀의 업무가 조직 목표에 어떻게 기여하는지 확인하세요.";
  closeSidebar();

  if (isAnalytics) {
    loadAnalytics();
  } else if (isWorkspace) {
    loadWorkspace();
  } else if (!state.tree) {
    loadTree();
  }
}

function workspaceRoleLabel(role) {
  return {
    admin: "관리자",
    level_leader: "Level Leader",
    team_leader: "팀장",
    member: "팀원",
  }[role] || "팀원";
}

async function loadTree() {
  elements.loading.classList.remove("hidden");
  elements.error.classList.add("hidden");
  elements.tree.classList.add("hidden");

  try {
    state.tree = await fetchJson("/tree");
    renderTree();
    elements.updatedAt.textContent = `Updated ${formatDate(new Date().toISOString())}`;
    elements.loading.classList.add("hidden");
    elements.tree.classList.remove("hidden");
  } catch (error) {
    console.error(error);
    elements.loading.classList.add("hidden");
    elements.error.classList.remove("hidden");
  }
}

async function loadWorkspace() {
  elements.workspaceLoading.classList.remove("hidden");
  elements.workspaceContent.classList.add("hidden");

  try {
    state.workspace = await fetchJson("/workspace");
    renderWorkspace(state.workspace);
    elements.workspaceLoading.classList.add("hidden");
    elements.workspaceContent.classList.remove("hidden");
    elements.updatedAt.textContent = `Updated ${formatDate(new Date().toISOString())}`;
  } catch (error) {
    elements.workspaceLoading.innerHTML = `<strong>${escapeHtml(error.message)}</strong>`;
  }
}

function renderWorkspace(data) {
  const role = data.role;
  const roleCopy = {
    member: {
      title: "My Work Space",
      description: "내게 할당된 KPI와 업무 기록, 목표를 관리하는 개인 화면입니다.",
    },
    team_leader: {
      title: "Team Leader Work Space",
      description: "팀 KPI와 팀원별 업무 진척도, Summary와 코멘트를 관리합니다.",
    },
    level_leader: {
      title: "Level Leader Work Space",
      description: "소속 팀들의 KPI 현황과 팀별 Summary를 비교하고 관리합니다.",
    },
    admin: {
      title: "Administrator Work Space",
      description: "전체 운영 현황과 사용자·권한·데이터 관리 진입점을 제공합니다.",
    },
  }[role] || {
    title: "My Work Space",
    description: "개인 KPI와 업무 기록을 관리합니다.",
  };
  elements.workspaceTitle.textContent = roleCopy.title;
  elements.workspaceDescription.textContent = roleCopy.description;

  const featureCards = {
    member: [
      ["업무 일지", "일별 업무 내용과 관련 파일을 기록합니다."],
      ["주·월 목표", "목표치와 실제값을 입력하고 Trend를 확인합니다."],
      ["AI Summary", "업무 기록을 주간·월간 Summary로 정리합니다."],
    ],
    team_leader: [
      ["팀 KPI 관리", "팀 KPI와 팀원별 담당 업무를 수정하고 관리합니다."],
      ["팀원 진척도", "팀원 업무와 목표 대비 진척도를 한눈에 확인합니다."],
      ["코멘트·알림", "업무에 코멘트를 남기고 담당자에게 알림을 보냅니다."],
    ],
    level_leader: [
      ["팀 비교", "소속 팀의 KPI와 위험 항목을 비교합니다."],
      ["그룹 Summary", "팀 Summary를 통합해 그룹 보고 자료를 만듭니다."],
      ["목표 조정", "팀별 목표와 우선순위를 검토하고 조정합니다."],
    ],
    admin: [
      ["사용자·권한", "관리자, Level Leader, 팀장 역할을 관리합니다."],
      ["데이터 운영", "KPI 원천 데이터와 파일 저장 상태를 관리합니다."],
      ["시스템 분석", "접속 추세와 활동 로그를 관리자 분석에서 확인합니다."],
    ],
  }[role] || [];

  elements.workspaceContent.innerHTML = `
    <div class="workspace-summary-grid">
      <article>
        <span>내 담당 KPI</span>
        <strong>${data.assignedKpis.length}</strong>
      </article>
      <article>
        <span>관리 팀</span>
        <strong>${data.scope.teamCount}</strong>
      </article>
      <article>
        <span>관리 KPI</span>
        <strong>${data.scope.kpiCount}</strong>
      </article>
      <article>
        <span>평균 진척도</span>
        <strong>${data.scope.kpiCount ? `${data.scope.averageProgress}%` : "-"}</strong>
      </article>
    </div>
    <div class="workspace-main-grid">
      <section class="workspace-panel">
        <div class="workspace-panel-header">
          <div><span>MY ASSIGNMENTS</span><h3>내게 할당된 KPI</h3></div>
          <small>${data.assignedKpis.length} items</small>
        </div>
        <div class="workspace-assignment-list">
          ${
            data.assignedKpis
              .map(
                (kpi) => `
                  <article data-category="${escapeHtml(kpi.category)}">
                    <div>
                      <strong>${escapeHtml(kpi.title)}</strong>
                      <p>${escapeHtml(kpi.teamName)} · 담당자 ${escapeHtml(kpi.ownerName)}</p>
                    </div>
                    <span>${kpi.progress}%</span>
                  </article>
                `,
              )
              .join("") ||
            '<div class="workspace-empty">현재 접속자에게 할당된 KPI가 없습니다.</div>'
          }
        </div>
      </section>
      <section class="workspace-panel">
        <div class="workspace-panel-header">
          <div><span>ROLE FEATURES</span><h3>${escapeHtml(workspaceRoleLabel(role))} 기능</h3></div>
          <small>Phase 2</small>
        </div>
        <div class="workspace-feature-list">
          ${featureCards
            .map(
              ([title, description]) => `
                <article>
                  <div><strong>${escapeHtml(title)}</strong><p>${escapeHtml(description)}</p></div>
                  <span>준비 중</span>
                </article>
              `,
            )
            .join("")}
        </div>
      </section>
      <section class="workspace-panel workspace-scope-panel">
        <div class="workspace-panel-header">
          <div><span>MANAGEMENT SCOPE</span><h3>관리 범위 Summary</h3></div>
          <small>${data.scope.teamCount} teams</small>
        </div>
        <div class="workspace-category-row">
          ${data.scope.categories
            .map(
              (item) => `
                <article data-category="${escapeHtml(item.category)}">
                  <span>${escapeHtml(categoryLabel(item.category))}</span>
                  <strong>${item.count}</strong>
                  <small>${item.count ? `평균 ${item.averageProgress}%` : "항목 없음"}</small>
                </article>
              `,
            )
            .join("")}
        </div>
        <div class="workspace-team-list">
          ${
            data.scope.teams
              .map(
                (team) => `
                  <article>
                    <strong>${escapeHtml(team.name)}</strong>
                    <span>${team.kpiCount} KPI · 평균 ${team.averageProgress}%</span>
                  </article>
                `,
              )
              .join("") ||
            '<div class="workspace-empty">팀원 화면에서는 개인 할당 KPI를 중심으로 표시합니다.</div>'
          }
        </div>
      </section>
    </div>
  `;
}

async function loadAnalytics() {
  if (!state.session?.isAdmin) return;
  elements.analyticsLoading.innerHTML =
    '<div class="loader"></div><span>관리자 분석 데이터를 불러오고 있습니다.</span>';
  elements.analyticsLoading.classList.remove("hidden");
  elements.analyticsContent.classList.add("hidden");

  try {
    const data = await fetchJson(
      `/admin/analytics?period=${encodeURIComponent(state.analyticsPeriod)}`,
    );
    renderAnalytics(data);
    elements.updatedAt.textContent = `Updated ${formatDate(new Date().toISOString())}`;
    elements.analyticsLoading.classList.add("hidden");
    elements.analyticsContent.classList.remove("hidden");
  } catch (error) {
    elements.analyticsLoading.innerHTML = `<strong>${escapeHtml(error.message)}</strong>`;
  }
}

function renderAnalytics(data) {
  const maxVisits = Math.max(...data.trend.map((item) => item.visits), 1);
  const actionLabels = {
    session_start: "접속",
    view_tree: "KPI Tree 조회",
    select_group: "그룹 선택",
    select_team: "팀 선택",
    select_kpi: "KPI 연결 조회",
    search_kpi: "KPI 검색",
    view_my_kpis: "내 KPI 조회",
    view_workspace: "Work Space 조회",
    open_team_detail: "팀 상세 조회",
    view_weekly_report: "Weekly Summary 조회",
    view_admin_analytics: "관리자 분석 조회",
    upload_weekly_report: "보고서 업로드",
  };

  elements.analyticsContent.innerHTML = `
    <div class="analytics-summary-grid">
      <article><span>전체 활동</span><strong>${data.summary.totalEvents.toLocaleString()}</strong></article>
      <article><span>확인된 사용자</span><strong>${data.summary.registeredUsers}</strong></article>
      <article><span>활동 사용자</span><strong>${data.summary.activeUsers}</strong></article>
      <article><span>최근 7일 사용자</span><strong>${data.summary.weeklyUsers}</strong></article>
    </div>
    <div class="analytics-main-grid">
      <section class="analytics-panel trend-panel">
        <div class="analytics-panel-header">
          <div><span>ACCESS TREND</span><h3>사용자 접속 추세</h3></div>
          <small>${escapeHtml(data.period.toUpperCase())}</small>
        </div>
        <div class="trend-chart">
          ${data.trend
            .map(
              (item) => `
                <div class="trend-column" title="${escapeHtml(item.label)} · ${item.visits} events">
                  <span class="trend-value">${item.visits}</span>
                  <div class="trend-bar-track">
                    <span style="height:${Math.max((item.visits / maxVisits) * 100, 5)}%"></span>
                  </div>
                  <small>${escapeHtml(item.label.replace(/^\d{4}-/, ""))}</small>
                </div>
              `,
            )
            .join("")}
        </div>
      </section>
      <section class="analytics-panel user-panel">
        <div class="analytics-panel-header">
          <div><span>USER DIRECTORY</span><h3>접속 사용자 정보</h3></div>
          <small>${data.users.length} users</small>
        </div>
        <div class="admin-user-list">
          ${
            data.users
              .map(
                (user) => `
                  <article class="admin-user-item">
                    <div>
                      <strong>${escapeHtml(user.name)}</strong>
                      <p>${escapeHtml(user.email)}</p>
                    </div>
                    <span>${escapeHtml(user.role.toUpperCase())}</span>
                    <small>${user.activityCount} events<br>${escapeHtml(formatDate(user.lastSeenAt))}</small>
                  </article>
                `,
              )
              .join("") || '<div class="search-empty">아직 접속한 사용자가 없습니다.</div>'
          }
        </div>
      </section>
      <section class="analytics-panel activity-panel">
        <div class="analytics-panel-header">
          <div><span>ACTIVITY LOG</span><h3>최근 사용자 활동</h3></div>
          <small>${data.recentLogs.length} logs</small>
        </div>
        <div class="activity-log-list">
          ${data.recentLogs
            .map(
              (log) => `
                <article class="activity-log-item">
                  <span class="activity-avatar">${escapeHtml(
                    log.userName
                      .split(/\s+/)
                      .map((part) => part[0])
                      .join("")
                      .slice(0, 2),
                  )}</span>
                  <div>
                    <strong>${escapeHtml(log.userName)}</strong>
                    <p>${escapeHtml(actionLabels[log.action] || log.action)} · ${escapeHtml(log.detail)}</p>
                  </div>
                  <time>${escapeHtml(formatDate(log.occurredAt))}</time>
                </article>
              `,
            )
            .join("") || '<div class="search-empty">아직 기록된 활동이 없습니다.</div>'}
        </div>
      </section>
    </div>
  `;
}

function flattenGroups(groups) {
  return groups.flatMap((group) => [group, ...flattenGroups(group.children || [])]);
}

function allTeams() {
  return flattenGroups(state.tree?.groups || []).flatMap((group) => group.teams || []);
}

function searchIndex() {
  return flattenGroups(state.tree?.groups || []).flatMap((group) => [
    ...group.kpis.map((kpi) => ({
      ...kpi,
      type: "group",
      groupId: group.id,
      groupName: group.name,
      groupLevel: group.level,
    })),
    ...(group.teams || []).flatMap((team) =>
      team.kpis.map((kpi) => ({
        ...kpi,
        type: "team",
        groupId: group.id,
        groupName: group.name,
        teamId: team.id,
        teamName: team.name,
      })),
    ),
  ]);
}

function categoryLabel(category) {
  return {
    growth: "Growth",
    quality: "Quality",
    innovation: "Innovation",
  }[category] || category;
}

function renderSearchResultList(results, emptyMessage) {
  elements.searchResults.innerHTML = results.length
    ? results
        .slice(0, 20)
        .map(
          (item) => `
            <button
              type="button"
              class="search-result-item"
              data-search-type="${item.type || "team"}"
              data-search-kpi-id="${item.id}"
            >
              <i data-category="${escapeHtml(item.category)}"></i>
              <span>
                <strong>${escapeHtml(item.title)}</strong>
                <small>${escapeHtml(categoryLabel(item.category))} · ${
                  item.type === "group"
                    ? `${escapeHtml(item.groupName)} 조직 KPI`
                    : `${escapeHtml(item.teamName)} · ${escapeHtml(item.ownerName)}`
                }</small>
              </span>
              <b>${item.progress}%</b>
            </button>
          `,
        )
        .join("")
    : `<div class="search-empty">${escapeHtml(emptyMessage)}</div>`;
  elements.searchResults.classList.remove("hidden");
  elements.searchResults.querySelectorAll("[data-search-kpi-id]").forEach((button) => {
    button.addEventListener("click", () => {
      selectSearchKpi(button.dataset.searchType, Number(button.dataset.searchKpiId));
    });
  });
}

function renderSearchResults() {
  if (!state.tree) return;
  const query = elements.searchInput.value.trim().toLowerCase();
  elements.searchClearButton.classList.toggle("hidden", !query && !state.selectedKpi);
  if (!query) {
    elements.searchResults.classList.add("hidden");
    return;
  }
  const results = searchIndex().filter((item) =>
    [item.category, categoryLabel(item.category), item.title, item.ownerName]
      .filter(Boolean)
      .some((value) => value.toLowerCase().includes(query)),
  );
  renderSearchResultList(results, "검색 결과가 없습니다.");
}

function renderMyKpiResults() {
  const results = state.myKpis.map((item) => ({ ...item, type: "team" }));
  elements.searchInput.value = "";
  renderSearchResultList(
    results,
    "현재 접속자에게 담당자로 지정된 KPI가 없습니다.",
  );
  void logActivity("view_my_kpis", `내 KPI ${results.length}개 조회`);
}

function clearKpiFocus() {
  elements.searchInput.value = "";
  elements.searchResults.classList.add("hidden");
  state.selectedTeam = null;
  state.selectedKpiId = null;
  state.selectedGroupKpiId = null;
  state.selectedKpi = null;
  state.selectedLinkedKpiIds = [];
  state.relatedTeamKpiIds = [];
  elements.searchClearButton.classList.add("hidden");
  if (state.tree) renderTree();
}

function selectSearchKpi(type, kpiId) {
  const item = searchIndex().find((candidate) => candidate.type === type && candidate.id === kpiId);
  if (!item) return;

  state.selectedKpi = item;
  state.relatedTeamKpiIds = [];
  if (type === "team") {
    const team = allTeams().find((candidate) => candidate.id === item.teamId);
    state.selectedGroupId = item.groupId;
    state.selectedTeam = team;
    state.selectedKpiId = item.id;
    state.selectedGroupKpiId = null;
    state.selectedLinkedKpiIds = item.linkedKpiIds || [];
  } else {
    const descendants = searchIndex().filter(
      (candidate) =>
        candidate.type === "team" && candidate.linkedKpiIds?.includes(item.id),
    );
    const relatedIds = new Set([item.id]);
    descendants.forEach((candidate) => {
      relatedIds.add(candidate.id);
      candidate.linkedKpiIds.forEach((linkedId) => relatedIds.add(linkedId));
    });
    state.selectedGroupId =
      descendants[0]?.groupId || (item.groupLevel === 3 ? item.groupId : state.selectedGroupId);
    state.selectedTeam = descendants[0]
      ? allTeams().find((team) => team.id === descendants[0].teamId) || null
      : null;
    state.selectedKpiId = null;
    state.selectedGroupKpiId = item.id;
    state.selectedLinkedKpiIds = [...relatedIds];
    state.relatedTeamKpiIds = descendants.map((candidate) => candidate.id);
  }
  elements.searchResults.classList.add("hidden");
  elements.searchClearButton.classList.remove("hidden");
  renderTree();
  void logActivity("search_kpi", `${item.title} 검색 연결 조회`);
}

function renderTree() {
  const root = state.tree.groups[0];
  const level2 = root?.children?.[0];
  const level3Groups = level2?.children || [];
  const selectedGroup = level3Groups.find((group) => group.id === state.selectedGroupId);
  const linkedIds = new Set(state.selectedLinkedKpiIds);
  const hasSelection = Boolean(state.selectedKpi);

  elements.tree.classList.toggle("has-team-selection", hasSelection);
  elements.tree.classList.toggle("has-kpi-selection", hasSelection);
  elements.selectionGuide.textContent = hasSelection
    ? state.selectedTeam
      ? `${state.selectedTeam.name}의 "${state.selectedKpi.title}"와 실제 연결된 상위 KPI입니다.`
      : `"${state.selectedKpi.title}"와 연결된 상위·하위 KPI를 표시합니다.`
    : selectedGroup
      ? state.selectedTeam
        ? "KPI 아이템을 선택하면 실제 연결된 상위 KPI의 설명이 함께 펼쳐집니다."
        : "팀을 선택하면 Summary와 카테고리별 KPI가 표시됩니다."
      : "하위 그룹을 선택한 뒤 가로 팀 목록에서 확인할 팀을 선택하세요.";

  elements.tree.innerHTML = `
    <div class="hierarchy-pane">
      <div class="hierarchy-scroll">
        <div class="tree-grid">
          ${renderGroupNode(root, linkedIds)}
          <div class="connector"></div>
          ${renderGroupNode(level2, linkedIds)}
          <div class="connector"></div>
          <div class="level-three-list">
            ${level3Groups
              .map((group) => renderGroupNode(group, linkedIds))
              .join("")}
          </div>
        </div>
      </div>
    </div>
    ${selectedGroup ? renderTeamBoard(selectedGroup) : renderTeamBoardEmpty()}
  `;

  elements.tree.querySelectorAll("[data-group-id]").forEach((node) => {
    node.addEventListener("click", () => selectGroup(Number(node.dataset.groupId)));
    node.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        selectGroup(Number(node.dataset.groupId));
      }
    });
  });
  elements.tree.querySelectorAll("[data-team-kpi-id]").forEach((card) => {
    card.addEventListener("click", () =>
      selectTeamKpi(Number(card.dataset.teamId), Number(card.dataset.teamKpiId)),
    );
  });
  elements.tree.querySelectorAll("[data-select-team-id]").forEach((button) => {
    button.addEventListener("click", () =>
      selectTeam(Number(button.dataset.selectTeamId)),
    );
  });
  elements.tree.querySelectorAll("[data-detail-team-id]").forEach((button) => {
    button.addEventListener("click", () =>
      openTeamDetail(Number(button.dataset.detailTeamId)),
    );
  });
}

function renderGroupNode(group, linkedIds) {
  if (!group) return '<div class="group-node">No group</div>';
  const selected = group.id === state.selectedGroupId;
  const initials = group.name
    .split(/\s+/)
    .map((word) => word[0])
    .join("")
    .slice(0, 2);

  return `
    <article
      class="group-node ${group.level === 3 ? "level-three" : ""} ${selected ? "selected" : ""}"
      data-group-level="${group.level}"
      ${group.level === 3 ? `data-group-id="${group.id}" role="button" tabindex="0"` : ""}
    >
      <div class="group-node-header">
        <div class="group-name">
          <span class="group-icon">${escapeHtml(initials)}</span>
          <span>${escapeHtml(group.name)}</span>
        </div>
        ${group.level === 3 ? `<span class="expand-label">${selected ? "선택됨" : "팀 KPI 보기"}</span>` : ""}
      </div>
      <div class="kpi-stack">
        ${group.kpis
          .map((kpi) =>
            renderKpiCard(
              kpi,
              linkedIds.has(kpi.id),
              state.progressVisibility[group.level],
            ),
          )
          .join("")}
      </div>
    </article>
  `;
}

function renderKpiCard(kpi, linked, showProgress) {
  return `
    <div
      class="kpi-card ${linked ? "linked focused" : ""} ${showProgress ? "" : "progress-hidden"}"
      data-category="${escapeHtml(kpi.category)}"
    >
      <div class="kpi-topline">
        <h3>${escapeHtml(kpi.title)}</h3>
        ${showProgress ? `<span class="progress-value">${kpi.progress}%</span>` : ""}
      </div>
      <p class="kpi-description">${escapeHtml(kpi.description)}</p>
      ${showProgress ? `<div class="progress-track"><span style="width: ${kpi.progress}%"></span></div>` : ""}
    </div>
  `;
}

function renderTeamBoard(group) {
  const activeTeam =
    state.selectedTeam?.groupId === group.id ? state.selectedTeam : null;
  return `
    <section class="team-board" aria-label="${escapeHtml(group.name)} 팀 KPI">
      <div class="team-board-header">
        <div>
          <strong>${escapeHtml(group.name)} Team Navigator</strong>
          <span>${group.teams.length}개 팀 · 팀을 선택하면 Summary와 카테고리별 KPI를 표시합니다.</span>
        </div>
        <span class="scroll-hint">최대 10개 팀 지원</span>
      </div>
      <div class="team-selector-scroll">
        <div class="team-selector-list">
          ${group.teams
            .map((team) => renderTeamSelector(team, activeTeam?.id === team.id))
            .join("")}
        </div>
      </div>
      ${activeTeam ? renderSelectedTeamPanel(activeTeam) : renderTeamSelectionEmpty()}
    </section>
  `;
}

function renderTeamBoardEmpty() {
  return `
    <div class="team-board team-board-empty">
      <strong>팀 KPI를 확인할 그룹을 선택하세요.</strong>
      <span>DRAM PTE 또는 WUXI를 선택하면 소속 팀과 KPI가 이 영역에 표시됩니다.</span>
    </div>
  `;
}

function renderTeamSelector(team, selected) {
  const averageProgress = Math.round(
    team.kpis.reduce((sum, kpi) => sum + kpi.progress, 0) /
      Math.max(team.kpis.length, 1),
  );
  return `
    <button
      type="button"
      class="team-selector ${selected ? "selected" : ""}"
      data-select-team-id="${team.id}"
      aria-pressed="${selected}"
    >
      <strong>${escapeHtml(team.name)}</strong>
      <span>${team.kpis.length} KPI</span>
      <small>평균 ${averageProgress}%</small>
    </button>
  `;
}

function renderTeamSelectionEmpty() {
  return `
    <div class="team-selection-empty">
      <strong>확인할 팀을 선택하세요.</strong>
      <span>위 팀 목록에서 하나를 선택하면 팀 Summary와 KPI가 카테고리별로 표시됩니다.</span>
    </div>
  `;
}

function renderSelectedTeamPanel(team) {
  const categories = ["growth", "quality", "innovation"];
  const averageProgress = Math.round(
    team.kpis.reduce((sum, kpi) => sum + kpi.progress, 0) /
      Math.max(team.kpis.length, 1),
  );
  const categorySummary = categories.map((category) => {
    const kpis = team.kpis.filter((kpi) => kpi.category === category);
    return { category, count: kpis.length };
  });

  return `
    <div class="selected-team-panel">
      <div class="team-summary">
        <div class="team-summary-heading">
          <div>
            <span>SELECTED TEAM</span>
            <h3>${escapeHtml(team.name)}</h3>
          </div>
          <button
            type="button"
            class="team-detail-button"
            data-detail-team-id="${team.id}"
            aria-label="${escapeHtml(team.name)} 상세 보기"
          >
            Weekly Summary · 상세
          </button>
        </div>
        <div class="team-summary-metrics">
          <article><span>전체 KPI</span><strong>${team.kpis.length}</strong></article>
          <article><span>평균 진척도</span><strong>${averageProgress}%</strong></article>
          ${categorySummary
            .map(
              (item) => `
                <article data-category="${item.category}">
                  <span>${escapeHtml(categoryLabel(item.category))}</span>
                  <strong>${item.count}</strong>
                </article>
              `,
            )
            .join("")}
        </div>
        <div class="team-latest-summary">
          <span>${escapeHtml(team.latestReport?.weekLabel || "Weekly Summary")}</span>
          <p>${escapeHtml(
            team.latestReport?.summary ||
              "등록된 Weekly Summary가 없습니다. 상세 화면에서 보고서를 업로드할 수 있습니다.",
          )}</p>
        </div>
      </div>
      <div class="team-category-grid">
        ${categories
          .map((category) => renderTeamCategory(category, team))
          .join("")}
      </div>
    </div>
  `;
}

function renderTeamCategory(category, team) {
  const kpis = team.kpis.filter((kpi) => kpi.category === category);
  return `
    <section class="team-category-section" data-category="${category}">
      <div class="team-category-header">
        <div>
          <i></i>
          <strong>${escapeHtml(categoryLabel(category))}</strong>
        </div>
        <span>${kpis.length} items</span>
      </div>
      <div class="team-category-kpis">
        ${
          kpis.map((kpi) => renderTeamKpi(kpi, team)).join("") ||
          '<div class="category-empty">등록된 KPI가 없습니다.</div>'
        }
      </div>
    </section>
  `;
}

function selectTeam(teamId) {
  const team = allTeams().find((item) => item.id === teamId);
  if (!team) return;
  state.selectedTeam = team;
  state.selectedKpiId = null;
  state.selectedGroupKpiId = null;
  state.selectedKpi = null;
  state.selectedLinkedKpiIds = [];
  state.relatedTeamKpiIds = [];
  renderTree();
  void logActivity("select_team", `${team.name} 선택`);
}

function selectGroup(groupId) {
  const isSelected = state.selectedGroupId === groupId;
  state.selectedGroupId = isSelected ? null : groupId;
  state.selectedTeam = null;
  state.selectedKpiId = null;
  state.selectedGroupKpiId = null;
  state.selectedKpi = null;
  state.selectedLinkedKpiIds = [];
  state.relatedTeamKpiIds = [];
  state.teamDetail = null;
  renderTree();
  const group = flattenGroups(state.tree.groups).find((item) => item.id === groupId);
  void logActivity(
    "select_group",
    `${group?.name || groupId} ${isSelected ? "선택 해제" : "선택"}`,
  );
}

function selectTeamKpi(teamId, kpiId) {
  const team = allTeams().find((item) => item.id === teamId);
  if (!team) return;
  const kpi = team.kpis.find((item) => item.id === kpiId);
  if (!kpi) return;

  const isSelected = state.selectedKpiId === kpiId;
  state.selectedTeam = team;
  state.selectedKpiId = isSelected ? null : kpi.id;
  state.selectedGroupKpiId = null;
  state.selectedKpi = isSelected ? null : kpi;
  state.selectedLinkedKpiIds = isSelected ? [] : kpi.linkedKpiIds || [];
  state.relatedTeamKpiIds = [];
  elements.searchClearButton.classList.toggle("hidden", isSelected);
  renderTree();
  if (!isSelected) {
    void logActivity("select_kpi", `${team.name} · ${kpi.title}`);
  }
}

function renderTeamKpi(kpi, team) {
  const selected = state.selectedKpiId === kpi.id;
  const related = state.relatedTeamKpiIds.includes(kpi.id);
  return `
    <button
      type="button"
      class="team-kpi-card ${selected ? "selected" : ""} ${related ? "related" : ""}"
      data-category="${escapeHtml(kpi.category)}"
      data-team-id="${team.id}"
      data-team-kpi-id="${kpi.id}"
      aria-pressed="${selected}"
    >
      <div class="team-kpi-titleline">
        <h3>${escapeHtml(kpi.title)}</h3>
        ${
          state.progressVisibility.team
            ? `<strong class="team-progress-value">${kpi.progress}%</strong>`
            : ""
        }
      </div>
      <p>${escapeHtml(kpi.description)}</p>
      <span class="team-kpi-owner">담당자 ${escapeHtml(kpi.ownerName)}</span>
      ${
        state.progressVisibility.team
          ? `<div class="progress-track"><span style="width: ${kpi.progress}%"></span></div>`
          : ""
      }
    </button>
  `;
}

async function openTeamDetail(teamId) {
  const team = allTeams().find((item) => item.id === teamId);
  if (!team) return;
  state.selectedTeam = team;
  void logActivity("open_team_detail", `${team.name} 상세 조회`);
  state.historyExpanded = false;
  elements.drawerTitle.textContent = team.name;
  elements.drawer.classList.add("open");
  elements.drawer.setAttribute("aria-hidden", "false");
  elements.drawerBackdrop.classList.remove("hidden");
  document.body.style.overflow = "hidden";
  elements.drawerBody.innerHTML = '<div class="loading-state"><div class="loader"></div></div>';

  try {
    const [detail, reportData] = await Promise.all([
      fetchJson(`/teams/${teamId}`),
      fetchJson(`/teams/${teamId}/reports`),
    ]);
    state.teamDetail = detail;
    state.reports = reportData.reports;
    renderDrawerBody();
  } catch (error) {
    elements.drawerBody.innerHTML = `<div class="error-state"><strong>${escapeHtml(error.message)}</strong></div>`;
  }
}

function closeDrawer() {
  elements.drawer.classList.remove("open");
  elements.drawer.setAttribute("aria-hidden", "true");
  elements.drawerBackdrop.classList.add("hidden");
  document.body.style.overflow = "";
}

function renderDrawerBody() {
  const team = state.teamDetail;
  const latest = state.reports[0] || team.latestReport;
  const visibleReports = state.historyExpanded ? state.reports : state.reports.slice(0, 3);
  const canUpload = canUploadTeamReport(team);

  elements.drawerBody.innerHTML = `
    <div class="detail-meta">
      <div><span>Parent group</span><strong>${escapeHtml(team.groupName)}</strong></div>
      <div><span>KPI items</span><strong>${team.kpis.length}개</strong></div>
    </div>

    <section class="detail-section">
      <div class="detail-section-header">
        <div>
          <span class="report-week">${escapeHtml(latest?.week_label || "No report")}</span>
          <h3>Latest Weekly Summary</h3>
        </div>
        <span class="ai-badge">AI SUMMARY</span>
      </div>
      <div class="summary-box">${escapeHtml(latest?.summary || "아직 등록된 Weekly Summary가 없습니다.")}</div>
    </section>

    <section class="detail-section">
      <div class="detail-section-header"><h3>KPI 세부 진행 현황</h3></div>
      <div class="detail-kpi-list">
        ${team.kpis
          .map(
            (kpi) => `
              <article class="detail-kpi" data-category="${escapeHtml(kpi.category)}">
                <div class="detail-kpi-title">
                  <strong>${escapeHtml(kpi.title)}</strong>
                  <span>${kpi.progress}%</span>
                </div>
                <p>${escapeHtml(kpi.description)}</p>
                <small>담당자 ${escapeHtml(kpi.ownerName)}</small>
              </article>
            `,
          )
          .join("")}
      </div>
    </section>

    ${
      canUpload
        ? `
          <section class="detail-section">
            <div class="detail-section-header">
              <h3>Weekly Summary 업로드</h3>
              <span class="report-week">DOCX · TXT · MD / 최대 10MB</span>
            </div>
            <form class="upload-form" id="uploadForm">
              <label class="field-label" for="weekLabel">대상 주차</label>
              <input
                class="week-input"
                id="weekLabel"
                name="week_label"
                type="week"
                value="${getCurrentWeek()}"
                required
              />
              <label class="file-drop" for="reportFile">
                <input id="reportFile" name="report_file" type="file" accept=".docx,.txt,.md" required />
                <strong>보고서 파일을 선택하세요</strong>
                <span id="fileName">Word 문서에서 텍스트를 추출해 자동 요약합니다.</span>
              </label>
              <button class="primary-button" type="submit">업로드 및 AI 요약</button>
            </form>
          </section>
        `
        : `
          <section class="detail-section">
            <div class="detail-section-header">
              <h3>Weekly Summary 업로드</h3>
              <span class="report-week">조회 전용</span>
            </div>
            <p class="report-week">
              관리자, 해당 팀장 또는 해당 그룹 Level Leader만 보고서를 업로드할 수 있습니다.
            </p>
          </section>
        `
    }

    <section class="detail-section">
      <div class="detail-section-header">
        <h3>Weekly History</h3>
        <span class="report-week">${state.reports.length} reports</span>
      </div>
      <div class="history-list">
        ${visibleReports.map(renderHistoryItem).join("") || '<p class="report-week">등록된 이력이 없습니다.</p>'}
      </div>
      ${
        state.reports.length > 3
          ? `<button class="history-toggle" id="historyToggle" type="button">${
              state.historyExpanded ? "최근 이력만 보기" : `전체 ${state.reports.length}개 펼쳐보기`
            }</button>`
          : ""
      }
    </section>
  `;

  const fileInput = document.querySelector("#reportFile");
  fileInput?.addEventListener("change", () => {
    document.querySelector("#fileName").textContent =
      fileInput.files[0]?.name || "Word 문서에서 텍스트를 추출해 자동 요약합니다.";
  });
  document.querySelector("#uploadForm")?.addEventListener("submit", uploadReport);
  document.querySelector("#historyToggle")?.addEventListener("click", () => {
    state.historyExpanded = !state.historyExpanded;
    renderDrawerBody();
  });
}

function renderHistoryItem(report) {
  return `
    <article class="history-item">
      <strong>${escapeHtml(report.week_label)} · ${escapeHtml(report.file_name || "Direct entry")}</strong>
      <p>${escapeHtml(report.summary)}</p>
    </article>
  `;
}

async function uploadReport(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const button = form.querySelector("button[type='submit']");
  const file = form.report_file.files[0];
  if (!file) return;

  const formData = new FormData();
  formData.append("week_label", form.week_label.value);
  formData.append("report_file", file);
  button.disabled = true;
  button.textContent = "요약 생성 중...";

  try {
    await fetchJson(`/teams/${state.teamDetail.id}/reports`, {
      method: "POST",
      body: formData,
    });
    const [team, reportData] = await Promise.all([
      fetchJson(`/teams/${state.teamDetail.id}`),
      fetchJson(`/teams/${state.teamDetail.id}/reports`),
    ]);
    state.teamDetail = team;
    state.reports = reportData.reports;
    void logActivity("upload_weekly_report", `${team.name} Weekly Summary 업로드`);
    renderDrawerBody();
    showToast("Weekly Summary가 등록되었습니다.");
  } catch (error) {
    showToast(error.message);
    button.disabled = false;
    button.textContent = "업로드 및 AI 요약";
  }
}

let toastTimer;
function showToast(message) {
  clearTimeout(toastTimer);
  elements.toast.textContent = message;
  elements.toast.classList.remove("hidden");
  toastTimer = setTimeout(() => elements.toast.classList.add("hidden"), 3000);
}

async function initializeApp() {
  try {
    await loadSession();
    await Promise.all([loadTree(), loadMyKpis()]);
  } catch (error) {
    console.error(error);
    elements.loading.classList.add("hidden");
    elements.error.classList.remove("hidden");
  }
}

initializeApp();
