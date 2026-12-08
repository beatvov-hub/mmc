import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from site_layout import apply_page_admax


class AdmaxRemovalTests(unittest.TestCase):
    def test_legacy_blocks_are_removed_for_every_page_type(self):
        legacy = '<main>before\n      <!-- MMC_ADMAX_START -->\n<script src="https://adm.shinobi.jp/example"></script>\n      <!-- MMC_ADMAX_END -->\nafter</main>'
        for name in ("index.html", "about.html", "lounge.html", "ai-forensics/case-new.html", "quiz/index.html"):
            with self.subTest(name=name):
                result = apply_page_admax(legacy, ROOT / name)
                self.assertEqual(result, '<main>before\nafter</main>')
                self.assertEqual(apply_page_admax(result, ROOT / name), result)

    def test_no_admax_in_published_html(self):
        for path in ROOT.rglob('*.html'):
            if '.git' in path.parts or 'node_modules' in path.parts:
                continue
            with self.subTest(path=path.relative_to(ROOT)):
                page = path.read_text(encoding='utf-8')
                self.assertNotIn('adm.shinobi.jp', page)
                self.assertNotIn('MMC_ADMAX_START', page)

    def test_new_pages_do_not_receive_admax(self):
        page = '<main>new article</main>'
        self.assertEqual(apply_page_admax(page, ROOT / 'ai-forensics/case-new.html'), page)


if __name__ == '__main__':
    unittest.main()
