from __future__ import annotations

import sys
import unittest
import json
import re
from collections import Counter
from copy import deepcopy
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import generate_daily_quiz as quiz


class DailyQuizTest(unittest.TestCase):
    def test_answer_positions_are_balanced_without_a_repeating_four_step_pattern(self) -> None:
        data = json.loads(quiz.DATA_PATH.read_text(encoding="utf-8"))
        for qualification in data["qualifications"]:
            questions = sorted(
                (item for item in data["questions"] if item["qualification"] == qualification["id"]),
                key=lambda item: (item["date"], item["id"]),
            )
            for start in range(0, len(questions), 100):
                block = questions[start:start + 100]
                if len(block) == 100:
                    self.assertEqual(Counter(item["correctAnswer"] for item in block),
                                     Counter({letter: 25 for letter in "ABCD"}))
            sequence = "".join(item["correctAnswer"] for item in questions)
            self.assertTrue(all(sequence[index:index + 4] * 3 != sequence[index:index + 12]
                                for index in range(len(sequence) - 11)))

    def test_rotation_day_changes_at_six_in_tokyo(self) -> None:
        self.assertEqual(quiz.rotation_day(datetime(2026, 9, 28, 20, 59, tzinfo=timezone.utc)), date(2026, 9, 28))
        self.assertEqual(quiz.rotation_day(datetime(2026, 9, 28, 21, 0, tzinfo=timezone.utc)), date(2026, 9, 29))

    def test_featured_selection_is_stable_and_covers_bank_before_repeating(self) -> None:
        questions = [{"id": f"g-{number}"} for number in range(10)]
        first = date(2026, 9, 28)
        selected = [
            quiz.featured_question(questions, "g-kentei", first + timedelta(days=offset))["id"]
            for offset in range(10)
        ]
        self.assertEqual(len(set(selected)), 10)
        self.assertEqual(
            quiz.featured_question(list(reversed(questions)), "g-kentei", first)["id"],
            selected[0],
        )

    def test_practice_pages_split_at_one_hundred_without_empty_pages(self) -> None:
        data = json.loads(quiz.DATA_PATH.read_text(encoding="utf-8"))
        qualification = next(item for item in data["qualifications"] if item["id"] == "g-kentei")
        original = next(item for item in data["questions"] if item["qualification"] == "g-kentei")
        questions = [
            {
                **original,
                "id": f"g-{number}",
                "slug": f"g-{number}",
                "date": (date(2026, 1, 1) + timedelta(days=number)).isoformat(),
                "title": f"テーマ{number}",
            }
            for number in range(205)
        ]
        pages = [quiz.render_practice(qualification, questions, page) for page in (1, 2, 3)]
        self.assertEqual([page.count('class="quiz-detail quiz-practice-question') for page in pages], [100, 100, 5])
        self.assertEqual([page.count('data-quiz-reveal') for page in pages], [100, 100, 5])
        self.assertEqual([page.count('data-quiz-choice') for page in pages], [400, 400, 20])
        self.assertIn('href="/quiz/g-kentei/practice/3/"', pages[0])
        self.assertIn('href="/quiz/g-kentei/practice/2/" aria-current="page"', pages[1])
        self.assertNotIn('公開中：100問', pages[0])
        self.assertIn('src="../../../../scripts/daily-quiz.js"', pages[1])
        self.assertNotIn("テーマ205", pages[2])
        self.assertIn('id="quiz-answer-practice-205"', pages[2])
        self.assertNotIn('href="/quiz/g-kentei/practice/4/"', pages[2])
        with self.assertRaises(ValueError):
            quiz.render_practice(qualification, questions, 4)

    def test_unpublished_ranges_are_visible_without_broken_links(self) -> None:
        ranges = quiz.practice_ranges("g-kentei", 10)
        self.assertIn('href="/quiz/g-kentei/practice/"', ranges)
        self.assertIn('101〜200問<small>準備中</small>', ranges)
        self.assertNotIn('href="/quiz/g-kentei/practice/2/"', ranges)
        self.assertIn('href="/quiz/g-kentei/practice/3/"', quiz.practice_ranges("g-kentei", 205))

    def test_bank_questions_can_share_a_publish_date_without_changing_legacy_routes(self) -> None:
        data = json.loads(quiz.DATA_PATH.read_text(encoding="utf-8"))
        original = data["questions"][0]
        bank_question = deepcopy(original)
        bank_question["id"] = "bank-route-test"
        bank_question["slug"] = "bank-route-test"
        data["questions"].append(bank_question)
        quiz.validate(data)
        self.assertEqual(quiz.route_for(original), f"/quiz/{original['qualification']}/{original['date']}/")
        self.assertEqual(quiz.route_for(bank_question), f"/quiz/{original['qualification']}/questions/bank-route-test/")
        qualification = next(item for item in data["qualifications"] if item["id"] == original["qualification"])
        page = quiz.render_detail(qualification, bank_question, None, None, 4)
        self.assertIn('href="/quiz/' + original["qualification"] + '/practice/"', page)
        self.assertIn('src="../../../../scripts/daily-quiz.js"', page)
        page_two = quiz.render_detail(qualification, bank_question, None, None, 4, bank_page=2)
        self.assertIn('href="/quiz/' + original["qualification"] + '/practice/2/"', page_two)
        duplicate = deepcopy(bank_question)
        duplicate["id"] = "another-id"
        data["questions"].append(duplicate)
        with self.assertRaises(ValueError):
            quiz.validate(data)

    def test_detail_pages_explain_related_terms_and_match_visible_breadcrumbs(self) -> None:
        data = json.loads(quiz.DATA_PATH.read_text(encoding="utf-8"))
        by_qualification = {
            qualification["id"]: [item for item in data["questions"] if item["qualification"] == qualification["id"]]
            for qualification in data["qualifications"]
        }
        for question in data["questions"]:
            related = quiz.related_terms(question, by_qualification[question["qualification"]])
            self.assertGreaterEqual(len(related), 2, question["id"])
            self.assertEqual(len({item["id"] for item in related}), len(related))
            qualification = next(item for item in data["qualifications"] if item["id"] == question["qualification"])
            page = quiz.render_detail(qualification, question, None, None, 3, related=related)
            self.assertIn(f"正解：{question['correctAnswer']}", page)
            for choice in question["choices"]:
                self.assertIn(f'<span>{choice["id"]}</span><strong>{escape(choice["text"])}</strong>', page)
            self.assertIn("選択肢とあわせて学ぶ用語", page)
            self.assertEqual(page.count('class="quiz-term-context"'), len(related))
            for item in related:
                self.assertIn(f'href="{quiz.route_for(item)}"', page)
            schemas = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page).group(1))
            breadcrumb, quiz_schema = schemas
            self.assertEqual(breadcrumb["@type"], "BreadcrumbList")
            self.assertGreaterEqual(len(breadcrumb["itemListElement"]), 3)
            self.assertEqual(breadcrumb["itemListElement"][-1]["name"],
                             question["title"] if question.get("slug") else f"{quiz.jp_date(question['date'])}の問題")
            self.assertEqual(quiz_schema["@type"], "Quiz")
            self.assertEqual(quiz_schema["hasPart"]["eduQuestionType"], "Flashcard")
            self.assertEqual(quiz_schema["hasPart"]["text"], question["question"])
            self.assertEqual(quiz_schema["hasPart"]["acceptedAnswer"]["text"], quiz.answer_term(question))
            description = re.search(r'<meta name="description" content="([^"]*)">', page).group(1)
            self.assertIn(escape(question["question"]), description)

    def test_generated_hub_and_bank_links_resolve_to_answerable_pages(self) -> None:
        data = json.loads(quiz.DATA_PATH.read_text(encoding="utf-8"))
        hub = (quiz.QUIZ_DIR / "index.html").read_text(encoding="utf-8")
        for qualification in data["qualifications"]:
            slug = qualification["id"]
            self.assertIn(f'href="/quiz/{slug}/"', hub)
            page = (quiz.QUIZ_DIR / slug / "index.html").read_text(encoding="utf-8")
            self.assertIn('data-learning-quiz', page)
            self.assertIn(f'data-qualification="{slug}"', page)
            self.assertIn('data-source="/src/data/dailyQuiz.json"', page)
            self.assertIn(f'href="/quiz/{slug}/practice/"', page)
            for number in range(1, 6):
                directory = quiz.QUIZ_DIR / slug / "practice"
                if number > 1:
                    directory /= str(number)
                practice = (directory / "index.html").read_text(encoding="utf-8")
                self.assertEqual(practice.count('data-quiz-reveal'), 100)
                self.assertEqual(practice.count('data-quiz-choice'), 400)
                self.assertIn('daily-quiz.js', practice)
        for route in re.findall(r'href="(/quiz(?:/[^"#?]*)?)"', hub):
            self.assertTrue((quiz.ROOT / route.lstrip("/") / "index.html").is_file(), route)


if __name__ == "__main__":
    unittest.main()
