from __future__ import annotations

import json
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]


class LearningRoomForensicsTest(unittest.TestCase):
    def test_curated_cards_link_to_published_articles_in_order(self):
        ids = json.loads((ROOT / 'src/data/learningRoomForensics.json').read_text(encoding='utf-8'))
        self.assertEqual(len(ids), 10)
        self.assertEqual(len(set(ids)), len(ids))
        urls = {node.text for node in ElementTree.parse(ROOT / 'sitemap.xml').findall('{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
        for article_id in ids:
            self.assertTrue((ROOT / 'src/data/ai-forensics' / (article_id + '.json')).is_file())
            self.assertTrue((ROOT / 'ai-forensics' / (article_id + '.html')).is_file())
            self.assertIn('https://mainichi-miru.com/ai-forensics/' + article_id, urls)
        page = (ROOT / 'quiz/index.html').read_text(encoding='utf-8')
        section = page.split('id="investigation"', 1)[1].split('</section>', 1)[0]
        rendered = re.findall(r'<h3><a href="/ai-forensics/([^"/]+)"', section)
        self.assertEqual(rendered, ids)
        self.assertIn('href="/ai-forensics/"', section)


if __name__ == '__main__':
    unittest.main()
