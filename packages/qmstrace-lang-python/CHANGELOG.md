# Changelog

[Unreleased]: https://github.com/Lightbridge-KS/qmstrace/compare/qmstrace-lang-python-v0.1.0...HEAD
[0.1.0]: https://github.com/Lightbridge-KS/qmstrace/releases/tag/qmstrace-lang-python-v0.1.0

## [Unreleased]

## [0.1.0] - 2026-12-21

Install this wheel alongside qmstrace 0.4.0 in the same tool environment.
It requires Python 3.13+ and a compatible host with plugin API v1.
See the [installation guide](https://github.com/Lightbridge-KS/qmstrace/blob/v0.4.0/contents/how-to/install.md).

### Added

- The `python-module` and `pytest` extractors now ship in this package. Existing
  configuration names, markers, identities, diagnostics and JUnit matching carry over.
- Extraction uses Python's standard library to parse source without importing it.
  Preserve the Python runtime version when comparing AST digests.
