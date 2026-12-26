import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import page_patch


def sample_page():
    """A stand-in for the real page, with each piece of code the changes look for."""
    return "\n".join(old for old, _ in page_patch.build_changes())


class PatchPageTests(unittest.TestCase):
    def test_applies_every_change(self):
        page = page_patch.patch_page(sample_page())
        for _, new in page_patch.build_changes():
            self.assertIn(new, page)

    def test_rejects_a_page_missing_any_piece(self):
        for old, _ in page_patch.build_changes():
            with self.subTest(old=old[:60]), self.assertRaises(page_patch.PageMismatchError):
                page_patch.patch_page(sample_page().replace(old, ""))

    def test_rejects_a_page_with_repeated_code(self):
        with self.assertRaises(page_patch.PageMismatchError):
            page_patch.patch_page(sample_page() * 2)

    def test_looks_for_every_page_function_the_new_code_calls(self):
        call = re.compile(r"(?<![\w.$])([A-Za-z]{1,2})\(")
        old, new = (set(call.findall("\n".join(side))) for side in zip(*page_patch.build_changes()))
        self.assertLessEqual(new, old)


class NormalizeServerTests(unittest.TestCase):
    def test_removes_trailing_slash(self):
        self.assertEqual(page_patch.normalize_server("http://127.0.0.1:11234/"), "http://127.0.0.1:11234")

    def test_rejects_unusable_addresses(self):
        for url in ("127.0.0.1:11234", "file:///page.html", "http://", "http://a:b@host", "http://host/?q=1"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                page_patch.normalize_server(url)


if __name__ == "__main__":
    unittest.main()
