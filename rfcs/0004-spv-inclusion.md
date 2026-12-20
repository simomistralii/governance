# RFC 0004: Bitcoin inclusion proofs, verified locally

- **Status:** Discussion
- **Author:** simomistralii
- **Created:** 2026-12-20
- **Labs affected:** UOL core (verification), rpc-mesh (fetching)
- **Discussion:** https://github.com/simomistralii/governance/pull/5

## Summary

Add `Header`, `MerkleProof` and `InclusionProof` as real types with a verifier in
the UOL core, so a program can prove that a transaction is in a block without
trusting the node that told it so.

## Motivation

The capability gap in one checkable sentence: **today UOL learns that a transaction
is confirmed only by believing a node's answer, and after this RFC a program proves
it from a block header and a merkle path, so a lying or broken node can withhold a
proof but cannot make a false one verify.**

A light wallet's whole security argument is that it trusts the chain's proof of
work, not the server it talks to. UOL currently has the opposite property: the
sidecar asks a node, the node answers, and the program prints what it was told.
`history` reads from a local indexer, which is better (your own node) but is still
trust in a database. The specification names `Header`, `SPVProof`, `MerkleProof`
and `InclusionProof` as first-class types; none of them exists.

## Design

Three builtins and three types, all verification in the core:

```
mode read

node btc = rpc("http://127.0.0.1:8332") chain "btc-regtest" network "regtest"

let head: Header = header(btc, 412)                 // fetched, then checked locally
let proof: MerkleProof = merkle_proof(btc, txid)    // fetched, then checked locally
let incl: InclusionProof = verify_inclusion(proof, head)
if incl.ok then
  print("in block " + head.hash)
end
```

- `header(node, height)` returns a `Header` whose hash, previous-hash linkage and
  proof-of-work target are checked **in the core** before the value exists. A
  header whose hash does not meet its own target is refused (`UOL-SPV-001`), and so
  is one whose `prev` does not match the header at the previous height when that
  one is also held (`UOL-SPV-002`).
- `merkle_proof(node, txid)` fetches the transaction's position and the sibling
  path. It returns data, not a verdict: nothing is trusted yet.
- `verify_inclusion(proof, header)` recomputes the merkle root from the path and
  compares it with the header's root. A mismatch is a refusal with a code
  (`UOL-SPV-003`), never a `false` the caller might ignore, and the same for a
  path of the wrong length or a proof for a different block.
- The types are opaque: a `Header` cannot be constructed from bytes by a program,
  only fetched and checked, so there is no path by which unchecked data becomes a
  checked value.

**Where the verification happens is the point of the RFC**: in the Rust core, on
bytes, with no sidecar involved in the verdict. The node is used to fetch data and
for nothing else. That keeps the proof checkable by `uol build --target c`'s
sibling code paths in future and, more importantly, keeps the trust boundary in one
readable place.

## Security

What an attacker gains today: a malicious node says "confirmed" and the program
believes it, or omits a transaction and the program cannot tell omission from
absence. After this RFC a node can still **withhold** a proof - that is a liveness
attack, not a safety one - but it cannot produce a proof that verifies for a
transaction that is not in the block.

- The proof-of-work check is against the header's own target, not against a
  difficulty-adjusted chain. This RFC does not implement header sync or chain
  selection, so it does not by itself tell a program which chain is the real one;
  that is stated plainly rather than implied.
- A reorg invalidates an inclusion proof. This RFC refuses a proof whose header is
  not the one the caller asked for and says in the docs that reorg handling is out
  of scope.
- Verification must not depend on any field the node can set freely (a "confirmed"
  boolean, a height claim); the merkle root and the header hash are the only inputs
  that matter, and both are recomputed.

## Compatibility and migration

Additive. `MerkleProof`, `SPVProof`, `InclusionProof` and `Header` are recognised
type names that refuse today; after acceptance they exist. Compiled targets refuse
a program that uses them, because they need a node (`UOL-CODEGEN-001`).

## What this does not solve

- Header sync, chain selection, difficulty retargeting across a chain of headers,
  and reorg handling. A single header's proof of work is checked; a chain of them
  is a separate proposal.
- Solana or EVM proofs. Their account and receipt models need their own design;
  this RFC is Bitcoin only, where the merkle path is the standard construction.
- Compact block filters (BIP-157/158), which are how a light client learns which
  blocks to ask about in the first place.
- Privacy. Asking a node for a specific transaction's proof tells it which
  transaction you care about.

## What is testable here, and how it will be proven

- **A real regtest chain**: mine blocks with `bitcoind -regtest`, take a real
  transaction id, fetch its block, build the path, verify locally. That runs in the
  nightly workflow that already proves the Bitcoin write path, and belongs in
  `docs/PROVENANCE.md`.
- **Known vectors**: Bitcoin Core's own merkle-root and block test data, for the
  root computation and for odd-length levels, which is where hand-written merkle
  code usually goes wrong.
- **The refusals, each a test**: a path with a flipped byte, a path of the wrong
  length, a proof for a transaction that is not in the block, a header whose hash
  misses its target, a header linked to a different parent. Each asserts the code
  and that nothing was printed as if it had verified.

## Current state, for the delta

- `let p: MerkleProof = 1` is refused today with
  `UOL-TYPE-002: type "MerkleProof" is declared in the specification but not
  implemented in this build`.
- `header(...)`, `merkle_proof(...)` and `verify_inclusion(...)` are unknown
  functions today (`UOL-NAME-004`).

After acceptance: the first is a fetched-and-checked value, and the three calls
exist, with their misuse refused by code.

## Alternatives

- **Trust the node's `confirmed` field.** Rejected: that is what the code does
  today, and it is the gap this RFC closes.
- **Full header sync and chain selection now.** Rejected as the first increment: it
  is a light client, not a proof, and it needs a checkpoint policy the maintainer
  has not set. A single-header proof is useful on its own and is a prerequisite for
  the larger thing.
- **Trust an Electrum-style server.** Rejected: it moves the trust, it does not
  remove it.

## Open questions

- Does a single header's proof of work need a checkpoint set to be useful, or is
  "this header's hash meets its own target" enough for a first increment? This RFC
  proposes the latter and says what it does not give you.
- Should `verify_inclusion` return a value or refuse? This RFC refuses, so a caller
  cannot ignore the answer; an `InclusionProof` value that carries `ok` is the
  alternative and is easier to print.
- Which chain families after Bitcoin, and in what order.
