# Release standard

**Hypertrial Standards · v1.0.0**

This standard fixes how a repository versions its releases, pins upstream standards and dependencies, records release decisions, scopes deployments and prepares rollback. It applies to every repository that publishes a release or changes a running system.

## Applicability

**MUST** indicates a requirement within scope. **SHOULD** indicates the default, with a documented reason for any deviation. **MAY** indicates an option.

- Every published release MUST have a release decision record.
- A release with no running system, such as a documentation or library release, MUST record its deployment and rollback sections as "not applicable".

## Semantic versioning

- Releases MUST use semantic versions in the form `MAJOR.MINOR.PATCH`.
- A project claims only the standards it follows. Adding a new standard is additive and MUST increase the minor version.
- Adding or tightening a requirement in an existing standard MUST increase the major version. So does removing or renaming a target or a term.
- Any other change to what a requirement means, such as relaxing it, MUST increase the minor version.
- A patch MUST only clarify wording without changing what any requirement means.

## Pins

- A pin MUST be a full `vMAJOR.MINOR.PATCH` tag plus the commit that the tag resolves to.
- A major alias such as `v1` is a moving alias for browsing. It MUST NOT be used as a pin.
- A pin MUST be updated deliberately, and the changelog for every version crossed MUST be reviewed before the update.
- A repository MUST claim only the standards it actually follows.

## Release decision record

Every published release MUST have a release decision record. It MUST state:

- the release candidate and its candidate revision;
- the options considered;
- the required gates and their check results;
- the decision owner;
- the residual risks and their owners;
- the reopening triggers;
- the operational decision.

An operational decision is `proceed`, `hold` or `reject`, made by the decision owner from the recorded results. A passing gate does not make the decision. Gate results are governed by [continuous integration](continuous-integration.md#missing-or-inconclusive-required-checks-fail). Bounded exceptions are governed by [waivers](evidence-records.md#waivers).

## Deployment scope and health criteria

For a release that changes a running system, the release decision record MUST declare, before rollout:

- the deployment scope, such as environments, regions, tenants or traffic share;
- the health criteria, each one measurable;
- the rollback trigger;
- the responsible owner.

For a release with no running system, record these fields as "not applicable".

## Rollback

- Before a rollback runs, the team MUST establish whether it can read and preserve the current persisted data, including data written after rollout.
- A rollback MUST be rehearsed separately from the deployment.
- The operational decision and its evidence MUST be retained even when the deployment tool reports success.

## Terms

| Term | Definition |
| --- | --- |
| **release candidate** | A candidate revision proposed for release and not yet released. |
| **release decision record** | The stored record that states a release's evidence, owner, risks, reopening triggers and operational decision. |
| **operational decision** | The decision to `proceed`, `hold` or `reject` a release or deployment, taken by the decision owner. |
| **upstream pin** | A reference that fixes an upstream standard or dependency to a full release tag and its commit. |
| **breaking change** | A change after which a previously conforming consumer may stop conforming. |
| **deployment scope** | The environments, regions, tenants or traffic share a deployment covers. |
| **health criterion** | A measurable condition that a deployment must meet to continue. |
| **rollback trigger** | A measurable condition that starts a rollback. |
| **reopening trigger** | A condition named in a decision that requires the decision and its evidence to be reassessed when it occurs. |

## Acceptance checks

1. Compare the tag history with the changelog. Confirm each change that adds or tightens a requirement, or removes or renames a target or term, is in a major release. Confirm each new standard is in a minor release.
2. For each upstream pin, confirm it names a full release tag and its commit, and that the changelog covers every version crossed. Confirm no pin names a major alias.
3. Open each release decision record. Confirm it lists the candidate revision, options, gates, check results, decision owner, risks, reopening triggers and operational decision.
4. For a release that changes a running system, confirm the record declares deployment scope, health criteria, rollback trigger and owner, dated before rollout. For a release with no running system, confirm those fields read "not applicable".
5. For a running system, rehearse a rollback in staging against a copy of persisted data. Confirm the data can be read and preserved before the rollback runs.
