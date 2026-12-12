#!/usr/bin/env python3
"""The code on the site is the code in the lesson.

`build_docs.rewrite()` repoints relative links at wherever the published site
puts the target. It used to do that to the whole page, fences included, and a
fenced block is not prose: in

    found = {"calculate": calculate, "count": count}[picked](question)

`[picked](question)` is a dict lookup applied to an argument and has exactly
the shape of a markdown link. Three lessons published

    ...[picked](https://github.com/Amey-Thakur/AI-ENGINEERING/blob/main/.../question)

which is Python that cannot run. The course promises that every lesson runs
and that the output shown is the output the code prints; both promises are
about the code a reader actually sees, and on the site that reader was
seeing something else.

Nothing caught it. `docs/` is generated at publish time and gitignored, so no
diff ever showed it, `check_links.py` resolves only links inside the
repository, and the invented URLs were external. It surfaced as three 404s on
a hand check of outbound links, and a rewrite landing on a path that happens
to exist would not even have 404ed.

Checking the built site would mean building the site. This asks the function
instead: rewrite every page the site publishes and require each fenced block
to come back exactly as it went in. The link mapping is deliberately empty,
because which URL a link lands on is not what this guards; whether a fence is
touched at all is.

    python tools/check_docs_code.py

Standard library only.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import build_docs  # noqa: E402

FENCE = re.compile(r"(?m)^```.*$[\s\S]*?^```")


def pages():
    """Every markdown file the site is built from."""
    for path in sorted(ROOT.rglob("*.md")):
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith(("docs/", "site/", ".git/")):
            continue
        yield rel, path


def main() -> int:
    checked = blocks = 0
    problems = []
    for rel, path in pages():
        text = path.read_text(encoding="utf-8")
        before = FENCE.findall(text)
        if not before:
            continue
        checked += 1
        # The page maps to itself and nothing else maps at all, so every link
        # in the prose falls through to a GitHub URL. That is the harshest
        # setting for this check: the rewrite does the most it ever does, and
        # the fences still have to come back untouched.
        after = FENCE.findall(build_docs.rewrite(text, rel, {rel: rel}))
        if len(before) != len(after):
            problems.append(f"{rel}: {len(before)} fenced block(s) in, "
                            f"{len(after)} out")
            continue
        for n, (was, now) in enumerate(zip(before, after), 1):
            blocks += 1
            if was == now:
                continue
            for a, b in zip(was.splitlines(), now.splitlines()):
                if a != b:
                    problems.append(
                        f"{rel}: block {n} was rewritten\n"
                        f"      in the lesson: {a.strip()[:88]}\n"
                        f"      on the site:   {b.strip()[:88]}")
                    break

    for p in problems:
        print(f"  FAIL  {p}")
    if problems:
        print(f"\n  {len(problems)} block(s) differ. The site would publish "
              f"code the lesson does not contain.")
        return 1
    print(f"  {blocks} fenced block(s) across {checked} page(s) survive the "
          f"link rewrite unchanged")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
