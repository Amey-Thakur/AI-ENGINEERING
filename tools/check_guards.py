#!/usr/bin/env python3
"""
File: tools/check_guards.py
Author: Amey Thakur
GitHub: https://github.com/Amey-Thakur
Repository: https://github.com/Amey-Thakur/AI-ENGINEERING
License: MIT

Description:
Proves that the checks can fail.

Every guarantee this course makes is a program rather than a promise, which is
the right design and is also the whole risk. A check that passes tells you
nothing on its own: it reports the same green whether the thing it watches is
sound or whether the check stopped watching. A guard that silently inspects
the wrong file, or whose pattern no longer matches anything, reports a clean
run forever and is worse than having no guard at all, because the green is
believed.

That is not a hypothetical. A verifier elsewhere in this author's work decided
whether a generated file was current by hashing a list of declared inputs, and
the list had drifted until it no longer named the two files whose contents
were printed on the artifact's cover. It passed, happily, while shipping the
wrong numbers, for exactly as long as nobody tested it.

So this runs each check twice over a throwaway copy of the repository. Once on
the copy as it stands, where it must pass, and once after one specific, named
defect has been introduced, where it must fail. A check that passes both times
has stopped watching, and that is reported as a failure here even though every
other check in the repository is green.

Nothing is written to your working copy. The defects are applied inside a
temporary directory that is removed afterwards, and the file each one touches
is restored before the next case runs.

Usage:
    python tools/check_guards.py            prove every check can fail
    python tools/check_guards.py --keep     leave the temporary copy in place
"""

from __future__ import annotations

import argparse
import io
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

#: One small, fast lesson stands in for the fifty. The checks that accept a
#: selector are narrowed to it, because running the whole book twice for
#: every case would turn a half minute into a quarter of an hour and nobody
#: would run this.
VICTIM = "phases/00-your-machine/03-your-first-program"

#: Copying 6 MB is cheap. Copying the history, the built site and the
#: scratch directories the lessons write into is not, and none of it is read
#: by any check.
SKIP = shutil.ignore_patterns(".git", "_site", "docs", ".work", "__pycache__",
                              "*.pyc", ".venv", "node_modules")


class Defect:
    """One named way of breaking the thing a check is supposed to watch."""

    def __init__(self, name, command, path, wound, because):
        self.name = name            # the guarantee, in the words the README uses
        self.command = command      # argv after the interpreter
        self.path = path            # the file the defect edits, relative to root
        self.wound = wound          # text -> text, raises if its anchor is gone
        self.because = because      # what the defect is, for the report


def digit_up(text: str) -> str:
    """Nudge the first digit, so shown output stops matching real output."""
    match = re.search(r"<!-- output: [\w./-]+ -->\r?\n```[\w]*\r?\n(.*?)```",
                      text, re.DOTALL)
    if not match:
        raise SystemExit(f"check_guards: no output block in {VICTIM}")
    body = match.group(1)
    found = re.search(r"\d", body)
    if not found:
        raise SystemExit("check_guards: the output block carries no digit")
    spoiled = body[:found.start()] + str((int(found.group()) + 1) % 10) \
        + body[found.end():]
    return text.replace(body, spoiled, 1)


def after_shebang(line: str):
    """Put a line of Python at the top of a solution, below any shebang."""
    def wound(text: str) -> str:
        lines = text.splitlines(keepends=True)
        at = 1 if lines and lines[0].startswith("#!") else 0
        return "".join(lines[:at] + [line + "\n"] + lines[at:])
    return wound


def append(line: str):
    def wound(text: str) -> str:
        return text.rstrip("\n") + "\n" + line + "\n"
    return wound


def reversion(text: str) -> str:
    """Put a version in CITATION.cff that the changelog has never heard of.

    An earlier version of this defect named the release it was written
    against, so the first bump after it removed the anchor and the whole
    meta-guard refused to run. A test that breaks on every release is a test
    somebody deletes. This one reads whatever version is there.
    """
    found = re.search(r'(?m)^version:\s*"([\d.]+)"\s*$', text)
    if not found:
        raise SystemExit("check_guards: CITATION.cff has no version line")
    return text[:found.start(1)] + "9.9.9" + text[found.end(1):]


def swap(before: str, after: str):
    def wound(text: str) -> str:
        if before not in text:
            raise SystemExit(f"check_guards: {before!r} is no longer there")
        return text.replace(before, after, 1)
    return wound


