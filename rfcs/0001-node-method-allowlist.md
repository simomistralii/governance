# RFC 0001: A per-node method allowlist, and a read-only run

- **Status:** Discussion
- **Author:** simomistralii
- **Created:** 2026-12-20
- **Labs affected:** uol (language surface, node declarations, raw_rpc), rpc-mesh (the layer that carries the call), indexer-lab (only in that its methods are named)
- **Discussion:** no pull request yet: this is the first RFC filed, and the process it starts is the subject of `rfcs/README.md`

## Summary

A UOL program can send any JSON-RPC method to its node through `raw_rpc`. This
RFC makes that explicit: a node declaration may list the methods a program is
allowed to send, `raw_rpc` refuses anything not on that list before a socket is
opened, and `uol run --read-only` refuses every method that is not on a fixed list
of reads. Nothing else about node access changes, and the chain-identity check
stays where it is.

## Motivation

The threat, in one sentence a stranger can check: **a program written by someone
else, run with your node configuration, can use `raw_rpc` to call any method your
node serves, including `eth_sendRawTransaction` and `sendrawtransaction`, so
reading a balance and moving funds are the same permission today.**

UOL's guards cover what a program may *contact* (a node must be declared, its
identity is checked against registry-lab, mainnet is refused) and what a program
may *hold* (no key crosses the sidecar boundary). They do not cover what a program
may *ask for*. A wallet's review story is "this program reads balances"; today it
could also be "this program broadcast a transaction", and the difference is
invisible in the declaration.

This cannot stay inside one lab because it changes the language's surface: a new
clause on the node declaration and a new refusal in `raw_rpc`, which is in
`deviations.md` section 29's list of the obvious next steps.

## Design

**A clause on the node declaration.** After `chain` and `network`, an optional
`allow` takes a list of method names:

```
node eth = rpc("http://127.0.0.1:8545") chain "eth" network "devnet"
  allow "eth_getBalance", "eth_call"
```

The list is part of the declaration, so `uol check` and `uol ast` see it, and the
canonical AST carries it in every human language, like every other clause.

**`raw_rpc` requires a declaration.** On a node with no `allow` clause,
`raw_rpc(node, ...)` is refused with `UOL-RPC-010`:

> UOL-RPC-010: raw_rpc needs a declared allowlist on node "eth"; declare
> `allow "eth_getBalance"` or `allow *` and say so in the review

`allow *` is permitted and means what it says: any method. It exists so a program
that genuinely needs the whole surface can say so out loud rather than by
omission. The refusal is raised before any socket is opened, so a refused program
cannot be used to probe what a node serves.

**A method not on the list** is refused with `UOL-RPC-011`, also before any
socket:

> UOL-RPC-011: "eth_sendRawTransaction" is not in node "eth"'s allowlist

**A read-only run.** `uol run --read-only` refuses any method that is not on a
fixed list of reads, regardless of the node's allowlist, with `UOL-RPC-012`. The
list is one table in the code, family by family:

| family | methods |
| --- | --- |
| EVM | `eth_getBalance`, `eth_call`, `eth_blockNumber`, `eth_getTransactionCount`, `eth_estimateGas`, `eth_getBlockByNumber`, `eth_getTransactionReceipt`, `eth_chainId` |
| Bitcoin family | `getblockchaininfo`, `getblockcount`, `getblockhash`, `getblock`, `getrawtransaction`, `scantxoutset`, `getbalance` |
| Solana | `getBalance`, `getGenesisHash`, `getTransaction`, `getLatestBlockhash`, `getSlot`, `getAccountInfo`, `getSignatureStatuses` |

Anything not in that table is refused, including any method that writes. The flag
is a run-time restriction, not a language feature: the same program without the
flag can send what its declaration allows.

**What the check costs.** One string comparison per call against a list that is
known at compile time for the declaration, and against a static table for
`--read-only`. No network round trip is added and no behaviour of an allowed call
changes.

## Security

An attacker who can write a UOL program and have it run with someone's node
configuration loses the ability to send a method that was not declared, and loses
the ability to broadcast at all under `--read-only`. What it does not do:

- **It does not stop a malicious node from lying.** An allowlisted
  `eth_getBalance` can return any number the node likes, and nothing here checks
  the answer. A node is trusted for the data it returns; this RFC is about what
  may be asked, not about whether the reply is true. Cross-checking an answer is a
  different piece of work and this RFC does not claim it.
- **It does not hide the program's traffic.** A node still sees which methods are
  called and when.
- **It does not make `allow *` safe.** It makes it explicit.
- **It does not replace the chain-identity check**, which stays: a declared node
  is still checked against registry-lab before the first call, and mainnet is
  still refused by chain id, network name and genesis hash.

SECURITY-REVIEW.md's item on "which hosts a lab may contact" is adjacent but not
the same: this is about what may be asked of a host already permitted. The
allowlist is tested from the refusal side (a refused method must fail before any
socket is opened, asserted with a node that records connections), and the
read-only table is tested method by method against the mock node.

## Compatibility and migration

A program that uses `raw_rpc` today on a node without an `allow` clause will stop
with `UOL-RPC-010`. That is deliberate: the change is a refusal, not a silent
narrowing, and the message says what to add. Programs that do not use `raw_rpc`
are unaffected, because `balance`, `history`, `sign` and `broadcast` do not go
through the escape hatch. `uol fmt` prints the new clause; `uol ast` gains one
field, which is a canonical-AST change and is the reason this needs an RFC rather
than a pull request.

## Alternatives

- **Default-deny with no escape (`allow *` removed).** Safer, and it breaks any
  program that needs a method we did not think of. A language for wallets should
  let an author say what they mean; the review value is in the declaration, not in
  the impossibility.
- **A per-method allowlist that defaults to the read-only table.** Tempting, and it
  makes `raw_rpc` look safe by default. It hides the decision: a program would
  inherit permissions nobody wrote down.
- **Refusing `raw_rpc` entirely.** Honest and useless: the escape hatch exists
  because nodes serve methods the language does not model, and removing it would
  push users to call nodes outside UOL, where no check applies at all.
- **A capability token passed to `raw_rpc`.** More expressive, more to get wrong,
  and it does not answer the question a reviewer asks, which is "what can this
  program send".

## Open questions

1. Should `allow` accept a prefix or a family wildcard (`eth_*`), or only exact
   names? Exact names are auditable; prefixes are convenient and harder to review.
2. Should `--read-only` also refuse `sign` and `broadcast` outright, rather than
   only the methods they would eventually send?
3. Should the read-only table live in registry-lab so every lab agrees on what a
   read is, or stay in UOL where the refusals are?
