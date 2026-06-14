from datetime import datetime, timedelta, timezone

from .database import get_connection


NOW = datetime.now(timezone.utc)


GROUPS = [
    (1, "M&T", 1, None),
    (2, "SYLD", 2, 1),
    (3, "DRAM PTE", 3, 2),
    (4, "WUXI", 3, 2),
]

TEAMS = [
    (1, "A Team", 3, "DRAM 공정 수율 안정화와 이상 원인 분석을 담당합니다.", "김민준"),
    (2, "B Team", 3, "테스트 생산성과 자동화 지표를 개선합니다.", "이서연"),
    (3, "C Team", 3, "품질 데이터 분석 및 불량 예방 활동을 수행합니다.", "박지훈"),
    (4, "D Team", 3, "장비 효율과 예방 보전 체계를 관리합니다.", "최유진"),
    (5, "E Team", 3, "신규 제품 양산 전환과 기술 문서화를 담당합니다.", "정도현"),
    (6, "F Team", 4, "WUXI 생산 라인의 수율 개선을 담당합니다.", "왕리"),
    (7, "G Team", 4, "현지 품질 대응 및 고객 이슈를 관리합니다.", "천웨이"),
    (8, "H Team", 4, "설비 자동화와 데이터 수집 체계를 개선합니다.", "리나"),
    (9, "I Team", 4, "원가 절감 및 생산 계획 최적화를 담당합니다.", "장민"),
]

MANAGED_USERS = [
    (
        1,
        "임현우",
        "imheon.u@company.com",
        "admin",
        "M&T / SYLD",
        "IH",
        1,
        "admin_registry",
        "admin",
        None,
        None,
    ),
    (
        10,
        "김민준",
        "minjun.kim@company.com",
        "viewer",
        "M&T / SYLD / DRAM PTE / A Team",
        "MK",
        1,
        "role_registry",
        "team_leader",
        1,
        None,
    ),
    (
        11,
        "서정우",
        "jungwoo.seo@company.com",
        "viewer",
        "M&T / SYLD / DRAM PTE",
        "JS",
        1,
        "role_registry",
        "level_leader",
        None,
        3,
    ),
]

TEAM_KPI_OWNERS = {
    1: [
        ("김민준", "minjun.kim@company.com"),
        ("임현우", "imheon.u@company.com"),
        ("한지수", "jisoo.han@company.com"),
        ("오세훈", "sehoon.oh@company.com"),
        ("윤아름", "areum.yoon@company.com"),
        ("조현석", "hyunseok.cho@company.com"),
    ],
    2: [
        ("이서연", "seoyeon.lee@company.com"),
        ("강도윤", "doyoon.kang@company.com"),
        ("문하린", "harin.moon@company.com"),
    ],
    3: [
        ("박지훈", "jihun.park@company.com"),
        ("배수민", "sumin.bae@company.com"),
        ("신재원", "jaewon.shin@company.com"),
        ("임채린", "chaerin.lim@company.com"),
        ("홍성민", "sungmin.hong@company.com"),
    ],
    4: [
        ("최유진", "yujin.choi@company.com"),
        ("김태윤", "taeyoon.kim@company.com"),
        ("서예린", "yerin.seo@company.com"),
        ("권민석", "minseok.kwon@company.com"),
    ],
    5: [
        ("정도현", "dohyun.jung@company.com"),
        ("송지아", "jia.song@company.com"),
        ("남우진", "woojin.nam@company.com"),
        ("백서윤", "seoyoon.baek@company.com"),
        ("유건우", "gunwoo.yoo@company.com"),
        ("전하은", "haeun.jeon@company.com"),
    ],
    6: [
        ("왕리", "li.wang@company.com"),
        ("류신", "xin.liu@company.com"),
        ("자오란", "lan.zhao@company.com"),
    ],
    7: [
        ("천웨이", "wei.chen@company.com"),
        ("저우밍", "ming.zhou@company.com"),
        ("우옌", "yan.wu@company.com"),
        ("린타오", "tao.lin@company.com"),
    ],
    8: [
        ("리나", "na.li@company.com"),
        ("쑨제", "jie.sun@company.com"),
        ("허팡", "fang.he@company.com"),
        ("마천", "chen.ma@company.com"),
        ("탕위", "yu.tang@company.com"),
    ],
    9: [
        ("장민", "min.zhang@company.com"),
        ("펑레이", "lei.feng@company.com"),
        ("쉬링", "ling.xu@company.com"),
        ("가오보", "bo.gao@company.com"),
        ("루양", "yang.lu@company.com"),
        ("덩신", "xin.deng@company.com"),
    ],
}

