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
attestations, pushes a version branch and dispatches Formula CI. It fast-forwards
main to the exact tested commit after installation tests pass on macOS and Linux on ARM64
and x86-64. If the branch differs from the generated update or main moves,
the workflow stops for review. Rerun the workflow after a transient CI failure.

Repository setup: allow pinned
`actions/checkout` and `Homebrew/actions/setup-homebrew`; protect main with
required `gate` and block force pushes/deletion. Workflow tokens are read-only
except the update job, which can write contents and dispatch tests.
No cross-repository write credential is required.

Manual formula regeneration, after verifying the upstream release:

```sh
python3 scripts/update-formula.py 0.2.6 /path/to/SHA256SUMS
```

Formula definitions and maintenance scripts use the MIT license in LICENSE.
The distributed gitforge-mcp executable retains its upstream MIT OR Apache-2.0
license.
