<!--
File: TROUBLESHOOTING.md
Purpose: Answer the failures a learner actually meets, in the words they see.
Description: Keyed by what is on the screen rather than by topic, because
  somebody stuck does not yet know which topic they are in. Every message
  quoted here was produced by running the thing that produces it, and every
  claim about what the course guarantees names the program that proves it.
License: MIT
Author: Amey Thakur (https://github.com/Amey-Thakur)
-->

# When something goes wrong

Nothing here is your fault. Each heading is what you see; underneath is why it
happens and what to do. If none of them match, the course would rather hear
about it than have you give up: [open an
issue](https://github.com/Amey-Thakur/AI-ENGINEERING/issues).

<br>

## `Python was not found; run without arguments to install from the Microsoft Store`

On Windows, `python` and `python3` are shortcuts that open the Microsoft Store.
They are installed by Windows itself, they sit ahead of the real interpreter in
the path, and **they fire even when Python is already installed**. The message
is the whole output, nothing runs, and nothing is wrong with your machine.

Use `py`, the Python launcher. It looks the interpreter up in the registry
rather than walking the path, so it finds the one the shortcut was standing in
front of:

```bash
py tools/run_lessons.py phases/00-your-machine/01-the-terminal
```

Everywhere this course writes `python`, `py` does the same thing on Windows.
`py --list` names every interpreter it can see, which is also the quickest way
to prove you had one all along. To get the plain word back instead, turn the
shortcut off in **Settings > Apps > Advanced app settings > App execution
aliases**.

<br>

## The check says `PASS` and you have not written anything yet

`run_lessons.py` is how the course checks itself, not how you check yourself.
It runs `solve.py`, the worked solution, and `solve.py` writes its output into
the lesson's `.work` folder. `check.py` marks whatever is in `.work`, so after
that it passes, and it is telling the truth: the solution does work.

To mark your own attempt, delete the folder first and produce the file
yourself:

```bash
rm -rf phases/01-teach-it-to-tell-two-things-apart/01-words-into-numbers/.work
```

```powershell
Remove-Item -Recurse -Force phases\01-teach-it-to-tell-two-things-apart\01-words-into-numbers\.work
```

`.work` is ignored by git, so there is nothing in it you can lose.

<br>

## `FAIL` names a file you have never heard of

```text
FAIL  there is no .work/counts.tsv
      write one row per word: the word, its count in questions, its count in statements, separated by tabs
```

The first line is what is wrong. The line under it is what to do about it.
Every check in this course is written to that shape, so when one fails the
remedy is already on the screen, and `.work/` is where your answer belongs.

<br>

## Starting a lesson again

Delete the lesson's `.work` folder, as above. There is no other state to
clear: no database, no cache, no account, and every file any lesson writes,
the practice git repository and the virtual environment in phase 0 included,
is created inside that one folder.

The single exception is deliberate, and it is yours rather than the course's.
[Lesson 5](phases/00-your-machine/05-git-and-your-copy/) asks you to tell git
who you are with `git config --global`, which writes to your own git settings
and not to this repository. If you already have an identity set there, you
already did that step and can skip it: running it again overwrites the name
and address on every commit you make afterwards, in every project on the
machine.

<br>

## Running a check from somewhere other than the repository

That works, by design. Give it the path and it finds its own lesson:

```bash
python /wherever/AI-ENGINEERING/phases/00-your-machine/01-the-terminal/check.py
```

<br>

## Your number differs from the number in the lesson

Almost always in the last digit, and almost always fine. Here is exactly what
is proved, and where, so you can tell a difference that matters from one that
does not.

Every push to `main`, every pull request, and once a night whether anybody has
touched it or not, the whole course runs on **Linux, macOS and Windows**: all
fifty lessons, each one's `solve.py` run and its `check.py` passed on all
three, with the network closed throughout. The output blocks printed in the
lesson pages are a narrower claim: each is compared against what the code
really prints, on Linux alone, by [`check_output.py`](tools/check_output.py).
A figure quoted inside a sentence rather than inside one of those blocks is
not compared by a program.

Most of the arithmetic here is identical on every machine. `math.sqrt` is
correctly rounded by the IEEE-754 standard, so it cannot differ. `math.exp`,
`math.log`, `math.lgamma` and `math.sin`, all four of which these lessons use,
are handed to the platform's own C library, which is allowed to round the
final bit differently on Windows and macOS than on Linux. A printed value that
passes through either can therefore end in a different last digit from the one
in the text.

That is not a failure, and the checks are built not to care. Where a check
compares a number you produced against the lesson's, it allows a margin:
`1e-4` at the tightest, more often `1e-3` or `0.02`, and `0.2` in one place,
with three checks comparing against a fraction of the value instead. A double
carries about sixteen significant digits, so even `1e-4` is some twelve orders
of magnitude wider than anything the last bit can do. Three tighter margins
exist, `1e-5`, `1e-6` and `1e-12`, and not one of them compares your figure
against a printed one: they check a calculation against itself, or against a
constant the lesson handed you. If your answer differs by more than a trailing
digit or two, it is a real difference, and the course would like to know: the
numbers here are meant to be reproducible, and a report that one is not is a
contribution.

<br>

## The check disagrees and you still think you are right

Read `solve.py`. It is in the lesson directory, it is written to be read rather
than hidden, and the lesson's own **What the solution does** section explains
why it does it that way. Reading it is not cheating.

If you then believe the check is wrong rather than your answer, that is worth
reporting too. A check too loose to notice a wrong answer is a defect in this
course, and so is one that rejects a right answer.

<br>

## Nothing above matches

[Open an issue](https://github.com/Amey-Thakur/AI-ENGINEERING/issues) with the
lesson, the command you ran and everything it printed. See
[`CONTRIBUTING.md`](.github/CONTRIBUTING.md) for what makes a report easy to
act on.
