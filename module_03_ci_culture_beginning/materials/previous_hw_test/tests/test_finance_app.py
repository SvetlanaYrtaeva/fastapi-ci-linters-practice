import unittest

from module_03_ci_culture_beginning.materials.previous_hw_test.finance_app import app, storage

class TestFinanceApp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        storage.clear()
        cls.test_data = [
            {'date': '20250115', 'amount': 1000, 'category': 'income'},
            {'date': '20250116', 'amount': -200, 'category': 'food'},
            {'date': '20250117', 'amount': 500, 'category': 'freelance'},
            {'date': '20250118', 'amount': -150, 'category': 'transport'}
        ]
        for data in cls.test_data:
            storage[data['date']] = (data['amount'], data['category'])

    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()

    def tearDown(self):
        storage.clear()

    def test_add_valid_data(self):
        response = self.client.post('/add/', data={
            'date': '20250120', 'amount': '300', 'category': 'test'
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn('20250120', storage)

    def test_add_invalid_date(self):
        response = self.client.post('/add/', data={
            'date': '2025-01-20', 'amount': '100', 'category': 'test'
        })
        self.assertEqual(response.status_code, 400)

    def test_add_negative_amount(self):
        response = self.client.post('/add/', data={
            'date': '20250121', 'amount': '-50', 'category': 'test'
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(storage['20250121'][0], -50)

    def test_add_no_date(self):
        response = self.client.post('/add/', data={
            'amount': '100', 'category': 'test'
        })
        self.assertEqual(response.status_code, 500)

    def test_balance_with_data(self):
        for data in TestFinanceApp.test_data:
            storage[data['date']] = (data['amount'], data['category'])
        response = self.client.get('/calculate/?type=balance')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'1150', response.data)

    def test_balance_empty(self):
        storage.clear()
        response = self.client.get('/calculate/?type=balance')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'0', response.data)

    def test_balance_zero(self):
        storage.clear()
        storage['20250122'] = (0, 'test')
        response = self.client.get('/calculate/?type=balance')
        self.assertIn(b'0', response.data)

    def test_categories_with_data(self):
        for data in TestFinanceApp.test_data:
            storage[data['date']] = (data['amount'], data['category'])
        response = self.client.get('/calculate/?type=categories')
        self.assertEqual(response.status_code, 200)

    def test_categories_empty(self):
        storage.clear()
        response = self.client.get('/calculate/?type=categories')
        self.assertEqual(response.status_code, 200)

    def test_categories_single(self):
        storage.clear()
        storage['20250123'] = (100, 'single')
        response = self.client.get('/calculate/?type=categories')
        self.assertEqual(response.status_code, 200)

    def test_invalid_calculate_type(self):
        response = self.client.get('/calculate/?type=wrong')
        self.assertEqual(response.status_code, 400)

if __name__ == '__main__':
    unittest.main()
