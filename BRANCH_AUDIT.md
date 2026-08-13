# Branch and attribution audit

## Before normalization

- Repository: `MachineLearning-Nerd/icml26-repro-9ylPoHEKed-magnitude-distance`
- Branch: `master` only
- Reachable commit: `80a37761523465fe86a12069633fdd5c1df7acbc`
- Historical author and committer: `repro-loop <loop@repro.local>`
- Historical message claimed “4/6 claims verified (8 pts)” and included a Claude co-author trailer.
- Historical files recorded Torch/POT results that are not rerunnable from this clone.

## After normalization

- Canonical repository: `MachineLearning-Nerd/icml26-magnitude-distance`
- Canonical branch: `main`
- Branch policy: one public branch; no claim-specific branch carries separate evidence.
- Audit commits use `MachineLearning-Nerd <37579156+MachineLearning-Nerd@users.noreply.github.com>`.
- All reachable commit identities are normalized to MachineLearning-Nerd and the unwanted Claude trailer is removed.
- The old `master` branch is deleted after `main` is pushed and made default.

The authoritative claim statuses are in [outputs/verdict.json](outputs/verdict.json), not in historical commit messages.
