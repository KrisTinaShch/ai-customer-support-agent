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

## Structured fact extraction and refined evaluation

Date: 2026-12-08

### Changes

- Added structured fact extraction before answer generation.
- Aligned the wrong-product question with its reference answer.
- Separated faithfulness and completeness in the judge rubric.
- Prevented the judge from requiring unrelated source details.

### Results

| Metric | Result |
|---|---:|
| Citation precision | 1.0000 |
| Citation recall | 1.0000 |
| Semantic similarity | 0.9519 |
| Mean response latency | 2.433 s |
| Faithfulness | 1.0000 |
| Completeness | 1.0000 |
| Answer relevance | 1.0000 |
| Language correctness | 1.0000 |

### Observations

- All answers cited only relevant chunks.
- Structured fact extraction fixed the incomplete Bulgarian warranty answer.
- All required facts were included in every evaluated answer.
- The evaluation dataset is still small and contains only six questions.
- Manual review found minor Bulgarian language issues that the automatic judge did not detect.

### Conclusion

Structured fact extraction improved citation precision, semantic similarity, and factual completeness. The automatic results are strong, but manual review and a larger evaluation dataset are still required.

## Source prioritization and citation validation

Date: 2026-12-21

### Changes

- Added strict validation for every `[Source N]` label.
- Rejected negative, non-numeric, out-of-range, and unselected source references.
- Added one controlled generation retry when citations are missing or invalid.
- Changed fact extraction to start with the highest-ranked chunk and expand to all retrieved chunks only when the first chunk is insufficient.
- Corrected the wrong-product evaluation label to match its reference answer and canonical policy chunk.

### Results

| Metric | Result |
|---|---:|
| Citation precision | 1.0000 |
| Citation recall | 1.0000 |
| Semantic similarity | 0.9596 |
| Mean response latency | 2.062 s |
| Faithfulness | 1.0000 |
| Completeness | 1.0000 |
| Answer relevance | 1.0000 |
| Language correctness | 1.0000 |

### Observations

- Every answer cited only the labeled relevant chunk.
- The invalid citation form `[Source -3]` is now detected instead of being silently ignored.
- Source prioritization removed repeated facts from overlapping policy documents.
- All six answers contained the required facts and remained directly relevant to their questions.
- Manual review still found minor Bulgarian phrasing issues that the automatic language judge scored as correct.

### Conclusion

The final pipeline achieved perfect citation and judge scores on the six-question evaluation set while reducing average response latency. Strict citation validation now prevents malformed source references from reaching the API response. The dataset remains too small to treat these scores as production guarantees, and Bulgarian language quality still benefits from manual review.
