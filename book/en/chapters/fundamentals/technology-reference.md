# Reference: document retrieval and protocols {#technology-reference}

If an answer disagrees with a document, start by [checking the citation](#rag-evidence). This reference supports the next two decisions: how to configure retrieval, and how to connect observability or an external service.

## 41a. Embedding models and vector databases {#41a-embedding-models-vector-db data-toc-label="41a. Embedding models and vector databases"}

The [embedding section](#6-embedding){.term-link} introduced the idea of representing text with a vector. When you build a [RAG](#40-rag-retrieval-augmented-generation){.term-link} system, you also need to choose which model produces the vectors and where they will be stored.

### Embedding models {#41a-embedding-models}

An embedding model for retrieval is trained to encode text so that **semantically related texts have nearby vectors**. It serves a different purpose from the LLM that writes the final answer.

These dense-vector dimensions come from specific model cards checked on December 10, 2026. When changing models, verify both dimensionality and compatibility of the vector spaces.

| Model | Dimensions | Details |
| --- | ---: | --- |
| `text-embedding-3-small` / `text-embedding-3-large` | 1,536 / 3,072 by default | The API supports shorter embeddings for these models. [OpenAI documentation](https://developers.openai.com/api/docs/guides/embeddings) |
| `voyage-3` | 1,024 | Multilingual retrieval. [Voyage AI documentation](https://docs.voyageai.com/docs/embeddings) |
| `BAAI/bge-m3` | 1,024 | Also supports retrieval representations other than its dense vector. [BGE-M3 model card](https://huggingface.co/BAAI/bge-m3) |
| `intfloat/e5-mistral-7b-instruct` | 4,096 | Format the search query with an instruction describing the task. [E5-Mistral model card](https://huggingface.co/intfloat/e5-mistral-7b-instruct) |
| `embed-multilingual-v3.0` | 1,024 | The `light` variant of the same generation has 384 dimensions. [Cohere reference](https://docs.cohere.com/docs/cohere-embed) |

!!! analogy "Everyday analogy"
    A generative model such as GPT-4 or Claude is like a writer composing text. A retrieval embedding model is like a librarian who recognizes a book’s subject and finds a suitable shelf for it. The two jobs require different skills.

**Similarity metrics**

- **Cosine similarity** is the cosine of the angle between two nonzero vectors and lies in [−1, 1]. The unit vectors (1, 0) and (−1, 0) have similarity −1. Normalizing length leaves direction unchanged.
- **Dot product** takes both direction and length into account. For unit vectors it equals cosine similarity. Check whether your search service reports raw similarity, distance, or a transformed score.
- **Euclidean distance** is the ordinary distance between points. Smaller values mean closer points.

**In practice.** A powerful generator cannot compensate for a retriever that sends it irrelevant passages. Choosing and evaluating an embedding model is one of the first design decisions when building a RAG system.

### Vector databases {#41a-vector-db}

A vector store supports efficient nearest-neighbor search over embeddings. An ordinary exact query might ask for `WHERE name = 'Ivan'`. A vector query might ask for the ten documents most similar to a given passage. Some databases can support both kinds of query.

| Store or library | Type | Characteristics |
| --- | --- | --- |
| FAISS | Vector index library | Save and load CPU indexes with `write_index` and `read_index`. Move GPU indexes to the CPU before writing them. The application supplies server access and transactions. [FAISS documentation](https://github.com/facebookresearch/faiss/wiki/Index-IO%2C-cloning-and-hyper-parameter-tuning) |
| Chroma | Embeddable database | A straightforward option for prototypes and small projects |
| Pinecone | Cloud service | Managed service that handles administration and scaling |
| Qdrant | Open-source server | Implemented in Rust, with filtering and an emphasis on performance |
| Weaviate | Open-source server | Embedding model integrations and hybrid search |
| pgvector | PostgreSQL extension | Can use your existing PostgreSQL database |

!!! analogy "Everyday analogy"
    A library catalog can look up an author or an exact title. A librarian can also help with “something about traveling through South America, with a mystery in it” and recommend five books with quite different titles. The second request resembles a vector search.

**Connection to [RAG](#40-rag-retrieval-augmented-generation){.term-link} and [chunking](#41-chunking){.term-link}.** A typical pipeline splits documents into chunks, encodes each chunk with an embedding model, and stores the vectors. At query time, it encodes the question in the compatible space and retrieves nearby chunks.

---

## 41b. Reranking and hybrid search {#41b-reranking}

If irrelevant passages rank highly or retrieval misses product codes, compare two changes: reranking the retrieved candidates and adding keyword search.

<h3 id="41b-reranking-detail">Reranking</h3>

After initial retrieval, a **reranker** scores the candidate passages again in the context of the query.

- A **bi-encoder** computes query and document vectors separately. Document vectors can be prepared during indexing.
- A **cross-encoder** processes the query together with each candidate. This can improve ranking but costs an extra computation per pair.

!!! analogy "Everyday analogy"
    A first assistant quickly selects 20 articles from the catalog by topic. An expert then reads those 20 with your actual question in mind and chooses the five best matches. The assistant resembles a bi-encoder retriever and the expert a cross-encoder reranker.

**Examples of rerankers** include Cohere Rerank, BGE Reranker, Jina Reranker, and Voyage Rerank.

For example, a reranker might choose five passages from 50 candidates. It cannot recover a relevant passage missing from the original 50. Measure top-result quality and added latency on real queries.

<h3 id="41b-hybrid-search">Hybrid search</h3>

Hybrid search combines semantic retrieval using embeddings with lexical retrieval such as BM25. Semantic search can match meaning across different phrasing, while lexical search often excels at exact names, numbers, and codes.

| Search method | Strengths | Limitations |
| --- | --- | --- |
| **Semantic (embedding)** | Synonyms, paraphrases, and similar meanings | Can miss exact matches, rare terms, and document numbers |
| **Lexical (BM25)** | Exact names, codes, numbers, and abbreviations | Can miss synonyms and paraphrases |
| **Hybrid** | Combines rankings based on words and meaning | Requires a ranking combination rule. Measure the benefit on real requests. |

!!! analogy "Everyday analogy"
    Ask a librarian for “something about how climate affects crop yields” and you are asking about meaning. Type “agronomy 2024 report no. 47” into the catalog and you are searching by specific terms. Hybrid search uses both sources of evidence.

**In practice.** Measure candidate recall before reranking and top-result quality afterward. A reranker can promote only a passage it was given.

---

## What an A2A agent card contains {#a2a-reference}

**A2A (Agent2Agent)** is an open protocol for communication between agents. For example, support could ask a pickup-counter agent to find an order’s holding period. In A2A 1.0, an `Agent Card` describes capabilities and lists `supportedInterfaces`. Each interface specifies its address, protocol binding, and version. The client chooses a compatible interface. Even when the card’s signature is verified, the service must separately authorize access to the particular store’s task. [Changes in A2A 1.0](https://a2a-protocol.org/latest/whats-new-v1/)

!!! analogy "Everyday analogy"
    A directory lists a pickup counter’s address and services, so you can find the right window. To collect a particular parcel, you still need an ID or pickup code.

## Fields to look for in an OpenTelemetry trace {#otel-reference}

**Tracing agents with OpenTelemetry.** Connect the agent step, model call, and tool call for one operator request in a single trace. Use `span_id` to locate an individual call. To see what it did, inspect `gen_ai.operation.name`, for example `chat` for a chat model call or `execute_tool` for a tool call. When known, the input token count is recorded in `gen_ai.usage.input_tokens`. Record the convention version used by your library. Run a sample request and inspect the exported events. Can you connect the calls? Does the token count agree with the model’s usage report? Did credentials and customer data stay out of the trace? [OpenTelemetry GenAI conventions](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-spans.md)

Open the search span in the trace tree. Its start and end times give its duration. Its parent reference takes you to the call that started the search. If you have only exported records, find the span in the same trace whose `span_id` matches the search span’s parent ID. [Example of parent and child spans](https://opentelemetry.io/docs/concepts/signals/traces/#traces)

!!! analogy "Everyday analogy"
    A mechanic’s work order lists “diagnostics, 10:00–10:20” and a separate entry for “battery check, 10:03–10:08, part of diagnostics.” The second entry tells you how long the check took and which job it belonged to. Its own entry number helps you find it in the log.
