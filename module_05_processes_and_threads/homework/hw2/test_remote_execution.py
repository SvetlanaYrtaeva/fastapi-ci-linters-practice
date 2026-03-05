import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
from unittest.mock import patch, Mock
import subprocess
from remote_execution import app, run_python_code_in_subprocess


class TestRemoteExecution(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_timeout_exceeded(self):
        with patch('remote_execution.subprocess.Popen') as mock_popen:
            mock_process = Mock()
            mock_process.communicate.side_effect = subprocess.TimeoutExpired([], timeout=1)
            mock_popen.return_value = mock_process

            response = self.app.post('/run_code', data={
                'code': 'import time; time.sleep(3)',
                'timeout': '1'
            })
            self.assertEqual(200, response.status_code)
            self.assertIn('уложилось в данное время', response.get_data(as_text=True))

    def test_success(self):
        with patch('remote_execution.subprocess.Popen') as mock_popen:
            mock_process = Mock()
            mock_process.communicate.return_value = ('Hello\n', '')
            mock_process.returncode = 0
            mock_popen.return_value = mock_process

            response = self.app.post('/run_code', data={
                'code': "print('Hello')",
                'timeout': '5'
            })
            self.assertEqual(200, response.status_code)

    def test_invalid_timeout_zero(self):
        response = self.app.post('/run_code', data={
            'code': 'print("test")',
            'timeout': '0'
        })
        self.assertEqual(200, response.status_code)
        self.assertIn('от 1 до 30 секунд', response.get_data(as_text=True))

    def test_empty_code(self):
        response = self.app.post('/run_code', data={'timeout': '5'})
        self.assertEqual(200, response.status_code)
        self.assertIn('This field is required', response.get_data(as_text=True))

    def test_shell_injection_protection(self):
        with patch('remote_execution.subprocess.Popen') as mock_popen:
            mock_process = Mock()
            mock_process.communicate.return_value = ('safe', '')
            mock_process.returncode = 0
            mock_popen.return_value = mock_process

            dangerous = 'print(); echo "hacked"'
            run_python_code_in_subprocess(dangerous, 5)

            args = mock_popen.call_args[0][0]
            self.assertEqual(len(args), 3)
            self.assertEqual(args[1], '-c')


if __name__ == '__main__':
    unittest.main()
