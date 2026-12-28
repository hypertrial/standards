# Applying the Hypertrial standards

## How to apply a standard

1. Find the standards that apply to the project in the [README index](README.md#standards). A standard applies when the project depends on what it governs.
2. Read the contract of each applicable standard at the full release tag the project pins. Do not work from memory or from an older copy.
3. Inspect the project README, agent instructions, Makefile, native scripts and CI definitions. Identify supported platforms and any commands that write files, contact services or require credentials.
4. Make the smallest change that meets the MUST requirements. Preserve native tools and local instructions. Record documented equivalents and exclusions separately from missing required checks.
5. In an isolated checkout with disposable data, run the standard's acceptance checks. Inspect actual exit statuses and compare source before and after validation.
6. Report the revision, the command mapping, the checks run, the results, the skips, the evidence locations and the open gaps, following [reporting](standards/reporting.md).

## Make

Read the [Make command standard](standards/make.md) before implementing or assessing an interface. The [example](examples/Makefile) illustrates one npm project; the contract applies to every toolchain.

- Map the twelve core commands to existing capabilities. Keep bare `make` safe.
- Share prerequisites, and keep source-writing actions out of validation.
- Run the [acceptance checks](standards/make.md#acceptance-checks). For the npm example, include the [missing script test](README.md#test-the-npm-example).
- An unavailable or inconclusive required check blocks its gate. Preserve the failure and escalate unresolved requirements to the maintainer.

## Evidence and claims

When a task asks for an assurance result, use the [claims and evidence](standards/claims-and-evidence.md) and [evidence records](standards/evidence-records.md) standards for the names and fields. Do not describe a result as verified without its property, artifact, evidence kind, assumptions and bounds.

## Command effects

- `make setup` creates `.venv/` and uses the network to install pinned dependencies.
- `make build` and `make verify` write `dist/`.
- `make format` rewrites files under `scripts/`.
- `make install-pre-push` changes the local git configuration so the versioned pre-push hook runs.

## Editing this repository

- Change the contract first, then reconcile the README, this guide, the example and the changelog.
- Keep existing release tags fixed. Never move a full version tag. A major alias such as `v1` moves only as the [release standard](standards/release.md#semantic-versioning) allows.
- Record each release in `releases/<tag>.md` from the decision record template.
- Run `make ci` before committing or pushing.
- Do not define a term that another standard already defines. Each term has one owning standard.
