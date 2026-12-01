# gh-notifications

A terminal UI for GitHub notifications, built with [Textual](https://textual.textualize.io/) and powered by the `gh` CLI.

## Prerequisites

- [gh](https://cli.github.com/) installed and authenticated (`gh auth login`)
- Python 3.14+
- [uv](https://docs.astral.sh/uv/)

## Install

Latest release:

```bash
uv tool install gh-notifications --from git+https://github.com/denrou/gh-notifications.git@v0.4.0
```

Or the tip of `main`:

```bash
uv tool install gh-notifications --from git+https://github.com/denrou/gh-notifications.git
```

Upgrade with `uv tool upgrade gh-notifications`, or re-run the install command with a newer tag.

To use it as a `gh` subcommand, add an alias:

```bash
gh alias set notifications --shell 'gh-notifications "$@"'
```

Then run it with:

```bash
gh notifications
```

### From source

```bash
git clone https://github.com/denrou/gh-notifications.git
cd gh-notifications
uv run gh-notifications
```

## Columns

For pull request notifications, the list shows the state of the pull request itself, fetched in one batched GraphQL request after the notifications load:

| Column     | Values                                                                          |
| ---------- | ------------------------------------------------------------------------------- |
| `State`    | `open`, `draft`, `merged`, `closed` (subject type otherwise)                    |
| `Review`   | `approved`, `changes`, `pending`, plus `CI!` when checks fail                   |
| `Activity` | `review`, `comment` or `review+comment` newer than your last read of the thread |

The detail view (`Enter`) adds the latest reviewer and verdict, the latest commenter, and the CI state.

## Keybindings

| Key     | Action                    |
| ------- | ------------------------- |
| `j`/`k` | Navigate down/up          |
| `Enter` | Show notification details |
| `s`     | Select/deselect row       |
| `a`     | Select/deselect all       |
| `/`     | Filter (regex)            |
| `c`     | Clear filter              |
| `r`     | Mark as read              |
| `R`     | Mark all as read          |
| `u`     | Unsubscribe               |
| `o`     | Open in browser           |
| `g`     | Refresh                   |
| `q`     | Quit                      |

## Status bars

A status bar that shows your unread count polls GitHub on its own schedule, so it lags behind what you do here. `--on-change` runs a shell command after notifications are marked read or unsubscribed (`r`, `R`, `u`), so the bar can refresh right away:

```bash
gh alias set notifications --shell 'gh-notifications --on-change ~/bin/refresh-status-bar "$@"'
```

The command's output is discarded, since it would draw over the screen; if it fails, its exit code shows in the status line.

A status bar can also list the notifications and open them. `--json` prints the unread notifications, the list the TUI shows, without opening it:

```json
[
  {
    "id": "27744557473",
    "repo": "denrou/gh-prs",
    "type": "PullRequest",
    "number": 57,
    "title": "feat!: --json lists the attention view, and --count is gone",
    "reason": "review_requested",
    "updatedAt": "2026-12-01T21:59:44Z"
  }
]
```

`number` is `null` for a subject that is neither an issue nor a pull request. `open <id>` opens a notification's page at its latest comment and marks it read, then runs `--on-change`, so a click in a menu does what `o` and `r` do here:

```bash
gh notifications open 27744557473
```

## Releasing

A `chore: release X.Y.Z` pull request bumps the version (`uv version X.Y.Z`) and the tag pinned above. Once it is merged, tag its merge commit and push the tag:

```bash
git tag -a v0.4.0 -m "v0.4.0" <merge commit> && git push origin v0.4.0
```

The [Release workflow](.github/workflows/release.yml) checks that the tag matches the version, lints, builds the sdist and wheel, and publishes them as a GitHub Release with generated notes.

## License

MIT
