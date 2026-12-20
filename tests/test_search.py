from app.search import search
from tests.helpers import AppTestCase


class SearchTests(AppTestCase):
    def titles(self, **kwargs):
        return [r["title"] for r in search(self.db_path, **kwargs)]

    def test_name_match_comes_first(self):
        self.assertEqual(self.titles(text="badshahi", kind="places")[0], "Badshahi Mosque")

    def test_all_words_must_match(self):
        self.assertEqual(self.titles(text="mosque zzzz"), [])

    def test_type_filter(self):
        results = search(self.db_path, text="Lahore", kind="stories")
        self.assertTrue(results)
        self.assertTrue(all(r["type"] == "stories" for r in results))

    def test_wildcards_and_quotes_are_plain_text(self):
        self.assertEqual(self.titles(text="%%%"), [])
        self.assertEqual(self.titles(text="'; DROP TABLE places; --"), [])
        self.assertTrue(self.titles(text="fort"))

    def test_sort_by_title(self):
        titles = self.titles(kind="places", sort="title")
        self.assertEqual(titles, sorted(titles, key=str.lower))