DEFECTS = [
    Defect(
        "every lesson runs",
        ["tools/run_lessons.py", VICTIM],
        f"{VICTIM}/solve.py",
        append("raise RuntimeError('injected by check_guards')"),
        "the solution raises",
    ),
    Defect(
        "every number shown is the number the code prints",
        ["tools/check_output.py", VICTIM],
        f"{VICTIM}/README.md",
        digit_up,
        "one digit of the shown output is changed",
    ),
    Defect(
        "nothing outside the standard library",
        ["tools/check_imports.py"],
        f"{VICTIM}/solve.py",
        after_shebang("import numpy"),
        "a solution imports numpy",
    ),
    Defect(
        "the same output on every run",
        ["tools/check_determinism.py", VICTIM],
        f"{VICTIM}/solve.py",
        append("print(hash('ai engineering') % 97)"),
        "a solution prints something the hash seed decides",
    ),
    Defect(
        "the glossary still points at the course",
        ["tools/check_glossary.py"],
        "GLOSSARY.md",
        swap("phases/00-your-machine/01-the-terminal/",
             "phases/00-your-machine/01-a-lesson-that-is-not-there/"),
        "a glossary row points at a lesson that does not exist",
    ),
    Defect(
        "every link resolves",
        ["tools/check_links.py"],
        "README.md",
        swap("(CURRICULUM.md)", "(CURRICULUM-THAT-IS-NOT-THERE.md)"),
        "the front page links to a file that is not there",
    ),
    Defect(
        "the changelog, the tags and the version agree",
        ["tools/check_changelog.py"],
        "CITATION.cff",
        reversion,
        "the citation claims a version the changelog has never heard of",
    ),
    Defect(
        "the site publishes the code the lesson contains",
        ["tools/check_docs_code.py"],
        "tools/build_docs.py",
        swap('    return "".join(chunk if i % 2 else LINK.sub(fix, chunk)\n'
             '                   for i, chunk in enumerate(FENCED.split(text)))',
             "    return LINK.sub(fix, text)"),
        "the link rewrite is let back into fenced code",
    ),
    Defect(
        "the curriculum matches the lessons",
        ["tools/build_curriculum.py", "--check"],
        "CURRICULUM.md",
        swap("**[1. The terminal]", "**[1. The terminal, renamed]"),
        "a lesson is titled differently from the lesson itself",
    ),
]


def run(copy: Path, command: list[str]) -> int:
    """A check, inside the copy, with its own output swallowed."""
    return subprocess.run(
        [sys.executable, *command], cwd=copy,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    ).returncode


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Prove that each check can fail.")
    parser.add_argument("--keep", action="store_true",
                        help="leave the temporary copy for inspection")
    arguments = parser.parse_args()

    holder = Path(tempfile.mkdtemp(prefix="ai-engineering-guards-"))
    copy = holder / "repo"
    shutil.copytree(ROOT, copy, ignore=SKIP)
    print(f"  a copy of the repository is at {copy}")
    print(f"  the lesson standing in for the fifty is {VICTIM}")
    print()

    width = max(len(d.name) for d in DEFECTS)
    broken: list[str] = []

    try:
        for defect in DEFECTS:
            target = copy / defect.path
            original = io.open(target, encoding="utf-8", newline="").read()

            clean = run(copy, defect.command)
            io.open(target, "w", encoding="utf-8", newline="").write(
                defect.wound(original))
            try:
                wounded = run(copy, defect.command)
            finally:
                io.open(target, "w", encoding="utf-8", newline="").write(
                    original)

            if clean != 0:
                verdict = "FAIL  it does not pass on an unbroken copy"
                broken.append(defect.name)
            elif wounded == 0:
                verdict = "FAIL  it passed while " + defect.because
                broken.append(defect.name)
            else:
                verdict = "ok    fails when " + defect.because

            print(f"  {defect.name:<{width}}   {verdict}")
    finally:
        if arguments.keep:
            print(f"\n  kept: {copy}")
        else:
            shutil.rmtree(holder, ignore_errors=True)

    print()
    if broken:
        print(f"{len(broken)} of {len(DEFECTS)} checks are not watching "
              f"what they claim to watch:")
        for name in broken:
            print(f"  {name}")
        return 1
    print(f"all {len(DEFECTS)} checks pass on a sound copy and fail on a "
          f"broken one")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
