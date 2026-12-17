# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
uv run gh-notifications     # Run the app
uv run ruff check .         # Lint
uv run ruff format .        # Format
uv add <pkg>                # Add dependency
uv add --dev <pkg>          # Add dev dependency
```

## Architecture

Three modules inside `gh_notifications/`:

- **`cli.py`** — Entry point (`main`). Without a command it starts the TUI, imported only then since Textual takes a second to load; `--json` prints the unread notifications and `open <id>` opens one and marks it read, both for scripts such as a status bar. Owns `run_on_change()`, shared with the TUI.
- **`gh.py`** — Stateless wrapper around the `gh` CLI. All GitHub API calls go through `subprocess.run(["gh", "api", ...])`, relying on the user's existing `gh auth` session. Exposes a `Notification` dataclass and functions for fetch/read/unsubscribe/open. Pull request state (`PullRequestInfo`: merged/draft, review decision, latest review and comment, CI) comes from a separate batched GraphQL query in `fetch_pull_request_info()`, run after the notifications are fetched so the table renders first and is enriched afterwards. `page_url()` asks the API for a notification's page, since a comment's API URL does not map to its anchor on the page.
- **`app.py`** — Textual TUI. `NotificationsApp` owns all state (`_notifications`, `_filtered`, `_selected`, `_filter_text`). API calls run in background threads via `@work(thread=True)` with UI updates through `call_from_thread()`. Modal screens handle filtering (`FilterInput`) and detail view (`DetailScreen`). After a change on GitHub (mark read, mark all read, unsubscribe), `_finish_change()` renders, runs the `--on-change` command through the shell with its output discarded (it would draw over the TUI), and reports errors, the command's exit code included, in the status bar.

Entry point: `gh_notifications.cli:main`.

## Releasing

Installation is `uv tool install` from a git tag; there is no PyPI or Homebrew publishing.

`main` takes squash-merged pull requests only, the release too:

1. Open a `chore: release X.Y.Z` pull request that bumps the version (`uv version X.Y.Z`, which updates `uv.lock` too) and the pinned tag in the README install command, with the release notes in its body, and squash-merge it.
2. Tag the merge commit of that pull request, not `origin/main`, and push the tag: `git tag -a vX.Y.Z --cleanup=whitespace -F <notes> "$(gh pr view <n> --json mergeCommit --jq .mergeCommit.oid)" && git push origin vX.Y.Z`.
3. `.github/workflows/release.yml` runs on the tag: it fails if the tag does not match the project version, lints with ruff, builds the sdist and wheel with `uv build`, and publishes them as a GitHub Release with generated notes.

## Notes

- Browser opening uses macOS `open` command (not cross-platform yet).
- `ruff` rule `E501` (line length) is not enforced.
