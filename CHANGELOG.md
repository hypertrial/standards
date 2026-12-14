# Changelog

## Unreleased

- Fixed the npm example so missing required scripts fail their Make targets and dependent checks even when npm has `if-present=true` configured.

## v0.1.0 — 2026-12-14

First release of the [Make command standard](standards/make.md).

- Defined twelve core targets and the default help behavior.
- Specified applicability, documented equivalents, failure propagation, evidence reuse and safe cleanup.
- Added a human adoption guide, agent instructions and an annotated npm example.
