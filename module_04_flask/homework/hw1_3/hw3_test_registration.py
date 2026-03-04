import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unittest
from hw1_registration import app


class TestRegistrationForm(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        self.client = app.test_client()

    VALID_DATA = {
        'name': 'Иван Иванов',
        'address': 'Москва, ул. Ленина 1',
        'index': '101000',
        'username': 'testuser',
        'email': 'test@example.com',
        'phone': '9123456789',
        'password': 'SecurePass123',
        'password_confirm': 'SecurePass123'
    }

    def test_name_valid(self):
        data = self.VALID_DATA.copy()
        response = self.client.post('/registration', data=data)
        self.assertEqual(response.status_code, 200)

    def test_name_empty(self):
        data = self.VALID_DATA.copy()
        data['name'] = ''
        response = self.client.post('/registration', data=data)
        self.assertEqual(response.status_code, 400)

    def test_address_valid(self):
        data = self.VALID_DATA.copy()
        response = self.client.post('/registration', data=data)
        self.assertEqual(response.status_code, 200)

    def test_address_empty(self):
        data = self.VALID_DATA.copy()
        data['address'] = ''
        response = self.client.post('/registration', data=data)
        self.assertEqual(response.status_code, 400)

    def test_index_valid(self):
        data = self.VALID_DATA.copy()
        response = self.client.post('/registration', data=data)
        self.assertEqual(response.status_code, 200)

    def test_index_invalid(self):
        data = self.VALID_DATA.copy()
        data['index'] = 'abc'
        response = self.client.post('/registration', data=data)
        self.assertEqual(response.status_code, 400)

    def test_username_valid(self):
        data = self.VALID_DATA.copy()
        response = self.client.post('/registration', data=data)
        self.assertEqual(response.status_code, 200)

    def test_username_empty(self):
        data = self.VALID_DATA.copy()
        data['username'] = ''
        response = self.client.post('/registration', data=data)
        self.assertEqual(response.status_code, 200)

    def test_email_valid(self):
        data = self.VALID_DATA.copy()
        response = self.client.post('/registration', data=data)
        self.assertEqual(response.status_code, 200)

    def test_email_invalid(self):
        data = self.VALID_DATA.copy()
        data['email'] = 'invalid'
        response = self.client.post('/registration', data=data)
        self.assertEqual(response.status_code, 400)

    def test_phone_valid(self):
        data = self.VALID_DATA.copy()
        response = self.client.post('/registration', data=data)
        self.assertEqual(response.status_code, 200)

    def test_phone_short(self):
        data = self.VALID_DATA.copy()
        data['phone'] = '123'
        response = self.client.post('/registration', data=data)
        self.assertEqual(response.status_code, 400)

    def test_phone_long(self):
        data = self.VALID_DATA.copy()
        data['phone'] = '1234567890123'
        response = self.client.post('/registration', data=data)
        self.assertEqual(response.status_code, 400)

    def test_password_valid(self):
        data = self.VALID_DATA.copy()
        response = self.client.post('/registration', data=data)
        self.assertEqual(response.status_code, 200)

    def test_password_empty(self):
        data = self.VALID_DATA.copy()
        data['password'] = ''
        response = self.client.post('/registration', data=data)
        self.assertEqual(response.status_code, 200)

    def test_password_confirm_match(self):
        data = self.VALID_DATA.copy()
        response = self.client.post('/registration', data=data)
        self.assertEqual(response.status_code, 200)

    def test_password_confirm_mismatch(self):
        data = self.VALID_DATA.copy()
        data['password_confirm'] = 'different'
        response = self.client.post('/registration', data=data)
        self.assertEqual(response.status_code, 200)


if __name__ == '__main__':
    unittest.main(verbosity=2)
