#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Tests for scripts/footnote-check (red-first, offline, deterministic).

Each test builds a throwaway repo (src/ pages + data/sources/ ledger) in a
temp dir. All fixture text is deliberately fake ("widgets").
"""

import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "footnote-check"

LEDGER = """\
schema_version = "0.2"

[source]
title = "Widget statistics"

[claims.acme-widgets-2024--widget-mass-2024]
basis = "quoted"
quote = "12 widgets"

[claims.acme-widgets-2024--widget-count-2023]
basis = "quoted"
quote = "3 widgets"
retired = "wrong year"
replaced_by = "acme-widgets-2024--widget-mass-2024"
"""

OTHER_LEDGER = """\
[source]
title = "More widgets"

[claims.beta-gadgets-2025--gadget-share]
basis = "quoted"
quote = "half"
"""

GOOD = "acme-widgets-2024--widget-mass-2024"
RETIRED = "acme-widgets-2024--widget-count-2023"
OTHER = "beta-gadgets-2025--gadget-share"


class FootnoteCheck(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        sources = self.root / "data" / "sources"
        sources.mkdir(parents=True)
        (sources / "acme-widgets-2024.toml").write_text(LEDGER, encoding="utf-8")
        sub = sources / "beta"
        sub.mkdir()
        (sub / "beta-gadgets-2025.toml").write_text(OTHER_LEDGER, encoding="utf-8")
        (self.root / "src" / "materials").mkdir(parents=True)
        (self.root / "src" / "SUMMARY.md").write_text(
            "# Summary\n\n[Intro](./intro.md)\n", encoding="utf-8"
        )

    def tearDown(self):
        self._tmp.cleanup()

    def page(self, body, name="materials/widget.md"):
        path = self.root / "src" / name
        path.write_text(textwrap.dedent(body), encoding="utf-8")
        return path

    def run_check(self, *extra):
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--root", str(self.root), *extra],
            capture_output=True,
            text=True,
        )

    # --- passing cases -------------------------------------------------

    def test_clean_page_passes(self):
        self.page(
            f"""\
            # Widget

            A widget weighs 12 units.[^c-{GOOD}] Half are gadgets.[^c-{OTHER}]

            ## Sources

            [^c-{GOOD}]: Acme (2024). Widget statistics.
            [^c-{OTHER}]: Beta (2025). More widgets.
            """
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_reference_used_twice_passes(self):
        self.page(
            f"""\
            One[^c-{GOOD}] and again[^c-{GOOD}].

            [^c-{GOOD}]: Acme.
            """
        )
        self.assertEqual(self.run_check().returncode, 0)

    def test_footnotes_in_comments_and_code_are_ignored(self):
        self.page(
            """\
            <!--
              Example: cite with [^c-made-up--thing] and define
              [^c-made-up--thing]: like this.
            -->

            Write `[^c-inline--example]` in prose.

            ```markdown
            Text[^c-fenced--example]

            [^c-fenced--example]: Fenced.
            ```

            ~~~
            [^c-tilde--example]
            ~~~
            """
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_summary_is_not_scanned(self):
        (self.root / "src" / "SUMMARY.md").write_text(
            "# Summary\n\n- [x](./x.md)[^c-nope--nothing]\n", encoding="utf-8"
        )
        self.assertEqual(self.run_check().returncode, 0)

    # --- failing cases -------------------------------------------------

    def test_unknown_claim_fails_with_location(self):
        self.page(
            """\
            # Widget

            Twelve.[^c-acme-widgets-2024--no-such-claim]

            [^c-acme-widgets-2024--no-such-claim]: Acme.
            """
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("src/materials/widget.md:3:", result.stdout)
        self.assertIn("acme-widgets-2024--no-such-claim", result.stdout)
        self.assertIn("not in the ledger", result.stdout)

    def test_retired_claim_fails(self):
        self.page(
            f"""\
            Three.[^c-{RETIRED}]

            [^c-{RETIRED}]: Acme.
            """
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn(RETIRED, result.stdout)
        self.assertIn("retired", result.stdout)

    def test_case_mismatch_is_unknown(self):
        upper = GOOD.replace("widget-mass", "Widget-mass")
        self.page(
            f"""\
            Twelve.[^c-{upper}]

            [^c-{upper}]: Acme.
            """
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("not in the ledger", result.stdout)

    def test_unused_definition_fails(self):
        self.page(
            f"""\
            Twelve.[^c-{GOOD}]

            [^c-{GOOD}]: Acme.
            [^c-{OTHER}]: Beta.
            """
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("src/materials/widget.md:4:", result.stdout)
        self.assertIn("never referenced", result.stdout)

    def test_reference_without_definition_fails(self):
        self.page(
            f"""\
            Twelve.[^c-{GOOD}] Half.[^c-{OTHER}]

            [^c-{GOOD}]: Acme.
            """
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("src/materials/widget.md:1:", result.stdout)
        self.assertIn(OTHER, result.stdout)
        self.assertIn("no definition", result.stdout)

    def test_draft_pages_are_checked_too(self):
        self.page(
            """\
            <!-- status: draft -->

            Twelve.[^c-acme-widgets-2024--missing]

            [^c-acme-widgets-2024--missing]: Acme.
            """,
            name="draft.md",
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("src/draft.md:3:", result.stdout)

    def test_all_problems_are_reported_not_just_first(self):
        self.page(
            f"""\
            A.[^c-x--one] B.[^c-{RETIRED}]

            [^c-x--one]: X.
            [^c-{RETIRED}]: Acme.
            [^c-{OTHER}]: U.
            """
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("x--one", result.stdout)
        self.assertIn(RETIRED, result.stdout)
        self.assertIn("never referenced", result.stdout)

    # --- review findings: text must never be hidden by mistake ---------

    BAD = "c-acme-widgets-2024--bad"

    def assert_bad_reference_found(self, body):
        self.page(body)
        result = self.run_check()
        self.assertEqual(result.returncode, 1, "check passed but should fail:\n" + body)
        self.assertIn("acme-widgets-2024--bad is not in the ledger", result.stdout)

    def test_fence_line_with_info_string_does_not_close_fence(self):
        self.assert_bad_reference_found(
            "```\ncode\n```js\n```\n\nBad.[^c-acme-widgets-2024--bad]\n"
        )

    def test_backtick_in_info_string_is_not_a_fence(self):
        self.assert_bad_reference_found(
            "``` a`b\n\nBad.[^c-acme-widgets-2024--bad]\n"
        )

    def test_unclosed_fence_does_not_hide_rest_of_page(self):
        self.assert_bad_reference_found(
            "- item\n  ```\n  code\n- next\n\nBad.[^c-acme-widgets-2024--bad]\n"
        )

    def test_unmatched_backtick_run_is_not_code(self):
        self.assert_bad_reference_found(
            "Use ``x [^c-acme-widgets-2024--bad] ` here.\n"
        )

    def test_code_span_across_lines_pairs_correctly(self):
        self.assert_bad_reference_found(
            "Some `code that\nwraps` and a claim[^c-acme-widgets-2024--bad] then `x`.\n"
        )

    def test_comment_opener_inside_code_is_code(self):
        self.assert_bad_reference_found(
            "Write `<!--` to open a comment. Bad.[^c-acme-widgets-2024--bad]\n\n"
            "Close with `-->`.\n"
        )

    def test_unclosed_comment_does_not_hide_rest_of_page(self):
        self.assert_bad_reference_found(
            "Text <!-- never closed\n\nBad.[^c-acme-widgets-2024--bad]\n"
        )

    def test_reference_followed_by_colon_mid_line(self):
        self.assert_bad_reference_found(
            "The ratio[^c-acme-widgets-2024--bad]: about five.\n"
        )

    def test_empty_comment_closes_itself(self):
        for empty in ("<!-->", "<!--->"):
            with self.subTest(empty=empty):
                self.assert_bad_reference_found(
                    f"{empty}\n\nBad.[^c-acme-widgets-2024--bad]\n\n<!-- note -->\n"
                )
                self.assert_bad_reference_found(
                    f"Text {empty} Bad.[^c-acme-widgets-2024--bad] <!-- x -->\n"
                )

    def test_footnote_without_claim_prefix_fails(self):
        for label in ("note", "C-" + GOOD, "c_" + GOOD):
            with self.subTest(label=label):
                self.page(f"A remark.[^{label}]\n\n[^{label}]: Note.\n")
                result = self.run_check()
                self.assertEqual(result.returncode, 1)
                self.assertIn("not a claim footnote", result.stdout)

    def test_code_span_still_ignored_with_longer_runs(self):
        self.page(
            "Write ``a ` [^c-x--y] `` and `` `[^c-x--z]` ``.\n"
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_inline_comment_is_ignored(self):
        self.page("Text <!-- e.g. [^c-x--y] --> more.\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    # --- second review: containers, labels, raw HTML ------------------

    def test_unclosed_fence_in_ordered_list_item(self):
        self.assert_bad_reference_found(
            "1. Step:\n   ```\n   code\n\nBad.[^c-acme-widgets-2024--bad]\n\n"
            "[^c-acme-widgets-2024--bad]: X.\n\n```\nok\n```\n"
        )

    def test_unclosed_fence_in_bullet_list_item(self):
        self.assert_bad_reference_found(
            "- Example:\n  ```\n  code\n- Bad item.[^c-acme-widgets-2024--bad]\n\n"
            "[^c-acme-widgets-2024--bad]: X.\n\n```\nok\n```\n"
        )

    def test_fence_line_inside_html_block(self):
        self.assert_bad_reference_found(
            "<div>\n```\n</div>\n\nBad.[^c-acme-widgets-2024--bad]\n\n"
            "[^c-acme-widgets-2024--bad]: X.\n\n```\nok\n```\n"
        )

    def test_backticks_do_not_pair_across_heading(self):
        self.assert_bad_reference_found(
            "# Title `x\nBad.[^c-acme-widgets-2024--bad] y`\n\n"
            "[^c-acme-widgets-2024--bad]: X.\n"
        )

    def test_backticks_do_not_pair_across_list_items(self):
        self.assert_bad_reference_found(
            "- a `b\n- Bad.[^c-acme-widgets-2024--bad] c`\n\n"
            "[^c-acme-widgets-2024--bad]: X.\n"
        )

    def test_backticks_do_not_pair_across_table_cells(self):
        self.assert_bad_reference_found(
            "| h | h |\n|---|---|\n| x `y | Bad.[^c-acme-widgets-2024--bad] z` |\n\n"
            "[^c-acme-widgets-2024--bad]: X.\n"
        )

    def test_text_after_comment_block_close_is_visible(self):
        self.assert_bad_reference_found(
            f"<!-- planned marker --> Made.[^c-acme-widgets-2024--bad] Good.[^c-{GOOD}]\n\n"
            f"[^c-{GOOD}]: Acme.\n"
        )

    def test_labels_with_spaces_or_code_are_checked(self):
        for label in ("c-no pe", "c-no\u00a0pe", "c-`x`"):
            with self.subTest(label=label):
                self.page(f"Bad.[^{label}]\n\n[^{label}]: X.\n")
                result = self.run_check()
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)

    # --- third review: raw-text HTML, what SUMMARY lists, page names ---

    def test_footnote_inside_raw_text_html_is_checked(self):
        for tag in ("style", "script", "textarea", "title", "xmp"):
            with self.subTest(tag=tag):
                self.page(
                    f"Share.<{tag}>[^c-acme-widgets-2024--bad]</{tag}>\n\n"
                    "[^c-acme-widgets-2024--bad]: Made up.\n"
                )
                result = self.run_check()
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("acme-widgets-2024--bad is not in the ledger", result.stdout)

    def test_literal_footnote_in_svg_or_math_style_is_reported(self):
        for wrap in ("svg", "math"):
            with self.subTest(wrap=wrap):
                self.page(f"x <{wrap}><style>Bad [^c-acme-widgets-2024--bad]</style></{wrap}>\n")
                result = self.run_check()
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("acme-widgets-2024--bad is not in the ledger", result.stdout)

    def test_summary_listing_a_non_md_page_fails(self):
        for target in ("x.markdown", "y.MD", "../outside.md"):
            with self.subTest(target=target):
                (self.root / "src" / "SUMMARY.md").write_text(
                    f"# Summary\n\n[X](./{target})\n", encoding="utf-8"
                )
                self.page("No footnotes.\n")
                result = self.run_check()
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("src/SUMMARY.md:3:", result.stdout)
                self.assertIn(target, result.stdout)

    def test_readme_pages_are_checked(self):
        for name in ("README.md", "materials/README.md"):
            with self.subTest(name=name):
                for old in (self.root / "src").rglob("*.md"):
                    if old.name != "SUMMARY.md":
                        old.unlink()
                self.page("Bad.[^c-acme-widgets-2024--bad]\n\n[^c-acme-widgets-2024--bad]: X.\n", name=name)
                result = self.run_check()
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("acme-widgets-2024--bad is not in the ledger", result.stdout)

    def test_odd_page_names_are_checked(self):
        for name in ("a>b.md", "a<b.md", "a]b.md", "a\\b.md", "a b (1).md", "\u00fcber.md"):
            with self.subTest(name=name):
                for old in (self.root / "src").rglob("*.md"):
                    if old.name != "SUMMARY.md":
                        old.unlink()
                self.page("Bad.[^c-acme-widgets-2024--bad]\n\n[^c-acme-widgets-2024--bad]: X.\n", name=name)
                result = self.run_check()
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("acme-widgets-2024--bad is not in the ledger", result.stdout)

    def test_percent_in_page_name_is_reported(self):
        self.page("Fine.\n", name="a%20b.md")
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("src/a%20b.md: page name contains %", result.stdout)

    def test_mdbook_writing_nothing_is_usage_error(self):
        self.page("No footnotes.\n")
        fake = self.root / "fake-mdbook"
        fake.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        fake.chmod(0o755)
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--root", str(self.root)],
            capture_output=True, text=True, env={**os.environ, "MDBOOK": str(fake)},
        )
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_claim_that_is_not_a_table_is_usage_error(self):
        (self.root / "data" / "sources" / "flat.toml").write_text(
            "[claims]\nflat-2024--x = 3\n", encoding="utf-8"
        )
        self.page("No footnotes.\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("flat-2024--x", result.stderr)

    # --- errors in the input -------------------------------------------

    def test_broken_ledger_file_is_usage_error(self):
        (self.root / "data" / "sources" / "bad.toml").write_text(
            "[claims.x\n", encoding="utf-8"
        )
        self.page("No footnotes.\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 2)
        self.assertIn("bad.toml", result.stderr)

    def test_same_claim_in_two_files_is_usage_error(self):
        (self.root / "data" / "sources" / "dup.toml").write_text(
            f"[claims.{GOOD}]\nbasis = \"quoted\"\n", encoding="utf-8"
        )
        self.page("No footnotes.\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 2)
        self.assertIn(GOOD, result.stderr)

    def test_missing_mdbook_is_usage_error(self):
        self.page("No footnotes.\n")
        env = {**os.environ, "MDBOOK": str(self.root / "no-such-mdbook")}
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--root", str(self.root)],
            capture_output=True, text=True, env=env,
        )
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("mdbook", result.stderr)

    def test_failing_mdbook_build_is_usage_error(self):
        (self.root / "book.toml").write_text("[book\n", encoding="utf-8")
        self.page("No footnotes.\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("mdbook build failed", result.stderr)

    def test_missing_src_is_usage_error(self):
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--root", str(self.root / "nowhere")],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
