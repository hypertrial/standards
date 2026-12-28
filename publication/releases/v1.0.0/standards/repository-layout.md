# Repository layout standard

**Hypertrial Standards · v1.0.0**

This standard fixes where a repository's entry points, source, tests, configuration and generated output live, and how published routes stay stable. It applies to every Hypertrial repository, so that a reader or agent can find the contract and the validation entry points without prior context.

## Applicability

**MUST** indicates a requirement within scope. **SHOULD** indicates the default, with a documented reason for any deviation. **MAY** indicates an option.

- The rules apply to the root of every repository and to every directory that holds tracked source or published material.
- A project MAY add directories. Each one MUST fall under a category below.

## Required root files

- The repository MUST provide a root `README.md` that states its purpose, installation, commands, contracts, evidence location and contribution instructions.
- The repository MUST provide root agent instructions in `AGENTS.md` that locate the project's contract and its validation entry points.
- A repository that declares Make commands MUST provide a root `Makefile`, or document a [documented equivalent](make.md#terms) for it.

## Categories

Every top-level directory and every published file MUST fall in one of these categories:

- Source: code and scripts that build, check or read the artifact.
- Tests: checks and fixtures that exercise source.
- Configuration: files that control tools, environments or builds.
- Documentation: files that people or agents read, including standards, templates and release decision records.
- Generated output: files that a command produces from the other categories.
- Generated output MUST be kept in documented directories that hold no source. Generated output that `make clean` may remove MUST be a documented [disposable output](make.md#terms).
- Cleanup and packaging MUST NOT remove source, tests, configuration, documentation, user data or retained evidence. [Make](make.md#execution-and-results) governs `make clean`.

## Stable paths for published material

- A published path, URL or release asset that other documents or repositories cite MUST NOT move or change meaning without a redirect or a changelog entry that names the old and new paths.
- The README MUST list the published paths that other repositories depend on.

## Terms

| Term | Definition |
| --- | --- |
| **tracked source** | Files under version control that a build, check or reader needs to reproduce the artifact. |
| **generated output** | Files that a command produces from tracked source and that the repository does not treat as source. |
| **stable route** | A published path, URL or release asset that other documents or repositories cite. |
| **root entry point** | A file at the repository root, such as the README or agent instructions, through which a reader finds the contract and the validation commands. |

## Acceptance checks

1. From a fresh clone, find the contract and the validation commands using only `README.md` and `AGENTS.md`, following no more than two links.
2. List each top-level directory. Confirm it falls in one of the five categories, and that each generated output path appears in the documentation.
3. In a fixture with user files, run `make clean`. Confirm tracked source and user files are unchanged.
4. Move a stable route in a fixture. Confirm the change includes a redirect or a changelog entry naming the old and new paths.
5. Confirm the root contains a `Makefile`, or a documented equivalent in `AGENTS.md`.
