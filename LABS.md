# Labs covered

Every public repository under [github.com/simomistralii](https://github.com/simomistralii) follows
these rules. The table lists the labs and where their own policy files live; where a lab has none,
GitHub shows the default from [simomistralii/.github](https://github.com/simomistralii/.github).

"Private reporting" is GitHub's private vulnerability reporting, checked on 2026-12-20. It is the
only reporting channel, so where it is off, a reporter has no private way in until it is turned on.

| Lab | SECURITY.md | CONTRIBUTING.md | Private reporting |
| --- | --- | --- | --- |
| [np-lab](https://github.com/simomistralii/np-lab) | own | own | off |
| [pcc-lab](https://github.com/simomistralii/pcc-lab) | default | own | off |
| [ecdlp-lab](https://github.com/simomistralii/ecdlp-lab) | own | own | off |
| [curvecheck](https://github.com/simomistralii/curvecheck) | own | own | off |
| [hd-wallet-lab](https://github.com/simomistralii/hd-wallet-lab) | own | own | off |
| [walletlab](https://github.com/simomistralii/walletlab) | own (`docs/`) | default | off |
| [watchlab](https://github.com/simomistralii/watchlab) | own | default | off |
| [chainlab](https://github.com/simomistralii/chainlab) | own | own | off |
| [explorerlab](https://github.com/simomistralii/explorerlab) | own | own | off |
| [registry-lab](https://github.com/simomistralii/registry-lab) | own | own | off |
| [rpc-mesh](https://github.com/simomistralii/rpc-mesh) | own | own | off |
| [indexer-lab](https://github.com/simomistralii/indexer-lab) | own | own | off |
| [uol](https://github.com/simomistralii/uol) | own | default | off |

## Turning on private reporting

For each lab: **Settings → Code security** (or **Advanced Security**) → **Private vulnerability
reporting** → **Enable**. Then change its row above to `on`.

## Adding a lab

When a new lab goes public, add its row here in the same week, and either give it its own
`SECURITY.md` that points to the shared policy or let the default apply.
