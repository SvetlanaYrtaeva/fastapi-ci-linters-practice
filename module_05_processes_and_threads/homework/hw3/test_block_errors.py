import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import unittest
from block_errors import BlockErrors


class TestBlockErrors(unittest.TestCase):
    def test_ignore_specified_error(self):
        try:
            with BlockErrors({ZeroDivisionError}):
                a = 1 / 0
        except:
            self.fail("ZeroDivisionError должна быть проигнорирована")

    def test_propagate_unexpected_error(self):
        with self.assertRaises(TypeError):
            with BlockErrors({ZeroDivisionError}):
                a = 1 / '0'

    def test_outer_ignore_inner_propagate(self):
        try:
            with BlockErrors({TypeError}):
                with BlockErrors({ZeroDivisionError}):
                    a = 1 / '0'
        except:
            self.fail("TypeError должна быть проигнорирована внешним блоком")

    def test_ignore_child_exceptions(self):
        try:
            with BlockErrors({Exception}):
                a = 1 / '0'
        except:
            self.fail("TypeError должна быть проигнорирована")


if __name__ == '__main__':
    unittest.main()
