# RFCs

An RFC (request for comments) is a short written proposal for a change that reaches beyond one
lab. It exists so the reasoning is written down before the code, and found again later.

## When you need one

- a format, schema or interface that another lab depends on;
- which hosts a lab may contact, or how it checks them;
- cryptography, signing, key handling, or anything in
  [SECURITY-REVIEW.md](../SECURITY-REVIEW.md)'s list that changes behaviour, not only a bug fix;
- a new lab, or retiring one;
- a change to [GOVERNANCE.md](../GOVERNANCE.md), [SECURITY-REVIEW.md](../SECURITY-REVIEW.md) or
  this process.

A bug fix, a new test or a feature inside one lab does not need an RFC.

## How it works

1. **Draft.** Copy [0000-template.md](0000-template.md) to `rfcs/0000-short-title.md` and open a
   pull request. Status: `Draft`.
2. **Number.** The maintainer gives it the next free number; rename the file to match.
   Status: `Discussion`.
3. **Discuss** on the pull request for at least 7 days. Change the text as the discussion goes.
4. **Final comment period.** The maintainer says which way they lean and why. Three more days for
   last objections.
5. **Decide.** Status becomes `Accepted`, `Rejected` or `Withdrawn`, with the reason in the
   pull request, and the pull request is merged either way so the record stays.
6. **Implement** in the labs, linking the RFC. Status becomes `Implemented` once it has shipped.

A security fix that cannot wait is merged first and written up as an RFC afterwards.

## Statuses

`Draft`, `Discussion`, `Accepted`, `Rejected`, `Withdrawn`, `Implemented`, `Superseded`.

## Index

| RFC | Title | Status |
| --- | --- | --- |
| [0001](0001-node-method-allowlist.md) | A per-node method allowlist, and a read-only run | Discussion |
