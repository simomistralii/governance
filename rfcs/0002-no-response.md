# RFC 0002: What happens when a proposal gets no response

- **Status:** Discussion
- **Author:** simomistralii
- **Created:** 2026-12-20
- **Labs affected:** the process itself (rfcs/README.md)
- **Discussion:** https://github.com/simomistralii/governance/pull/2

## Summary

The process says how long a proposal is discussed and who decides, but not what
happens when nobody says anything. This RFC adds one rule: silence is not
consent, and a proposal whose window closes without a response lapses to
`Withdrawn` rather than being carried forward or quietly accepted.

## Motivation

`rfcs/README.md` step 3 says "discuss on the pull request for at least 7 days",
step 4 has the maintainer state a lean, step 5 decides. If a proposal gets no
comment at all, none of those steps fire, and the proposal sits in `Discussion`
indefinitely. Two bad outcomes follow from that, and both have already happened
in this repository's short life:

- a proposal that nobody objected to can be read later as accepted, which is how
  a process acquires decisions nobody made;
- a proposal that nobody read stays open, and the index stops being a list of
  what is live.

Neither is fixed by waiting longer. The rule has to say which way silence falls.

## Design

Add one step to "How it works", after step 5:

> 6. **When nobody answers.** Silence is not consent. If a discussion window
>    closes with no comment and no maintainer position, the RFC moves to
>    `Withdrawn` with the reason `no response in the window`, and the pull request
>    is merged so the record stays. It may be refiled once, as the next free
>    number, and the refile has to say in its Summary what changed since the
>    proposal that lapsed. A number is never reused.
>
>    Silence after the maintainer has stated a lean is different: the final
>    comment period is a last call for objections, and if none comes the RFC may
>    be `Accepted` - the maintainer answered, and the answer is recorded with its
>    reasoning. What silence cannot do is decide anything on its own.

The rule applies from the moment this RFC is accepted; RFCs opened before it keep
their window and are subject to the same rule when it closes.

## Security

None directly. It changes who can be bound by inaction: with this rule, nobody is
bound by it. A proposal cannot become policy because its comment thread was
empty, which is the failure mode a security process least wants, since an empty
thread is also what a deliberately ignored proposal looks like.

## Compatibility and migration

`rfcs/README.md` gains the step and the index gains a `Withdrawn` row convention,
which the statuses list already allows. Nothing else changes: the same numbers,
the same windows, the same maintainer.

## Alternatives

- **Silence means acceptance after the window.** Rejected: it makes every
  proposal pass unless someone is watching, which inverts the point of writing
  the reasoning down.
- **Leave the RFC in `Discussion` until someone acts.** Rejected: that is what
  happens today, and it is why the index cannot be trusted as a list of live
  proposals.
- **Let the maintainer decide case by case.** Rejected: a rule that says nothing
  is a rule that depends on who is reading the thread that week.

## Open questions

- Should the window be extended automatically when a proposal is refiled, or does
  the refile start a fresh 7 days? The RFC as written starts fresh.
- Does a comment from the author alone count as a response? As written, no: the
  rule asks for a comment and a maintainer position, and an author talking to
  themselves is not a discussion.