KPIS = [
    (1, "group", 1, "growth", "전사 생산성 12% 향상", "핵심 제조 조직의 생산성과 처리량을 개선합니다.", "M&T Strategy", 68, "on_track"),
    (2, "group", 1, "quality", "Critical 품질 사고 Zero", "중대 품질 사고를 예방하고 고객 신뢰를 강화합니다.", "M&T Quality", 82, "on_track"),
    (3, "group", 1, "innovation", "AI 기반 업무 전환", "데이터와 AI를 활용한 의사결정 비중을 확대합니다.", "M&T DX", 54, "attention"),
    (4, "group", 2, "growth", "SYLD 수율 목표 달성", "주요 제품군의 연간 수율 목표를 달성합니다.", "SYLD Leader", 71, "on_track"),
    (5, "group", 2, "quality", "반복 불량 30% 감축", "Top 반복 불량의 재발 방지 체계를 완성합니다.", "Quality Office", 64, "attention"),
    (6, "group", 2, "innovation", "분석 자동화 70% 적용", "정형 분석 업무를 자동화하고 리드타임을 줄입니다.", "Data TF", 59, "attention"),
    (7, "group", 3, "growth", "DRAM PTE 수율 +1.8%p", "핵심 공정 개선을 통해 제품 수율을 높입니다.", "DRAM PTE", 73, "on_track"),
    (8, "group", 3, "quality", "주요 Defect 25% 감소", "고빈도 불량 항목을 선정해 근본 원인을 제거합니다.", "DRAM PTE", 61, "attention"),
    (9, "group", 3, "innovation", "분석 리드타임 40% 단축", "자동 리포트와 분석 파이프라인을 구축합니다.", "DRAM PTE", 56, "attention"),
    (10, "group", 4, "growth", "WUXI 생산량 10% 확대", "라인 운영 효율을 높여 안정적인 생산량을 확보합니다.", "WUXI", 77, "on_track"),
    (11, "group", 4, "quality", "고객 불량률 20% 개선", "출하 품질과 현지 대응 속도를 개선합니다.", "WUXI", 69, "on_track"),
    (12, "group", 4, "innovation", "스마트 팩토리 지표 정착", "설비 데이터 기반 운영 지표를 현장에 정착시킵니다.", "WUXI", 48, "risk"),
    (13, "group", 1, "growth", "전략 제품 생산성 강화", "전략 제품군의 병목을 제거하고 생산 대응력을 높입니다.", "M&T Strategy", 62, "attention"),
    (14, "group", 2, "growth", "핵심 라인 Cycle Time 15% 단축", "핵심 라인의 공정 대기와 처리 시간을 함께 단축합니다.", "SYLD Leader", 58, "attention"),
    (15, "group", 3, "growth", "병목 공정 처리량 12% 향상", "DRAM 핵심 병목 공정의 시간당 처리량을 개선합니다.", "DRAM PTE", 66, "on_track"),
    (16, "group", 4, "growth", "핵심 라인 Cycle Time 10% 단축", "WUXI 핵심 라인의 대기 시간을 줄이고 흐름을 안정화합니다.", "WUXI", 63, "attention"),
]

TEAM_KPI_TEMPLATES = [
    ("growth", "핵심 성과 지표 개선", "팀 핵심 지표의 목표치를 달성합니다.", "growth_primary"),
    ("growth", "병목 공정 처리량 개선", "핵심 병목 구간의 처리량을 높이고 대기 시간을 줄입니다.", "growth_secondary"),
    ("quality", "반복 이슈 제거", "주요 반복 이슈의 원인을 제거하고 표준화합니다.", "quality"),
    ("quality", "사전 품질 검증 강화", "변경 전 검증 항목을 강화해 품질 리스크를 조기에 차단합니다.", "quality"),
    ("innovation", "업무 자동화 적용", "반복 업무를 자동화해 분석 시간을 단축합니다.", "innovation"),
    ("innovation", "데이터 기반 의사결정 확대", "공정 데이터를 표준화해 의사결정과 협업 속도를 높입니다.", "innovation"),
]

TEAM_KPI_TEMPLATE_INDEXES = {
    1: (0, 1, 2, 3, 4, 5),
    2: (0, 2, 4),
    3: (0, 2, 3, 4, 5),
    4: (0, 1, 2, 4),
    5: (0, 1, 2, 3, 4, 5),
    6: (0, 2, 4),
    7: (0, 2, 3, 4),
    8: (0, 1, 2, 4, 5),
    9: (0, 1, 2, 3, 4, 5),
}


