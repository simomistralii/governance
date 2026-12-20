# RFC 0003: Threshold signatures with MuSig2

- **Status:** Discussion
- **Author:** simomistralii
- **Created:** 2026-12-20
- **Labs affected:** a new implementation (see Design), UOL core and sidecar
- **Discussion:** https://github.com/simomistralii/governance/pull/4

## Summary

Add `threshold(k, n, participants)` and a `ThresholdSignature` value to UOL, so
`n` parties can jointly control one key and any `k` of them can sign, without any
party ever holding the whole key.

## Motivation

The capability gap in one checkable sentence: **today a key that several people
share can only be spent by putting the whole key in one place, so a two-of-three
custody arrangement is not expressible, and after this RFC a 2-of-3 key is spent
by any two of the three with no party ever holding the whole key.**

The wallet example in this repository derives a key from one mnemonic in one
process. That is honest for a single owner and wrong for a treasury, a joint
account or an inheritance: the only way to share control today is to share the
seed, which turns three holders into three copies of one secret. Bitcoin has
native multisig through scripts, but that produces a different address type and a
different signing path, and it is not what the specification asks for:
`threshold(k, n, participants)` is a named token in `docs/phase0-spec.md`, and
`ThresholdSignature`, `MuSigNonce` and `FROSTNonce` are named types.

## Design

A first increment, MuSig2 only (BIP-327), key aggregation and signing:

```
mode sign

secure {
  @secret let mine = seed_file("/keys/alice.seed")
  let group = threshold(2, 3, [alice, bob, carol])   // key aggregation, one public key
  let session = group.nonce(mine)                    // round 1: a public nonce, committed
  let partial = group.sign(session, mine, message)    // round 2: a partial signature
  let sig: ThresholdSignature = group.aggregate([partial, other])
  broadcast(node, tx_with(sig))
}
```

- `threshold(k, n, participants)` takes the participants' public keys (or handles)
  and returns an aggregate key plus the sessions above. `k` and `n` are checked
  against the participant list at run time: `k > n` or `k < 1` or a list shorter
  than `n` is a refusal with a code, not a wrong signature later.
- Nonces are deterministic from the declared `EntropySource` and the message, per
  BIP-327, because a repeated nonce with a different message reveals the key. The
  interpreter refuses to reuse a session nonce for a second message.
- A partial signature that does not verify against the aggregate key is refused
  with a code naming which participant's share failed, before any broadcast.
- `ThresholdSignature` is a value that can be passed to `sign`/`broadcast` and
  cannot be printed, exported or turned into bytes: the same treatment `KeyHandle`
  already gets.

**Where the implementation lives** is part of what this RFC asks the maintainer to
settle. The two honest options are a new lab (`threshold-lab`) with the BIP-327
vectors and a Python implementation behind the sidecar, or a vendored Rust crate
in the core. The decision should follow the vectors: whichever can be shown to
reproduce BIP-327's published vectors, including the Taproot-tweaked aggregation,
without hand-waving, is the one to take. What this RFC fixes is the surface and the
refusals, not the location.

## Security

What an attacker gains today: one seed, one key, one place. What this removes: the
single point of key material, at the cost of a new failure mode - nonce handling.

- Nonce reuse is catastrophic and is the reason BIP-327 specifies deterministic
  nonces. The implementation must derive them from the declared entropy and the
  message, and the interpreter must refuse a session reused for a second message
  (`UOL-THRESH-00x`).
- A malicious participant can stall a signing session by withholding round-2
  output. This RFC does not solve liveness; it says so, and the refusal a caller
  sees is a timeout with a code, not a hang.
- A malicious coordinator can ask for a signature on a message the group did not
  agree to. The message is a parameter the caller passes and the aggregate
  signature verifies against it, so a verifier outside the group catches this; the
  RFC adds no protection inside the group, and the docs will say so.
- Constant-time behaviour matters for the scalar arithmetic. The implementation
  must not branch on secret scalars; that is the same rule `hd-wallet-lab` is held
  to, and it is a review item under SECURITY-REVIEW.md.

## Compatibility and migration

Additive. No existing program changes meaning; `threshold(...)` currently fails as
an unknown function and the type names fail as unimplemented, so a program that
used either was already refused. Compiled targets keep refusing a program that
uses them (`UOL-CODEGEN-002`/`003`): threshold signing needs key material and the
sidecar, which no compiled target has.

## What this does not solve

- FROST, which is the same goal without the two interactive rounds. It stays a
  named refusal until a second RFC, because the protocol and its vectors are
  different work.
- Key refresh, proactive re-sharing, and identifying a party who signs wrongly
  beyond "this partial does not verify".
- Hardware or HSM adapters. `KeyHandle` signing still refuses with `UOL-KEY-001`.
- Anything on chain other than what MuSig2 produces: a Taproot key-path spend. A
  script-path spend is a different construction and is not in this RFC.

## What is testable here, and how it will be proven

- **BIP-327 vectors**: key aggregation (including the Taproot tweak), nonce
  generation, partial signing and aggregation, for the published test vectors. A
  test that reproduces them is the price of admission for the implementation.
- **A real spend on regtest**: a 2-of-2 MuSig2 key funded on `bitcoind -regtest`,
  a transaction signed by both parties through this API, broadcast, accepted and
  mined. That proof belongs in `docs/PROVENANCE.md` and in the nightly workflow
  that already runs the Bitcoin proof.
- **The refusals**: `k > n`, a repeated nonce, a tampered partial signature, a
  partial signature from a participant not in the group. Each is a test asserting
  the code and that no broadcast happens.

## Current state, for the delta

- `let sig: ThresholdSignature = 1` is refused today with
  `UOL-TYPE-002: type "ThresholdSignature" is declared in the specification but not
  implemented in this build`.
- `threshold(2, 3, [])` is refused today with `UOL-NAME-004: call to unknown
  function "threshold"`.

After acceptance: the first constructs a value, and the second is a function whose
misuse is refused by a code that names the misuse.

## Alternatives

- **Share the seed (Shamir secret sharing with reconstruction).** Rejected: the
  whole point is that no party ever holds the whole key. Reconstruction puts it
  back in one process, and `ShamirShare` stays a refused type name.
- **Native Bitcoin multisig (P2WSH with `OP_CHECKMULTISIG`).** Rejected as the
  first increment: a different address type and signing path, larger scripts and
  higher fees, and it does not match the specification's token. It remains a
  reasonable later addition for compatibility with existing wallets.
- **FROST first.** Rejected only on testability: MuSig2 has a published vector set
  and a two-round protocol that fits the existing sandbox, while FROST's
  distributed key generation is a second protocol to get right.

## Open questions

- MuSig2 first, or FROST first, or both in one RFC? This RFC proposes MuSig2 only.
- Where the implementation lives: a new lab with the vectors, or a vendored crate.
- Whether `threshold()` returns a session object (as sketched) or a key plus
  separate session functions. The sketch is closer to how the protocol works; a
  key-only surface is easier to read.
