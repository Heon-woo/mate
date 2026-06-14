import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from urllib.parse import unquote

from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, UploadFile

from ..core.config import settings
from ..database import UPLOAD_DIR
from ..permissions import can_upload_team_report, is_admin
from ..repository import (
    get_admin_activity_logs,
    get_admin_analytics,
    get_admin_users,
    get_reports,
    get_team_detail,
    get_tree,
    get_user,
    get_user_kpis,
    get_workspace,
    record_activity,
    resolve_user_identity,
    save_report,
)
from ..schemas import ActivityEvent
from ..summarizer import extract_text, summarize


router = APIRouter(prefix="/api")


def current_user(
    x_user_email: Optional[str] = Header(default=None, alias="X-User-Email"),
    x_user_name: Optional[str] = Header(default=None, alias="X-User-Name"),
    x_user_group: Optional[str] = Header(default=None, alias="X-User-Group"),
    x_user_initials: Optional[str] = Header(default=None, alias="X-User-Initials"),
    x_user_id: Optional[int] = Header(default=None, alias="X-User-Id"),
) -> dict:
    if x_user_email:
        name = unquote(x_user_name or x_user_email.split("@")[0]).strip()
        initials = (x_user_initials or "".join(part[:1] for part in name.split()))[:2]
        user = resolve_user_identity(
            email=x_user_email,
            name=name,
            group_path=unquote(x_user_group or "조직 정보 미연동").strip(),
            initials=(initials or "US").upper(),
        )
    elif x_user_id is not None and settings.allow_demo_identity:
        # Local API testing fallback. Production trusts only SSO proxy headers.
        user = get_user(x_user_id)
    elif settings.allow_demo_identity:
        user = get_user(1)
    else:
        user = None
    if not user:
        raise HTTPException(status_code=401, detail="유효한 사용자 정보가 없습니다.")
    return user


def admin_user(user: dict = Depends(current_user)) -> dict:
    if not is_admin(user):
        raise HTTPException(status_code=403, detail="관리자 권한이 필요합니다.")
    return user


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/session")
def session(user: dict = Depends(current_user)) -> dict:
    record_activity(user["id"], "session_start", "KPI Align 접속")
    return {"user": user}


@router.post("/activity", status_code=204)
def activity(event: ActivityEvent, user: dict = Depends(current_user)) -> None:
    record_activity(user["id"], event.action, event.detail)


@router.get("/admin/analytics")
def admin_analytics(
    period: str = "daily",
    user: dict = Depends(admin_user),
) -> dict:
    if period not in {"daily", "weekly", "monthly"}:
        raise HTTPException(status_code=400, detail="지원하지 않는 분석 주기입니다.")
    record_activity(user["id"], "view_admin_analytics", f"{period} 분석 조회")
    return get_admin_analytics(period)


@router.get("/admin/users")
def admin_users(
    search: str = "",
    limit: int = 100,
    user: dict = Depends(admin_user),
) -> dict:
    safe_limit = min(max(limit, 1), 500)
    return {"users": get_admin_users(search=search.strip(), limit=safe_limit)}


@router.get("/admin/activity-logs")
def admin_activity_logs(
    search: str = "",
    action: str = "",
    limit: int = 100,
    user: dict = Depends(admin_user),
) -> dict:
    safe_limit = min(max(limit, 1), 500)
    return {
        "logs": get_admin_activity_logs(
            search=search.strip(),
            action=action.strip(),
            limit=safe_limit,
        )
    }


@router.get("/my/kpis")
def my_kpis(user: dict = Depends(current_user)) -> dict:
    return {"kpis": get_user_kpis(user["email"])}


@router.get("/workspace")
def workspace(user: dict = Depends(current_user)) -> dict:
    record_activity(user["id"], "view_workspace", f"{user['workspaceRole']} workspace")
    return get_workspace(user)


@router.get("/tree")
def tree() -> dict:
    return get_tree()


@router.get("/teams/{team_id}")
def team_detail(team_id: int) -> dict:
    team = get_team_detail(team_id)
    if not team:
        raise HTTPException(status_code=404, detail="팀을 찾을 수 없습니다.")
    return team


@router.get("/teams/{team_id}/reports")
def team_reports(team_id: int, limit: int = 20) -> dict:
    if not get_team_detail(team_id):
        raise HTTPException(status_code=404, detail="팀을 찾을 수 없습니다.")
    safe_limit = min(max(limit, 1), 100)
    return {"reports": get_reports(team_id, safe_limit)}


@router.post("/teams/{team_id}/reports", status_code=201)
async def upload_report(
    team_id: int,
    week_label: str = Form(...),
    report_file: UploadFile = File(...),
    user: dict = Depends(current_user),
) -> dict:
    team = get_team_detail(team_id)
    if not team:
        raise HTTPException(status_code=404, detail="팀을 찾을 수 없습니다.")
    if not can_upload_team_report(user, team_id, team.get("groupId")):
        raise HTTPException(
            status_code=403,
            detail="이 팀의 Weekly Report를 업로드할 권한이 없습니다.",
        )
    if not re.fullmatch(r"\d{4}-W\d{2}", week_label):
        raise HTTPException(status_code=400, detail="주차 형식은 YYYY-Www 이어야 합니다.")

    # Browsers may submit either Windows or POSIX path separators.
    original_name = Path((report_file.filename or "report").replace("\\", "/")).name
    content = await report_file.read()
    if len(content) > settings.max_upload_bytes:
        max_megabytes = settings.max_upload_bytes // (1024 * 1024)
        raise HTTPException(
            status_code=413,
            detail=f"파일 크기는 {max_megabytes}MB 이하여야 합니다.",
        )

    try:
        source_text = extract_text(original_name, content)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    timestamp = datetime.now(timezone.utc)
    stored_name = f"team-{team_id}_{timestamp.strftime('%Y%m%dT%H%M%S')}_{original_name}"
    (UPLOAD_DIR / stored_name).write_bytes(content)
    report = save_report(
        team_id=team_id,
        week_label=week_label,
        summary=summarize(source_text),
        source_text=source_text,
        file_name=original_name,
        uploaded_at=timestamp.isoformat(),
    )
    record_activity(
        user["id"],
        "upload_report",
        f"{team['name']} {week_label} Weekly Report 업로드",
    )
    return {"report": report}
