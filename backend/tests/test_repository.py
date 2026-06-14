import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from app import database
from app.database import initialize_database
from app.repository import (
    get_admin_activity_logs,
    get_admin_analytics,
    get_admin_users,
    get_tree,
    get_user,
    get_user_kpis,
    get_workspace,
    record_activity,
    resolve_user_identity,
)
from app.seed import seed_database


class RepositoryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir = TemporaryDirectory()
        cls.original_database_path = database.DATABASE_PATH
        database.DATABASE_PATH = Path(cls.temp_dir.name) / "test_kpi_align.db"
        initialize_database()
        seed_database()

    @classmethod
    def tearDownClass(cls):
        database.DATABASE_PATH = cls.original_database_path
        cls.temp_dir.cleanup()

    def test_tree_includes_team_kpis_and_each_link_path(self):
        tree = get_tree()
        dram_pte = tree["groups"][0]["children"][0]["children"][0]
        first_team = dram_pte["teams"][0]

        self.assertGreaterEqual(len(first_team["kpis"]), 3)
        self.assertLessEqual(len(first_team["kpis"]), 6)
        self.assertEqual(first_team["kpis"][0]["linkedKpiIds"], [1, 4, 7])
        self.assertEqual(first_team["kpis"][1]["category"], "growth")
        self.assertEqual(first_team["kpis"][1]["linkedKpiIds"], [13, 14, 15])

    def test_managed_roles_are_seeded_and_member_is_created_from_identity(self):
        admin = get_user(1)
        team_leader = get_user(10)
        level_leader = get_user(11)
        member = resolve_user_identity(
            email="new.member@company.com",
            name="신규팀원",
            group_path="M&T / SYLD / DRAM PTE",
            initials="NM",
        )
        record_activity(member["id"], "session_start", "KPI Align 접속")
        analytics = get_admin_analytics("daily")

        self.assertTrue(admin["isAdmin"])
        self.assertEqual(team_leader["workspaceRole"], "team_leader")
        self.assertEqual(team_leader["managedTeamId"], 1)
        self.assertEqual(level_leader["workspaceRole"], "level_leader")
        self.assertEqual(level_leader["managedGroupId"], 3)
        self.assertFalse(member["isAdmin"])
        self.assertEqual(member["workspaceRole"], "member")
        self.assertEqual(member["source"], "company_sso")
        self.assertGreater(len(analytics["trend"]), 0)
        self.assertGreater(len(analytics["recentLogs"]), 0)
        self.assertEqual(len(get_admin_users()), 4)
        self.assertEqual(len(get_admin_activity_logs()), 1)

    def test_my_kpis_are_matched_by_item_owner_email(self):
        my_kpis = get_user_kpis("imheon.u@company.com")

        self.assertGreaterEqual(len(my_kpis), 1)
        self.assertEqual(my_kpis[0]["ownerName"], "임현우")
        self.assertEqual(my_kpis[0]["teamName"], "A Team")

    def test_workspace_scope_changes_by_role(self):
        member_workspace = get_workspace(
            resolve_user_identity(
                email="imheon.u@company.com",
                name="임현우",
                group_path="M&T / SYLD",
                initials="IH",
            )
        )
        team_workspace = get_workspace(get_user(10))
        level_workspace = get_workspace(get_user(11))

        self.assertEqual(member_workspace["role"], "admin")
        self.assertEqual(team_workspace["scope"]["teamCount"], 1)
        self.assertEqual(team_workspace["scope"]["teams"][0]["name"], "A Team")
        self.assertEqual(level_workspace["scope"]["teamCount"], 5)


if __name__ == "__main__":
    unittest.main()
