import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import check_rfcs  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
GOOD = """# RFC 0001: Shared chain identifiers

- **Status:** Discussion
- **Author:** someone
- **Created:** 2026-12-20
- **Labs affected:** registry-lab
- **Discussion:** https://example.invalid/pr/1

## Summary
x
## Motivation
x
## Design
x
## Security
x
## Compatibility and migration
x
## Alternatives
x
"""


class CheckRfcsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        for name in ("rfcs", "GOVERNANCE.md", "SECURITY-REVIEW.md", "LABS.md", "README.md"):
            src = REPO / name
            if src.is_dir():
                shutil.copytree(src, self.tmp / name)
            else:
                shutil.copy(src, self.tmp / name)
        # The fixtures are numbered 0001 and so is the repository's first real RFC,
        # so the copy starts with no RFCs and the placeholder index row: a test
        # about index handling must not depend on what the repository happens to
        # contain today.
        rfcs = self.tmp / "rfcs"
        for path in rfcs.glob("[0-9][0-9][0-9][0-9]-*.md"):
            path.unlink()
        readme = rfcs / "README.md"
        lines = [line for line in readme.read_text(encoding="utf-8").splitlines()
                 if not line.startswith("| [")]
        out = []
        placed = False
        for line in lines:
            out.append(line)
            if not placed and line.strip() == "| --- | --- | --- |":
                out.append("| — | No RFCs yet | — |")
                placed = True
        readme.write_text("\n".join(out) + "\n", encoding="utf-8")
        self.old_root = check_rfcs.ROOT
        check_rfcs.ROOT = self.tmp

    def tearDown(self) -> None:
        check_rfcs.ROOT = self.old_root
        shutil.rmtree(self.tmp)

    def add_rfc(self, name: str, text: str = GOOD) -> None:
        (self.tmp / "rfcs" / name).write_text(text, encoding="utf-8")

    def index(self, row: str) -> None:
        readme = self.tmp / "rfcs" / "README.md"
        text = readme.read_text(encoding="utf-8")
        if "| — | No RFCs yet | — |" in text:
            text = text.replace("| — | No RFCs yet | — |", row)
        else:
            # the placeholder is gone as soon as the repository has a real RFC, so
            # the row goes after the last row of the table instead of relying on it
            lines = text.splitlines()
            last = max(i for i, line in enumerate(lines) if line.startswith("|"))
            lines.insert(last + 1, row)
            text = "\n".join(lines) + "\n"
        readme.write_text(text, encoding="utf-8")

    def test_repository_as_committed_is_clean(self) -> None:
        check_rfcs.ROOT = REPO
        self.assertEqual(check_rfcs.main(), 0)

    def test_good_rfc_listed_in_index(self) -> None:
        self.add_rfc("0001-shared-chain-ids.md")
        self.index("| [0001](0001-shared-chain-ids.md) | Shared chain identifiers | Discussion |")
        self.assertEqual(check_rfcs.main(), 0)

    def test_missing_from_index(self) -> None:
        self.add_rfc("0001-shared-chain-ids.md")
        problems = check_rfcs.check_index({1: "Discussion"})
        self.assertIn("missing from the index", problems[0])

    def test_index_status_mismatch(self) -> None:
        self.index("| [0001](0001-x.md) | X | Accepted |")
        problems = check_rfcs.check_index({1: "Discussion"})
        self.assertIn("listed as Accepted", problems[0])

    def test_number_mismatch_and_bad_status(self) -> None:
        text = GOOD.replace("# RFC 0001", "# RFC 0002").replace("Discussion\n", "Maybe\n", 1)
        self.add_rfc("0001-x.md", text)
        problems, number, _ = check_rfcs.check_rfc(self.tmp / "rfcs" / "0001-x.md")
        self.assertEqual(number, 1)
        joined = "\n".join(problems)
        self.assertIn("does not match the file name", joined)
        self.assertIn("status 'Maybe'", joined)

    def test_missing_field_section_and_bad_date(self) -> None:
        text = GOOD.replace("- **Author:** someone\n", "").replace("## Security\nx\n", "")
        text = text.replace("2026-12-20", "yesterday")
        self.add_rfc("0001-x.md", text)
        problems, _, _ = check_rfcs.check_rfc(self.tmp / "rfcs" / "0001-x.md")
        joined = "\n".join(problems)
        self.assertIn("missing header field 'Author'", joined)
        self.assertIn("missing section '## Security'", joined)
        self.assertIn("Created must be a date", joined)

    def test_unnumbered_must_be_draft_and_numbered_must_not(self) -> None:
        self.add_rfc("0000-idea.md", GOOD.replace("0001", "0000"))
        problems, _, _ = check_rfcs.check_rfc(self.tmp / "rfcs" / "0000-idea.md")
        self.assertIn("can only be a Draft", "\n".join(problems))
        self.add_rfc("0003-y.md", GOOD.replace("0001", "0003").replace("Discussion\n", "Draft\n", 1))
        problems, _, _ = check_rfcs.check_rfc(self.tmp / "rfcs" / "0003-y.md")
        self.assertIn("past Draft", "\n".join(problems))

    def test_bad_file_name(self) -> None:
        self.add_rfc("1-Bad Name.md")
        problems, number, _ = check_rfcs.check_rfc(self.tmp / "rfcs" / "1-Bad Name.md")
        self.assertIsNone(number)
        self.assertIn("NNNN-short-title.md", problems[0])

    def test_duplicate_number(self) -> None:
        self.add_rfc("0001-a.md")
        self.add_rfc("0001-b.md")
        self.index("| [0001](0001-a.md) | A | Discussion |")
        self.assertEqual(check_rfcs.main(), 1)

    def test_broken_relative_link(self) -> None:
        (self.tmp / "LABS.md").write_text("see [x](missing.md)\n", encoding="utf-8")
        problems = check_rfcs.check_links()
        self.assertEqual(problems, ["LABS.md: link to 'missing.md' does not exist"])


if __name__ == "__main__":
    unittest.main()
