# Governance

The founding maintainers work on Lipan. The first benchmark uses an upstream
Lipan driver and verifier. This is a material affiliation. It does not imply
endorsement by any other project. We welcome maintainers of competing
implementations as reviewers and co-maintainers.

## How decisions are made

1. Anyone may propose a workload, correction, replication or alternative adapter
   in a public issue or pull request. State affiliations and the user question.
2. Agree on observable output, inputs, timing boundary and failure criteria before
   interpreting a change in rank. Invite affected maintainers to review.
3. A repository maintainer records the decision, reasons, evidence and unresolved
   objections in the pull request. Seek a reviewer independent of the affected
   engine. If one is unavailable, disclose that in the report. An implementation's
   author can advise on its adapter. No project has veto power over a result.
4. Keep prior measurements addressable by Git revision. A material method
   change starts a new series and requires rerunning every affected adapter.
   Place a visible correction on an invalid report with links to the evidence.

Challenge a result with its exact revision, host, command and observed mismatch.
Reproduce disputes against the same contract. If a disagreement remains, mark
the affected comparison disputed and publish the competing evidence together.
Use the same process for changes to this policy and new maintainers.
