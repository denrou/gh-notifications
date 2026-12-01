"""Command line entry point: the TUI, or a one-shot command for scripts."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from importlib.metadata import version
from typing import TypedDict

from gh_notifications.gh import (
    Notification,
    fetch_notification,
    fetch_notifications,
    mark_as_read,
    open_in_browser,
)


def run_on_change(command: str) -> str | None:
    """Run the --on-change command; return why it failed, if it did."""
    # Deliberate: in the TUI its output would draw over the screen, so it goes nowhere.
    result = subprocess.run(
        command,
        shell=True,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    if result.returncode != 0:
        return f"--on-change command exited with {result.returncode}"
    return None


class NotificationSummary(TypedDict):
    """A notification as --json prints it, the shape a status bar reads."""

    id: str
    repo: str
    type: str
    number: int | None
    title: str
    reason: str
    updatedAt: str


def _summary(n: Notification) -> NotificationSummary:
    return {
        "id": n.id,
        "repo": n.repo,
        "type": n.type,
        "number": n.number,
        "title": n.title,
        "reason": n.reason,
        "updatedAt": n.updated_at,
    }


def _print_json() -> int:
    try:
        notifications = fetch_notifications()
    except RuntimeError as e:
        print(e, file=sys.stderr)
        return 1
    print(json.dumps([_summary(n) for n in notifications], indent=2))
    return 0


def _open(thread_id: str, on_change: str | None) -> int:
    try:
        notification = fetch_notification(thread_id)
        open_in_browser(notification)
        mark_as_read(thread_id)
    except RuntimeError as e:
        print(e, file=sys.stderr)
        return 1
    if on_change and (failure := run_on_change(on_change)):
        print(failure, file=sys.stderr)
        return 1
    return 0


def _thread_id(value: str) -> str:
    # It goes into an API path, so anything but digits could reach another endpoint.
    if not value.isascii() or not value.isdigit():
        raise argparse.ArgumentTypeError(f"not a notification id: {value!r}")
    return value


def main() -> None:
    """Start the TUI, or run the one-shot command the arguments name."""
    parser = argparse.ArgumentParser(
        prog="gh-notifications",
        description="TUI for GitHub notifications powered by gh CLI.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {version('gh-notifications')}",
    )
    parser.add_argument(
        "--on-change",
        metavar="COMMAND",
        help="shell command to run after notifications are marked read or "
        "unsubscribed, e.g. to refresh a status bar showing the unread count",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="print the unread notifications as JSON instead of opening the TUI",
    )
    commands = parser.add_subparsers(dest="command", metavar="COMMAND")
    open_parser = commands.add_parser(
        "open",
        help="open a notification's page in the browser and mark it read",
        description="Open a notification's page in the browser, at its latest "
        "comment, and mark it read.",
    )
    open_parser.add_argument(
        "thread_id", type=_thread_id, metavar="ID", help="notification id"
    )
    args = parser.parse_args()

    if args.command == "open":
        if args.json:
            parser.error("--json does not apply to open")
        sys.exit(_open(args.thread_id, args.on_change))
    if args.json:
        sys.exit(_print_json())

    # Deliberate: Textual takes a second to import, which a script's call would wait on.
    from gh_notifications.app import NotificationsApp

    NotificationsApp(on_change=args.on_change).run()
