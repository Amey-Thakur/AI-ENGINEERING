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
