# governance

How the simomistralii labs are run: who decides what, how a change that spans labs is proposed,
and who looks at a security report.

| Document | What it covers |
| --- | --- |
| [GOVERNANCE.md](GOVERNANCE.md) | Roles, how decisions are made, how the rules change |
| [SECURITY-REVIEW.md](SECURITY-REVIEW.md) | Security roles, which changes need a security review, how a report is handled |
| [rfcs/](rfcs/README.md) | The RFC process and its [template](rfcs/0000-template.md) |
| [LABS.md](LABS.md) | Every lab these rules cover, and where its own policy files are |

The day-to-day files a contributor reads first (security policy, contributing guide, code of
conduct) are in [simomistralii/.github](https://github.com/simomistralii/.github), because GitHub
shows them on every repository that has none of its own.

## Checks

`python tools/check_rfcs.py` checks that every RFC has the required header and sections, a valid
status, a file name that matches its number and a row in the index, and that every relative link
in these documents points to a file that exists. CI runs it, with its tests, on every pull request.
