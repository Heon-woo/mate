from datetime import datetime, timezone
from typing import Dict, List, Optional, Set

from .database import get_connection


def _kpi_dict(row) -> Dict:
    return {
        "id": row["id"],
        "category": row["category"],
        "title": row["title"],
        "description": row["description"],
        "ownerName": row["owner_name"],
        "ownerEmail": row["owner_email"],
        "progress": row["progress"],
        "status": row["status"],
        "updatedAt": row["updated_at"],
    }


def _parents_by_child(link_rows) -> Dict[int, List[int]]:
    parents: Dict[int, List[int]] = {}
    for row in link_rows:
        parents.setdefault(row["child_kpi_id"], []).append(row["parent_kpi_id"])
    return parents


def _linked_kpi_ids(kpi_id: int, parents_by_child: Dict[int, List[int]]) -> List[int]:
    linked_ids: Set[int] = set()
    frontier = list(parents_by_child.get(kpi_id, []))

    while frontier:
        parent_id = frontier.pop()
        if parent_id in linked_ids:
            continue
        linked_ids.add(parent_id)
        frontier.extend(parents_by_child.get(parent_id, []))

    return sorted(linked_ids)


def _team_kpi_dict(row, parents_by_child: Dict[int, List[int]]) -> Dict:
    kpi = _kpi_dict(row)
    kpi["linkedKpiIds"] = _linked_kpi_ids(row["id"], parents_by_child)
    return kpi


def get_tree() -> Dict:
    with get_connection() as connection:
        groups = [dict(row) for row in connection.execute("SELECT * FROM groups ORDER BY level, id")]
        teams = [dict(row) for row in connection.execute("SELECT * FROM teams ORDER BY id")]
        kpi_rows = connection.execute("SELECT * FROM kpis ORDER BY id").fetchall()
        link_rows = connection.execute(
            "SELECT child_kpi_id, parent_kpi_id FROM kpi_links"
        ).fetchall()
        latest_reports = connection.execute(
            """
            SELECT weekly_reports.team_id, weekly_reports.week_label,
                   weekly_reports.summary, weekly_reports.uploaded_at
            FROM weekly_reports
            JOIN (
                SELECT team_id, MAX(uploaded_at) AS latest_at
                FROM weekly_reports
                GROUP BY team_id
            ) latest
              ON latest.team_id = weekly_reports.team_id
             AND latest.latest_at = weekly_reports.uploaded_at
            """
        ).fetchall()
        kpi_summary = connection.execute(
            "SELECT COUNT(*) AS count, ROUND(AVG(progress)) AS average FROM kpis"
        ).fetchone()

    parents_by_child = _parents_by_child(link_rows)
    kpis_by_group: Dict[int, List[Dict]] = {}
    kpis_by_team: Dict[int, List[Dict]] = {}
    latest_report_by_team = {
        row["team_id"]: {
            "weekLabel": row["week_label"],
            "summary": row["summary"],
            "uploadedAt": row["uploaded_at"],
        }
        for row in latest_reports
    }
    for row in kpi_rows:
        if row["owner_type"] == "group":
            kpis_by_group.setdefault(row["owner_id"], []).append(_kpi_dict(row))
        else:
            kpis_by_team.setdefault(row["owner_id"], []).append(
                _team_kpi_dict(row, parents_by_child)
            )

    teams_by_group: Dict[int, List[Dict]] = {}
    for team in teams:
        teams_by_group.setdefault(team["group_id"], []).append(
            {
                "id": team["id"],
                "name": team["name"],
                "groupId": team["group_id"],
                "description": team["description"],
                "lead": team["lead"],
                "kpis": kpis_by_team.get(team["id"], []),
                "latestReport": latest_report_by_team.get(team["id"]),
            }
        )

    groups_by_parent: Dict[Optional[int], List[Dict]] = {}
    for group in groups:
        groups_by_parent.setdefault(group["parent_id"], []).append(group)

    def build_group(group: Dict) -> Dict:
        return {
            "id": group["id"],
            "name": group["name"],
            "level": group["level"],
            "kpis": kpis_by_group.get(group["id"], []),
            "children": [
                build_group(child)
                for child in groups_by_parent.get(group["id"], [])
            ],
            "teams": teams_by_group.get(group["id"], []),
        }

    roots = [build_group(group) for group in groups_by_parent.get(None, [])]
    return {
        "groups": roots,
        "meta": {
            "groupCount": len(groups),
            "teamCount": len(teams),
            "kpiCount": kpi_summary["count"],
            "averageProgress": kpi_summary["average"],
        },
    }


