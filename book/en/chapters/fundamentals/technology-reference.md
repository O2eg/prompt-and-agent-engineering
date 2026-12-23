# Reference guide to document retrieval and protocols {#technology-reference}

When an answer contradicts a document, start by [checking the citation](#rag-evidence). This section covers what comes next, from tuning retrieval to adding monitoring and connecting external services.

## 41a. Embedding models and vector databases {#41a-embedding-models-vector-db data-toc-label="41a. Embedding models and vector databases"}

In [RAG](#40-rag-retrieval-augmented-generation), you can search for documents based on keywords, vectors, or by combining both methods. For dense [vectors](#6-embedding), you need to decide how to encode the documents and queries, where to store the vectors, and which metric should be used for comparing them.

### How embedding models represent queries and documents for search {#41a-embedding-models}

The search embedding model teaches how to place similar queries and fragments together in a vector space. To do this, a separate model is often used.

!!! misconception "Common misconception"
    “The new embedding model has the same dimensions, so we can reuse the old index without testing.”

    Suppose the old encoder mapped both a query and a relevant document to `(1, 0)`. The new encoder swaps the two axes. The query now maps to `(0, 1)`, while the index still stores `(1, 0)` for the document. The vectors are 90° apart, so their cosine similarity drops from 1 to 0.

When changing the embedding model, make sure to check the compatibility of the request and document encoders. Also, measure the Recall@k for requests with known relevant fragments. The sizes are taken from the model cards dated December 10, 2026.

| Model | Dimensions | Description |
| --- | ---: | --- |
| `text-embedding-3-small` / `text-embedding-3-large` | 1536 / 3072 by default | For these API models, dimensionality reduction is supported. [OpenAI documentation](https://developers.openai.com/api/docs/guides/embeddings) |
| `voyage-3` | 1024 | Multilingual search. [Description of Voyage AI](https://docs.voyageai.com/docs/embeddings) |
| `BAAI/bge-m3` | 1024 | In addition to the dense vector, the model also supports other representations for searching. [BGE-M3 Card](https://huggingface.co/BAAI/bge-m3) |
| `intfloat/e5-mistral-7b-instruct` | 4096 | The search query should be formatted with instructions for the task. [E5-Mistral Card](https://huggingface.co/intfloat/e5-mistral-7b-instruct) |
| `embed-multilingual-v3.0` | 1024 | In the `light` variant of the same generation, the size is 384. [Cohere Manual](https://docs.cohere.com/docs/cohere-embed) |

**Similarity metrics:**

- **Cosine similarity** is equal to the cosine of the angle between the non-zero vectors. It lies within the range of [−1, 1]. The unit vectors (1, 0) and (−1, 0) yield a value of −1. Normalizing the length does not change the direction of the vector.
- The **dot product** takes into account both the direction and the length of the vectors. For two unit vectors, it is equivalent to cosine similarity. Clarify whether the search service returns the original similarity, the distance, or the transformed score.
- **Euclidean Distance** - This is a standard measure of the distance between points. The smaller the value, the closer the two points are.

**In practice.** When choosing an embedding model, check how often the desired fragment appears among the first k results of your queries. If it is found, but not present in the prompt, then check the subsequent [fragment selection](#rag-evidence).

### Vector databases {#41a-vector-db}

In the process of finding the nearest neighbors, the system compares vectors. For example, it can find ten fragments whose vectors are closest to the vector representing the “question”. This can be achieved by using index libraries, separate storage mechanisms, or by extending existing databases. For instance, PostgreSQL, with pgvector, supports both nearest-neighbor search and normal equality conditions for field comparisons.

| Store or library | Type | Features |
| --- | --- | --- |
| FAISS | Vector indexing library | The CPU index can be written to and read from using `write_index` and `read_index`. The GPU index is transferred to the CPU before being written to the storage device. Server access and transactions are handled by the application itself. [FAISS documentation](https://github.com/facebookresearch/faiss/wiki/Index-IO%2C-cloning-and-hyper-parameter-tuning) |
| Chroma | Embeddable | It’s simple and suitable for prototypes and small projects. |
| Pinecone | Cloud service | Managed, scalable, no need for administration |
| Qdrant | Open-source server | Rust, high performance, filtering |
| Weaviate | Open-source server | Built-in embedding models and hybrid search |
| pgvector | PostgreSQL extension | If you already use PostgreSQL, there’s no need for a separate database. |

**Example [RAG](#40-rag-retrieval-augmented-generation) with dense vectors.** Documents are divided into [sections](#41-chunking). Their vectors are calculated, and an index is constructed. Questions are encoded in a compatible format. The nearest sections are found, and the context is selected for modeling purposes.

---

## 41b. Reranking and hybrid search {#41b-reranking}

Suppose a customer searches by part number. Check first whether the part appears among the top 50 matches, then whether it makes the five products the customer sees.

!!! distinction "Commonly confused terms"
    - **Hybrid retrieval** combines candidates from different methods. An exact part number match can add a product that semantic search missed.
    - **Reranking** reorders retrieved candidates. It helps when similar models outrank the desired product.

### Reranking {#41b-reranking-detail}

After the initial search for **reranker**, it re-evaluates the found fragments, taking into account the query.

- **Bi-encoder** calculates the vectors for the request and the document separately. The vectors for the documents can be prepared during indexing.
- The **Cross-encoder** processes the request together with each candidate. This kind of matching can improve the order in which results are returned. However, it requires additional calculations for each pair of candidates.

!!! analogy "Everyday analogy"
    The Bi-encoder is a tool that quickly scans the catalog and selects 20 articles that are “related in theme”. It doesn’t go into detail when making these selections. The Cross-Encoder/Re-Ranker is an expert who carefully reads each of these 20 articles and selects 5 that are truly suitable for inclusion in the final list.

**Popular reranker models include:** Cohere Rerank, BGE Reranker, Jina Reranker, and Voyage Rerank.

For example, out of the 50 fragments that are found by reranker, it selects 5 fragments as the answer. If the desired fragment isn’t among the 50 fragments found, then reordering them won’t bring it back into the list. Compare the quality of the first positions and the additional delay caused by this process for working requests.

### Hybrid search {#41b-hybrid-search}

Hybrid search combines the results of vector-based and lexical searches. For example, BM25 ranks documents based on the similarity of terms, taking into account both the frequency of those terms and the length of the document. Exact matches of fields are checked separately.

| Search type | Works well for | Struggles with |
| --- | --- | --- |
| **Semantic (embedding)** | Synonyms, paraphrases, “find something similar in meaning” | Exact matches, rare terms, document numbers |
| **Lexical (BM25)** | Search for rare words, names, and symbols from the index. | It may ignore paraphrasing. The division of the code into parts depends on the analyzer used. |
| **Hybrid** | It combines lists obtained based on words and their meanings. | It requires alignment of ranks. The checks are performed based on operational requests. |

**Example.** Find product `ZX-81` in a catalog that also contains `ZX-18`. For exact matching, compare the complete product codes after applying the same normalization to both. In full-text search an [analyzer](https://www.elastic.co/docs/reference/text-analysis/analysis-standard-analyzer) may split `ZX-81` into `zx` and `81`. Compare the product’s rank in exact, lexical and vector search.

**Practice.** Before re-ranking, check how often the desired snippet appears in the list of found documents. After the re-ranking, calculate how often it appears among the top results that the application returns to the models. Re-ranking can make a relevant snippet more prominent, provided that it has already been included in the set of candidates.

---

## What an A2A agent card contains {#a2a-reference}

**A2A (Agent2Agent)** - An open protocol for interaction between agents. For example, a support agent can send a task to another agent to clarify the retention period of an order. In A2A 1.0, the `Agent Card` describes the capabilities and a list of `supportedInterfaces`. Each interface specifies its address, protocol version, and other relevant information. The application that sends the task selects a compatible interface from the agent’s card. Even if the signature on the card is verified, the service still checks separately whether the requesting party has access to the task for a specific store. [Changes in A2A 1.0](https://a2a-protocol.org/latest/whats-new-v1/)

!!! distinction "Commonly confused terms"
    - **MCP** lets an agent application call a tool, for example to look up a pickup date by order number.
    - **A2A** lets you delegate a task to another agent. Ask the pickup point’s agent whether it can extend the holding period. It decides what information to request and may call a tool via MCP.

To find out what tasks the agent can perform, look for the `skills` field in its `Agent Card`. To check whether it supports streaming responses, see if `capabilities.streaming = true` is set. [Fields of the Agent Card](https://a2a-protocol.org/latest/specification/)

!!! analogy "Everyday analogy"
    The reference guide provides the address and services offered at the delivery point. By following the instructions in the guide, one can find the desired window. To pick up a specific package, the customer still needs to present a document or code for verification.

## Tracing a model call with OpenTelemetry {#otel-reference}

The pickup example showed how to assemble a trace with OpenTelemetry. Now open a trace for one operator request. Find an agent step and use span fields to distinguish model calls from tool calls.

!!! use-cases "When this helps"
    - Find every model and tool call for one customer request in a saved trace.
    - Locate the delayed step and the call that triggered it.

| Field | What to check |
| --- | --- |
| `span_id` | Which individual call are you currently considering? |
| `gen_ai.operation.name` | What operation was performed? To call the model in dialog mode, look for `chat`. For the tool, look for `execute_tool`. |
| `gen_ai.usage.input_tokens` | If the counter is available, does it match the report of the model? |

Indicate which version of the OpenTelemetry agreements applies to the names of fields in your tracing library. In the exported trace, check whether you can link the operator’s requests with the model and tool calls. Make sure that sensitive keys and customer data aren’t included in the fields of the trace. [OpenTelemetry Agreements for GenAI](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-spans.md)

In the operator’s request path, open the search span that contains information about the call of the tool that was used to find the order. At the beginning and end of the span, you can calculate the duration of the call. By clicking on the parent span, you can see which call initiated the search. If you only have exports of individual spans, find the span in the same path whose `span_id` matches the ID of the parent span specified in the search. [Example of parent and child spans](https://opentelemetry.io/docs/concepts/signals/traces/#traces)

!!! analogy "Everyday analogy"
    Suppose a technician records “Diagnostics, 10:00-10:20” on a work order and adds a separate line, “Battery check, 10:03-10:08, part of diagnostics”. The second line tells you how long the check took and which larger task it belonged to. Its own ID lets you find it in the log.
