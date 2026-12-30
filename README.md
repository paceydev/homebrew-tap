# paceydev Homebrew tap

Install [gitforge-mcp](https://github.com/paceydev/gitforge-mcp):

```sh
brew install paceydev/tap/gitforge-mcp
```

Update:

```sh
brew update
brew upgrade paceydev/tap/gitforge-mcp
```

Check the installed version:

```sh
"$(brew --prefix)/bin/gitforge-mcp" --version
```

Read third-party notices offline with `gitforge-mcp --licenses` or open
`$(brew --prefix paceydev/tap/gitforge-mcp)/share/doc/gitforge-mcp/THIRD-PARTY-NOTICES.txt`.

If you previously installed with Cargo, `~/.cargo/bin` may appear first on
PATH. Use `type -a gitforge-mcp` to check which installation your client uses.
Restart your MCP client after upgrading.

## Platforms

Prebuilt macOS and Linux binaries for ARM64 and x86-64. No Rust compiler
required. Linux requires glibc 2.35 or newer; Alpine/musl is unsupported.
The upstream macOS binaries are currently unsigned by a publisher; Developer
ID signing and notarization are planned. Homebrew verifies the pinned archive
checksum. Upstream also publishes GitHub build attestations.

## Maintenance

The tap checks for new stable releases hourly. You can also run **Update formula**
manually on main. The workflow verifies all four checksums and GitHub build
attestations, pushes a version branch and opens a pull request against main.
It dispatches Formula CI for that branch. The updater merges the PR only
when all checks pass, including the required `gate` covering macOS and Linux
on ARM64 and x86-64. GitHub checks the exact tested head again at merge time.

A later run reuses the same open PR after a transient failure. Closing the PR
or marking it as a draft stops automatic merging. A changed branch, moved
base or unexpected PR author requires manual review.

Keep the required `gate` strict (branches must be current), block force
pushes and deletion, and allow GitHub Actions to create pull requests.
Allow pinned `actions/checkout` and `Homebrew/actions/setup-homebrew`.
Only the updater needs write access to contents, pull requests and Actions.
It uses the built-in workflow token and never pushes directly to main.

Manual formula regeneration, after verifying the upstream release:

```sh
python3 scripts/update-formula.py 0.2.7 /path/to/SHA256SUMS
```

Formula definitions and maintenance scripts use the MIT license in LICENSE.
The distributed gitforge-mcp executable retains its upstream MIT OR Apache-2.0
license.
