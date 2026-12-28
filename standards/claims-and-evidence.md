# Claims and evidence standard

**Hypertrial Standards · v1.0.0**

This standard fixes how a project states what an artifact must satisfy, how it records the evidence for that statement, and how it separates check results, requirement statuses and operational decisions. It applies to anyone who writes or reviews a verification claim for software, data or models.

## Applicability

**MUST** indicates a requirement within scope. **SHOULD** indicates the default, with a documented reason for any deviation. **MAY** indicates an option.

- A project that claims a property of an artifact MUST state that claim as a verification claim.
- Informal statements such as "tested" or "works" MUST be restated as verification claims before they are reported as assurance. Reporting is governed by [reporting](reporting.md).

## Verification claims

A verification claim MUST state:

1. the property, written so that a check can succeed or fail;
2. the artifact and revision it concerns;
3. the evidence method, with its oracle or theorem;
4. the assumptions;
5. the bounds.

The outcome is recorded in a separate field. A missing field MUST be marked missing. A specification the project wrote itself MUST be labelled an assumed specification.

A verification claim is material when a release, publication or external statement relies on it. Material claims need a verification plan.

## Evidence kinds

Each evidence record MUST name one of these evidence kinds, unchanged. This table is the only list of evidence kinds in the repository.

| Evidence kind | Method and scope |
| --- | --- |
| reviewed | A reviewer examined a named artifact against stated criteria. The evidence rests on judgment. |
| tested | Concrete executions were judged by a stated oracle. The results cover those executions. |
| property-tested | A stated generator produced cases checked against a general property. Report the case count and generator limits. |
| fuzzed | A fuzzing harness exercised inputs against a stated oracle over a reported campaign. |
| statically analyzed | An analyzer examined the artifact under a stated abstraction and configuration. |
| type-checked | A checker evaluated the artifact against a stated type system. The guarantee depends on that system and its trusted base. |
| solver-checked | A solver checked a stated formula. Report `sat`, `unsat` or `unknown` and how the encoding relates to the artifact. |
| bounded model-checked | A model checker evaluated a property within an explicit bound. |
| model-checked | A model checker evaluated a property over reachable model behavior under stated semantics and assumptions. |
| proved (pen-and-paper) | A human-readable argument establishes a stated theorem under explicit hypotheses. |
| proved (machine-checked) | A proof checker accepted evidence for a stated theorem under the reported axioms and trusted base. |

## Check results

A check result is one of `pass`, `fail`, `error`, `inconclusive` or `not run`. A check that completes without a decision, such as a timeout or an exhausted budget, is `inconclusive`. A required check that is missing, unimplemented, unavailable or not run has the result `not run`.

Keep three fields separate: the check result; the requirement status (`satisfied`, `unsatisfied`, or `not applicable` with a scope-based reason); and the operational decision (`proceed`, `hold` or `reject`, as defined in [release](release.md)).

A required check whose result is `fail`, `error`, `inconclusive` or `not run` MUST keep the gate failing and its requirement `unsatisfied`. A passing check MUST be argued to support the claim before the claim is accepted.

## Solver outcomes

An `unsat` result for a negated condition establishes the condition under the stated encoding and is recorded as `pass`. A `sat` result is a candidate counterexample. Until it is reproduced on the claimed artifact, it is recorded as `inconclusive`. Once reproduced, it is recorded as `fail`. An `unknown` result or a timeout leaves the obligation open and is recorded as `inconclusive`.

## Verification plan

For each material claim, the project MUST record a versioned plan before any result is observed. Other claims SHOULD have the same plan. The plan maps each property to its oracle, method, bounds and required independence ([review](review.md)). It also records premises, coverage limits, acceptance thresholds and a control that shows the oracle rejects a representative violation. Thresholds MUST NOT be weakened after results are observed.

## Terms

| Term | Definition |
| --- | --- |
| **property** | One checkable statement about the behavior of an artifact. |
| **specification** | The set of properties an artifact must satisfy for its intended use. |
| **invariant** | A property that must hold in every reachable state or at every step of an execution. |
| **verification claim** | A statement that names a property, artifact and revision, evidence method, assumptions and bounds, with its outcome recorded separately. |
| **material claim** | A verification claim that is material, as defined in [verification claims](#verification-claims). |
| **evidence kind** | The named method class by which evidence was produced, from the table in this standard. |
| **check result** | The outcome of one run of a check: `pass`, `fail`, `error`, `inconclusive` or `not run`. |
| **requirement status** | Whether an applicable requirement is `satisfied`, `unsatisfied` or `not applicable` for a stated scope-based reason. |
| **oracle** | The stated rule that decides whether an observed behavior is correct. |
| **formal verification** | Evidence from a solver, model checker or proof checker that evaluates a formally stated property under stated semantics and assumptions, and bounds where the method is bounded. |
| **counterexample** | An input, execution or solver model that violates a property under the stated oracle and correspondence to the artifact. |

## Acceptance checks

1. Select three verification claims. Confirm each states the five fields and records its outcome separately. Confirm each material claim has a verification plan.
2. Search the repository for each evidence kind name. Confirm the names appear only in the table above and in reports that quote them.
3. Search evidence records and decision records for check result values. Confirm each value is one of the five, and that no requirement status or operational decision uses them.
4. In a fixture, make one required check fail and another unimplemented. Confirm the gate exits nonzero, the first result is `fail`, the second is `not run`, and both requirements read `unsatisfied`.
5. Feed fixture solver outputs through a record: `sat` before reproduction, `sat` after reproduction, `unsat` and `unknown`. Confirm the results are `inconclusive`, `fail`, `pass` and `inconclusive`.
6. Compare each verification plan with its revision history. List any threshold changed after results as a deviation.
