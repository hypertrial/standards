# Environments standard

**Hypertrial Standards · v1.0.0**

This standard fixes how a repository declares the platforms, tools, dependencies and external services its checks need, and keeps credentials and generated files out of tracked source. It applies to local development environments and hosted CI.

## Applicability

**MUST** indicates a requirement within scope. **SHOULD** indicates the default, with a documented reason for any deviation. **MAY** indicates an option.

- The rules apply to every environment in which a required check runs.
- Hosted-only prerequisites are listed under [continuous integration](continuous-integration.md#hosted-only-prerequisites).

## Declared platforms, shell and tool versions

- The project MUST declare its supported platforms, shell and toolchain versions in its README or agent instructions.
- The project MUST document the setup commands and MUST create the declared environment from a clean checkout.
- When a platform, dependency or interpreter version changes, the affected checks MUST be rerun in a clean environment before their results are reused.

## Dependency pinning

- Every dependency that a check uses MUST be pinned to an exact version or to a lock file that the repository commits.
- A dependency update MUST be a deliberate change that names the new version. If it affects a check, the affected evidence MUST be invalidated under [evidence records](evidence-records.md#invalidation).

## Secrets and generated files

- Credentials, tokens and private keys MUST NOT appear in tracked source, fixtures or logs.
- Generated output MUST be kept out of tracked source, as [repository layout](repository-layout.md#categories) requires.
- The repository MUST record each environment-dependent assumption that its checks rely on.

## Services and credentials

- The README MUST list each required external service and credential by name and say how to obtain it. It MUST NOT contain the value.
- A required check that needs an absent service or credential MUST record the result `not run` and fail its gate. It MUST NOT be skipped silently.

## Terms

| Term | Definition |
| --- | --- |
| **declared platform** | An operating system, architecture, shell or toolchain version that the project documents as supported. |
| **dependency pin** | An exact version or a committed lock file that fixes a dependency used by a check. |
| **service credential** | A secret or access grant that an external service requires, identified by name and never stored in tracked source. |
| **environment-dependent assumption** | A statement that a result holds only for a stated platform, tool version, service or configuration. |

## Acceptance checks

1. Read the README. Confirm it lists the platforms, shell, tool versions, setup commands and services.
2. In a fresh clone, run `make setup` and then `make ci`, using only the documented steps. Confirm both succeed.
3. Search tracked files for credentials and private keys, for example with `git grep`. Confirm none are found.
4. For each dependency that a check uses, confirm an exact pin or a committed lock file exists.
5. In a fixture, remove a required credential. Confirm the required check fails rather than being skipped.
