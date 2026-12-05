# Written before we moved to pytest. Kept until someone rewrites it.
import unittest

from pantry.report import format_item
from pantry.store import find, load_items


class FormatItemTest(unittest.TestCase):
    def test_format(self):
        item = find(load_items(), "MILK-1L")
        self.assertEqual(format_item(item), "MILK-1L\tWhole milk\t4 carton\tValley Dairy")
