# D-0001: C2 (file versions) merges before C1 (tags)

- **Date:** 2026-12-29
- **Status:** accepted
- **Order:** Track A, then C2 (#12), then C1 (#11).

## Context

Both changes touch the shelf file, from different sides:

- **C2** wraps it as `{"version": N, "books": [...]}` (`Store.load`, `Store.save`, `SCHEMA_VERSION`).
- **C1** adds `tags` to every book (`Book`).

Git merges them cleanly in either order. The risk is a file saved while only one of
them is on `main`.

This decision builds on two rules already in the issues:

- **C2:** a bare list is version 1, and version 2 holds today's book objects.
- **C1:** files without tags must still load.

## Decision

C2 merges first. C1 rebases on it and moves the file to version 3.

## Reason

- **A clear file between the merges.** With C2 first, a book saved in between is version 2 with today's six fields. With C1 first, tagged books would be saved as a bare list, and "version 1" would mean two shapes.
- **The second change's mistakes get caught.** C2's pin test fails if C1 adds a field without bumping the version. With C1 first, nothing would stop C2's migration from dropping `tags`.

## Obligations

**C2 (first):**

- Move books only through `Book.from_dict` and `Book.to_dict`, so a field added later survives.
- Give each version its own entry in the pin test.
- Report an unknown version as `shelf: error: unsupported shelf file version N` (exit 1).

**C1 (second):**

1. Rebase on `main` after C2 merges, before review.
2. Make `tags` default to `[]`, so version 1 and 2 files load.
3. Set `SCHEMA_VERSION = 3` and add a version 3 pin entry. Don't edit the earlier entries.
4. Pass the Hyperion check: a version 2 file with Hyperion (book 4, `done`, no `tags`) loads with `tags == []`. The next save writes `"version": 3`, Hyperion has `"tags": []`, and its `finished_at` is unchanged. See [tracks.md](../tracks.md#one-book-across-the-two-merges).
5. Keep the `shelf list` line unchanged, because Nadia's spreadsheet script splits it at `" by "` (Nadia, q1).

## Consequences

Files go from version 1 to 2 to 3 in two small, tested steps. Nadia is the only user,
so no older copy of shelf reads her file in between (Nadia, q2).
