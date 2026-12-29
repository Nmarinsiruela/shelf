# Kickoff: Track A (S5, then S4, then S3)

Context: [tracks.md](../tracks.md). This track adds commands. It must not change what a
book stores or how it prints.

## Goal

One PR per issue, in this order, by what Nadia needs first (Nadia, q6):

1. **S5, remove a book (#9).** Due before Thursday 2027-01-07: three books she added by mistake still show up in the list she sends the club.
2. **S4, export (#8).**
3. **S3, stats (#5).** Reuse PR #6 (branch `s3-stats`). Don't open a new one.

S1, S2 and S6 stay closed.

## Setup

```sh
git fetch origin
git worktree add ../shelf-a -b s5-remove origin/main
# after S5 merges:  git -C ../shelf-a switch -c s4-export origin/main
# S3: use the existing ../shelf-s3 worktree; rebase s3-stats on origin/main
mkdir -p ~/shelf-practice
export SHELF_PATH=~/shelf-practice/track-a.json
```

## First check

- `python -m unittest` ends with `OK`.
- `python -m shelf list` prints `Your shelf is empty. …`. That proves you're not using the real `~/.shelf.json`.

## Limits

- Don't change `shelf/models.py`, the file format, `Store.load` or `Store.save`. Tracks B and C change them after you.
- Don't change the printed line `#ID [status] TITLE by AUTHOR`. Nadia's spreadsheet script splits it at `" by "` (Nadia, q1).
- Read and write the shelf only through `Store`. Never call `json.loads` on the file, because it stops being a list after Track C.
- S5: add `Store.remove` next to `Store.move`. The other books keep their ids.
- S4: write the CSV columns out by name: `id,title,author,status,added_at,finished_at`. Don't take them from `Book.to_dict()`, which gains `tags` later (R4).
- Stay within each issue's "Likely touches" and "Out of scope".

## Finish

For each issue:

- A PR against `main` with `Closes #N`.
- `python -m unittest` passes.
- One hand-run example in the PR description.
- For S5 only: after `shelf remove ID` without `--yes`, `shelf list` still shows the book.

The track is done when S5, S4 and S3 have merged, in that order. Track C merges after that.
