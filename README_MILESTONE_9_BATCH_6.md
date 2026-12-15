# Milestone 9 — Batch 6: Chunk and Embedding Integrity

## What changed

- Chunk regeneration now explicitly deletes embeddings attached to the old chunks before replacing those chunks. This prevents stale/orphaned vectors even in SQLite environments where foreign-key cascade enforcement is not enabled by default.
- Embedding generation continues to refresh existing vectors instead of inserting duplicates.
- `embeddings_created` now reports the number of newly inserted embedding rows, rather than incorrectly reporting the total number of chunks on every run. The response message distinguishes new embeddings from refreshed ones.
- Added API integration tests for stale-embedding cleanup during chunk regeneration and repeated embedding generation without duplicate rows.

## Apply

Extract the ZIP into the project root and allow the listed files to overwrite.

## Verify

From the project root:

```powershell
py -m pytest -q
```

From `frontend`:

```powershell
npm run build
```

No new dependencies, paid APIs, environment changes, or database migrations are required.
