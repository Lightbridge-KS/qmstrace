# qmstrace

!!! abstract "TL;DR"

    qmstrace keeps the traceability of a software project — from the agreement, through
    requirements and design, to code and tests — in the repositories where that work is already
    done, so that an auditor's questions are answered by a query instead of by assembly. It is a
    command-line tool. It reads a repo, follows its threads, checks it, and shows the impact
    of changing several items. It also attributes pytest report results to requirements.

## What it does

People and coding agents already write requirements, design notes, code and tests. qmstrace
asks for a little more precision in the same places — an ID in a requirement's heading, a line
under a design section, a marker on a test — and then:

``` mermaid
flowchart LR
  write["markers, where the work is written"] --> read["qmstrace reads them"]
  read --> judge["judges them against the project's rules"]
  judge --> answer["answers: what was read, what is wrong, what is missing"]
```

The rules are data, declared by the project in one file and printed on request — never hidden
in the tool. The standard is data too: ISO/IEC 29110 comes first.

## Where to start

| To… | Read |
|---|---|
| build one complete thread yourself, in fifteen minutes | [Your first thread](tutorials/your-first-thread.md) |
| set up an existing product repo | [Set up a repo](how-to/set-up-a-repo.md) |
| use a different checkout layout | [Use a workspace map](how-to/use-a-workspace-map.md) |
| inspect checkout selection and locations | [qmstrace paths](reference/commands/paths.md) |
| explore links and findings interactively | [Explore a trace](how-to/explore-a-trace.md) |
| read a small project with an agreement and two repos | [A first look](tutorials/first-look.md) |
| prepare a change request's impact analysis | [Write an impact list](how-to/write-an-impact-list.md) |
| interpret a pytest report against requirements | [Read test results](how-to/read-test-results.md) |
| change or retire a frozen item | [Change a frozen item](how-to/change-a-frozen-item.md) |
| review dependants of changed frozen text | [Review downstream suspects](how-to/review-suspects.md) |
| look up a command, a finding, an exit code or a configuration key | [Reference](reference/commands/status.md) |
| understand what *not pinned* and *not verified here* mean | [Around the repo](explanation/around-the-repo.md) |

This manual follows [Diátaxis](https://diataxis.fr/): tutorials teach, how-to guides reach a
goal, reference states facts, explanation gives the reasons. Every page opens with a TL;DR.

## Where it stands

Built: `qmstrace init`, `status`, `thread`, `impact`, `results`, `check`, `rules` and `graph`,
including baseline/change-request guards and downstream suspects. Ledger import, signatures
and project-wide traversal at pins remain future work.
