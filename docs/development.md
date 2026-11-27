# Development

## Environment

Enter the Nix development shell for Python 3.14+ and `uv`:

```sh
nix develop
```

Use `uv` 0.12.4. Development dependencies are pinned in `uv.lock`; packaging uses `uv_build==0.12.4`. CI runs checks and tests on Python 3.14 and 3.15.

## Commands

```sh
make dev            # uv sync --locked
make check          # ruff, mypy, and ty
make test           # pytest
make build          # uv build --no-sources
make release-check  # build and test installed wheel + sdist
```

## Releases

Releases publish to GitHub Releases and PyPI. To prepare a release, update `project.version` in `pyproject.toml`, run `uv lock`, and verify locally:

```sh
make dev check test
RELEASE_TAG=v0.1.1 make release-check  # match the new version
```

`release-check` rejects a mismatched tag before building, runs `uv build --no-sources`, installs the wheel and sdist separately in temporary virtual environments outside the checkout, and verifies metadata, `py.typed`, and runtime behavior. Verified wheels, sdist, `SHA256SUMS`, and a hashed `index.html` are written to `dist/release/`. Without `RELEASE_TAG`, the check uses `pyproject.toml`'s version.

Commit the version bump and `uv.lock`, then push a matching `vVERSION` tag (`X.Y.Z`, `X.Y.ZaN`, `X.Y.ZbN`, or `X.Y.ZrcN`; prerelease tags publish as GitHub prereleases without changing latest):

- Only `v*` tag pushes reachable from the default branch in the canonical repository can publish; manual workflow dispatch uploads Actions artifacts only.
- Existing GitHub releases are never overwritten. If publication fails after creating a draft, inspect the draft before completing or deleting it.
- After GitHub publication, a separate `pypi` environment job publishes only the verified wheel and sdist to PyPI via Trusted Publishing with attestations (owner `denismaciel`, repository `typed-registry`, workflow `release.yml`, environment `pypi`, no checkout or build step, no PyPI API token).
- If PyPI publication fails after GitHub publication succeeds, rerun only the failed `pypi` job; do not replace the GitHub release or reuse a published version.

## Installing from GitHub Releases

To pin directly against a release's hashed flat wheel index instead of PyPI:

```sh
uv add --no-index --find-links https://github.com/denismaciel/typed-registry/releases/download/v0.1.1/index.html typed-registry==0.1.1
```
