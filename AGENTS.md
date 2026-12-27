# Applying the Make and terminology standards

## Make

Read the [v0.1.0 command contract](standards/make.md) before implementing or assessing an interface. The [example](examples/Makefile) illustrates one npm project. The contract defines the behavior for every toolchain.

1. Inspect the project README, local agent instructions, Makefile, native scripts and CI definitions. Identify supported platforms and any commands that write files, contact services or require credentials.
2. Map the twelve commands to existing capabilities. Preserve native tools and local instructions. Record documented equivalents and exclusions separately from missing required checks. Record documented extensions such as `dev`, `run` or `serve` separately from the twelve.
3. When asked to implement the interface, add the smallest adapters that provide the missing behavior. Keep bare `make` safe. Share prerequisites and keep source-writing actions out of validation.
4. In an isolated checkout, exercise the [acceptance checks](standards/make.md#acceptance-checks). Confirm the claim evaluated by `verify`, inspect actual exit statuses and compare source before and after validation. Use disposable fixtures for failure and cleanup tests. For the npm example, include the [missing script test](README.md#test-the-npm-example).
5. Report the revision, command mapping, checks run, results, skips, evidence locations and open gaps. An unavailable or inconclusive required check blocks its gate. Preserve the failure and escalate unresolved requirements to the maintainer.

## Terminology

For data investigations, use the canonical words of the [terminology standard](standards/terminology.md) in reports, documents and new code identifiers. Leave frozen artifacts unchanged.

## Editing this repository

When editing this repository, change the contract first and reconcile the README, this guide, example and changelog. Keep existing release tags fixed.
