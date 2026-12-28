# Reporting standard

**Hypertrial Standards · v1.0.0**

This standard fixes how assurance results are reported, so that a reader can tell what was established, for which artifact, and under which assumptions. It applies to reports, release notes, READMEs, pull requests and agent replies that state assurance results.

## Applicability

**MUST** indicates a requirement within scope. **SHOULD** indicates the default, with a documented reason for any deviation. **MAY** indicates an option.

- Every reported assurance result MUST follow the rules below, including negative results and statements of "no findings".
- Terms, evidence kinds, check results and solver outcomes are defined in [claims and evidence](claims-and-evidence.md). This standard MUST NOT redefine them.

## Reporting rules

1. Qualify "verified", "correct", "safe", "secure", "proven" and "works" with the property, artifact, evidence kind, assumptions and bounds. Do not report those words alone.
2. Name the evidence kind using the names in [claims and evidence](claims-and-evidence.md#evidence-kinds). State the check result separately, using a value from [check results](claims-and-evidence.md#check-results).
3. Report an absence of findings only within the stated search budget. Include runs, time, seeds and coverage when available.
4. State the bounds: domains, depths, configurations and platforms. For filtered generation, report valid cases, discard rate and excluded inputs.
5. Disclose gaps and the trusted base: admits, axioms, unchecked assumptions, suppressed warnings, skipped or expected-failing tests with reasons, and unverified dependencies. Lead with any assumption added or specification weakened. Treat a precondition as discharged only where the caller obligation has evidence.
6. Distinguish partial from total correctness where relevant. For concurrency, name the property: race freedom, deadlock freedom, functional correctness or progress.
7. Where a property has premises or a precondition, show that they are not vacuous: they have witnesses, and relevant behavior is reachable. Where applicable, run a known-bad control and report what the oracle detects.
8. Distinguish conformance to the specification from validation that the specification serves the intended use.
9. Give the command, tool version, configuration, environment and seeds. Label a result "not reproducible as run" when the record cannot reproduce it.
10. Name the evidence still needed for each open claim.

Use the [assurance report template](../templates/assurance-report.md) for any report beyond a one-line result.

## Distinctions commonly confused

- Coverage measures what was exercised. Adequacy asks which faults the checks could detect. Do not report one as the other.
- A model is not the implementation. State which artifact a result concerns. Transfer to the implementation requires evidence of correspondence, such as refinement, extraction or conformance tests.
- Soundness relates derivations to truth. Completeness relates truth to derivability. For an analyzer, state its documented guarantee and the errors or reports it covers.
- Solver outcomes are reported as [claims and evidence](claims-and-evidence.md#solver-outcomes) defines them.
- Verification checks the specified property. Validation asks whether that property serves the intended use.

## Defaults when the request is vague

- State the property of interest. Label any inferred specification as assumed.
- For a yes or no question, lead with the answer for the named property and assumptions, the counterexample, or "not established".
- Start with the least expensive method likely to find a relevant defect. Report each property on the evidence it has.

## Terms

| Term | Definition |
| --- | --- |
| **assurance report** | A written account of the claims, evidence, gaps and decisions for one artifact, structured by the [assurance report template](../templates/assurance-report.md). |
| **trusted base** | The components whose correctness a result depends on without being checked by the result itself, such as a kernel, solver, compiler or external specification. |
| **vacuity** | The condition in which a property holds only because its premises can never be satisfied or its relevant behavior is never reached. |
| **known-bad control** | A deliberately defective input or implementation that the oracle must reject, showing that the oracle can detect a violation. |
| **search budget** | The stated limit on runs, time, seeds or coverage within which an absence of findings is reported. |
| **candidate counterexample** | A satisfying model or trace that has not yet been reproduced on the claimed artifact. |

## Acceptance checks

1. Every evidence kind named in a report appears in the evidence-kind table of [claims and evidence](claims-and-evidence.md#evidence-kinds).
2. Take a report that uses "verified". Confirm it names the property, artifact, evidence kind, assumptions and bounds, as rule 1 requires.
3. Search each report for "no findings" or "no issues". Confirm a search budget is stated next to it.
4. Confirm each report lists its gaps, skipped tests with reasons, and its trusted base.
5. For each candidate counterexample, confirm the report states whether it was reproduced on the claimed artifact.
6. Confirm each report gives the command, tool version, configuration and seeds, or the label "not reproducible as run".
