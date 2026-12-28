# Version control standard

**Hypertrial Standards · v1.0.0**

This standard fixes how a repository keeps its default branch passing, identifies the revision under review, keeps release tags immutable and ties evidence to the revision it describes. It applies to every repository that records evidence or publishes releases.

## Applicability

**MUST** indicates a requirement within scope. **SHOULD** indicates the default, with a documented reason for any deviation. **MAY** indicates an option.

- The rules apply to the native version control system of the repository. Examples below use Git.
- Revisions are named by their full commit identifier in every record.

## Default branch health

- The default branch MUST pass `make ci` at every revision that is tagged or proposed as a release candidate.
- A failing default branch SHOULD be restored to passing, by a fix or a revert, before other changes merge.

## Commit content and messages

- A commit MUST NOT contain credentials, or generated output that the repository does not declare as tracked.
- A commit message SHOULD state the change and any evidence that it invalidates.

## Identifying the revision under review

- Every verification claim, evidence record and release decision MUST name its candidate revision by full commit identifier.
- For a working tree, the record MUST name the baseline revision and a fingerprint of each changed evidence-bearing file.
- Evidence from an earlier revision MUST NOT be presented as applying to a later one.

## Tags are immutable

- An immutable tag, of the form `vMAJOR.MINOR.PATCH`, MUST NOT be moved, deleted or re-pointed after it is published.
- A major alias such as `v1` MAY move, but only to the newest release in its major line.
- A release tag MUST point to a revision that passed `make ci`.

## Changes that invalidate evidence

- A change to contracts, code, dependencies or checks that are covered by retained evidence MUST be reviewed for the evidence it invalidates. The review MAY be recorded in the commit message.
- Each affected evidence record MUST be invalidated or rerun before its result is reused, as [evidence records](evidence-records.md#invalidation) requires.

## Terms

| Term | Definition |
| --- | --- |
| **candidate revision** | The full commit identifier of the revision that gates, claims and decisions are evaluated against. |
| **baseline revision** | The revision against which a change is compared when selecting affected checks or fingerprinting a working tree. |
| **immutable tag** | A published release tag of full version form that is never moved, deleted or re-pointed. |
| **invalidating change** | A change that stops one or more evidence records from matching their artifact revision, contract, dependency, configuration or tool versions. |

## Acceptance checks

1. Resolve the tag `v1.0.0` and compare the commit it points to with the revision recorded in its release decision record. They must match, and the tag must not appear to have been moved.
2. Run `make ci` on the latest commit of the default branch. Confirm it exits zero.
3. Search the repository history for committed credentials and undeclared generated output. Confirm none are found.
4. In a fixture, change a dependency. Confirm each evidence record citing the old revision is marked invalid.
5. Inspect the release process for any step that moves or deletes a full version tag. Confirm none exists.