def get_team_detail(team_id: int) -> Optional[Dict]:
    with get_connection() as connection:
        team = connection.execute(
            """
            SELECT teams.*, groups.name AS group_name
            FROM teams JOIN groups ON groups.id = teams.group_id
            WHERE teams.id = ?
            """,
            (team_id,),
        ).fetchone()
        if not team:
            return None

        team_kpis = connection.execute(
            "SELECT * FROM kpis WHERE owner_type = 'team' AND owner_id = ? ORDER BY id",
            (team_id,),
        ).fetchall()
        latest_report = connection.execute(
            """
            SELECT id, week_label, summary, file_name, uploaded_at
            FROM weekly_reports WHERE team_id = ?
            ORDER BY uploaded_at DESC LIMIT 1
            """,
            (team_id,),
        ).fetchone()
        link_rows = connection.execute(
            "SELECT child_kpi_id, parent_kpi_id FROM kpi_links"
        ).fetchall()

    parents_by_child = _parents_by_child(link_rows)
    enriched_kpis = [_team_kpi_dict(row, parents_by_child) for row in team_kpis]
    linked_ids = {
        linked_id
        for kpi in enriched_kpis
        for linked_id in kpi["linkedKpiIds"]
    }
    return {
        "id": team["id"],
        "name": team["name"],
        "groupId": team["group_id"],
        "groupName": team["group_name"],
        "description": team["description"],
        "lead": team["lead"],
        "kpis": enriched_kpis,
        "linkedKpiIds": sorted(linked_ids),
        "latestReport": dict(latest_report) if latest_report else None,
    }


def get_reports(team_id: int, limit: int = 20) -> List[Dict]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, week_label, summary, file_name, uploaded_at
            FROM weekly_reports
            WHERE team_id = ?
            ORDER BY uploaded_at DESC
            LIMIT ?
            """,
            (team_id, limit),
        ).fetchall()
    return [dict(row) for row in rows]


def save_report(
    team_id: int,
    week_label: str,
    summary: str,
    source_text: str,
    file_name: str,
    uploaded_at: str,
) -> Dict:
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO weekly_reports
            (team_id, week_label, summary, source_text, file_name, uploaded_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (team_id, week_label, summary, source_text, file_name, uploaded_at),
        )
        report_id = cursor.lastrowid
    return {
        "id": report_id,
        "week_label": week_label,
        "summary": summary,
        "file_name": file_name,
        "uploaded_at": uploaded_at,
    }


def get_user(user_id: int) -> Optional[Dict]:
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT id, name, email, role, group_path, initials, is_active,
                   source, first_seen_at, last_seen_at, workspace_role,
                   managed_team_id, managed_group_id
            FROM users WHERE id = ? AND is_active = 1
            """,
            (user_id,),
        ).fetchone()
    if not row:
        return None
    return {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"],
        "role": row["role"],
        "groupPath": row["group_path"],
        "initials": row["initials"],
        "isAdmin": row["role"] == "admin",
        "workspaceRole": row["workspace_role"],
        "managedTeamId": row["managed_team_id"],
        "managedGroupId": row["managed_group_id"],
        "source": row["source"],
        "firstSeenAt": row["first_seen_at"],
        "lastSeenAt": row["last_seen_at"],
    }


