# Tracks and risks

Open work: S3 (#5, PR #6), S4 (#8), S5 (#9), C1 (#11), C2 (#12), S7 (#13).
S1, S2 and S6 (#10) are closed.

## Order

**Track A, then C (C2, file versions), then B (C1, tags).**
See [D-0001](decisions/D-0001-storage-change-order.md) (2026-12-29) for the reasons.
In short: with C2 first, the file saved between the two merges has one clear shape,
and C2's pin test catches C1 if it forgets to bump the version.

## The shared contract

C1 and C2 both change the shelf file, which is the contract between writing a book
and reading it back:

| | File › symbol | Today |
| --- | --- | --- |
| Write | `shelf/models.py` › `Book.to_dict`, `shelf/store.py` › `Store.save` | `asdict(book)` for each book, saved as a bare JSON list |
| Read | `shelf/store.py` › `Store.load`, `shelf/models.py` › `Book.from_dict` | expects a list; `cls(**data)` rejects unknown keys |
| Print | `shelf/models.py` › `Book.__str__` | `#4 [done] Hyperion by Dan Simmons` |

The code assumes the file's keys are exactly `Book`'s fields. Nothing in the file says
which version wrote it. If the code meets a file it can't read, it crashes with a
`TypeError` traceback, not `shelf: error: …`.

### One book across the two merges

Hyperion by Dan Simmons, status `done`, as book 4. The timestamps are examples.

**Between merges.** After C2, my book Hyperion by Dan Simmons is saved as:

```json
{
  "version": 2,
  "books": [
    {
      "id": 4,
      "title": "Hyperion",
      "author": "Dan Simmons",
      "status": "done",
      "added_at": "2026-12-29T10:00:00+00:00",
      "finished_at": "2026-12-29T10:00:00+00:00"
    }
  ]
}
```

No tags are here, and we have the original 6 fields.

**After both.** It'll add a new version and add a new property, tags, defaulted to an empty array:

```json
{
  "version": 3,
  "books": [
    {
      "id": 4,
      "title": "Hyperion",
      "author": "Dan Simmons",
      "status": "done",
      "added_at": "2026-12-29T10:00:00+00:00",
      "finished_at": "2026-12-29T10:00:00+00:00",
      "tags": []
    }
  ]
}
```

**Failure.** If C1 kept its assumption, I'd still get v2. I'd fail a test that expects 6 fields for an v2 element. Also, if my system tries to open a new element, it'll crash because if a book stored tags, the old system is unaware of how to open those, so it will throw a TypeError.

## Tracks

| Track | Issues | Files | Worktree, `SHELF_PATH` | Kickoff |
| --- | --- | --- | --- | --- |
| **A** | S5, S4, S3, in that order. One PR each. S3 reuses PR #6. | S5: `commands/remove.py`, **`store.py`** (`Store.remove`). S4: `commands/export.py`. S3: `commands/stats.py`. Each with a new test file. | `../shelf-a`, and `../shelf-s3` for S3; `~/shelf-practice/track-a.json` | [a.md](kickoffs/a.md) |
| **C** | C2 (#12) | **`store.py`** (`load`, `save`), **`models.py`** (`SCHEMA_VERSION`), **`tests/test_store.py`**, a version 1 fixture | `../shelf-c2`; `~/shelf-practice/track-c2.json` | [c2.md](kickoffs/c2.md) |
| **B** | C1 (#11) | **`models.py`** (`Book.tags`), **`store.py`** (`Store.add`), `commands/add.py`, `commands/list_books.py`, **`tests/test_store.py`**, `tests/test_cli.py` | `../shelf-c1`; `~/shelf-practice/track-c1.json` | [c1.md](kickoffs/c1.md) |

Paths are under `shelf/` unless they start with `tests/`.

**Shared files** (bold): `store.py` (A, B, C), `models.py` (B, C), `tests/test_store.py` (B, C).
Git sees these. At worst they cause a merge conflict.

**Shared data format:** the shelf file and the printed line. Git doesn't see these.
B and C each change the file (D-0001 orders them). B would change the printed line
that Nadia's script reads (R6). A must use only `Store.load` and `Store.save`, and must
not change `Book`.

## Start and merge order

**Start:** all three tracks start now, each in its own worktree.

**Merge:**

1. **Track A**, one PR at a time, ordered by what Nadia needs first:
   1. **S5, remove a book.** Due before **Thursday 2027-01-07**, the club's next meeting: "Last month I added three books by mistake and they still show up in the list I send the club." (Nadia, q6)
   2. **S4, export.** "Everything else can wait" (Nadia, q6). S4 comes next because she already moves the list into a spreadsheet (Nadia, q1).
   3. **S3, stats.** Not mentioned by her. PR #6 is ready, but that's convenience, not value.
2. **Track C (C2)**, after S3 has merged. It rebases on `main` first.
3. **Track B (C1) integrates last.** After rebasing on C2, it must check:
   - `SCHEMA_VERSION` is 3, and version 1 and 2 files still load.
   - Hyperion above loads from version 2 with `tags == []`. The next save writes `"version": 3`, and Hyperion's `finished_at` is unchanged.
   - The `shelf list` line has not changed (R6).
   - `shelf export --format csv` still has six columns (R4).

   The full check is in [c1.md](kickoffs/c1.md).

## S7: book clubs

**Nadia's answer (q2):** "Each month we pick one book. I want to mark each month's pick
and list all our picks, oldest first. Meetings, votes and members stay in our group
chat, not in shelf." She is the only user. q7 asked for details and got her q2 and q1
replies again. q8 asked how she'd pick the months and got her q2 reply again.

**First slice** (accepted 2026-12-29):

- **Commands:** `shelf pick ID [--month YYYY-MM]` marks a month's pick. `shelf picks` lists picks, oldest first.
- **File format: changes.** Each book gets a pick-month field, which becomes version 4.
- **Waits for:** Track B. C1 takes version 3. Starting S7 earlier would compete with C1 for the same version.
- **Our assumptions, unconfirmed (q7, q8):**
  - "oldest first" means the pick month;
  - one pick per book;
  - `shelf list` doesn't change (Nadia, q1).

## Risks

- **R1. C1 and C2 both change what a stored book is.**
  - Where: `Book`'s fields, `from_dict`, `to_dict`.
  - If C1 landed first, "version 1" would cover two shapes, with tags and without, and C2's migration could drop `tags`.
  - **Settled by D-0001:** C2 first, and C1 moves the file to version 3.
- **R2. An older shelf reading a newer file crashes** (`Store.load`, `Book.from_dict`). Doesn't apply: Nadia is the only user, with one copy of shelf (Nadia, q2).
- **R3. C1 changes `Book.__str__`.**
  - S5's `Removed …` message and S2's search output print that line.
  - Their tests use untagged books, so they'd still pass.
  - Covered by R6's rule: the line doesn't change.
- **R4. Export built from `Book.to_dict`** (S4, `commands/export.py`). After C1 it would gain a `tags` column. S4 must name its six columns itself.
- **R5. S5 frees ids for reuse.**
  - `Store.add` uses the highest id plus one. Removing the newest book lets the next one reuse its number.
  - Nadia didn't say whether she uses numbers (q4). Her script puts `#3 [reading] Kindred` in the Title column, so the numbers are probably in the club's spreadsheet.
  - Accepted by S5 for now. Revisit if she confirms she uses them.
- **R6. Nadia's spreadsheet script parses `shelf list` lines.**
  - What she relies on: every month she pastes the list into the club's spreadsheet. Her script splits each line at `" by "`, Title on the left and Author on the right (Nadia, q1). The club gets that list (Nadia, q2).
  - What breaks: C1's issue puts tags after the author, so Author would become `Frank Herbert (sci-fi, classics)`. No test or error catches it.
  - **Before C1 merges:**
    - the `shelf list` line stays exactly as it is, even for tagged books, unless Nadia agrees to update her script first;
    - a test pins the line for a tagged book.
  - Separately, titles that contain `" by "` already split wrongly today. S4's CSV export would help her there.
