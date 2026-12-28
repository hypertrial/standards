# Evidence records standard

**Hypertrial Standards · v1.0.0**

This standard fixes what an evidence record contains, when it may be reused, when it is invalidated, and how a waiver is recorded. It applies to every stored check result that supports a verification claim or a release decision.

## Applicability

**MUST** indicates a requirement within scope. **SHOULD** indicates the default, with a documented reason for any deviation. **MAY** indicates an option.

- Every stored result that supports a claim or decision MUST be an evidence record.
- A project MAY use the [evidence record template](../templates/evidence-record.md). It MUST keep every field listed below.

## What a record binds to

An evidence record MUST bind:

- the property or requirement it supports;
- the artifact revision, contract versions and data versions or fingerprints;
- the environment, method and configuration, including tool versions;
- the assumptions, bounds and oracle;
- the evidence kind and the check result, as separate fields;
- the expected and actual results, the limitations and the artifact location.

A record shows how evidence was produced. It does not show that the evidence is sufficient for a claim. The argument for sufficiency belongs in the decision or report ([reporting](reporting.md)).

## Retention

- For evidence that a release decision relies on, each record MUST name a retention owner, a retention duration and any restrictions on its use.
- Such records MUST be protected from unauthorized alteration. Committing the record to version control satisfies this.
- A superseded record MUST be kept with its original revision. A later run MUST NOT overwrite an earlier outcome.

## Reuse

A record MAY be reused only when the revision, contracts, inputs, configuration, relevant tool versions, execution environment (including platform and architecture) and assumptions all match, as [make.md](make.md#execution-and-results) requires, and no invalidation trigger has fired. Otherwise the affected check MUST be rerun.

## Invalidation

An evidence record MUST be marked invalid, and its reuse barred, when its provenance no longer matches the artifact, contract, dependency, data, environment, method or assumptions. Invalidating a record MUST reopen each claim and decision that cites it, as set out by the reopening trigger in [release](release.md).

## Waivers

A waiver is a bounded exception approved by an authorized decision owner for a requirement that is waivable. Each waiver MUST record:

- the unmet requirement and its required check;
- the unchanged check result and requirement status;
- the reason and scope of the bounded action;
- the residual risk and the affected users or systems;
- the compensating controls and evidence;
- the approving authority and the decision date;
- the expiry and the reopening trigger;
- the owner responsible for follow-up.

A waiver does not change the check result, the requirement status or the gate. Non-waivable controls remain blocking. An agent MUST NOT approve a waiver for its own work. A project MAY use the [waiver template](../templates/waiver.md).

## Terms

| Term | Definition |
| --- | --- |
| **evidence record** | A stored check result with the bindings, outcome and retention fields that this standard requires. |
| **provenance** | The record of how an artifact or result was produced, including its revisions, inputs, environment and method. |
| **invalidation trigger** | A change named in the project's rules, such as a dependency update, a changed contract or an altered data snapshot, that makes an evidence record invalid. |
| **reuse condition** | The set of matches that must hold before a record may be reused. |
| **waiver** | A bounded, time-limited exception approved by an authorized owner for a waivable requirement, without changing its check result. |
| **retention owner** | The person or role accountable for keeping an evidence record available, unaltered and for its stated duration. |

## Acceptance checks

1. Select five evidence records. Confirm each binds the fields listed above, with the evidence kind and check result in separate fields.
2. In a fixture, change one dependency version. Confirm each record that cites the old version is marked invalid and cannot be reused.
3. Rerun a check in a fixture that writes results. Confirm the earlier outcome remains with its original revision.
4. For a release decision, confirm each record it relies on names a retention owner, duration and restrictions, and is committed to version control.
5. Inspect each waiver. Confirm it names an owner, bound, expiry and reopening trigger, and that the requirement still reads `unsatisfied`.
6. Run the gate with a waived failing check. Confirm it still exits nonzero.