def seed_database() -> None:
    with get_connection() as connection:
        cleanup_name = "remove_legacy_seeded_users_and_activity_v1"
        cleanup_done = connection.execute(
            "SELECT 1 FROM schema_migrations WHERE name = ?",
            (cleanup_name,),
        ).fetchone()
        if not cleanup_done:
            # Earlier MVP versions generated viewer accounts and 120 days of fake logs.
            connection.execute("DELETE FROM activity_logs")
            connection.execute("DELETE FROM users WHERE role != 'admin'")
            connection.execute(
                "INSERT INTO schema_migrations (name, applied_at) VALUES (?, ?)",
                (cleanup_name, NOW.isoformat()),
            )

        existing = connection.execute("SELECT COUNT(*) FROM groups").fetchone()[0]
        if existing:
            _upsert_managed_users(connection)
            _sync_existing_kpi_owners(connection)
            return

        connection.executemany(
            "INSERT INTO groups (id, name, level, parent_id) VALUES (?, ?, ?, ?)",
            GROUPS,
        )
        connection.executemany(
            "INSERT INTO teams (id, name, group_id, description, lead) VALUES (?, ?, ?, ?, ?)",
            TEAMS,
        )
        _upsert_managed_users(connection)

        timestamp = NOW.isoformat()
        connection.executemany(
            """
            INSERT INTO kpis
            (id, owner_type, owner_id, category, title, description, owner_name, owner_email, progress, status, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, '', ?, ?, ?)
            """,
            [item + (timestamp,) for item in KPIS],
        )

        links = [
            (4, 1), (5, 2), (6, 3),
            (7, 4), (8, 5), (9, 6),
            (10, 4), (11, 5), (12, 6),
            (14, 13), (15, 14), (16, 14),
        ]

        next_kpi_id = 17
        for team in TEAMS:
            team_id, team_name, group_id, _, lead = team
            group_parent_ids = (
                {
                    "growth_primary": 7,
                    "growth_secondary": 15,
                    "quality": 8,
                    "innovation": 9,
                }
                if group_id == 3
                else {
                    "growth_primary": 10,
                    "growth_secondary": 16,
                    "quality": 11,
                    "innovation": 12,
                }
            )
            for owner_index, index in enumerate(TEAM_KPI_TEMPLATE_INDEXES[team_id]):
                template = TEAM_KPI_TEMPLATES[index]
                category, title, description, parent_key = template
                progress = 45 + ((team_id * 9 + index * 13) % 45)
                status = "on_track" if progress >= 65 else "attention"
                owner_name, owner_email = TEAM_KPI_OWNERS[team_id][owner_index]
                connection.execute(
                    """
                    INSERT INTO kpis
                    (id, owner_type, owner_id, category, title, description, owner_name, owner_email, progress, status, updated_at)
                    VALUES (?, 'team', ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        next_kpi_id,
                        team_id,
                        category,
                        f"{team_name} {title}",
                        description,
                        owner_name,
                        owner_email,
                        progress,
                        status,
                        timestamp,
                    ),
                )
                links.append((next_kpi_id, group_parent_ids[parent_key]))
                next_kpi_id += 1

        connection.executemany(
            "INSERT INTO kpi_links (child_kpi_id, parent_kpi_id) VALUES (?, ?)",
            links,
        )

        reports = []
        for team_id, team_name, _, _, _ in TEAMS:
            for weeks_ago in range(3):
                report_date = NOW - timedelta(weeks=weeks_ago)
                week_label = f"{report_date.isocalendar().year}-W{report_date.isocalendar().week:02d}"
                source = (
                    f"{team_name}은 이번 주 핵심 KPI 개선 활동을 계획대로 수행했습니다. "
                    f"주요 데이터 검증을 완료했고 관련 부서와 원인 분석 결과를 공유했습니다. "
                    f"다음 주에는 개선안 현장 적용과 효과 모니터링을 진행할 예정입니다."
                )
                summary = (
                    "• 핵심 KPI 개선 활동을 계획대로 수행했습니다.\n"
                    "• 주요 데이터 검증과 원인 분석 결과 공유를 완료했습니다.\n"
                    "• 다음 주 개선안 현장 적용 및 효과 모니터링을 진행합니다."
                )
                reports.append(
                    (
                        team_id,
                        week_label,
                        summary,
                        source,
                        f"{team_name.lower().replace(' ', '_')}_{week_label}.docx",
                        report_date.isoformat(),
                    )
                )

        connection.executemany(
            """
            INSERT INTO weekly_reports
            (team_id, week_label, summary, source_text, file_name, uploaded_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            reports,
        )


def _sync_existing_kpi_owners(connection) -> None:
    """Populate per-item owners when opening a database created by an older MVP."""
    for team_id, owners in TEAM_KPI_OWNERS.items():
        rows = connection.execute(
            """
            SELECT id FROM kpis
            WHERE owner_type = 'team' AND owner_id = ?
            ORDER BY id
            """,
            (team_id,),
        ).fetchall()
        for index, row in enumerate(rows):
            owner_name, owner_email = owners[index % len(owners)]
            connection.execute(
                "UPDATE kpis SET owner_name = ?, owner_email = ? WHERE id = ?",
                (owner_name, owner_email, row["id"]),
            )


def _upsert_managed_users(connection) -> None:
    connection.executemany(
        """
        INSERT INTO users
        (id, name, email, role, group_path, initials, is_active, source,
         workspace_role, managed_team_id, managed_group_id,
         first_seen_at, last_seen_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(email) DO UPDATE SET
            name = excluded.name,
            role = excluded.role,
            group_path = excluded.group_path,
            initials = excluded.initials,
            workspace_role = excluded.workspace_role,
            managed_team_id = excluded.managed_team_id,
            managed_group_id = excluded.managed_group_id,
            source = excluded.source,
            is_active = 1
        """,
        [item + (NOW.isoformat(), NOW.isoformat()) for item in MANAGED_USERS],
    )
