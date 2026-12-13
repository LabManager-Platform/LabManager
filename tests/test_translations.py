"""Keep the English catalog complete for every literal UI translation call."""
from pathlib import Path
import re
import unittest

from translations import EN

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_CALL = re.compile(r"""\bt\(\s*(['"])(.*?)\1\s*\)""", re.DOTALL)
BACKEND_CALL = re.compile(r"""\btr\(\s*(['"])(.*?)\1\s*\)""", re.DOTALL)


class TranslationCatalogTests(unittest.TestCase):
    def test_all_literal_template_and_backend_strings_have_english_translations(self):
        required = set()
        for template in (ROOT / "templates").glob("*.html"):
            source = template.read_text(encoding="utf-8")
            required.update(match.group(2) for match in TEMPLATE_CALL.finditer(source))

        for source_path in (ROOT / "app.py",):
            source = source_path.read_text(encoding="utf-8")
            required.update(match.group(2) for match in BACKEND_CALL.finditer(source))

        missing = sorted(key for key in required if key not in EN or not EN[key].strip())
        self.assertEqual(
            missing,
            [],
            "Every literal UI translation call must have a non-empty English catalog entry.",
        )


if __name__ == "__main__":
    unittest.main()
