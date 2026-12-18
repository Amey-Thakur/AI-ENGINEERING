# Changelog

Every released version of this course, newest first. The course material and
the programs that check it are versioned together, because a guarantee is only
worth the version of the checker that enforced it.

Each heading is a git tag. [`check_changelog.py`](tools/check_changelog.py)
resolves them against the repository on every change, so a release cannot be
cut without a note here and a note cannot invent a version that was never
tagged. The full notes for each release, with the reasoning behind it, are on
the [releases page](https://github.com/Amey-Thakur/AI-ENGINEERING/releases).

<br>

## v1.3.4

**A learner on Windows can have Python installed, type the first command in
the README, and be told they do not have Python.** Windows ships shortcuts
named `python` and `python3` that open the Microsoft Store, and they sit ahead
of a real interpreter on the path. The whole output is one line:

```text
Python was not found; run without arguments to install from the Microsoft Store, or disable this shortcut from Settings > Apps > Advanced app settings > App execution aliases.
```

No check in this repository could ever have caught that. The Windows runner
image already carries a real interpreter ahead of the shortcut on the path, so
the job never meets it, so the course goes on passing on all three operating
systems while a reader on the most common desktop in the world is stopped at
the third line of the front page. It is a failure of documentation, and the
fix is documentation.

[`TROUBLESHOOTING.md`](TROUBLESHOOTING.md) is new, and is keyed by what is on
the screen rather than by topic, because somebody stuck does not yet know
which topic they are in. Every message it quotes was produced by running the
thing that produces it. It covers the shortcut above, a check that reports
`PASS` before you have written anything, how to start a lesson again, and what
a `FAIL` naming an unfamiliar file is telling you. The README links it from
**Start Here**, where a Windows reader meets the problem, and the FAQ links it
from the answer about being stuck.

**It also writes down, for the first time, what is proved on which operating
system.** The claim the course has always made is that every lesson runs and
every check passes on Linux, macOS and Windows, and that is enforced on every
push to `main`, on every pull request, and nightly. The narrower claim it had
never stated is that the output blocks printed in the lesson pages are
compared against real output on Linux alone, and that a figure quoted inside a
sentence is not compared by a program at all. `math.sqrt` is correctly rounded
by IEEE-754 and cannot differ between machines, but `math.exp`, `math.log`,
`math.lgamma` and `math.sin` are handed to the platform's C library, which may
round the last bit differently, so a printed value can end in a different
final digit on macOS or Windows. That is not a failure: where a check compares
a number you produced against the lesson's it allows a margin, `1e-4` at the
tightest and more often `1e-3` or `0.02`, which is some twelve orders of
magnitude wider than the last bit of a double. The three tighter margins in
the course compare a calculation against itself, or against a constant the
lesson gave you, and so cannot differ between machines.

**One honest exception is now recorded.** Every file the course writes lands
inside the lesson's own `.work` folder, the practice git repository and the
virtual environment in phase 0 included, so deleting that folder resets a
lesson completely. The exception is that lesson 5 asks you to set a git
identity with `git config --global`, which writes to your own git settings.
That is deliberate and correct for somebody new to git, and
`TROUBLESHOOTING.md` now flags it for the reader who already has an identity
and should skip the step rather than overwrite it.

<br>

## v1.3.3

**Every action this repository runs was behind, and GitHub had started saying
so.** Each run of the checks ended with a warning:

> Node.js 20 is deprecated. The following actions target Node.js 20 but are
> being forced to run on Node.js 24.

Being forced onto a newer runtime is not a failure, and nothing here was broken
by it. It is a notice that the pinned versions are running on borrowed time,
because the runner will not keep that bridge in place indefinitely. The pins
are now current:

| Action | Was | Now |
| :-- | :-- | :-- |
| `actions/checkout` | v4 | v7 |
| `actions/setup-python` | v5 | v7 |
| `actions/upload-artifact` | v4 | v7 |
| `actions/upload-pages-artifact` | v3 | v5 |
| `actions/deploy-pages` | v4 | v5 |
| `actions/configure-pages` | v5 | v6 |

**Three of those majors carry a breaking change, and each was checked against
this repository rather than assumed harmless.**

`actions/upload-pages-artifact` stopped including hidden files at v4, so a site
that relies on a dotfile would publish without it and no step would fail. This
one does not: the site was built here and searched, and `_site` contains no
dotfile at all. The site is assembled by MkDocs and needs no `.nojekyll`,
because an artefact deployment is served as static files and never runs Jekyll.

`actions/setup-python` removed its `pip-install` input at v7. All three uses
here pass only `python-version`.

`actions/checkout` began refusing to check out a fork's pull request under
`pull_request_target` and `workflow_run` at v7. No workflow here uses either
trigger.

**One pin is deliberately not the newest tag of its own series.**
`actions/deploy-pages@v5.0.0` was published pointing at the v3 implementation,
which answers `Found 0 artifact(s)` and fails every deployment. That is fixed
upstream: the moving `v5` tag now resolves to v5.0.1, which was confirmed by
comparing the commit each tag points at before this was pinned.

<br>

## v1.3.2

**The site was publishing Python that cannot run.** [`build_docs.py`](tools/build_docs.py)
repoints every relative link at wherever the published site puts the target, and
it was doing that to the whole page, fenced code included. In three lessons a
line of Python has exactly the shape of a markdown link:

```python
found = {"calculate": calculate, "count": count}[picked](question)
```

`[picked](question)` is a dict lookup applied to an argument, not a link. The
builder rewrote it anyway, and the published page carried

```python
found = {"calculate": calculate, "count": count}[picked](https://github.com/Amey-Thakur/AI-ENGINEERING/blob/main/.../question)
```

The lessons were [5. Measuring an agent](phases/06-tools-and-agents/05-measuring-an-agent/),
[3. The baseline you forgot](phases/07-measuring-whether-any-of-it-works/03-the-baseline-you-forgot/)
and [5. The thing you ship](phases/08-shipping-cost-latency-failure-safety/05-the-thing-you-ship/).
The lesson files themselves were always correct, which is why every lesson still
ran and every number shown still matched the number printed. Only the pages a
reader on the site was looking at were wrong.

**Nothing here could have caught it.** `docs/` is generated at publish time and
is not tracked, so no diff ever showed it. [`check_links.py`](tools/check_links.py)
resolves the links inside the repository and says so in its own output, and the
invented URLs pointed outside it. It surfaced only on a hand check of all 120
outbound links, as three 404s, and a rewrite that happened to land on a path
that does exist would not have 404ed at all.

**So there is now a program for it.** [`check_docs_code.py`](tools/check_docs_code.py)
puts every page the site is built from through the link rewrite and requires each
fenced block to come back exactly as it went in: 285 blocks across 65 pages. It
runs in CI beside the other checks, and it is registered in
[`check_guards.py`](tools/check_guards.py), which proves it the way the others
are proved, by letting the rewrite back into fenced code and failing the run if
the check still passes.

## v1.3.1

**A second list.** The course was accepted into [awesome-machine-learning](https://github.com/josephmisiti/awesome-machine-learning/blob/master/courses.md) on 30 November 2026, under Machine-Learning / Data Mining ([josephmisiti/awesome-machine-learning#1478](https://github.com/josephmisiti/awesome-machine-learning/pull/1478)).

That list carries a note at the top of its README, there since April 2026: too many
pull requests were being generated by language models for the queue to stay
reviewable, so the maintainer now asks a contributor to email him and confirm they
are a person. The entry was merged the same day that email was sent.

**Where It Is Listed is a table now.** Two listings rather than one, each with its
section and the date it was accepted, and the paragraph saying what a listing does
not mean is kept: that somebody outside this repository read the entry and judged
it a free course, and nothing more. The course itself is unchanged in this release.

## v1.3.0

**Checks that are checked.** Each guarantee in this repository is a program
rather than a promise, which is the right design and has one hole in it: a
check that has quietly stopped watching reports exactly the same green as a
check that is working. [`check_guards.py`](tools/check_guards.py) closes it. It
runs every other check twice over a throwaway copy of the repository, once as
it stands, where it must pass, and once with one named defect introduced, where
it must fail. A check that passes both times is reported as broken even when
nothing else in the repository is.

**The slow checks can be narrowed.** `check_output.py` was the one checker that
always ran the whole book, which is a nine minute wait for somebody who has
edited one page. It now takes the same selector `run_lessons.py` and
`check_determinism.py` already took, and says plainly when it has skipped the
front page excerpts rather than reporting a pass it did not check.

**The contract was wrong.** `CONTRIBUTING.md` told contributors to run five
checks before opening a pull request while the workflow ran eight, so anyone
following it failed on two they were never told about. It now lists all eight,
says which are slow, and says to use a selector while working.

**How to mark your own work is written down.** Forty-seven of the fifty lesson
pages never named `check.py`, and the front page described the file without
showing the command, so the one program whose whole job is to mark a reader's
attempt had no stated way to run it. It is in [Start Here](README.md#start-here)
and in the [FAQ](FAQ.md) now.

**Counts in prose are gone.** Five files said "five guarantees" while the table
listed six and the workflow ran seven. Rather than renumber them and leave the
same trap, the numbers are removed: a count in one file that has to agree with
a list in another is a thing that rots silently, and this one had.

<br>

## v1.2.0

**Listed in free-programming-books.** The course is in the
[Artificial Intelligence section](https://github.com/EbookFoundation/free-programming-books/blob/main/courses/free-courses-en.md#artificial-intelligence)
of the Free Ebook Foundation's course list, accepted on 21 November 2026. Every
entry on that list is read by a maintainer before it is merged, which is the
only reason it is recorded here: it is not a badge anybody can award
themselves. The README carries the listing, the link and a screenshot, and
says plainly what the listing does not mean.

<br>

## v1.1.0

**A record anyone can verify.** The record of completion is redrawn, and
`verify_certificate.py` recomputes its credential from the file or from fields
typed off a photograph. One flag checks out the commit on the record and runs
the whole course. [VERIFY.md](VERIFY.md) sets out every route and states what
the credential cannot prove.

**One result in full.** The front page shows a complete result from phase 9 as
the program prints it, marked as an excerpt, and the build fails if it stops
being a verbatim slice of that lesson's output.

**Figures outside a lesson are checked too.** `check_output.py` only read
lesson pages, so a number quoted on the front page was unguarded. It is not any
more.

**Every link is checked.** `check_links.py` resolves every relative path and
heading anchor across all 69 pages using GitHub's own anchor rules. It
deliberately does not fetch external URLs, because the course promises to run
with the network closed and a guard that fails when somebody else's server is
down teaches readers to ignore it.

**A machine to borrow.** A devcontainer, so the first lesson runs in a browser
tab for a reader who cannot install Python. It weakens nothing: every lesson
still imports only the standard library, checked on every change.

<br>

## v1.0.0

**The course is complete.** Fifty lessons across ten phases, from opening a
terminal to writing a transformer block and proving its gradients by hand.
Nothing is installed at any point: no account, no API key, no GPU, no paid
service, and no network access while a lesson runs.

One system is built the whole way through. It starts as a rule that tells a
question from a statement and ends as something with tools, a retrieval index,
a cost meter, an access boundary and a release sheet, with a transformer block
built beside it.

The guarantees shipped as programs from the first release: every lesson runs on
Linux, macOS and Windows, every number shown is the number the code prints,
nothing outside the standard library is imported anywhere, the network is
closed while lessons run, and every solution prints the same thing under
different hash seeds.
