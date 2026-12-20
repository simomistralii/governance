# Security review

How a vulnerability report is handled, and which changes need a second look before they merge.
How to *send* a report is in the
[security policy](https://github.com/simomistralii/.github/blob/main/SECURITY.md).

## Roles

| Role | Responsibilities | Held by today |
| --- | --- | --- |
| Security lead | Reads every report, decides severity, coordinates the fix, publishes the advisory, keeps the reporter informed | Simo |
| Security reviewer | Reviews security-sensitive changes and fixes before they merge | Simo |

This is the roadmap's "security committee". It has one member today, so there is no independent
second reviewer yet. Until there is:

- every security-sensitive change carries tests against published vectors or a recorded fixture,
  not only against the lab's own output;
- CI and CodeQL must be green before merge, with no check skipped;
- each lab's README and `SECURITY.md` keep saying plainly that it is unaudited.

People join this group as [GOVERNANCE.md](GOVERNANCE.md) describes.

## Changes that need a security review

- elliptic-curve, field or hash arithmetic, signatures, key derivation, encryption at rest;
- anything that builds, signs or broadcasts a transaction;
- parsing of untrusted input: addresses, keys, transactions, blocks, PSBTs, RPC responses, files;
- endpoint policy: which hosts a lab may contact, redirects, proxies, the local servers;
- new runtime dependencies, and workflow changes that touch secrets or publishing.

The pull request says which of these it touches. The review checks the change against the
standard it implements, not against the code it replaces.

## Handling a report

1. **Acknowledge** within 7 days (a goal), in the private advisory or by email.
2. **Assess** within 30 days (a goal): is it a vulnerability, which versions, how serious. Use
   CVSS where it fits and say so where it does not.
3. **Fix privately** in the advisory's temporary fork, with a test that fails before the fix.
4. **Release** the fix, then **publish** the advisory, crediting the reporter unless they ask
   not to be named. Request a CVE through GitHub when the lab is published as a package.
5. **Follow up**: if the same mistake could exist in another lab, check those labs too and say
   in the advisory that they were checked.

If no fix is ready after 90 days, agree a disclosure date with the reporter.

## Repository settings this process relies on

Each public lab needs **private vulnerability reporting** turned on (Settings → Code security →
Private vulnerability reporting → Enable). [LABS.md](LABS.md) lists where it is still off.
