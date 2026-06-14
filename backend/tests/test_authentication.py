import unittest
from dataclasses import replace
from unittest.mock import patch

from fastapi import HTTPException

from app.api import router as router_module


class AuthenticationTest(unittest.TestCase):
    def test_x_user_id_is_rejected_when_demo_identity_is_disabled(self):
        production_settings = replace(
            router_module.settings,
            allow_demo_identity=False,
        )
        with patch.object(router_module, "settings", production_settings):
            with self.assertRaises(HTTPException) as raised:
                router_module.current_user(
                    x_user_email=None,
                    x_user_name=None,
                    x_user_group=None,
                    x_user_initials=None,
                    x_user_id=1,
                )

        self.assertEqual(raised.exception.status_code, 401)


if __name__ == "__main__":
    unittest.main()
