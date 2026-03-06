import unittest
import sys
import os
from io import StringIO

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from redirect import Redirect


class TestRedirect(unittest.TestCase):

    def test_stdout_redirect(self):
        capture = StringIO()
        with Redirect(stdout=capture):
            print('Captured stdout')
        capture.seek(0)
        self.assertIn('Captured stdout', capture.read())

    def test_stderr_redirect(self):
        capture = StringIO()
        with Redirect(stderr=capture):
            sys.stderr.write('Captured stderr\n')
        capture.seek(0)
        self.assertIn('Captured stderr', capture.read())

    def test_both_redirect(self):
        stdout_capture = StringIO()
        stderr_capture = StringIO()

        with Redirect(stdout=stdout_capture, stderr=stderr_capture):
            print('To stdout')
            sys.stderr.write('To stderr\n')

        stdout_capture.seek(0)
        stderr_capture.seek(0)

        self.assertIn('To stdout', stdout_capture.read())
        self.assertIn('To stderr', stderr_capture.read())

    def test_no_args(self):
        old_stdout = sys.stdout
        old_stderr = sys.stderr

        with Redirect():
            print('Normal output')

        self.assertIs(sys.stdout, old_stdout)
        self.assertIs(sys.stderr, old_stderr)

    def test_restoration(self):
        old_stdout = sys.stdout
        capture = StringIO()

        try:
            with Redirect(stdout=capture):
                raise ValueError('test')
        except ValueError:
            pass

        self.assertIs(sys.stdout, old_stdout)


if __name__ == '__main__':
    unittest.main(verbosity=2)
