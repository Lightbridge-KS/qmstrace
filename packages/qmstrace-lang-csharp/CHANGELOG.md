# Changelog

[Unreleased]: https://github.com/Lightbridge-KS/qmstrace/compare/qmstrace-lang-csharp-v0.1.0...HEAD
[0.1.0]: https://github.com/Lightbridge-KS/qmstrace/releases/tag/qmstrace-lang-csharp-v0.1.0

## [Unreleased]

## [0.1.0] - 2026-12-21

Install this wheel alongside qmstrace 0.4.0 in the same tool environment.
It requires Python 3.13+ and a compatible host with plugin API v1.
See the [installation guide](https://github.com/Lightbridge-KS/qmstrace/blob/v0.4.0/contents/how-to/install.md).

### Added

- The `csharp-file` and `xunit` extractors now ship in this package, including
  support for top-level statements and Razor. Existing configuration names, IDs,
  markers, digests and TRX run identities carry over.
- This plugin installs `tree-sitter>=0.26,<0.27` and `tree-sitter-c-sharp>=0.23.5,<0.24`.
