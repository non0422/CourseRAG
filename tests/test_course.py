from datetime import datetime, timedelta
from pathlib import Path
import unittest

from labs.actions import clock, draft
from labs.rank import reorder
from notes import chunks, documents


class CourseTests(unittest.TestCase):
    def test_tools(self):
        self.assertEqual(datetime.fromisoformat(clock()).utcoffset(), timedelta(hours=8))
        self.assertIn("正文", draft("实验", "正文"))
        with self.assertRaises(ValueError):
            draft("标题\nCc: extra@example.invalid", "正文")

    def test_topics_and_keys(self):
        rows = list(documents())
        self.assertEqual({r[0] for r in rows}, {p.name for p in Path('data').glob('*.md')})
        self.assertEqual(len(rows), len({r[:2] for r in rows}))
        for keyword in ("Miniforge", "MCP", "长期记忆", "重排序", "Nuxt"):
            self.assertTrue(any(keyword in r[2] for r in rows), keyword)

    def test_split(self):
        sections = list(chunks("# 主题\n## 实验\n" + "记录步骤。" * 200))
        self.assertGreater(len(sections), 1)
        self.assertTrue(all(h == "主题 / 实验" and 0 < len(t) <= 500 for h, t in sections))

    def test_reorder(self):
        class FixedScores:
            def predict(self, pairs):
                return [0.1, 0.8]
        hits = [("a", 1, "甲", "正文", .9), ("b", 2, "乙", "正文", .7)]
        self.assertEqual(reorder("问题", hits, FixedScores(), 1), [(0.8, hits[1])])
        self.assertEqual(reorder("问题", [], FixedScores(), 1), [])


if __name__ == "__main__":
    unittest.main()
