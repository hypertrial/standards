# Continuous integration standard

**Hypertrial Standards · v1.0.0**

This standard fixes how automated gates run, what they must prove before a candidate revision moves on, and how local and hosted runs stay equivalent. It applies to every repository that runs required checks, locally or in hosted CI.

## Applicability

**MUST** indicates a requirement within scope. **SHOULD** indicates the default, with a documented reason for any deviation. **MAY** indicates an option.

- The rules apply to every gate that decides whether a candidate revision may be merged, released or deployed.
- A project MAY have no hosted CI if `make ci` plus a versioned pre-push hook is its documented gate. The README MUST state that choice.

## Gates run on the candidate revision

- Every required shared check MUST run against the candidate revision.
- `make ci` MUST be the aggregate gate. A shared check SHOULD run once per invocation, as the [Make standard](make.md#execution-and-results) describes.

## Local and hosted parity

- A hosted job MUST invoke `make ci`, not a separate list of commands.
- Any difference between local and hosted runs MUST be documented as a hosted-only prerequisite.

## Missing or inconclusive required checks fail

- A required check whose result is `not run`, `error` or `inconclusive` MUST fail the gate. A missing or unimplemented required check has the result `not run`.
- An optional skip MUST be reported with its reason. A gate MUST NOT exit zero while a required check did not run.

## Hosted-only prerequisites

- Each prerequisite that exists only in hosted CI, such as a runner, secret, service, hardware or permission, MUST be listed in the README with the checks that depend on it.
- Where feasible, such a check MUST also run locally. If it cannot, its local result MUST be recorded as `not run`.

## Conservative selection of affected checks

- Selection of affected checks MUST distinguish a change with no applicable check from a selected check that fails or cannot run.
- When the baseline revision is unavailable, every affected check MUST run.

## Terms

| Term | Definition |
| --- | --- |
| **required check** | A check that the project's gate must run and that must pass for the gate to pass. |
| **affected check** | A specialist check that selection logic runs because a change may affect its inputs. |
| **hosted-only prerequisite** | A runner, secret, service, hardware or permission that exists only in hosted CI. |
| **pre-push hook** | A versioned repository hook that runs the documented local gate before a push is accepted. |

## Acceptance checks

1. In a hosted job, compare the commands run with the output of `make -n ci`. They must match.
2. In a fixture, remove the implementation of one required check. Confirm `make ci` exits nonzero and names the check.
3. In a fixture, make the baseline revision unavailable. Confirm every affected check runs.
4. Push a commit that fails the gate to a local bare remote. Confirm the pre-push hook blocks the push.
5. Confirm the README lists every hosted-only prerequisite, or states that the project has no hosted CI.
