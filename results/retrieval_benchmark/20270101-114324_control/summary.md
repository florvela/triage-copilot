# Retrieval benchmark: control

Repeats the 10 original queries and compares them with the numbers already reported.

- date: 2027-01-01 11:43:24
- commit: ef6079f58b49351053e6d524344a1da931a81152
- uncommitted_code: False
- python: 3.13.18
- torch: 2.6.0+cu124
- sentence_transformers: 3.3.1
- transformers: 4.47.1
- device: Tesla T4

## base (10 queries)

Document ranking, mean and 95% interval. The last column is the paired nDCG@5 difference with the first row of the same strategy; if its interval includes 0, the difference may be chance.

| embedding | re-ranker | top_retrieve | strategy | Recall@5 | nDCG@5 | MRR | Hit@5 | Recall@10 | Hit@10 | Δ nDCG@5 |
|---|---|---|---|---|---|---|---|---|---|---|
| minilm | none | 30 | rrf | 0.567 [0.300, 0.817] | 0.482 [0.234, 0.726] | 0.543 [0.307, 0.785] | 0.700 [0.400, 1.000] | 0.817 [0.667, 0.950] | 1.000 [1.000, 1.000] | (reference) |
| minilm | none | 30 | filter_post:correct | 0.917 [0.800, 1.000] | 0.866 [0.757, 0.965] | 0.900 [0.750, 1.000] | 1.000 [1.000, 1.000] | 0.917 [0.800, 1.000] | 1.000 [1.000, 1.000] | (reference) |
| minilm | none | 30 | filter_post_graph:correct | 1.000 [1.000, 1.000] | 0.884 [0.782, 0.973] | 0.850 [0.700, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | (reference) |
| minilm | msmarco-minilm | 30 | rrf | 0.517 [0.250, 0.783] | 0.386 [0.176, 0.600] | 0.423 [0.227, 0.645] | 0.600 [0.300, 0.900] | 0.617 [0.367, 0.833] | 0.800 [0.500, 1.000] | -0.096 [-0.202, -0.001] |
| minilm | msmarco-minilm | 30 | filter_post:correct | 0.917 [0.800, 1.000] | 0.827 [0.717, 0.938] | 0.833 [0.667, 1.000] | 1.000 [1.000, 1.000] | 0.917 [0.800, 1.000] | 1.000 [1.000, 1.000] | -0.039 [-0.100, +0.000] |
| minilm | msmarco-minilm | 30 | filter_post_graph:correct | 1.000 [1.000, 1.000] | 0.874 [0.748, 0.990] | 0.817 [0.633, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | -0.010 [-0.115, +0.098] |

Evidence that reaches the LLM for each `top_final` (chunks), with today's strategy. Δ is the paired recall gain over the previous row.

| embedding | re-ranker | top_retrieve | per_doc_cap | top_final | recall | Δ recall | hit | documents | words |
|---|---|---|---|---|---|---|---|---|---|
| minilm | none | 30 | 2 | 3 | 0.867 [0.733, 1.000] |  | 1.000 [1.000, 1.000] | 2.3 | 186 |
| minilm | none | 30 | 2 | 5 | 0.967 [0.900, 1.000] | +0.100 [+0.000, +0.250] | 1.000 [1.000, 1.000] | 2.9 | 304 |
| minilm | none | 30 | 2 | 8 | 1.000 [1.000, 1.000] | +0.033 [+0.000, +0.100] | 1.000 [1.000, 1.000] | 3.5 | 516 |
| minilm | none | 30 | 2 | 10 | 1.000 [1.000, 1.000] | +0.000 [+0.000, +0.000] | 1.000 [1.000, 1.000] | 3.6 | 529 |
| minilm | none | 30 | 2 | 15 | 1.000 [1.000, 1.000] | +0.000 [+0.000, +0.000] | 1.000 [1.000, 1.000] | 3.6 | 529 |
| minilm | none | 30 | 2 | 20 | 1.000 [1.000, 1.000] | +0.000 [+0.000, +0.000] | 1.000 [1.000, 1.000] | 3.6 | 529 |
| minilm | none | 30 | 2 | 30 | 1.000 [1.000, 1.000] | +0.000 [+0.000, +0.000] | 1.000 [1.000, 1.000] | 3.6 | 529 |
| minilm | msmarco-minilm | 30 | 2 | 3 | 0.833 [0.700, 0.950] |  | 1.000 [1.000, 1.000] | 2.3 | 231 |
| minilm | msmarco-minilm | 30 | 2 | 5 | 0.967 [0.900, 1.000] | +0.133 [+0.000, +0.267] | 1.000 [1.000, 1.000] | 3.1 | 337 |
| minilm | msmarco-minilm | 30 | 2 | 8 | 1.000 [1.000, 1.000] | +0.033 [+0.000, +0.100] | 1.000 [1.000, 1.000] | 3.6 | 502 |
| minilm | msmarco-minilm | 30 | 2 | 10 | 1.000 [1.000, 1.000] | +0.000 [+0.000, +0.000] | 1.000 [1.000, 1.000] | 3.6 | 525 |
| minilm | msmarco-minilm | 30 | 2 | 15 | 1.000 [1.000, 1.000] | +0.000 [+0.000, +0.000] | 1.000 [1.000, 1.000] | 3.6 | 525 |
| minilm | msmarco-minilm | 30 | 2 | 20 | 1.000 [1.000, 1.000] | +0.000 [+0.000, +0.000] | 1.000 [1.000, 1.000] | 3.6 | 525 |
| minilm | msmarco-minilm | 30 | 2 | 30 | 1.000 [1.000, 1.000] | +0.000 [+0.000, +0.000] | 1.000 [1.000, 1.000] | 3.6 | 525 |

## Check against the reported numbers

| re-ranker | strategy | metric | reported | now |  |
|---|---|---|---|---|---|
| none | rrf | Recall@5 | 0.5667 | 0.5667 | OK |
| none | rrf | nDCG@5 | 0.4822 | 0.4822 | OK |
| none | rrf | MRR | 0.5433 | 0.5433 | OK |
| none | filter_post:correct | Recall@5 | 0.9167 | 0.9167 | OK |
| none | filter_post:correct | nDCG@5 | 0.8660 | 0.8660 | OK |
| none | filter_post:correct | MRR | 0.9000 | 0.9000 | OK |
| none | filter_post_graph:correct | Recall@5 | 1.0000 | 1.0000 | OK |
| none | filter_post_graph:correct | nDCG@5 | 0.8842 | 0.8842 | OK |
| none | filter_post_graph:correct | MRR | 0.8500 | 0.8500 | OK |
| msmarco-minilm | rrf | Recall@5 | 0.5167 | 0.5167 | OK |
| msmarco-minilm | rrf | nDCG@5 | 0.3861 | 0.3861 | OK |
| msmarco-minilm | filter_post:correct | Recall@5 | 0.9167 | 0.9167 | OK |
| msmarco-minilm | filter_post:correct | nDCG@5 | 0.8274 | 0.8274 | OK |
| msmarco-minilm | filter_post_graph:correct | Recall@5 | 1.0000 | 1.0000 | OK |
| msmarco-minilm | filter_post_graph:correct | nDCG@5 | 0.8740 | 0.8740 | OK |

