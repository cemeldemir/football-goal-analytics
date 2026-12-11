import unittest
import discovery as d


class Tests(unittest.TestCase):
    def test_values(self):
        for v in (0, "0", "0.00"):
            self.assertTrue(d.numeric(v))
        for v in (None, "", False, "NaN", -1):
            self.assertFalse(d.numeric(v))

    def test_pages(self):
        def get(path):
            n = 2 if path == "x?page=2" else 1
            return dict(data=dict(matches=[n]), pagination=dict(page=n, total_pages=2))
        self.assertEqual(d.pages(get, "x", "matches"), [1, 2])
        with self.assertRaises(d.Stop):
            d.pages(lambda _: get("x"), "x", "matches")

    def test_mapping(self):
        row = dict(country_code="DE", name="Bundesliga", id="abc")
        self.assertIsNone(d.resolve([row, row], d.TARGETS[2]))
        self.assertIsNone(d.resolve([row], d.TARGETS[16]))
        self.assertIs(d.resolve([row], d.TARGETS[2]), row)

    def test_cap(self):
        with self.assertRaises(d.Stop):
            d.Client(0).get("x")

    def test_sample(self):
        rows = [dict(id="a", status="finished", score_home=0, score_away=0),
                dict(id="b", status="live")]
        item = dict(key="expected_goals", title="Expected goals", home="0", away="0.2")
        def get(path):
            if path.startswith("leagues"):
                return dict(data=dict(league=dict(id="l", season="2025"), matches=rows))
            return dict(data=dict(match_id="a", periods=[dict(period="ALL", groups=[dict(items=[item])])]))
        self.assertEqual(d.probe(get, dict(id="l"), "2025"), [2,1,1,1,1,1,1,1,1,0,0,0,0])
        item["away"] = None
        self.assertEqual(d.probe(get, dict(id="l"), "2025")[-5], 0)
