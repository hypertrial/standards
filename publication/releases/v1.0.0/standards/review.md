# Review standard

**Hypertrial Standards · v1.0.0**

This standard fixes who may review a piece of work, what a review record holds, how material fixes are reviewed, and how disagreement is recorded. It applies when a decision owner asks for an assessment separate from authorship, and when a material claim or material fix makes independent review applicable.

## Applicability

**MUST** indicates a requirement within scope. **SHOULD** indicates the default, with a documented reason for any deviation. **MAY** indicates an option.

- This standard applies to reviews of verification claims, evidence records, material fixes and release decisions.
- A project MAY define its own review criteria for an artifact. It MUST record those criteria in the review record.

## Independence

- An independent reviewer MUST NOT be the person or agent that authored, operated or attested to the work under review.
- An agent MUST NOT act as independent reviewer of its own work.
- Independence MAY be technical, organizational or financial. The project MUST record which kind applies and any conflict of interest.
- Separation of roles does not establish domain expertise. The review record MUST state the reviewer's qualifications for the criteria.

## Review record

A review record MUST identify:

- the reviewer and the basis of independence;
- the reviewer's qualifications for the criteria;
- the artifact revision reviewed;
- the criteria applied;
- the findings and their disposition.

## Material fixes

- A material fix MUST be assessed by an independent reviewer before it is relied on.
- The assessment MUST be a new review record that cites the fixed revision. The earlier record stays unchanged.

## Material claims

- Independent review SHOULD be applied to every material claim.
- When a material claim is not independently reviewed, the project MUST record the exception, its reason and its authority.

## Unresolved disagreement

- A disagreement between reviewer and author MUST be recorded in the review record, with the stated basis of each side.
- An unresolved disagreement stays open. It MUST be referred to the decision owner, and the author MUST NOT close it.

## Terms

| Term | Definition |
| --- | --- |
| **independent review** | An examination of work by a reviewer who meets the independence rules in this standard. |
| **independent reviewer** | The person or agent that performs an independent review and is recorded with its basis of independence. |
| **review record** | The stored record of an independent review, with its reviewer, revision, criteria, findings and disposition. |
| **material fix** | A change made in response to a finding that alters a claim, an evidence record or a decision. |
| **unresolved disagreement** | A recorded difference between a reviewer and the author that the reviewer and author have not resolved. |

## Acceptance checks

1. Select a review record. Confirm it states the reviewer, basis of independence, qualifications, revision, criteria, findings and disposition.
2. For that record, compare the reviewer with the commit authors and run records of the work. Confirm the reviewer did not author, operate or attest to it.
3. For each material fix, confirm a second review record cites the fixed revision.
4. Search review records for disagreements. Confirm each open one is referred to the decision owner.
5. For each material claim without independent review, confirm the exception names its reason and authority.
