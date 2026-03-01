import unittest
from datetime import datetime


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
        self.name = name

    def set_address(self, address: str) -> None:
        self.address = address

    def get_address(self) -> str:
        return self.address

    def is_homeless(self) -> bool:
        return self.address == ''


class TestPerson(unittest.TestCase):

    def setUp(self):
        self.person = Person("Иван", 1990, "Москва")

    def test_init(self):
        self.assertEqual(self.person.name, "Иван")
        self.assertEqual(self.person.yob, 1990)
        self.assertEqual(self.person.address, "Москва")
        person2 = Person("Мария", 1985)
        self.assertEqual(person2.address, "")

    def test_get_age(self):
        age = self.person.get_age()
        self.assertIsInstance(age, int)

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
        homeless_person = Person("Бездомный", 2000)
        self.assertEqual(homeless_person.get_address(), "")

    def test_is_homeless(self):
        homeless_person = Person("Бездомный", 2000)
        homeless_person.is_homeless()


if __name__ == '__main__':
    unittest.main(verbosity=2)
