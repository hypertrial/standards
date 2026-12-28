# Terminology standard

**Hypertrial Standards · v1.0.0**

This standard fixes one word for each concept in a data investigation. A data investigation checks a published dataset's stated numbers against its own records with exact arithmetic and replayable evidence and, where the contract declares it, a solver or a proof checker.

## Applicability

**MUST** indicates a requirement within scope. **SHOULD** indicates the default, with a documented reason for any deviation. **MAY** indicates an option.

- New documents, reports and code identifiers MUST use the canonical terms.
- Frozen contracts, protocols, published editions and released schemas are not renamed.
- A project MAY keep a domain word for its unit, such as "hour". It MUST state once which canonical term the word stands for.
- Names that a dependency's public interface requires, such as Bettong's `check(claim_id, unit_ref, …)` and `ClaimResult`, keep their spelling.
- Deviations MUST be documented.

## Precedence

- This standard governs data-investigation terms.
- [Claims and evidence](claims-and-evidence.md) governs general assurance terms: specification, property, invariant, verification claim, evidence kinds, check results and formal verification.
- [Reporting](reporting.md) governs how results are reported, and [review](review.md) governs independent review.
- [Bettong v2.0.0](https://github.com/hypertrial/bettong/tree/v2.0.0) field and enum names are the reference spelling for the terms it implements.

## Terms

### Setting up

| Term | Definition | Do not use for this |
| --- | --- | --- |
| **investigation** | One whole piece of work that checks one dataset against a frozen contract. | study, audit, census, verification. "Study" MAY appear in research publications if mapped once. |
| **source** | A registered raw file or feed from the publisher. | |
| **snapshot** | The frozen, digest-identified copy of the sources an investigation reads. | generation, archive |
| **contract** | The file that declares the tables and claims, frozen before outcomes are inspected. | protocol |
| **protocol** | The research plan around a contract: cohorts, endpoints and review procedure. | contract |
| **freeze** | Fixing the contract and code before outcomes are inspected. | |
| **reader** | A program that turns one source file into rows. | A person or agent who examines work, who is a **reviewer**. |

### What is claimed

| Term | Definition | Do not use for this |
| --- | --- | --- |
| [property](claims-and-evidence.md) | The general term defined in claims and evidence; a claim is a property of a dataset. | |
| **claim** | A property declared in the contract that must hold for every unit of a population. | One evaluated item, which is a pair. |
| **rule** | The relation a claim states, saying how a reported value follows from records; a project MAY give a rule an identifier. | |
| **reading** | One permitted way to read the source inside a claim. | interpretation policy, scenario, treatment, convention. A single measured value is a "measurement". |
| **radius** | How far a number may be from what is printed. | "Tolerance" is an accepted synonym in prose. |

### What it is claimed about

| Term | Definition | Do not use for this |
| --- | --- | --- |
| **population** | The set of units a claim covers. | The values inside one unit. Bettong's evidence field `population`, which counts a unit's records, keeps its name. |
| **unit** | One member of the population. | |
| **cohort** | A declared subset of a population, such as discovery, confirmation or a stratum. | |
| **reported value** | A number the publisher states; "published value" is accepted. | operand, data point |
| **record** | A row behind a reported value; a number in it is a record value. | operand, data point |
| **field** | A named, typed column of a table. | |
| **pair** | One claim on one unit, `(claim, unit)`, which is decided and receives a verdict. | instance, case, check, evaluation |

### What comes out

A **verdict**, the result of deciding a pair, has exactly six uppercase values. The last four decide nothing and MUST NOT be recorded as one another; totals MAY group them only if the per-verdict counts are also given.

| Term | Definition |
| --- | --- |
| **verdict** | The result of deciding a pair, one of six uppercase values. |
| **status** | Any other documented per-pair outcome word, which is not a verdict. |

| Verdict | Meaning |
| --- | --- |
| `SAT` | The reported values are compatible with the records. |
| `UNSAT` | The reported values contradict the records. |
| `UNKNOWN` | The rows, a size limit, the solver or the result history did not allow a decision. |
| `TIMEOUT` | A method ran past its time limit. |
| `ERROR` | A method failed, or methods disagreed between `SAT` and `UNSAT`. |
| `UNAVAILABLE` | A number the claim needs is not there at all. For a `linear` claim, a gap in only some records is `UNKNOWN`, although a reading that leaves the gap out may still give `SAT`. |

Any other per-pair outcome word, such as a review queue or not-applicable marker, is a **status**. It MUST be documented and MUST NOT be called a verdict. For a `linear` claim, Bettong reports a solver timeout as `UNKNOWN` with the reason `timeout`.

| Term | Definition | Do not use for this |
| --- | --- | --- |
| **contradiction** | A pair whose verdict is `UNSAT`, which is a result under the contract and not yet a conclusion about the publisher. | discrepancy, mismatch, conflict, incompatible, different, defect, anomaly |
| **review** | Independent examination of contradictions by someone other than the author, operator and attesting verifier (Bettong's falsifier; [review standard](review.md)). | |
| **finding** | The reviewer's recorded classification of a review entry or rule. | |
| **confirmed contradiction** | A contradiction examined in review, with the finding `rule-holds` (or a project's documented equivalent) and no uncleared blocking finding; a finding on a group does not confirm members that were not examined. | verified, corroborated or validated contradiction |

The role names operator, falsifier and verifier keep the meanings in [Bettong's architecture guide](https://github.com/hypertrial/bettong/blob/v2.0.0/docs/ARCHITECTURE.md).

[Bettong's review guide](https://github.com/hypertrial/bettong/blob/v2.0.0/docs/REVIEW.md) allows four finding values; the last three block publication while relevant.

| Finding | Meaning |
| --- | --- |
| `rule-holds` | Cited documents support the rule, so the contradiction stands. |
| `our-reading` | Cited documents show that the investigation's reading was wrong. |
| `source-changed` | The contradiction is attributed to a change in the source. |
| `undecided` | The reviewer cannot decide. |

Bettong names these values without defining them. The `source-changed` and `undecided` glosses are this standard's reading of the names; the other two also follow from what Bettong requires of them.

Review examines only selected contradictions. One that was not examined is not confirmed.

| Term | Definition | Do not use for this |
| --- | --- | --- |
| **evidence** | The sealed records, one for each pair, holding its verdict and what it was derived from. | |
| **audit** | The report that counts verdicts from the evidence and checks coverage. | The whole investigation. |
| **candidate** | A publication built from the evidence and not yet promoted; a preliminary one cannot be attested. | |
| **edition** | A promoted publication recorded in the ledger. | |
| **replay kit** | A folder of evidence and related files that anyone can check offline. | |
| **attestation** | The verifier's signed ledger event for a candidate, made after running the checks again. | |

## Words that change meaning

| Word | Ruling |
| --- | --- |
| **check** | Something run with a result of pass, fail, error, inconclusive or not run, as in [claims and evidence](claims-and-evidence.md), or the `make check` target. It MUST NOT mean a claim or a pair. Bettong's contract field `check` names a claim's decision method and keeps its name. |
| **sat / unsat** | An uppercase verdict describes the pair; `UNSAT` means the reported values contradict the records under every reading that counts. Lowercase is raw solver output, as the solver prints it, and its meaning depends on the encoding. When quoting it, state how the formula relates to the artifact and claim. |
| **claim / verification claim** | The **verification claim** is the full statement of property, artifact and revision, evidence method, assumptions and bounds, as [defined in claims and evidence](claims-and-evidence.md#verification-claims); use both words for that sense. |
| **record** | A data row. A stored result is an "evidence record" ([evidence records](evidence-records.md)). |
| **candidate** | A publication built from the evidence and not yet promoted. For a satisfying model not yet reproduced on the artifact, write "candidate counterexample" in full ([reporting](reporting.md)). |

## Counting

State scale as three separate numbers:

- **claims** declared in the contract;
- **units** in the populations, counting each unit once;
- **pairs**, found by summing over claims the units in each claim's population.

For example, if one claim covers 100 units and a second covers 40 of them, there are 2 claims, 100 units and 140 pairs. A product of claims and values MUST NOT be reported as pairs unless it equals that sum.

## Describing the method and results

- Name the evidence kind with the [claims and evidence names](claims-and-evidence.md#evidence-kinds), such as "solver-checked" or "proved (machine-checked)". Describe the arithmetic as "exact arithmetic".
- "Formal verification" keeps its definition in [claims and evidence](claims-and-evidence.md).
- An investigation MUST NOT be summarised as "formally verified data", or as "verified" without the property, artifact, evidence, assumptions and bounds ([reporting rule 1](reporting.md#reporting-rules)).
- A contradiction MUST NOT be reported as an error by the publisher unless review confirmed it. Even then, state the contract and reading it rests on.

## Acceptance checks

Run these on documents, reports and new code, skipping frozen artifacts and quotations.

1. Search for each word in a "Do not use for this" column, and for "check" and "sat". Judge only uses in that row's sense. Fix or document each misuse.
2. Confirm that every printed verdict is one of the six and every other per-pair outcome word is a documented status.
3. Confirm that each domain word for a unit is mapped exactly once.
4. Confirm that counts are labelled claims, units or pairs. Recompute the pairs by summing over claims.
5. Trace each "confirmed contradiction" and each statement of publisher error to a `rule-holds` finding or documented equivalent with no uncleared blocking finding.
6. Check that each "verified" states property, artifact, evidence, assumptions and bounds.
