# RFC 0006: Signing through a KeyHandle in a compiled target

- **Status:** Discussion
- **Author:** simomistralii
- **Created:** 2026-12-20
- **Labs affected:** UOL core (semantic checker, C codegen)
- **Discussion:** https://github.com/simomistralii/governance/pull/6

## Summary

Let a program compiled with `uol build --target c` sign through a `KeyHandle` by
calling a host-provided function, so the key never exists in the compiled program,
and move the refusal from check time to run time so a host has a chance to answer.

## Motivation

The capability gap in one checkable sentence: **today a program that signs must be
interpreted, because `sign` on a `KeyHandle` is refused before the program runs and
the C target refuses everything that touches key material; after this RFC the same
program compiles, and the generated binary asks its host to sign a digest through
one function it does not implement.**

That is the difference between an embedded story that exists and one that is
nominal. A hardware wallet, an HSM or a secure element is a thing outside the
process: the program should hand it a digest and get a signature back. Today it
cannot, because the refusal happens where no host can be consulted.

## Design

Three changes, all of them behavioural rather than syntactic:

1. **`UOL-KEY-001` moves from check time to run time.** `sign(h, chain, payload)`
   where `h` is a `KeyHandle` no longer fails the checker; it fails at run time
   when no adapter answers, with the same code and the same message. The reason is
   that whether an adapter exists is a property of the host, and the checker runs
   before the host is known.
2. **The C target emits a host boundary.** A program that signs compiles to a
   translation unit that declares one function it does not define:

   ```c
   #if defined(__GNUC__)
   __attribute__((weak))
   #endif
   int uol_host_sign(const char *device, const char *label,
                     const unsigned char *digest, size_t digest_len,
                     unsigned char *signature, size_t signature_cap);
   ```

   The generated code calls it, checks the return value, and treats a missing
   symbol (`NULL` under the weak declaration) as "no adapter", refusing with
   `UOL-KEY-001` rather than failing to link. A host that provides the function
   signs; a host that does not gets a clear refusal at run time.
3. **The handle stays opaque in the generated code.** A `KeyHandle` is a
   `struct uol_keyhandle { const char *device; const char *label; }` - a name and a
   label, no key bytes, no way to construct one from data - and `print`, string
   conversion and `software_export` still refuse with `UOL-KEY-002`, at build time
   for the compiled target and at run time for the interpreter.

What the generated program can therefore do: name a device and a label, pass a
digest, receive a signature, and refuse everything else. What it cannot do: hold key
material, export it, print the handle, or sign without a host that implements one
function.

## Security

What an attacker gains if this is wrong: a signing oracle that signs digests the
program did not intend, or a compiled program that appears to hold a key.

- The generated code contains no key material and no derivation. It cannot read a
  key because there is nothing to read; the only thing it can do is ask.
- The digest is built by the program, so the host must display what it is signing.
  This RFC does not specify that interface - it is the host's, not the language's -
  and the docs will say a host that signs blind is a host that can be tricked.
- The weak symbol means the refusal is a UOL code at run time, not a linker error
  nobody can read.
- `UOL-KEY-002` stays a refusal in every direction, so the handle cannot become a
  byte string through printing, formatting or export.
- The check-time refusal was a real safety property: a program that could never work
  was rejected before it ran. Moving it to run time gives that up. The tradeoff is
  the point of this RFC, and it should be argued rather than assumed - see
  Alternatives.

## Compatibility and migration

A program that signs through a `KeyHandle` currently fails `uol check`. After this
RFC it passes the check and fails at run time without an adapter. That is a visible
change: `uol check` becomes less strict for exactly this call, and the docs will say
so in `docs/limits.md` and in the deviations entry. Nothing else changes; the
interpreter's behaviour on a host with no adapter is the same refusal, later.

## What this does not solve

- **No device is claimed.** The only thing that can sign in this repository's tests
  is a stub that returns a fixed signature; a test that signs through it proves the
  plumbing, not a hardware wallet, and it will say so.
- Constant-time behaviour, pin entry, user confirmation on the device, and the
  display of what is being signed are all the host's, not this language's.
- Key derivation on the host, and any adapter protocol (APDU, WebAuthn, PKCS#11).
- Signing through a `KeyHandle` in the JavaScript or WebAssembly targets, which
  have no equivalent boundary and keep refusing (`UOL-CODEGEN-002`/`003`).
- The audit log's record of a key access through a host adapter: the log entry is
  written by the program, and a host that signs without the program asking is
  outside what this can see.

## What is testable here, and how it will be proven

- **The plumbing**: a program that signs through a `KeyHandle` compiles for C,
  links against a stub adapter that returns a known value, runs, and prints what the
  stub returned. The stub is labelled a stub in the test and in the docs.
- **The refusals**: the same program with no adapter refuses at run time with
  `UOL-KEY-001`; `print(h)`, `str(h)` and `software_export(h)` refuse with
  `UOL-KEY-002` after compilation, with the same code the interpreter gives.
- **The absence of key material**: a test reads the generated C and asserts that it
  contains no key bytes, no derivation call and no field that could hold a secret -
  the check is mechanical, so it can be reviewed rather than trusted.
- **A real signature, if an adapter exists**: the honest end state is a test that
  signs with a real device on a machine that has one, and that test skips with a
  reason elsewhere. It is not claimed until it runs.

## Current state, for the delta

- `sign(h, "eth", "deadbeef")` where `h` is a `KeyHandle` is refused today at check
  time: `UOL-KEY-001: signing with a KeyHandle needs a device adapter, which this
  build does not implement`.
- `uol build --target c` refuses a program in `mode sign` with `UOL-CODEGEN-005`, and
  one with a `secure { ... }` block with `UOL-CODEGEN-004`.
- `print(h)` and `software_export(h)` are refused with `UOL-KEY-002`.

After acceptance: the first compiles and refuses at run time without a host; the
second and third are unchanged.

## Alternatives

- **Keep the check-time refusal and have no compiled signing path.** This is today's
  state, and it is the safe answer. It is rejected only because it makes the
  embedded story unreachable, and the language claims to be for wallets.
- **Generate the key handling into the binary.** Rejected outright: it puts key
  material in a process, which is the thing `KeyHandle` exists to prevent, and it
  would mean reimplementing derivation in C.
- **A new declaration for adapters (`host signer ...`).** Rejected as a first step:
  it is new syntax for a boundary that needs no syntax, and it would need this RFC
  anyway.
- **Move the refusal to run time for every target, including the interpreter.**
  This is what the RFC does, and it is the part worth arguing about: it trades an
  early refusal for a reachable capability, everywhere, not only in C.

## Open questions

- Is trading the check-time refusal for a compiled signing path worth it? This is
  the whole RFC in one question.
- Should the host boundary be one function taking a digest, or should it take the
  unsigned transaction so the host can display it? The second is better for security
  and worse for portability, and it decides what a host has to implement.
- Should the weak symbol be a GCC extension or a required definition with a stub
  the program links? The extension keeps one file, the stub keeps it portable.
