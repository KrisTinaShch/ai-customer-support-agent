# Retrieval experiments

## Setup

- Date: 2026-12-02
- GPU: NVIDIA GeForce RTX 3070 Ti, 8 GB
- Python: 3.12
- Documents: 10
- Chunks: 58
- Evaluation questions: 20
- Languages: English and Bulgarian
- K: 3

## Embedding model comparison

| Model | Parameters | Dimensions | Recall@3 | MRR@3 | Hit Rate@3 | Indexing time | Query latency |
|---|---:|---:|---:|---:|---:|---:|---:|
| `intfloat/multilingual-e5-small` | 0.1B | 384 | 1.000 | 0.950 | 1.000 | 4.030 s | 11.67 ms |
| `intfloat/multilingual-e5-base` | 0.3B | 768 | 1.000 | 0.975 | 1.000 | 5.771 s | 23.95 ms |

Model cards:

- [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small)
- [multilingual-e5-base](https://huggingface.co/intfloat/multilingual-e5-base)

## Retrieval backend comparison

| Backend | Persistent storage | Startup indexing | Recall@3 | MRR@3 | Hit Rate@3 | Query latency |
|---|---|---:|---:|---:|---:|---:|
| In-memory | No | 0.698 s | 1.000 | 0.950 | 1.000 | 11.61 ms |
| Qdrant | Yes | Pre-indexed | 1.000 | 0.950 | 1.000 | 21.69 ms |

Both backends produced identical retrieval results. Qdrant added
approximately 10 ms of local HTTP overhead per query, but it provides
persistent vector storage, payload filtering, and a production-ready
path for scaling beyond the current knowledge base.

Qdrant is selected as the production retrieval backend. The in-memory
backend remains available as a lightweight experimental baseline.

## Retrieval method comparison

| Method | Vector weight | BM25 weight | Recall@3 | MRR@3 | Hit Rate@3 | Query latency |
|---|---:|---:|---:|---:|---:|---:|
| Vector | — | — | 1.0000 | 0.9500 | 1.0000 | 18.58 ms |
| BM25 | — | — | 0.9000 | 0.8500 | 0.9000 | 13.04 ms |
| Hybrid | 1.0 | 1.0 | 1.0000 | 0.9417 | 1.0000 | 19.00 ms |
| Hybrid | 1.5 | 1.0 | 1.0000 | 0.9417 | 1.0000 | 21.89 ms |
| Hybrid | 2.0 | 1.0 | 1.0000 | 0.9417 | 1.0000 | 20.08 ms |

Vector search achieved the highest MRR while preserving perfect
Recall@3 and Hit Rate@3. BM25 was faster, but it failed to retrieve
a relevant chunk for two Bulgarian questions.

Hybrid search preserved perfect recall, but changing the vector weight
from 1.0 to 2.0 did not improve MRR. The weights affected some retrieved
candidates, but did not change the ranks of the labeled relevant chunks.

Vector search remains the current production baseline. Hybrid search
will be evaluated again together with reranking.

## Reranker candidate comparison

| Reranker | Candidate limit | Recall@3 | MRR@3 | Hit Rate@3 | Query latency |
|---|---:|---:|---:|---:|---:|
| None | — | 1.0000 | 0.9500 | 1.0000 | 18.58 ms |
| `BAAI/bge-reranker-v2-m3` | 10 | 1.0000 | 1.0000 | 1.0000 | 1775.65 ms |
| `BAAI/bge-reranker-v2-m3` | 5 | 1.0000 | 1.0000 | 1.0000 | 969.12 ms |
| `BAAI/bge-reranker-v2-m3` | 3 | 1.0000 | 1.0000 | 1.0000 | 563.49 ms |

The cross-encoder reranker moved the relevant chunk to the first
position for all 20 evaluation questions. Increasing the candidate
limit from 3 to 10 did not improve retrieval quality on the current
dataset.

A candidate limit of 5 is selected as the default. It reduced latency
by approximately 45% compared with 10 candidates while preserving two
additional candidates beyond the final top three results. A candidate
limit of 3 remains available as a faster demo configuration.

## Error analysis

The small model ranked the relevant chunk second for two Bulgarian
questions:

- `bg-returns-wrong-product`
- `bg-shipping-tracking`

The base model moved `bg-shipping-tracking` to the first position.
It still ranked the relevant chunk second for
`bg-returns-wrong-product`.
The cross-encoder reranker corrected both ranking errors. With
reranking enabled, every labeled relevant chunk was ranked first.

## Decision

`intfloat/multilingual-e5-small` remains the default embedding model.
It achieved perfect Recall@3 and Hit Rate@3 while its average query
latency was approximately half that of the base model.

Qdrant vector search followed by
`BAAI/bge-reranker-v2-m3` is selected as the production retrieval
pipeline. The default candidate limit is 5.

The reranker improves ranking quality but adds substantial latency.
The candidate limit remains configurable so deployments can choose
between ranking robustness and response time.

## Limitations

The evaluation dataset contains 20 manually created questions based
on the current knowledge base. Timings are from a single local run and
do not represent production infrastructure.

Reranker latency was measured after model loading. The evaluation does
not include model download or startup time.