def resolve_user_identity(
    email: str,
    name: str,
    group_path: str,
    initials: str,
) -> Dict:
    normalized_email = email.strip().lower()
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as connection:
        existing = connection.execute(
            "SELECT id FROM users WHERE email = ?",
            (normalized_email,),
        ).fetchone()
        if existing:
            connection.execute(
                """
                UPDATE users
                SET name = ?, group_path = ?, initials = ?, is_active = 1,
                    last_seen_at = ?
                WHERE id = ?
                """,
                (name, group_path, initials, now, existing["id"]),
            )
            user_id = existing["id"]
        else:
            cursor = connection.execute(
                """
                INSERT INTO users
                (name, email, role, group_path, initials, is_active, source,
                 first_seen_at, last_seen_at)
                VALUES (?, ?, 'viewer', ?, ?, 1, 'company_sso', ?, ?)
                """,
                (name, normalized_email, group_path, initials, now, now),
            )
            user_id = cursor.lastrowid
    return get_user(user_id)


def record_activity(user_id: int, action: str, detail: str) -> None:
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO activity_logs (user_id, action, detail, occurred_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                user_id,
                action[:80],
                detail[:240],
                datetime.now(timezone.utc).isoformat(),
            ),
        )


def get_user_kpis(email: str) -> List[Dict]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT kpis.*, teams.name AS team_name, teams.group_id,
                   groups.name AS group_name
            FROM kpis
            JOIN teams ON teams.id = kpis.owner_id
            JOIN groups ON groups.id = teams.group_id
            WHERE kpis.owner_type = 'team'
              AND lower(kpis.owner_email) = lower(?)
            ORDER BY teams.id, kpis.id
            """,
            (email,),
        ).fetchall()
        link_rows = connection.execute(
            "SELECT child_kpi_id, parent_kpi_id FROM kpi_links"
        ).fetchall()

    parents_by_child = _parents_by_child(link_rows)
    return [
        {
            **_team_kpi_dict(row, parents_by_child),
            "teamId": row["owner_id"],
            "teamName": row["team_name"],
            "groupId": row["group_id"],
            "groupName": row["group_name"],
        }
        for row in rows
    ]


def _category_summary(kpis: List[Dict]) -> List[Dict]:
    categories = ("growth", "quality", "innovation")
    return [
        {
            "category": category,
            "count": len([kpi for kpi in kpis if kpi["category"] == category]),
            "averageProgress": round(
                sum(kpi["progress"] for kpi in kpis if kpi["category"] == category)
                / max(len([kpi for kpi in kpis if kpi["category"] == category]), 1)
            ),
        }
        for category in categories
    ]


def get_workspace(user: Dict) -> Dict:
    tree = get_tree()
    groups = []

    def collect(group: Dict) -> None:
        groups.append(group)
        for child in group["children"]:
            collect(child)

    for root in tree["groups"]:
        collect(root)

    teams = [team for group in groups for team in group["teams"]]
    role = user["workspaceRole"]
    scope_teams: List[Dict] = []
    assigned_kpis = get_user_kpis(user["email"])

    if role == "team_leader" and user["managedTeamId"]:
        scope_teams = [
            team for team in teams if team["id"] == user["managedTeamId"]
        ]
    elif role == "level_leader" and user["managedGroupId"]:
        managed_group = next(
            (group for group in groups if group["id"] == user["managedGroupId"]),
            None,
        )
        scope_teams = managed_group["teams"] if managed_group else []
    elif role == "admin":
        scope_teams = teams

    scope_kpis = [kpi for team in scope_teams for kpi in team["kpis"]]
    return {
        "role": role,
        "user": user,
        "assignedKpis": assigned_kpis,
        "scope": {
            "teamCount": len(scope_teams),
            "kpiCount": len(scope_kpis),
            "averageProgress": round(
                sum(kpi["progress"] for kpi in scope_kpis)
                / max(len(scope_kpis), 1)
            ),
            "categories": _category_summary(scope_kpis),
            "teams": [
                {
                    "id": team["id"],
                    "name": team["name"],
                    "kpiCount": len(team["kpis"]),
                    "averageProgress": round(
                        sum(kpi["progress"] for kpi in team["kpis"])
                        / max(len(team["kpis"]), 1)
                    ),
                    "latestReport": team.get("latestReport"),
                }
                for team in scope_teams
            ],
        },
    }


def get_admin_users(search: str = "", limit: int = 100) -> List[Dict]:
    query = """
        SELECT
            users.id, users.name, users.email, users.role, users.group_path,
            users.source, users.first_seen_at, users.last_seen_at,
            users.workspace_role,
            COUNT(activity_logs.id) AS activity_count
        FROM users
        LEFT JOIN activity_logs ON activity_logs.user_id = users.id
    """
    params: List = []
    if search:
        query += """
            WHERE lower(users.name) LIKE ? OR lower(users.email) LIKE ?
               OR lower(users.group_path) LIKE ?
        """
        term = f"%{search.lower()}%"
        params.extend([term, term, term])
    query += """
        GROUP BY users.id
        ORDER BY users.last_seen_at DESC, users.name
        LIMIT ?
    """
    params.append(limit)
    with get_connection() as connection:
        rows = connection.execute(query, params).fetchall()
    return [
        {
            "id": row["id"],
            "name": row["name"],
            "email": row["email"],
            "role": row["role"],
            "workspaceRole": row["workspace_role"],
            "groupPath": row["group_path"],
            "source": row["source"],
            "firstSeenAt": row["first_seen_at"],
            "lastSeenAt": row["last_seen_at"],
            "activityCount": row["activity_count"],
        }
        for row in rows
    ]


def get_admin_activity_logs(
    search: str = "",
    action: str = "",
    limit: int = 100,
) -> List[Dict]:
    query = """
        SELECT
            activity_logs.id, users.name, users.email, users.role,
            activity_logs.action, activity_logs.detail, activity_logs.occurred_at
        FROM activity_logs
        JOIN users ON users.id = activity_logs.user_id
        WHERE 1 = 1
    """
    params: List = []
    if search:
        query += """
            AND (lower(users.name) LIKE ? OR lower(users.email) LIKE ?
                 OR lower(activity_logs.detail) LIKE ?)
        """
        term = f"%{search.lower()}%"
        params.extend([term, term, term])
    if action:
        query += " AND activity_logs.action = ?"
        params.append(action)
    query += " ORDER BY activity_logs.occurred_at DESC LIMIT ?"
    params.append(limit)
    with get_connection() as connection:
        rows = connection.execute(query, params).fetchall()
    return [
        {
            "id": row["id"],
            "userName": row["name"],
            "userEmail": row["email"],
            "role": row["role"],
            "action": row["action"],
            "detail": row["detail"],
            "occurredAt": row["occurred_at"],
        }
        for row in rows
    ]


def get_admin_analytics(period: str) -> Dict:
    period_config = {
        "daily": ("%Y-%m-%d", 14),
        "weekly": ("%Y-W%W", 12),
        "monthly": ("%Y-%m", 12),
    }
    date_format, limit = period_config.get(period, period_config["daily"])

    with get_connection() as connection:
        trend_rows = connection.execute(
            f"""
            SELECT
                strftime('{date_format}', occurred_at) AS label,
                COUNT(*) AS visits,
                COUNT(DISTINCT user_id) AS active_users
            FROM activity_logs
            GROUP BY label
            ORDER BY label DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        summary = connection.execute(
            """
            SELECT
                COUNT(*) AS total_events,
                COUNT(DISTINCT user_id) AS active_users,
                COUNT(DISTINCT CASE
                    WHEN occurred_at >= datetime('now', '-6 days') THEN user_id
                END) AS weekly_users
            FROM activity_logs
            """
        ).fetchone()
        user_count = connection.execute(
            "SELECT COUNT(*) AS count FROM users WHERE is_active = 1"
        ).fetchone()

    return {
        "period": period,
        "summary": {
            "totalEvents": summary["total_events"],
            "activeUsers": summary["active_users"],
            "weeklyUsers": summary["weekly_users"],
            "registeredUsers": user_count["count"],
        },
        "trend": [
            {
                "label": row["label"],
                "visits": row["visits"],
                "activeUsers": row["active_users"],
            }
            for row in reversed(trend_rows)
        ],
        "recentLogs": get_admin_activity_logs(limit=30),
        "users": get_admin_users(limit=50),
    }
