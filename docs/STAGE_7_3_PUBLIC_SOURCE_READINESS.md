# Stage 7.3 • GitHub source readiness

**CONDITIONAL • 22 December 2026.** The owner must approve the exact final revision separately before publication. No remote, push, release archive, deployment or binary distribution was authorized. Personal use on trusted loopback is the supported environment. This support boundary does not restrict AGPL rights.

## Scope and decision

The owner described personal Codex-assisted development, no known competing claims and authority limited to material owned or licensable by him. He approved the sanitized history and public attribution subject to privacy and licensing verification. He authorized an additional AGPL-3.0-only grant throughout the original 81 commits. Earlier MIT grants and third-party rights survive. See [license evidence and provenance](LICENSING.md) and [notices](../THIRD_PARTY_NOTICES.md).

No specific incompatible grant or mandatory runtime change was identified for these sources. Repository evidence cannot independently establish originality of every contribution. No third-party wheels, native libraries or model weights are included. Confirm integrated resource rights and corresponding source with Artifex before any future bundling. Shared hosting, binaries and containers remain blocked. A source archive would require its own review.

The owner accepts the documented residual dependency risks for this source-only candidate subject to verification, accurate disclosure and final approval. The [eight advisory records](KNOWN_DEPENDENCY_ADVISORIES.md) were rechecked individually. All still affect the pins with no listed fix. Embedded Rust storage, application-provided vectors, fixed configuration, owner checks and the absence of affected JSON calls in the assessed workflows support this limited exception. It expires on materially changed exposure. Untrusted local processes, hostile documents and plaintext storage remain risks. CI continues to report failures. See [Stage 7.2](STAGE_7_2_RELEASE_ASSESSMENT.md).

## Revision and checks

- Base devmentor-v2 at `70197b7bd89989cc91461f1eb143e32fc0b9ccbb`, 81 reachable commits, clean, no remote. The licensing commit is `d482385066924eb7aa01b35dfa1e881a775c83e1`. Final count **83**. The final HEAD is the commit adding this report. Resolve its full ID with the command below. Embedding a commit's own hash in its contents would change that hash.
- Changed at root: LICENSE, CONTRIBUTING.md, THIRD_PARTY_NOTICES.md, README.md and SECURITY.md. Under docs: HISTORICAL_MIT.txt, LICENSING.md, KNOWN_DEPENDENCY_ADVISORIES.md, SECURITY.md, FEATURE_MATRIX.md, V2_PROGRESS.md, V2_TEST_REPORT.md, STAGE_7_2_RELEASE_ASSESSMENT.md and this report.
- Compared the license with [GNU's text](https://www.gnu.org/licenses/agpl-3.0.txt) by SHA-256 on LF bytes, `0d96a4ff68ad6d4b6f1f30f713b18d5184912ba8dd389f86aa7710db079abcb0`. Historical MIT blob matches the base. Reviewed the 2.2 source package, upstream licensing, asset history and notices.
- Checked Git integrity, author identity, tracked paths, reachable commit and text blob patterns for keys, private paths and email addresses. The private-key header in test_projects.py is a rejection fixture without key data. No confirmed private configuration, personal records or usable secret found. Binary visual review relies on [Stage 7.1](STAGE_7_1_RELEASE_CLEARANCE.md). Screening is not a guarantee.
- Documentation-only diff. No runtime, UI, prompts, dependency manifests, lockfiles, tests, CI or behavior changed. Historical Stage 7.1 results were 390 backend and 24 frontend passes, successful lint, type checks and build, clean npm audits and an unresolved Python audit. No new installation, inference, suite, browser run or full dependency audit in this stage.

## Publication runbook for the owner

> Historical instructions only. The owner has since configured a private origin on main. Do not use the repository creation or push commands below. Follow [Stage 7.4](STAGE_7_4_CI_VERIFICATION.md) for private CI verification. Public release still needs separate approval.

Only after separate approval, run in the sanitized checkout using PowerShell and GitHub CLI authenticated as the intended owner. Confirm the displayed SHA against the approved handoff, review the current advisories and stop on any mismatch. Use a new empty repository. Never fetch private history.

```powershell
$tip = git log -1 --format=%H --diff-filter=A -- docs/STAGE_7_3_PUBLIC_SOURCE_READINESS.md
$tip
if (!$tip -or (git rev-parse HEAD) -ne $tip -or (git branch --show-current) -ne 'devmentor-v2') { throw 'Unexpected revision' }
if ((git status --porcelain) -or (git remote) -or (git rev-list --count HEAD) -ne '83') { throw 'Check candidate' }
git fsck --full --strict
if ($LASTEXITCODE) { throw 'Integrity check failed' }
git shortlog -sne HEAD
$repo = 'Ritesh0052/DevMentor-AI-Public'
gh repo create $repo --public
if ($LASTEXITCODE) { throw 'Stop before pushing' }
git remote add origin "https://github.com/$repo.git"
if ($LASTEXITCODE) { throw 'Check remote' }
git -c push.followTags=false push origin HEAD:refs/heads/devmentor-v2
if ($LASTEXITCODE) { throw 'Check remote status' }
gh repo edit $repo --default-branch devmentor-v2
```

Under repository Settings → Advanced Security, enable [private vulnerability reporting](https://docs.github.com/en/code-security/security-advisories/working-with-repository-security-advisories/configuring-private-vulnerability-reporting-for-a-repository), dependency graph and [Dependabot alerts](https://docs.github.com/en/code-security/dependabot/dependabot-alerts/configuring-dependabot-alerts). Check the reporting button under Security → Advisories, alert recipients and detected manifests. Review Actions failures without suppressing advisories.

Confirm the only public branch has the approved SHA. The identical Git commit identifies the same tree, parents, messages and dates. Compare all 83 public commits against the local list and inspect GitHub's author links for the approved account.

```powershell
git ls-remote --heads origin
$public = gh api --paginate "repos/$repo/commits?sha=devmentor-v2&per_page=100" --jq '.[].sha'
if ($LASTEXITCODE -or $public.Count -ne 83 -or $public[0] -ne $tip -or (Compare-Object (git rev-list HEAD) $public)) { throw 'History mismatch' }
git log HEAD --format='%an %ae | %cn %ce' | Sort-Object -Unique
```

Expect only Ritesh Verma with GitHub noreply ID 120048597+Ritesh0052 for both roles. Keep backup refs local.
