import unittest

from app.permissions import can_upload_team_report, is_admin


def _user(**overrides):
    user = {
        "isAdmin": False,
        "role": "viewer",
        "workspaceRole": "member",
        "managedTeamId": None,
        "managedGroupId": None,
    }
    user.update(overrides)
    return user


class PermissionsTest(unittest.TestCase):
    def test_admin_can_upload_any_team(self):
        admin = _user(isAdmin=True, role="admin", workspaceRole="admin")
        self.assertTrue(is_admin(admin))
        self.assertTrue(can_upload_team_report(admin, team_id=7, team_group_id=4))

    def test_team_leader_can_upload_only_managed_team(self):
        leader = _user(workspaceRole="team_leader", managedTeamId=1)
        self.assertTrue(can_upload_team_report(leader, team_id=1, team_group_id=3))
        self.assertFalse(can_upload_team_report(leader, team_id=2, team_group_id=3))

    def test_level_leader_can_upload_only_managed_group(self):
        leader = _user(workspaceRole="level_leader", managedGroupId=3)
        self.assertTrue(can_upload_team_report(leader, team_id=1, team_group_id=3))
        self.assertFalse(can_upload_team_report(leader, team_id=6, team_group_id=4))

    def test_member_cannot_upload(self):
        member = _user(workspaceRole="member")
        self.assertFalse(can_upload_team_report(member, team_id=1, team_group_id=3))

    def test_missing_group_does_not_grant_level_leader(self):
        leader = _user(workspaceRole="level_leader", managedGroupId=3)
        self.assertFalse(can_upload_team_report(leader, team_id=1, team_group_id=None))


if __name__ == "__main__":
    unittest.main()
