import unittest

import _support  # noqa: F401  (path setup)

from oc4ids_peppol.project import normalise, strip_comments, strip_empty


class TestNormalise(unittest.TestCase):
    def test_strip_comments_nested(self):
        node = {"_comment": "x", "a": 1, "b": [{"_comment": "y", "c": 2}]}
        self.assertEqual(strip_comments(node), {"a": 1, "b": [{"c": 2}]})

    def test_strip_empty_removes_empties(self):
        node = {"a": 1, "b": [], "c": {}, "d": None, "e": [None, {}], "f": [1]}
        self.assertEqual(strip_empty(node), {"a": 1, "f": [1]})

    def test_strip_empty_keeps_zero_and_false(self):
        # 0 and False are NOT empty - must survive.
        node = {"amount": 0, "flag": False}
        self.assertEqual(strip_empty(node), {"amount": 0, "flag": False})

    def test_normalise_order(self):
        node = {"_comment": "x", "keep": [{"_comment": "y"}, {"v": 1}]}
        # comment-only dict becomes {} then is stripped as empty.
        self.assertEqual(normalise(node), {"keep": [{"v": 1}]})


if __name__ == "__main__":
    unittest.main()
