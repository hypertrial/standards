# Hypertrial Standards

**Hypertrial Standards · v1.0.0** · [Agent guide](AGENTS.md) · [Changes](CHANGELOG.md) · [Release decision](releases/v1.0.0.md) · [Annotated Makefile](examples/Makefile)

Hypertrial Standards are the canonical engineering standards for Hypertrial repositories and the AI agents that work in them. Each standard is a short contract with MUST, SHOULD and MAY requirements, a glossary of its terms and acceptance checks that a person or agent can run. A repository adopts the standards by pinning a release tag and claiming only the standards it follows.

## Standards

| Standard | Purpose |
| --- | --- |
| [Make command standard](standards/make.md) | The twelve core Make targets, optional extensions and failure rules. |
| [Terminology standard](standards/terminology.md) | One canonical word for each concept in a data investigation, and how terms take precedence. |
| [Repository layout](standards/repository-layout.md) | Root files, the five directory categories, and stable published paths. |
| [Documentation](standards/documentation.md) | Contents of the README and agent instructions, canonical pages, owners and reopening. |
| [Environments](standards/environments.md) | Declared platforms and tools, dependency pins, credentials and generated files. |
| [Version control](standards/version-control.md) | Default branch health, the candidate revision, immutable tags and invalidating changes. |
| [Continuous integration](standards/continuous-integration.md) | Gates on the candidate revision, local and hosted parity, and failure on missing checks. |
| [Release](standards/release.md) | Semantic versioning, upstream pins, release decision records, deployment and rollback. |
| [Claims and evidence](standards/claims-and-evidence.md) | Verification claims, evidence kinds, check results, requirement status and counterexamples. |
| [Reporting](standards/reporting.md) | Rules for reporting assurance results, common confusions and defaults for vague requests. |
| [Review](standards/review.md) | Independent review, review records, material fixes and unresolved disagreement. |
| [Evidence records](standards/evidence-records.md) | What an evidence record binds to, reuse, invalidation and waivers. |

## Which command should I run?

| I want to… | Run |
| --- | --- |
| See the prerequisites, commands and side effects | `make` or `make help` |
| Prepare the environment | `make setup` |
| Produce the main artifact | `make build` |
| Run the usual tests | `make test` |
| Inspect style, formatting or types | `make lint`, `make format-check`, `make typecheck` |
| Apply formatting to source files | `make format` |
| Get routine feedback on a change | `make check` |
| Evaluate the project's stated claims | `make verify` |
| Run the combined automated checks | `make ci` |
| Remove disposable build outputs | `make clean` |
| Run or watch the project locally while developing, if the project provides it | `make dev` |

For example, a package can pass every unit test and still omit a file from its distribution. Use `test` to exercise the code, `check` to run routine quality checks as well, and `verify` to exercise a claim such as “a consumer can import the built package.” Use `ci` to combine those checks with the build.

## Adopt the standards

