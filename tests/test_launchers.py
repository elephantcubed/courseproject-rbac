import runpy
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]


class LauncherTests(unittest.TestCase):
    def test_each_launcher_selects_its_policy_and_the_shared_database(self):
        for filename, mode in (
            ('run_hardened.py', 'rbac'),
            ('run_baseline.py', 'baseline'),
        ):
            with self.subTest(filename=filename), patch('todor.create_app') as create_app:
                runpy.run_path(str(ROOT / filename))
                create_app.assert_called_once_with({
                    'AUTHZ_MODE': mode,
                    'SQLALCHEMY_DATABASE_URI': 'sqlite:///courseproject_demo.db',
                })


if __name__ == '__main__':
    unittest.main()
