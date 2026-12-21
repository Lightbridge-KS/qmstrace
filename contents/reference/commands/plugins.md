# plugins

!!! abstract "TL;DR"
    Inspect installed extractor packages and compatibility problems without importing handlers
    or opening a traced repository. Installation and successful discovery do not prove extraction.

```text
--8<-- "cli/golden/help-plugins.txt"
```

Use `qmstrace plugins --json` for `qmstrace.cli/2` data. The result lists distributions,
versions, declared extractor names, API majors, parser dependencies and admission problems.
An unrelated rejected provider does not block inspection or assessment. Selecting
an absent, rejected or ambiguous extractor stops assessment with exit 2.

The host includes Markdown. Python and pytest require `qmstrace-lang-python`.
C#, Razor and xUnit require `qmstrace-lang-csharp`. See
[installation](../../how-to/install.md) for installing one or both in the host environment.
