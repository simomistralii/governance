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
>
>    **A maintainer position counts as a response.** This rule exists so a
>    proposal cannot be buried by being ignored, not so the maintainer can bury
>    one by saying nothing and pointing at the silence: the end of the window has
>    to produce a visible outcome either way. If the maintainer has stated a lean,
>    the RFC moves to the final comment period and may be accepted. If the
>    maintainer has said nothing, the RFC moves to `Withdrawn` with the reason
>    recorded, which is a decision a reader can see and argue with.
>
>    **A refile starts a fresh window.** The clock does not carry over, and a
>    proposal may be refiled once, so it can neither be kept alive indefinitely by
>    refiling nor run out of window because the first attempt was badly timed.

The rule applies from the moment this RFC is accepted; RFCs opened before it keep
their window and are subject to the same rule when it closes.

## Design: how long a window is

Five proposals each waiting a week is how a process turns into a queue nobody
watches, so the length of the window should depend on what the proposal does:

- **A proposal that changes or removes an existing behaviour or guarantee** keeps
  the full 7-day discussion and 3-day final comment period. A guarantee that is
  being traded away deserves a week of attention.
- **A purely additive proposal** - a new type, builtin or function that nothing
  existing depends on, and that weakens no refusal - may take a 3-day discussion
  and a 2-day final comment period. The maintainer states which window applies when
  the RFC is numbered, so the author knows from the first day and nobody has to
  argue about it later.

This is a process change, so it goes through this RFC rather than being applied by
fiat: until 0002 is accepted, every proposal keeps the 7-day window.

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

Both questions this RFC opened were answered in the discussion on the pull
request and are now part of the design above:

- a refile starts a fresh window, and is allowed once;
- a maintainer position counts as a response, and the end of a window always
  produces a visible outcome - `Accepted` after a stated lean, `Withdrawn` with a
  reason after silence.

What is left open, and deliberately: whether a comment from the author alone
counts as a response. As written it does not, because the rule asks for a
maintainer position or a discussion, and an author talking to themselves is
neither. If the first few RFCs show that this is too strict for a one-person
repository, that is a reason to revisit it with an RFC of its own.
