#!/usr/bin/env python3
"""
File: tools/check_changelog.py
Author: Amey Thakur
GitHub: https://github.com/Amey-Thakur
Repository: https://github.com/Amey-Thakur/AI-ENGINEERING
License: MIT

Description:
Keeps the changelog, the tags and the version metadata telling one story.

A changelog is the easiest file in a repository to let slip, because nothing
breaks when it is wrong. A release goes out, the notes live on the releases
page, and the file in the repository quietly describes a version that is two
behind. Readers who clone rather than browse then read a history that is
missing its most recent chapter, and nobody finds out, because no program ever
looks.

Three things are compared here:

  * every git tag has a section in CHANGELOG.md, so a release cannot be cut
    without a note
  * every section in CHANGELOG.md is a tag that exists, so a note cannot
    invent a version that was never released
  * CITATION.cff and codemeta.json carry the newest version in the changelog,
    so what a citation claims and what the history says cannot drift apart

The first is the one that would have caught a real omission. The third is the
one that catches a half-finished release, where the notes were written and the
metadata was not bumped.

Tags are read with `git tag`, so this is skipped rather than failed when the
repository is a tarball with no history, which is how the course is sometimes
downloaded.

Usage:
    python tools/check_changelog.py
"""

from __future__ import annotations

import io
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHANGELOG = ROOT / "CHANGELOG.md"
CITATION = ROOT / "CITATION.cff"
CODEMETA = ROOT / "codemeta.json"

#: A heading in the changelog, which is the tag without its leading v.
HEADING = re.compile(r"^## v(\d+\.\d+\.\d+)\s*$", re.M)

#: A release tag. Anything else in the tag list, such as a moved pointer or a
#: name used for something other than a release, is not this file's business.
TAG = re.compile(r"^v(\d+\.\d+\.\d+)$")


def key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def tags() -> list[str] | None:
    """Released versions, newest first, or None without a git history."""
    try:
        finished = subprocess.run(
            ["git", "tag", "--list"], cwd=ROOT, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=False)
    except OSError:
        return None

    if finished.returncode != 0:
        return None

    found = [match.group(1) for match in
             (TAG.match(line.strip()) for line in finished.stdout.splitlines())
             if match]
    return sorted(found, key=key, reverse=True)


def main() -> int:
    if not CHANGELOG.exists():
        print("FAIL  there is no CHANGELOG.md")
        return 1

    text = io.open(CHANGELOG, encoding="utf-8").read()
    written = [match.group(1) for match in HEADING.finditer(text)]
    problems: list[str] = []

    if not written:
        print("FAIL  CHANGELOG.md has no '## vN.N.N' section")
        return 1

    # Newest first, because that is the order the file claims to be in and a
    # reader who scrolls expects the top to be current.
    ordered = sorted(written, key=key, reverse=True)
    if written != ordered:
        problems.append(f"the sections are not newest first: "
                        f"{', '.join('v' + v for v in written)}")

    if len(set(written)) != len(written):
        problems.append("a version has two sections")

    released = tags()
    if released is None:
        print("  no git history here, so the tags were not read")
    else:
        for version in released:
            if version not in written:
                problems.append(f"v{version} is tagged but has no section")
        for version in written:
            if version not in released:
                problems.append(
                    f"v{version} has a section but is not tagged. "
                    f"Tag it as part of the release, or take the section out.")
        print(f"  {len(released)} tag(s), {len(written)} section(s)")

    # The newest section is what the repository currently claims to be.
    newest = ordered[0]
    for path, pattern in ((CITATION, r'(?m)^version:\s*"?([\d.]+)"?\s*$'),
                          (CODEMETA, None)):
        if not path.exists():
            problems.append(f"{path.name} is missing")
            continue
        if pattern:
            found = re.search(pattern, io.open(path, encoding="utf-8").read())
            stated = found.group(1) if found else None
        else:
            stated = json.loads(io.open(path, encoding="utf-8").read()).get(
                "version")
        if stated != newest:
            problems.append(
                f"{path.name} says {stated}, the changelog's newest is {newest}")

    for problem in problems:
        print(f"FAIL  {problem}")

    print()
    if problems:
        print(f"{len(problems)} problem(s) between the changelog, the tags "
              f"and the version metadata")
        return 1
    print(f"the changelog, the tags and the version metadata all say "
          f"v{newest} is current")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
