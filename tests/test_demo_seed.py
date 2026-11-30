import unittest
from unittest.mock import patch

from seed_demo import derive_seed, seed_demo
from todor import create_app, db
from todor.models import Todo, User


class DemoSeedTests(unittest.TestCase):
    def test_seed_is_sum_of_four_two_digit_suffixes_modulo_eleven(self):
        self.assertEqual(derive_seed(['12', '34', '56', '78']), 4)

    def test_seed_rejects_missing_or_malformed_suffixes(self):
        for suffixes in (['12', '34', '56'], ['1', '34', '56', '78'], ['aa', '34', '56', '78']):
            with self.subTest(suffixes=suffixes):
                with self.assertRaises(ValueError):
                    derive_seed(suffixes)

    def test_seed_uses_configured_database(self):
        app = create_app({
            'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
            'TESTING': True,
        })
        try:
            with patch('seed_demo.DEMO_DATABASE_URL', 'sqlite:///:memory:'), \
                    patch('seed_demo.create_app', return_value=app) as factory, \
                    patch('builtins.print'):
                self.assertEqual(seed_demo(['12', '34', '56', '78']), 4)
            factory.assert_called_once_with({
                'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
            })
            with app.app_context():
                self.assertEqual(str(db.engine.url), 'sqlite:///:memory:')
                self.assertEqual(User.query.count(), 3)
                self.assertEqual(Todo.query.count(), 2)
        finally:
            with app.app_context():
                db.session.remove()
                db.engine.dispose()


if __name__ == '__main__':
    unittest.main()
