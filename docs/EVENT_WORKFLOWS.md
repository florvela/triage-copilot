# Event-driven workflows (ingestion and alert triggering)

Not everything needs a reactive agent: asynchronous, event-based work (a corpus document changes, a
new SIEM alert arrives) is a good fit for a workflow that separates the trigger from the synchronous
agent pipeline. This documents the two options, the chosen path, and the minimal prototype.

## Two paths

1. **n8n + local Ollama (Docker):** a visual workflow (webhook / file / schedule trigger → nodes)
   wired to a local Ollama via Docker. Good for a demo and for non-developers to edit.
2. **Script/CLI + scheduler (chosen):** a small script that watches a folder or endpoint and enqueues
   investigations, run by cron / a systemd timer / a serverless schedule.

**Trade-off and choice.** As noted in class, visual workflow tools lose ground to scripts + CLI /
serverless for anything that has to be versioned, tested and reviewed. This project already ships a
CLI (`app/cli.py`) and a deterministic, cached indexer, so the **script/CLI + scheduler** path reuses
what exists, stays in-repo, and is unit-testable. n8n remains a valid demo front-end that could call
the same CLI.

## Design

```
file dropped / changed            scheduler loop (cron / timer)
   in a watched dir      ──►   scan_new_files(dir, since=cursor)   ──►  for each new file:
                                (app/adapters/local/event_watch.py)      • alert JSON  → run CLI investigation
                                                                         • corpus doc  → re-index (incremental)
```

- **Trigger primitive:** `app/adapters/local/event_watch.py` `scan_new_files(dir, since, pattern)`
  returns files modified after a cursor plus the new cursor, so a loop processes each file once. It
  has no dependency on the agent pipeline, so it is a thin, tested building block
  (`tests/test_event_watch.py`).
- **Alert ingestion:** a new alert JSON triggers one `app/cli.py` run (or an API `POST`), fully
  reusing the synchronous pipeline.
- **Incremental re-index:** when a corpus document changes, the store is rebuilt but the dense index
  **skips re-encoding unchanged chunks** — `rag/dense_index.py` caches embeddings keyed by a
  fingerprint of `(model_name, chunks)` under `.cache/`, so only changed content is re-embedded.

## Status

The trigger primitive and incremental-reindex cache are implemented and tested. Wiring a long-running
watcher process (the scheduler loop that calls the CLI per new file) is deployment glue left as
follow-up; the primitive above is what it would call.
