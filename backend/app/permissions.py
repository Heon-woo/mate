"""Side-effect-free authorization rules used by API routes."""

from typing import Dict, Optional


def is_admin(user: Dict) -> bool:
    """Return whether the database-backed user has administrator privileges."""
    return bool(user.get("isAdmin")) or user.get("role") == "admin"


def can_upload_team_report(
    user: Dict,
    team_id: int,
    team_group_id: Optional[int],
) -> bool:
    """Return whether a user can upload a Weekly Report for the given team."""
    if is_admin(user):
        return True

    role = user.get("workspaceRole")
    if role == "team_leader" and user.get("managedTeamId") == team_id:
        return True
    if (
        role == "level_leader"
        and team_group_id is not None
        and user.get("managedGroupId") == team_group_id
    ):
        return True
    return False
