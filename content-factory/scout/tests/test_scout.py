import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from viral_scout import analytics, brief  # noqa: E402
from viral_scout.models import Post  # noqa: E402
from viral_scout.scoring import classify_hook, rank  # noqa: E402
from viral_scout.sources import apify, csv_import, reddit, youtube  # noqa: E402

FIX = ROOT / "tests" / "fixtures"
NOW = datetime(2026, 12, 14, tzinfo=timezone.utc)


class Scoring(unittest.TestCase):
    def setUp(self):
        self.posts = csv_import.load(FIX / "sample_scrape_SYNTHETIC.csv")

    def test_dedup_and_duration_filter(self):
        scored = rank(self.posts, now=NOW)
        urls = [s.post.url for s in scored]
        self.assertEqual(len(urls), len(set(urls)))
        self.assertNotIn("https://example.test/t/9", urls)  # 12-minute clip is not short-form

    def test_outlier_beats_big_account(self):
        scored = rank(self.posts, ["private equity", "cap rate"], now=NOW)
        top = scored[0].post
        self.assertEqual(top.url, "https://example.test/t/1")  # 38k-follower account at ~55x its median
        big = next(s for s in scored if s.post.author == "bigfinance")
        self.assertLess(big.outlier, 1.2)

    def test_number_parsing(self):
        p = next(p for p in self.posts if p.author == "smallbiz_finance")
        self.assertEqual((p.views, p.likes, p.comments, p.author_followers), (1_200_000, 98_000, 2_100, 38_000))

    def test_hooks(self):
        self.assertIn("how_it_works", classify_hook("How private equity buys a $100M company"))
        self.assertIn("money_figure", classify_hook("How private equity buys a $100M company"))
        self.assertIn("number_list", classify_hook("3 mistakes new investors make"))
        self.assertIn("contrarian", classify_hook("Stop saving: do this instead"))

    def test_platforms_ranked_separately(self):
        reddit_post = Post("reddit", "a", "https://r/a", "u", "t", NOW, likes=5)
        scored = rank(self.posts + [reddit_post], now=NOW)
        self.assertTrue(any(s.post.platform == "reddit" for s in scored))

    def test_single_post_does_not_crash(self):
        self.assertEqual(len(rank(self.posts[:1], now=NOW)), 1)


class Sources(unittest.TestCase):
    def test_youtube_duration_and_mapping(self):
        self.assertEqual(youtube.parse_duration("PT1M5S"), 65)
        self.assertEqual(youtube.parse_duration("PT45S"), 45)
        item = {"id": "abc", "snippet": {"title": "t", "channelTitle": "c", "channelId": "ch", "publishedAt": "2026-12-01T10:00:00Z", "tags": ["x"]},
                "statistics": {"viewCount": "1000", "likeCount": "50", "commentCount": "5"}, "contentDetails": {"duration": "PT30S"}}
        p = youtube.video_to_post(item, {"statistics": {"subscriberCount": "900"}}, 400.0)
        self.assertEqual((p.views, p.duration_s, p.author_followers, p.author_median_views), (1000, 30, 900, 400.0))
        self.assertTrue(p.url.endswith("/shorts/abc"))

    def test_apify_mappers_tolerate_field_spellings(self):
        tt = apify.tiktok_item({"id": 7, "webVideoUrl": "u", "text": "hi", "createTimeISO": "2026-12-01T00:00:00Z", "playCount": 10,
                                "diggCount": 2, "authorMeta": {"name": "n", "fans": 99}, "videoMeta": {"duration": 20}})
        self.assertEqual((tt.views, tt.author, tt.author_followers, tt.duration_s), (10, "n", 99, 20))
        ig = apify.instagram_item({"shortCode": "x", "url": "u", "caption": "c", "timestamp": "2026-12-01T00:00:00.000Z", "videoPlayCount": 5, "ownerUsername": "o"})
        self.assertEqual((ig.views, ig.author), (5, "o"))

    def test_reddit_mapping(self):
        p = reddit.child_to_post({"kind": "t3", "data": {"id": "1", "permalink": "/r/x/1", "author": "a", "title": "T", "created_utc": 1_765_000_000, "score": 300, "num_comments": 40, "subreddit": "x"}})
        self.assertEqual((p.likes, p.comments, p.reach()), (300, 40, 300))


class Analytics(unittest.TestCase):
    def setUp(self):
        self.rows = analytics.load(FIX / "sample_own_posts_SYNTHETIC.csv")

    def test_groups_and_insights(self):
        styles = {g["group"]: g for g in analytics.by_group(self.rows, "style")}
        self.assertGreater(styles["kurzgesagt"]["avg_view_pct"], styles["blueprint"]["avg_view_pct"])
        notes = " ".join(analytics.insights(self.rows))
        self.assertIn("style=kurzgesagt", notes)
        self.assertIn("above", notes)

    def test_small_samples_make_no_verdict(self):
        notes = analytics.insights(self.rows[:2])
        self.assertTrue(notes[0].startswith("No group"))

    def test_report_renders(self):
        md = analytics.report_md(self.rows)
        self.assertIn("## By hook_type", md)
        self.assertIn("Top posts", md)


class Brief(unittest.TestCase):
    def test_brief_sections_and_word_budget(self):
        scored = rank(csv_import.load(FIX / "sample_scrape_SYNTHETIC.csv"), ["private equity"], now=NOW)
        md = brief.build("How PE buys with debt", "explainer", scored, 45)
        for h in ("## 1.", "## 2.", "## 4. Facts to verify", "## 5. Script skeleton", "## 6. Compliance gate"):
            self.assertIn(h, md)
        self.assertIn("~112 spoken words", md)


if __name__ == "__main__":
    unittest.main()
