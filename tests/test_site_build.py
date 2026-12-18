"""Automated stdlib unittest suite for security-career-paths validation and static site build."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_site  # noqa: E402
import validate  # noqa: E402


class TestSecurityCareerPathsBuild(unittest.TestCase):
    """End-to-end verification of Markdown validation and static site generation."""

    def test_validate_structure_cross_links_and_freshness(self) -> None:
        errors = validate.validate()
        self.assertEqual(errors, [], f"Validation errors: {errors}")

        stale = validate.check_staleness(max_age_months=12)
        self.assertEqual(stale, [], f"Stale files (>12 months): {stale}")

    def test_employers_and_markets_covers_new_regions(self) -> None:
        guide_text = (ROOT / "guides" / "employers-and-markets.md").read_text(encoding="utf-8")
        self.assertIn("*Last reviewed: December 2026*", guide_text)
        for region in ("**Canada:**", "**Latin America:**", "**Middle East:**", "**Africa:**"):
            self.assertIn(region, guide_text, f"Missing regional section {region}")

    def test_build_site_datasets_study_plan_404_and_job_crawler_links(self) -> None:
        with tempfile.TemporaryDirectory(prefix="scp-test-dist-") as tmpdir:
            out_dir = Path(tmpdir)
            build_site.build_site(out_dir)

            check_errors = build_site.check_built_site(out_dir)
            self.assertEqual(check_errors, [], f"check_built_site errors: {check_errors}")

            # 1. Verify exactly 20 career paths & live job-crawler links on every path page
            paths_data = json.loads((out_dir / "data" / "paths.json").read_text(encoding="utf-8"))
            self.assertEqual(len(paths_data), 20)
            for p in paths_data:
                slug = p["slug"]
                self.assertIn(slug, build_site.PATH_JOB_QUERIES)
                self.assertTrue(
                    p["job_search_url"].startswith(f"{build_site.JOB_CRAWLER_BASE_URL}?q="),
                    f"Invalid job_search_url for {slug}: {p['job_search_url']}",
                )
                path_html = (out_dir / "paths" / f"{slug}.html").read_text(encoding="utf-8")
                self.assertIn(p["job_search_url"], path_html)
                self.assertIn("See live open roles", path_html)

            # 2. Verify at least 40 interview Q&As
            interviews_data = json.loads(
                (out_dir / "data" / "interviews.json").read_text(encoding="utf-8")
            )
            self.assertGreaterEqual(len(interviews_data["questions"]), 40)

            # 3. Verify study-plan.html and data/study-plans.json
            sp_html_path = out_dir / "study-plan.html"
            self.assertTrue(sp_html_path.exists())
            sp_html = sp_html_path.read_text(encoding="utf-8")
            self.assertIn('id="study-plan-app"', sp_html)
            self.assertIn('id="sp-copy-md"', sp_html)
            self.assertIn('id="sp-print"', sp_html)

            sp_data = json.loads(
                (out_dir / "data" / "study-plans.json").read_text(encoding="utf-8")
            )
            plans = sp_data.get("plans", [])
            self.assertEqual(len(plans), 20)
            for plan in plans:
                self.assertGreater(len(plan.get("learn_resources", [])), 0)
                self.assertGreater(len(plan.get("practice_tasks", [])), 0)
                self.assertGreater(len(plan.get("ready_milestones", [])), 0)
                self.assertTrue(
                    plan.get("job_search_url", "").startswith(
                        f"{build_site.JOB_CRAWLER_BASE_URL}?q="
                    )
                )

            # 4. Verify 404.html uses root-absolute /security-career-paths/ paths
            nf_html = (out_dir / "404.html").read_text(encoding="utf-8")
            self.assertIn(
                f'<meta name="site-root" content="{build_site.SITE_ROOT_PATH}">', nf_html
            )
            self.assertIn(f'href="{build_site.SITE_ROOT_PATH}assets/styles.css"', nf_html)
            self.assertIn(f'src="{build_site.SITE_ROOT_PATH}assets/app.js"', nf_html)


if __name__ == "__main__":
    unittest.main()
