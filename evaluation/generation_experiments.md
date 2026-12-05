# Generation evaluation experiments

## Baseline: Qwen3 4B

Date: 2026-12-05

### Configuration

- Generator: `qwen3:4b-instruct`
- Embedding model: `intfloat/multilingual-e5-small`
- Retrieval: Qdrant hybrid search with vector search and BM25
- Fusion: RRF
- Reranker: `BAAI/bge-reranker-v2-m3`
- Reranker candidates: 5
- Context chunks: 3
- Evaluation questions: 6
- Languages: English and Bulgarian

### Results

| Metric | Result |
|---|---:|
| Citation precision | 0.9167 |
| Citation recall | 1.0000 |
| Semantic similarity | 0.9276 |
| Mean response latency | 2.841 s |

### Observations

- Every answer cited its expected relevant chunk.
- Five of six answers cited only the expected chunk.
- The Bulgarian warranty-claim answer cited an additional chunk, reducing citation precision to 0.5 for that question.
- The Bulgarian warranty-claim answer omitted the order number, product model, and serial number even though these facts were present in the context.
- One Bulgarian tracking answer contained the Russian word `необычно`.
- Semantic similarity remained high for the incomplete warranty answer, showing that embedding similarity alone does not measure factual completeness or faithfulness.

### Conclusion

The baseline produces relevant answers with strong citation coverage and acceptable local latency. Additional judge-based metrics are required to evaluate factual faithfulness, completeness, and language consistency.