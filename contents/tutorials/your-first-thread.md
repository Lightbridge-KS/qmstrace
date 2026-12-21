# Your first thread

!!! abstract "TL;DR"

    In fifteen minutes: take a small repo that already has code and tests, set qmstrace up in
    it, write one requirement and one design element, and link the code and the tests to them.
    You finish with one complete thread, a passing gate, and a test verdict for the
    requirement. You need Git, [uv](https://docs.astral.sh/uv/) and qmstrace with the Python
    package — [install](../how-to/install.md).

## What you will build

The product is **Tasks**, a to-do service. Its code is one module and two tests. You will add
the two documents above them, and the four links between the five items:

``` mermaid
flowchart RL
  dsn["DSN-TASK-01 · design element<br/>Title check"] -- Satisfies --> req["REQ-TASK-01 · requirement<br/>A task has a title"]
  mod["src/tasks/store.py · component"] -- Implements --> dsn
  t2["test_the_title_is_checked_… · automated test"] -- verifies --> dsn
  t1["test_a_task_with_an_empty_title_… · automated test"] -- verifies --> req
```

Each arrow is one line that you write, in the file at the arrow's tail.

The finished repo, and every output on this page, is in
[`01-first-thread`](https://github.com/Lightbridge-KS/qmstrace-examples/tree/4b4e06bfbabada659fc404e1e271a684dd25e659/01-first-thread)
of the examples repository. This page includes those files; it does not retype them.

## Get the starting code

Start in a new, empty directory. Run this block as one command in a POSIX shell.
It checks out the exact example used on this page and stops if either directory
already exists. If a step fails, start again in another empty directory.

``` sh
mkdir tasks &&
mkdir qmstrace-examples &&
git clone https://github.com/Lightbridge-KS/qmstrace-examples.git qmstrace-examples &&
git -C qmstrace-examples checkout --detach 4b4e06bfbabada659fc404e1e271a684dd25e659 &&
cp -R qmstrace-examples/01-first-thread/start/. tasks/ &&
cd tasks &&
git init
```

A product repo is a Git repository, so make this one. In a Git repository qmstrace reads only
the files that Git does not ignore. You do not need to commit.

The module refuses a task with an empty title:

``` python
--8<-- "fixtures/examples/01-first-thread/start/src/tasks/store.py"
```

## 1. Set the repo up

``` sh
qmstrace init --subject tasks --key TASK
```

``` text
--8<-- "fixtures/examples/01-first-thread/expected/1-init.txt"
```

A **subject** is a named body of requirements. In this starter, its **key** appears in
the requirement ID `REQ-TASK-01` and the design ID `DSN-TASK-01`. The module uses its
file path and the tests use their pytest node IDs. The run wrote four files:

- `qmstrace.toml` — the rules, and where each kind of item is read from. Requirements come
  from `docs/req/*-srs.md`, design elements from `docs/design/*.md`, components from
  `src/**/*.py`, automated tests from `tests/**/test_*.py`.
- `AGENTS.md` and `.agents/skills/qmstrace/SKILL.md` — the same rules, for a coding agent that
  works in this repo.
- `pyproject.toml` — one line that registers the `verifies` marker with pytest.

## 2. See what is missing

``` sh
qmstrace check
```

``` text
--8<-- "fixtures/examples/01-first-thread/expected/2-check-code-only.txt"
```

Three **gaps**. A gap is work not done yet, not an error: the module implements no design
element, and each test verifies nothing. Every line ends with `Fix:`, the next move. The exit
code is `0`, because gaps fail only the gate, `qmstrace check --strict`.

There is nothing to point the code at yet. Write that first.

## 3. Write the requirement

Create `docs/req/tasks-srs.md`:

``` markdown
--8<-- "fixtures/examples/01-first-thread/finished/docs/req/tasks-srs.md"
```

The heading starts with the ID, and that makes it an item. Everything under the heading is the
requirement. `Category` and `Verify-by` are the two fields this repo's rules require.

## 4. Write the design element

Create `docs/design/tasks-design.md`:

``` markdown
--8<-- "fixtures/examples/01-first-thread/finished/docs/design/tasks-design.md"
```

`Satisfies: REQ-TASK-01` is the first link. It is written here, at the downstream end: the
design element names the requirement it satisfies, and the requirement names nothing.

``` sh
qmstrace check
```

``` text
--8<-- "fixtures/examples/01-first-thread/expected/3-check-with-documents.txt"
```

Six gaps now, and that is progress: the two documents are read, and each says what it still
needs. The three new lines name real IDs, so their next moves can be copied as they stand.

## 5. Write the three links

In `src/tasks/store.py`, add the `Implements:` line to the module's docstring:

``` python
--8<-- "fixtures/examples/01-first-thread/finished/src/tasks/store.py"
```

In `tests/unit/test_store.py`, add one marker above each test:

``` python
--8<-- "fixtures/examples/01-first-thread/finished/tests/unit/test_store.py"
```

A link states a fact, so write one only where it is true. The first test fails when the title
check is removed: it verifies the requirement. The second fails when a task is stored before
it is checked: it verifies the design element.

``` sh
qmstrace check --strict
```

``` text
--8<-- "fixtures/examples/01-first-thread/expected/4-check-strict.txt"
```

No violation, no gap, exit `0`. This is the gate a commit must pass.

## 6. Follow the thread

``` sh
qmstrace thread REQ-TASK-01
```

``` text
--8<-- "fixtures/examples/01-first-thread/expected/5-thread.txt"
```

You wrote four lines, each pointing backward. qmstrace derives the forward view: from the
requirement to everything that hangs off it. *Backward* is empty because this repo has no
agreement; a project with a ledger traces each requirement to a clause of it.

## 7. Read the test results

``` sh
uv run pytest --junitxml=report.xml
qmstrace results report.xml
```

``` text
--8<-- "fixtures/examples/01-first-thread/expected/7-results.txt"
```

`REQ-TASK-01` has a verdict, `pass`, from the test that verifies it. The other test verifies
the design element, so it is listed apart and gives the requirement no verdict.

## 8. See it

``` sh
qmstrace graph REQ-TASK-01 --out trace.html
```

``` text
--8<-- "fixtures/examples/01-first-thread/expected/8-graph.txt"
```

Open `trace.html` in a browser. It is one offline file: the five items, the four links, and an
inspector that names each item's source line.

## Next

- Work through a longer list of findings: [check your work](../how-to/check-your-work.md).
- Put qmstrace in a repo of your own: [set up a repo](../how-to/set-up-a-repo.md).
- Give an item sub-sections, tables and diagrams:
  [write traced docs](../how-to/write-traced-docs.md).
- Why every link is written at its downstream end: [the chain](../explanation/the-chain.md).
- A project with an agreement and several repos: [a first look](first-look.md) reads one.
