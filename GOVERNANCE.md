# Governance

## The short version

The labs have one maintainer, Simo ([@simomistralii](https://github.com/simomistralii)), who
makes the final call. What this document adds is *how* calls are made: in public, with reasons
written down, and through an RFC whenever a change reaches beyond one lab.

## Roles

| Role | What it does | Held by today |
| --- | --- | --- |
| Maintainer | Merges, releases, decides RFCs, owns the roadmap | Simo |
| Security lead | Triages vulnerability reports, publishes advisories | Simo |
| Security reviewer | Second review on security-sensitive changes | Simo (see below) |
| Code of conduct enforcement | Handles conduct reports | Simo |
| Contributor | Anyone who opens an issue, a pull request or an RFC | Everyone |

Every role is held by one person today. Where these documents describe a two-person check, it is
the target the process is built for, and [SECURITY-REVIEW.md](SECURITY-REVIEW.md) says what
stands in for it until a second person holds the role.

## How decisions are made

1. **Inside one lab:** in the pull request. The maintainer merges when CI is green and the change
   does what it says. A declined pull request gets a written reason.
2. **Across labs, or breaking:** through an RFC (see [rfcs/README.md](rfcs/README.md)). That
   covers a shared format or interface (a registry schema, an RPC policy, a CLI that other labs
   call), a change to which hosts a lab may contact, any change to cryptography, signing or key
   handling, and any change to these documents.
3. **Security fixes:** handled privately first, as [SECURITY-REVIEW.md](SECURITY-REVIEW.md) says,
   and explained in public once released.

The maintainer decides an RFC after its comment period and writes the reason on the pull request,
whether it is accepted or not. Silence is not acceptance.

## Adding people to a role

Anyone can be proposed for a role, including themselves, through an RFC that links the work they
have done on the labs. A security reviewer should already have had security-relevant changes
merged. Adding a person changes the "Held by today" column above in the same pull request.

A person leaves a role by saying so, or after an RFC when they have been inactive for six months.

## Conflicts of interest

Anyone reviewing or deciding a change that benefits them, their employer or a project they work
on says so on the pull request.

## Changing these rules

By RFC, like any other cross-lab change.
