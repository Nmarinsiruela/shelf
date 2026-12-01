"""shelf stats"""

from __future__ import annotations

import argparse
from datetime import date, datetime, timezone

from shelf.models import STATUSES, Book
from shelf.store import Store


def register(subparsers) -> None:
    parser = subparsers.add_parser("stats", help="count your books by status")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    for line in count(store.load()):
        print(line)
    return 0


def count(books: list[Book], today: date | None = None) -> list[str]:
    """The lines ``shelf stats`` prints: one per status, then the books finished this year.

    "This year" is the year of ``today``, which defaults to the current date in
    UTC, the time zone of the stored timestamps. A book whose status is not one
    of ``STATUSES`` is not counted in any line.
    """
    if today is None:
        today = datetime.now(timezone.utc).date()
    counts = dict.fromkeys(STATUSES, 0)
    finished_this_year = 0
    for book in books:
        if book.status not in counts:
            continue
        counts[book.status] += 1
        if book.status == "done" and finished_year(book) == today.year:
            finished_this_year += 1
    lines = [f"{status}: {number}" for status, number in counts.items()]
    lines.append(f"finished this year: {finished_this_year}")
    return lines


def finished_year(book: Book) -> int | None:
    """The year ``book`` was finished in UTC, or None if ``finished_at`` is not a timestamp.

    A timestamp without an offset is read as UTC, since that is how the store
    writes them.
    """
    try:
        finished = datetime.fromisoformat(book.finished_at)
        if finished.tzinfo is None:
            finished = finished.replace(tzinfo=timezone.utc)
        return finished.astimezone(timezone.utc).year
    except (TypeError, ValueError, OverflowError):
        return None
