import unittest
from module_03_ci_culture_beginning.materials.previous_hw_test.decrypt import decrypt

class TestDechifratorGrouped(unittest.TestCase):

    def test_no_dots_cases(self):
        cases = [
            ("абра-кадабра.", "абра-кадабра"),
            ("абра--..кадабра", "абра-кадабра")
        ]

        for encrypted, expected in cases:
            with self.subTest(encrypted=encrypted):
                self.assertEqual(decrypt(encrypted), expected)

    def test_one_dot_cases(self):
        cases = [
            ("абр......a.", "a"),
            (".", "")
        ]

        for encrypted, expected in cases:
            with self.subTest(encrypted=encrypted):
                self.assertEqual(decrypt(encrypted), expected)

    def test_two_dots_cases(self):
        cases = [
            ("абраа..-кадабра", "абра-кадабра"),
            ("абраа..-.кадабра", "абра-кадабра")  # ← УБРАЛ ПРОБЕЛ!
        ]

        for encrypted, expected in cases:
            with self.subTest(encrypted=encrypted):
                self.assertEqual(decrypt(encrypted), expected)

    def test_three_dots_cases(self):
        self.assertEqual(decrypt("абрау...-кадабра"), "абра-кадабра")

    def test_many_dots_cases(self):
        cases = [
            ("абра........", ""),
            ("1.......................", "")
        ]

        for encrypted, expected in cases:
            with self.subTest(encrypted=encrypted):
                self.assertEqual(decrypt(encrypted), expected)

    def test_digits_cases(self):
        self.assertEqual(decrypt("1..2.3"), "23")


if __name__ == '__main__':
    unittest.main()
