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

## Error analysis

The small model ranked the relevant chunk second for two Bulgarian
questions:

- `bg-returns-wrong-product`
- `bg-shipping-tracking`

The base model moved `bg-shipping-tracking` to the first position.
It still ranked the relevant chunk second for
`bg-returns-wrong-product`.

## Decision

`intfloat/multilingual-e5-small` remains the default embedding model.
It achieved perfect Recall@3 and Hit Rate@3 while its average query
latency was approximately half that of the base model.

The remaining ranking error will be revisited during reranker
experiments.

## Limitations

The evaluation dataset contains 20 manually created questions based
on the current knowledge base. Timings are from a single local run and
do not represent production infrastructure.