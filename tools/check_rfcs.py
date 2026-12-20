"""Check the RFCs and the relative links in this repository.

Run from anywhere: ``python tools/check_rfcs.py``. Exits non-zero and prints one line per
problem when something is wrong.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

STATUSES = {
    "Draft",
    "Discussion",
    "Accepted",
    "Rejected",
    "Withdrawn",
    "Implemented",
    "Superseded",
}
FIELDS = ("Status", "Author", "Created", "Labs affected", "Discussion")
SECTIONS = (
    "Summary",
    "Motivation",
    "Design",
    "Security",
    "Compatibility and migration",
    "Alternatives",
)
NAME = re.compile(r"^(\d{4})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
TITLE = re.compile(r"^# RFC (\d{4}): \S.*$")
FIELD = re.compile(r"^- \*\*(.+?):\*\* (.+)$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
INDEX_ROW = re.compile(r"^\| \[?(\d{4})\]?(?:\([^)]*\))? \| .+? \| (\w+) \|$")
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def check_rfc(path: Path) -> tuple[list[str], int | None, str | None]:
    """Return (problems, number, status) for one RFC file."""
    problems: list[str] = []
    rel = path.relative_to(ROOT).as_posix()
    m = NAME.match(path.name)
    if not m:
        return [f"{rel}: file name must be NNNN-short-title.md"], None, None
    number = int(m.group(1))
    lines = path.read_text(encoding="utf-8").splitlines()
    t = TITLE.match(lines[0]) if lines else None
    if not t:
        problems.append(f"{rel}: first line must be '# RFC {m.group(1)}: Title'")
    elif t.group(1) != m.group(1):
        problems.append(f"{rel}: title number {t.group(1)} does not match the file name")
    fields: dict[str, str] = {}
    for line in lines[1:]:
        f = FIELD.match(line)
        if f:
            fields[f.group(1)] = f.group(2).strip()
    for name in FIELDS:
        if name not in fields:
            problems.append(f"{rel}: missing header field '{name}'")
    status = fields.get("Status")
    if status is not None and status not in STATUSES:
        problems.append(f"{rel}: status '{status}' is not one of {sorted(STATUSES)}")
    if number == 0 and status not in (None, "Draft"):
        problems.append(f"{rel}: an unnumbered RFC (0000) can only be a Draft")
    if number != 0 and status == "Draft":
        problems.append(f"{rel}: a numbered RFC is past Draft; use Discussion")
    created = fields.get("Created")
    is_template = path.name == "0000-template.md"
    if created is not None and not is_template and not DATE.match(created):
        problems.append(f"{rel}: Created must be a date like 2026-12-20")
    headings = {line[3:].strip() for line in lines if line.startswith("## ")}
    for section in SECTIONS:
        if section not in headings:
            problems.append(f"{rel}: missing section '## {section}'")
    return problems, number, status


def check_index(rfcs: dict[int, str]) -> list[str]:
    """Every numbered RFC appears in rfcs/README.md's index with its status."""
    problems: list[str] = []
    index: dict[int, str] = {}
    for line in (ROOT / "rfcs" / "README.md").read_text(encoding="utf-8").splitlines():
        m = INDEX_ROW.match(line)
        if m:
            index[int(m.group(1))] = m.group(2)
    for number, status in sorted(rfcs.items()):
        if number not in index:
            problems.append(f"rfcs/README.md: RFC {number:04d} is missing from the index")
        elif index[number] != status:
            problems.append(
                f"rfcs/README.md: RFC {number:04d} is listed as {index[number]}, file says {status}"
            )
    for number in sorted(set(index) - set(rfcs)):
        problems.append(f"rfcs/README.md: RFC {number:04d} is listed but has no file")
    return problems


def check_links() -> list[str]:
    """Every relative link in a Markdown file points to a file that exists."""
    problems: list[str] = []
    for path in sorted(ROOT.rglob("*.md")):
        if ".git" in path.parts:
            continue
        for target in LINK.findall(path.read_text(encoding="utf-8")):
            if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
                continue
            local = target.split("#", 1)[0]
            if local and not (path.parent / local).resolve().exists():
                rel = path.relative_to(ROOT).as_posix()
                problems.append(f"{rel}: link to '{target}' does not exist")
    return problems


def main() -> int:
    problems: list[str] = []
    numbered: dict[int, str] = {}
    for path in sorted((ROOT / "rfcs").glob("*.md")):
        if path.name == "README.md":
            continue
        found, number, status = check_rfc(path)
        problems += found
        if number:
            if number in numbered:
                problems.append(f"rfcs: RFC {number:04d} is used by more than one file")
            numbered[number] = status or "?"
    problems += check_index(numbered)
    problems += check_links()
    for problem in problems:
        print(problem)
    if not problems:
        print(f"ok: {len(numbered)} numbered RFC(s), template, index and links")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
