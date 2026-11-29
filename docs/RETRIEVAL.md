# Retrieval design: sparse, dense, hybrid

The retriever combines a **sparse** and a **dense** branch and fuses them, because the security
domain needs both exact-term matching and semantic matching.

## When each branch wins

| Branch | Module | Good at | Example in this corpus |
| --- | --- | --- | --- |
| Sparse (BM25) | `rag/bm25_index.py` | exact tokens: IDs, codes, technical names | the MITRE id `T1078.004`, `DeleteTrail`, `access key` |
| Dense (embeddings) | `rag/dense_index.py` | meaning / paraphrase | "login that skipped MFA" ≈ a chunk about multi-factor authentication |
| Hybrid (both + RRF) | `rag/hybrid.py` | recover an exact term **and** its context | an alert naming `T1078.004` plus a vague free-text description |

This is exactly the regulated/technical-document case described in class: you must retrieve an exact
term and the surrounding meaning, which neither branch alone does well.

## Fusion, not score blending

The two branches are fused with **Reciprocal Rank Fusion** (`rag/fusion.py`, `1/(k+rank)`), which
combines by *rank position*, not by raw score. BM25 scores and cosine similarities are on different
scales, so blending raw scores would be meaningless; RRF sidesteps normalization. `rrf_k` is set in
`config/config.json`.

## How much sparse vs dense?

As noted in class, the sparse/dense balance is tuned **experimentally**, not by eye. RRF already
weights both branches equally by rank; the effective mix is observed through the golden retrieval
eval (`app/eval/run.py`, pre/post re-rank), and `top_retrieve` / `top_final` / `per_doc_cap` are the
knobs adjusted against those metrics.

## Persistence

Both indexes are persisted to `.cache/` (gitignored) keyed by a fingerprint of the chunk set:
`dense_index.npy` for embeddings and `bm25_index.pkl` for BM25. A changed corpus invalidates the
fingerprint and rebuilds. Keeping BM25 on disk rather than only in memory follows the course note
that an in-memory-only index is not production-shaped.
