# Changelog

## v1.0.0 — 2026-12-28

First stable release. From this version the SemVer rules in the [release standard](standards/release.md#semantic-versioning) apply. Breaking since v0.1.0: the standards now define general assurance terms themselves, and terminology no longer defers to an external document for them. Projects pinned to v0.1.0 must review this list before re-pinning.

- Added ten standards: [repository layout](standards/repository-layout.md), [documentation](standards/documentation.md), [environments](standards/environments.md), [version control](standards/version-control.md), [continuous integration](standards/continuous-integration.md), [release](standards/release.md), [claims and evidence](standards/claims-and-evidence.md), [reporting](standards/reporting.md), [review](standards/review.md) and [evidence records](standards/evidence-records.md).
- Released the [terminology standard](standards/terminology.md). Its precedence now points to the standards in this repository and to Bettong v2.0.0 for field and enum names.
- [Make command standard](standards/make.md): added a Terms section. Included the two previously unreleased changes: the npm example fails missing required scripts even when npm skips them, and an optional `make dev` extension is documented outside the twelve core contracts.
- Added templates for the assurance report, evidence record, release decision record and waiver.
- Added the Makefile and local tooling, including `make install-pre-push`, and a `standards.json` index attached to each GitHub Release.
- Added the release decision record for this release: [releases/v1.0.0.md](releases/v1.0.0.md).
- Defined the semantic versioning policy and the pin rule: pins name a full tag and its commit, and `v1` is never a pin.
- Rewrote the README index and the adoption snippets. The adoption snippets pin Make at v1.0.0.

## v0.1.0 — 2026-12-14

First release of the [Make command standard](standards/make.md).

- Defined twelve core targets and the default help behavior.
- Specified applicability, documented equivalents, failure propagation, evidence reuse and safe cleanup.
- Added a human adoption guide, agent instructions and an annotated npm example.
