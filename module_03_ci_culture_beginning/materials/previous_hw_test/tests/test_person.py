import unittest
from module_03_ci_culture_beginning.materials.previous_hw_test.person import Person

class TestPerson(unittest.TestCase):
    def setUp(self):
        self.person = Person("Иван", 1990, "Москва")
        self.person_no_address = Person("Петр", 1985)

    def test_init_with_all_params(self):
        self.assertEqual(self.person.name, "Иван")
        self.assertEqual(self.person.yob, 1990)
        self.assertEqual(self.person.address, "Москва")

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
    unittest.main(verbosity=2)
