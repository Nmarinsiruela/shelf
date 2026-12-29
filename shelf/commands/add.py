"""shelf add TITLE AUTHOR [--status STATUS]"""

from __future__ import annotations

import argparse

from shelf.models import STATUSES
from shelf.store import Store


class Title(argparse.Action):
    """Store the title, rejecting one that is empty or only whitespace."""

    def __call__(self, parser, namespace, value, option_string=None):
        if not value.strip():
            parser.error("title must not be empty")
        setattr(namespace, self.dest, value)


class Status(argparse.Action):
    """Store the status, rejecting one that is not in STATUSES."""

    def __call__(self, parser, namespace, value, option_string=None):
        if value not in STATUSES:
            parser.error(f"unknown status {value!r} (use to-read, reading or done)")
        setattr(namespace, self.dest, value)


def register(subparsers) -> None:
    parser = subparsers.add_parser("add", help="add a book to your shelf")
    parser.add_argument("title", action=Title)
    parser.add_argument("author")
    parser.add_argument(
        "--status", default="to-read", action=Status, help="to-read (default), reading or done"
    )
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    book = store.add(args.title, args.author, args.status)
    print(f"Added {book}")
    return 0