1. List the commands that already run locally and in CI. Map each applicable target to its native command. Record missing checks separately from capabilities outside the project's scope.
2. Add a root Makefile or document the equivalent interface and why it fits the project. Adapt the [example](examples/Makefile) to the project's own tools. This repository contains documentation and an example, so run project commands in the adopting repository.
3. Document prerequisites, side effects and the claims that `verify` checks. Run the [acceptance checks](standards/make.md#acceptance-checks) in a disposable checkout.
4. Add the following references to your existing instructions. Pin the full release tag and the commit it resolves to. Include links to any project-specific exceptions.

**For the project README**

```markdown
We follow [Hypertrial Make v1.0.0](https://github.com/hypertrial/standards/blob/v1.0.0/standards/make.md).
Run `make help` for this project's commands and prerequisites.
```

**For the project's AGENTS.md**

```markdown
Follow [Hypertrial Make v1.0.0](https://github.com/hypertrial/standards/blob/v1.0.0/standards/make.md).
Read the local command mapping before running checks. Report required
checks that failed, could not run or gave inconclusive results.
```

Adjust the help instruction if your project uses an equivalent interface. Add other standards to these references only when the project follows them.

### Test the npm example

The example uses `npm run --if-present=false` so a missing script always fails, even when npm is configured to skip it. In a disposable project where `make ci` passes, set `if-present=true` in `.npmrc` and remove the `lint` script from `package.json`. Run `make lint`, `make check` and `make ci` separately. Each must exit nonzero and identify the missing script.

## Releases

- Versions follow [semantic versioning](standards/release.md#semantic-versioning). A project claims only the standards it follows.
- Adding a new standard is a minor release. Adding or tightening a requirement, or removing or renaming a target or term, is a major release. A patch only clarifies wording without changing what any requirement means.
- Pin a full `vMAJOR.MINOR.PATCH` tag and the commit it resolves to, such as `v1.0.0`. `v1` is a moving alias for browsing, never a pin.
- Each GitHub Release attaches `standards.json`, a machine-readable index of the standards in that release.
- Each release is recorded in `releases/<tag>.md`. Read the [changelog](CHANGELOG.md) before updating a pin.

## Conformance

This repository follows its own standards.

- **Owner:** Hypertrial Labs. Maintainer Matt Faltyn, for every document in this repository.
- **Environment:** macOS or Linux, POSIX `sh`, GNU Make 3.81 or later, Python 3.12 or later. Node.js and npm are required by `make verify` only. ruff and mypy are pinned in `requirements-dev.txt`.
- **Gate:** no hosted CI. `make ci` plus the versioned pre-push hook is the gate. The hook refuses to run on a dirty tree.
- **What `make verify` claims:** documents are structurally valid and internally linked; the index build is deterministic; the annotated example Makefile behaves as documented.
- **Published paths:** `standards/<id>.md`, `templates/`, `examples/Makefile`, and the release asset `standards.json`, built to `dist/standards.json`.
- **Evidence:** release decision records in `releases/<tag>.md`.
- **Layout:** `standards/`, `templates/` and `releases/` hold documentation. `examples/` and `scripts/` hold source. `dist/` holds generated output.

## Downstream

The Hypertrial handbook repository (`hypertrial/handbook`) is a glossary derived from these standards. It is downstream of this repository. When it conflicts with a standard, the standard wins.

## Work on this repository

- `make help` lists the commands and their side effects.
- `make setup` prepares the environment.
- `make ci` runs the full gate. Run it before pushing.
- `make install-pre-push` installs the versioned pre-push hook.

Editing rules for this repository are in [AGENTS.md](AGENTS.md).

Released under the [MIT license](LICENSE).

## Static website

Choose All standards to browse by topic or expand a topic in the sidebar. With JavaScript enabled, the sidebar highlights All standards while you read the topic index. Open Foundations for Terminology. Each standard links to its topic and edition below the title. Previous and next links follow the sidebar order within the selected edition. Under Reference, choose Resources for templates, examples and the machine-readable index. On this page lists each section heading in reading order. Use the same menu in the toolbar on smaller screens. These links work without JavaScript. Select Search or press `/` to search the current edition. Choose All Resources to include the latest Standards, Handbook and Anki indexes. The dialog loads indexes on demand and lets you retry a failed request without retyping the query. Follow the [browser checks](publication/README.md) to test navigation and search recovery in the generated site.

The public website renders the approved release snapshot in `publication/releases/`. The version manifest pins each file and the published index checksum. Run `make setup` once, then `make site-build` to write the static site to `dist/site/`. `make site-test` builds in temporary directories and checks its release inventory, routes, headings, links and reproducibility. Both use the pinned renderer in `requirements-dev.txt`. The existing `make build` still writes `dist/standards.json`. To publish a new edition, add a verified release snapshot and update the selected version and manifest through a reviewed change. Do not edit past snapshots.
