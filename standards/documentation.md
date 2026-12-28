# Documentation standard

**Hypertrial Standards · v1.0.0**

This standard fixes what a repository's README and agent instructions contain, how each topic has one authoritative page, and how documents name owners and reopen when what they cite changes. It applies to people and agents who write or depend on project documents.

## Applicability

**MUST** indicates a requirement within scope. **SHOULD** indicates the default, with a documented reason for any deviation. **MAY** indicates an option.

- The rules apply to every document a repository publishes or tells an agent to follow.
- Repository layout rules are in [repository layout](repository-layout.md).

## README contents

The README MUST state:

- the purpose of the repository, in one paragraph;
- how to install or set up, with a link to the setup commands;
- the commands, or a pointer to `make help`;
- the contract and the pinned standards with their release tags;
- where evidence is kept;
- how to contribute.

## Agent instructions contents

The agent instructions MUST state:

- the standards the project follows, each pinned to a release tag;
- the local command mapping, with any documented equivalents and exclusions;
- which commands write files, contact services or require credentials;
- how to report results, with a link to [reporting](reporting.md).

## One canonical page per topic

- Each topic MUST have one canonical page. Other pages MUST link to it rather than restate it.
- A rule that appears in two files MUST be reduced to a link, or both copies MUST be generated from one source.
- Links MUST use relative paths and MUST resolve.

## Owners and reopening

- Each document MUST have an owner. A repository MAY declare one owner for all its documents in the README. Name a separate owner in a document only where it differs.
- When a cited standard, requirement or tool behavior changes, the owner MUST review the document and reopen any guidance that it affects.
- A decision record MUST state its context, the options considered, the decision owner and its review trigger.
- A superseded decision MUST be kept as history and linked to the decision that supersedes it.

## Terms

| Term | Definition |
| --- | --- |
| **canonical page** | The one page that is authoritative for a topic and that other pages link to. |
| **document owner** | The person or role accountable for keeping a document correct and reviewing it when what it cites changes. |
| **agent instructions** | The root document, `AGENTS.md`, that tells an agent how to work in the repository. |
| **superseded decision** | A recorded decision that a later decision replaces, kept as history with a link to its successor. |

## Acceptance checks

1. Open the README and agent instructions of a fixture. Confirm each required item is present or linked.
2. Search the repository for a rule stated in two files. Confirm one copy is a link to the canonical page.
3. Check the README for a declared owner, or each document header for a separate owner. Confirm every document has one or the other.
4. In a fixture, change a cited standard's version. Confirm a reopening entry is recorded for each affected guidance page.
5. Run the project's link check, or follow each relative link in a fixture. Confirm every link resolves.
