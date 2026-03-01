import unittest
from freezegun import freeze_time
from module_03_ci_culture_beginning.materials.previous_hw_test.hello_word_with_day import app


class TestHelloWorldWithDayApp(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['DEBUG'] = False
        self.app = app.test_client()
        self.base_url = '/hello-world/'

    def test_can_get_correct_username_with_weekdate(self):
        test_cases = [
            ('Хорошего понедельника', 'понедельник', '2026-02-23'),
            ('Хорошей среды', 'среда', '2026-02-25'),
            ('Хорошей пятницы', 'пятница', '2026-02-27'),
            ('Доброй субботы', 'суббота', '2026-02-28'),
        ]

        for username, expected_day, date_str in test_cases:
            with self.subTest(username=username, day=expected_day):
                with freeze_time(date_str):
                    response = self.app.get(self.base_url + username)
                    response_text = response.data.decode()
                    self.assertTrue(username in response_text)
                    self.assertIn(expected_day, response_text)

    def test_extracts_weekday_from_username_correctly(self):
        test_cases = [
            ('Хорошего понедельника', 'понедельник', '2026-02-23'),
            ('Приятного вторника', 'вторник', '2026-02-24'),
            ('Хорошей среды', 'среда', '2026-02-25'),
            ('Хорошего четверга', 'четверг', '2026-02-26'),
            ('Хорошей пятницы', 'пятница', '2026-02-27'),
            ('Доброй субботы', 'суббота', '2026-02-28'),
            ('Хорошего воскресенья', 'воскресенье', '2026-03-01'),
        ]

        for greeting, expected_day, date_str in test_cases:
            with self.subTest(day=expected_day, input=greeting):
                with freeze_time(date_str):
                    response = self.app.get(self.base_url + greeting)
                    response_text = response.data.decode()
                    self.assertIn(expected_day, response_text)
                    self.assertEqual(response.status_code, 200)

    def test_handles_mixed_username_with_weekday(self):
        with freeze_time('2026-02-27'):
            response = self.app.get(self.base_url + 'Иван_Хорошей_пятницы')
            response_text = response.data.decode()

            self.assertIn('пятница', response_text)
            self.assertIn('Иван', response_text)
            self.assertIn('Иван_Хорошей_пятницы', response_text)

    def test_returns_none_for_wrong_weekday(self):
        with freeze_time('2026-02-25'):
            response = self.app.get(self.base_url + 'Хорошей пятницы')
            response_text = response.data.decode()

            self.assertNotIn('пятница', response_text)
            self.assertIn('среда', response_text)
            self.assertIn('Хорошей пятницы', response_text)

    def test_returns_today_for_regular_username(self):
        with freeze_time('2026-02-25'):
            response = self.app.get(self.base_url + 'Иван')
            response_text = response.data.decode()

            self.assertIn('среда', response_text)
            self.assertIn('Иван', response_text)


if __name__ == '__main__':
    unittest.main()
