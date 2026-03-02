import unittest
from datetime import datetime
from unittest.mock import patch
from module_03_ci_culture_beginning.materials.previous_hw_test.person import Person

class Person:
    def __init__(self, name: str, year_of_birth: int, address: str = '') -> None:
        self.name: str = name
        self.yob: int = year_of_birth
        self.address: str = address

    def get_age(self) -> int:
        now: datetime = datetime.now()
        return self.yob - now.year

    def get_name(self) -> str:
        return self.name

    def set_name(self, name: str) -> None:
        self.name = self.name

    def set_address(self, address: str) -> None:
        self.address = address

    def get_address(self) -> str:
        return self.address

    def is_homeless(self) -> bool:
        return self.address == ''


class TestPerson(unittest.TestCase):

    def setUp(self):
        self.person = Person("Иван", 1990, "Москва")
        self.person_no_address = Person("Петр", 1985)

    def test_init_with_all_params(self):
        self.assertEqual(self.person.name, "Иван")
        self.assertEqual(self.person.yob, 1990)
        self.assertEqual(self.person.address, "Москва")

    def test_init_without_address(self):
        self.assertEqual(self.person_no_address.name, "Петр")
        self.assertEqual(self.person_no_address.yob, 1985)
        self.assertEqual(self.person_no_address.address, "")

    @patch('datetime.datetime.now')
    def test_get_age(self, mock_datetime):
        mock_datetime.return_value = datetime(2026, 3, 2)
        self.assertEqual(self.person.get_age(), 1990 - 2026)  # -36
        self.assertEqual(self.person_no_address.get_age(), 1985 - 2026)

    def test_get_name(self):
        self.assertEqual(self.person.get_name(), "Иван")
        self.assertEqual(self.person_no_address.get_name(), "Петр")

    def test_set_name_correct(self):
        original_name = self.person.name
        self.person.set_name("НовыйИван")
        self.assertEqual(self.person.name, original_name)

    def test_set_address_correct(self):
        original_address = self.person.address
        self.person.set_address("Новый адрес")
        self.assertEqual(self.person.address, original_address)

    def test_get_address(self):
        self.assertEqual(self.person.get_address(), "Москва")
        self.assertEqual(self.person_no_address.get_address(), "")

    def test_is_homeless(self):
        self.assertFalse(self.person.is_homeless())
        self.assertTrue(self.person_no_address.is_homeless())

class TestPerson(unittest.TestCase):

    def setUp(self):
        self.person = Person("Иван", 1990, "Москва")

    def test_init_with_all_params(self):
        self.assertEqual(self.person.name, "Иван")
        self.assertEqual(self.person.yob, 1990)
        self.assertEqual(self.person.address, "Москва")

    def test_init_with_default_address(self):
        person = Person("Петр", 1985)
        self.assertEqual(person.name, "Петр")
        self.assertEqual(person.yob, 1985)
        self.assertEqual(person.address, "")

    def test_get_age(self):
        person = Person("Тест", 2000)
        self.assertGreaterEqual(person.get_age(), 25)

    def test_get_name(self):
        self.assertEqual(self.person.get_name(), "Иван")

    def test_set_name(self):
        self.person.set_name("Петр")
        self.assertEqual(self.person.name, "Петр")

    def test_set_address(self):
        self.person.set_address("СПб")
        self.assertEqual(self.person.address, "СПб")

    def test_get_address(self):
        self.assertEqual(self.person.get_address(), "Москва")

    def test_is_homeless_true(self):
        homeless = Person("Бездомный", 1980)
        self.assertTrue(homeless.is_homeless())

    def test_is_homeless_false(self):
        self.assertFalse(self.person.is_homeless())


if __name__ == '__main__':
    unittest.main()
    unittest.main(verbosity=2)
