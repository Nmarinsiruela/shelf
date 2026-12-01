import json
from datetime import date

from shelf.store import Store
from tests.support import ShelfTestCase

TODAY = date(2026, 12, 1)


def book(book_id, status, finished_at=None, added_at="2000-01-01T00:00:00+00:00"):
    """One book as it is stored in the shelf file."""
    return {
        "id": book_id,
        "title": f"Book {book_id}",
        "author": "Some Author",
        "status": status,
        "added_at": added_at,
        "finished_at": finished_at,
    }


class StatsTestCase(ShelfTestCase):
    def write_shelf(self, *books) -> None:
        self.shelf_path.write_text(json.dumps(list(books)), encoding="utf-8")

    def count_lines(self, today=TODAY) -> list[str]:
        from shelf.commands.stats import count

        return count(Store(self.shelf_path).load(), today=today)


class CountTest(StatsTestCase):
    def test_counts_each_status_and_the_books_finished_this_year(self):
        self.write_shelf(
            book(1, "to-read"),
            book(2, "reading"),
            book(3, "to-read"),
            book(4, "bogus"),
            book(5, "done", "2026-03-10T12:00:00+00:00"),
            book(6, "done", "2026-01-01T00:00:00+00:00"),
            book(7, "done", "2025-12-31T23:59:59+00:00"),
        )

        self.assertEqual(self.count_lines(), [
            "to-read: 2",
            "reading: 1",
            "done: 3",
            "finished this year: 2",
        ])

    def test_only_books_finished_inside_the_calendar_year_count(self):
        self.write_shelf(
            book(1, "done", "2025-12-31T23:59:59+00:00"),
            book(2, "done", "2026-01-01T00:00:00+00:00"),
            book(3, "done", "2026-12-31T23:59:59+00:00"),
            book(4, "done", "2027-01-01T00:00:00+00:00"),
        )

        self.assertEqual(self.count_lines()[2:], ["done: 4", "finished this year: 2"])

    def test_the_year_is_taken_in_utc(self):
        cases = [
            ("2026-01-01T00:30:00+01:00", 0),  # 2025-12-31 23:30 in UTC
            ("2025-12-31T23:30:00-01:00", 1),  # 2026-01-01 00:30 in UTC
            ("2026-01-01T00:30:00", 1),  # no offset: read as UTC
            ("2025-12-31T23:30:00", 0),
        ]
        for finished_at, expected in cases:
            with self.subTest(finished_at=finished_at):
                self.write_shelf(book(1, "done", finished_at))

                self.assertEqual(self.count_lines()[3], f"finished this year: {expected}")

    def test_a_book_added_as_done_counts_like_any_finished_book(self):
        added = "2026-05-01T10:00:00+00:00"
        self.write_shelf(book(1, "done", finished_at=added, added_at=added))

        self.assertEqual(self.count_lines()[2:], ["done: 1", "finished this year: 1"])

    def test_an_unknown_status_is_not_counted_in_any_line(self):
        self.write_shelf(
            book(1, "to-read"),
            book(2, "bogus"),
            book(3, "Done", "2026-05-01T10:00:00+00:00"),
        )

        self.assertEqual(self.count_lines(), [
            "to-read: 1",
            "reading: 0",
            "done: 0",
            "finished this year: 0",
        ])

    def test_a_done_book_without_a_valid_finished_at_is_not_finished_this_year(self):
        self.write_shelf(
            book(1, "done", None),
            book(2, "done", "not a date"),
            book(3, "done", ""),
            book(4, "done", "2026-05-01T10:00:00+00:00"),
        )

        self.assertEqual(self.count_lines()[2:], ["done: 4", "finished this year: 1"])


class StatsCommandTest(StatsTestCase):
    def test_prints_the_four_lines_in_order(self):
        self.write_shelf(
            book(1, "to-read"),
            book(2, "reading"),
            book(3, "done", "2000-06-01T12:00:00+00:00"),
        )

        result = self.shelf("stats")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout, "to-read: 1\nreading: 1\ndone: 1\nfinished this year: 0\n"
        )
        self.assertEqual(result.stderr, "")

    def test_an_empty_shelf_prints_zeros_and_is_not_created(self):
        result = self.shelf("stats")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout, "to-read: 0\nreading: 0\ndone: 0\nfinished this year: 0\n"
        )
        self.assertFalse(self.shelf_path.exists())

    def test_stats_does_not_modify_the_shelf_file(self):
        self.write_shelf(book(1, "done", "2000-06-01T12:00:00+00:00"))
        before = (self.shelf_path.read_bytes(), self.shelf_path.stat().st_mtime_ns)

        result = self.shelf("stats")

        self.assertEqual(result.returncode, 0, result.stderr)
        after = (self.shelf_path.read_bytes(), self.shelf_path.stat().st_mtime_ns)
        self.assertEqual(before, after)
