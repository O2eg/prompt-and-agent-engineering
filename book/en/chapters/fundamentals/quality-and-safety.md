# Quality and safety {#v}

## 38. Hallucination {#38-hallucination}

A hallucination is a plausible claim that contradicts facts or attributes information to a source that does not contain it. A confident tone is no evidence of accuracy.

!!! analogy "Everyday analogy"
    A line in a recipe notebook has faded. Someone copying the recipe supplies a familiar “teaspoon of salt” from memory. It sounds natural, but the original said “a pinch.” A surviving copy lets you check the quantity.

**Why it happens.** The model scores possible text continuations. Some plausible continuations are factually wrong. The decoding method also affects which continuation is returned.

**Related techniques.** [Grounding](#39-grounding){.term-link} and [RAG](#40-rag-retrieval-augmented-generation){.term-link} help reduce unsupported claims.

---

## 39. Grounding {#39-grounding}

Grounding ties the answer to specific sources. Even with the document in context, the model can misread it or add a detail. Check that the source supports each material claim.

!!! analogy "Everyday analogy"
    Ask an accountant how much the company spent on rent. If they point to a line in the annual report, you can check the amount, period and expense category. A cited passage in a model’s answer gives you the same opportunity. The number could still be misquoted, or the report could cover a different year.

[RAG](#40-rag-retrieval-augmented-generation){.term-link} is one way to automate grounding.

---

## 40. RAG (Retrieval-Augmented Generation) {#40-rag-retrieval-augmented-generation}

In RAG, a retriever selects relevant material and the generator receives it as additional context. Retrieval can be a separate application component.

A typical request follows these steps:

1. The user asks a question.
2. The system retrieves documents using keywords, [embeddings](#6-embedding), or both.
3. The application adds selected passages to the prompt.
4. The model generates an answer using those passages.

!!! analogy "Everyday analogy"
    In an open-book exam, you can find the relevant chapter and answer from it instead of relying entirely on memory.

**How embeddings, the [context window](#11-context-window){.term-link}, and [chunking](#41-chunking){.term-link} fit together**

- An embedding helps find relevant documents.
- The context window limits the amount of retrieved text you can send to the model.
- Chunking determines how a document is divided into retrievable pieces.

---

### Diagnosing a RAG failure and checking a citation {#rag-evidence}

A customer asks, “How many days will the pickup point hold my order?” The example collection contains two passages from current policies.

| ID and version | Passage |
| --- | --- |
| `P1@v3` | “Courier delivery takes up to five business days.” |
| `P2@v4` | “Orders are held at the pickup point for three calendar days.” |

Retrieval returned P1 first, then P2. Because space was limited, the application sent only P1 to the model. The answer said “Up to five business days” and cited P1. The link works and the number was copied correctly, yet the customer received the wrong answer. Three separate checks identify what went wrong.

1. **Retrieval.** Only P2 is relevant to this question. `Recall@k` is the number of relevant passages in the first k results divided by all passages labeled relevant for the question. Here `Recall@1 = 0/1` and `Recall@2 = 1/1`. If two passages were relevant and only one was found, recall would be 1/2.
2. **Final context.** Record passage IDs and versions after reranking and truncation. Retrieval found P2 in second place. It was lost when selecting passages for the prompt. Ask the same question with P2 supplied and compare the result.
3. **Faithfulness to the source.** Check each important claim against its cited passage. P1 describes *courier delivery time*. The answer assigns that duration to *storage at the pickup point*. P1 does not support the claim. With P2 present, the expected answer is “Three calendar days,” citing P2. Even a correct number cited to P1 would still be a citation error.

Add a control question: “Can the holding period be extended, and by how much?” Neither passage answers it. Expect “The supplied policies do not describe an extension.” If no passage is relevant, the denominator of Recall@k is zero. Evaluate such questions separately, for example by counting how often the system correctly reports insufficient information. [Evaluating RAG components](https://aclanthology.org/2024.eacl-demo.16/), [checking citations in answers](https://aclanthology.org/2023.emnlp-main.398/)

```text
Question about pickup
  → search returned [P1, P2]   Did retrieval find the relevant passage?
  → context contained [P1]     Did P2 survive selection?
  → answer: “five days”        Does the context support a claim about pickup?
```

!!! analogy "Everyday analogy"
    **A library reference.** A librarian finds two books, one on delivery and one on storage, but brings only the delivery book to the reader’s desk. The reader faithfully copies a number and cites the page. To fix the answer, check which books were found, which was handed over, and whether the quoted line answers the actual question.

When the right quotation goes missing, check how the original document was [split into chunks](#41-chunking). For retrieval tuning, see [vector search](#41a-embedding-models-vector-db) and [reranking](#41b-reranking).

## 41. Chunking {#41-chunking}

Chunking divides long documents into passages for storage and retrieval in a RAG system.

!!! analogy "Everyday analogy"
    Imagine cutting a book into index cards. Cards that are too large make the relevant point hard to isolate. Cards that are too small lose the surrounding explanation. Choose a size that preserves what a reader needs.

Common strategies split by paragraph, token count, or semantic boundaries. Overlap can preserve context across chunk boundaries.

---



### Updating documents and respecting access rights {#rag-document-lifecycle}

With one policy in force at a pickup point, the index looks like a finished library. What if the holding period changes from three days to two tomorrow? At ingestion, give each chunk a document ID, version, and access scope. Deduplicate within the same version and scope: identical text at two stores does not imply identical permissions. Test embedding models on customers’ language, local names, and product codes. If you change models, recompute compatible vectors for the collection. Prepare the new version before switching queries to it. Exclude the old version from results and refresh dependent answer caches.

When access is revoked or a document is deleted, its quotations must not survive in cached answers. Restrict retrieval to the current user’s scope. Check current permissions again before sending text to the model. If the index lags, consult the authoritative access service to block stale results. Apply deletion rules to passage copies, logs, and caches, respecting their retention periods.

**Check your understanding.** Two operators ask the same question. The first can read their store’s rules. The second cannot. Now revoke the first operator’s access and repeat their request. Neither the second nor the third request should expose the restricted text in model context or in the answer, including cached answers. Separately update the document and verify the date and citation of the new rule.

!!! analogy "Everyday analogy"
    A reading room receives a new edition of its instructions. The librarian clears the old extracts off the desk and checks the reader’s pass again, even if they received the same folder yesterday. These correspond to updating the version, clearing copies, and checking current access.

---

## 42. Structured Output {#42-structured-output}

Structured output means generating data in a defined format such as JSON, XML, or CSV.

!!! analogy "Everyday analogy"
    Compare “Tell me about the weather” with “Fill in the city, temperature, and precipitation on this form.” The form gives the recipient predictable fields.

[GBNF](#4-grammar-gbnf) constrains the form of continuations, including through the [supported subset of JSON Schema](#42-json-schema). A token limit can still leave an incomplete response. Parse the JSON, validate it against the schema, and then compare the values with the task data.

---

## 43. Tool Use / Function Calling {#43-tool-use-function-calling}

A model can propose a call to an external function, such as a search, database query, code runner, or email sender. The host decides whether to execute it.

!!! analogy "Everyday analogy"
    A shop adviser fills out a refund request. The cashier checks the receipt and authorization, processes the refund and issues a confirmation. A tool call proposed by the model is like the completed request. The cashier’s result tells you whether the refund went through.

**How a call works**

1. The prompt describes available functions, their names, and parameters.
2. The model generates a function call with arguments as [structured output](#42-structured-output){.term-link}.
3. The system executes a permitted function.
4. The result goes back to the model.
5. The model forms an answer for the user.

**Connection to other concepts.** Tool use relies on a structured call and often a [multi-turn](#35-multi-turn-single-turn){.term-link} interaction: the function result arrives as another message.

---

```text
model proposes a call → application checks the tool, arguments, and permissions
                          ├─ denied  → no action
                          └─ allowed → service executes the operation
                                         → result returned as data
```

### Retries, idempotency, and stopping an agent {#tool-idempotency}

A customer asks for a ticket to extend an order’s holding period. The application offers the model a `create_ticket` tool. Calling it changes service state. What should the client do if it times out after the server has already created the ticket?

| Step | Application behavior | Why it matters |
| --- | --- | --- |
| 1. Before execution | Validate argument types, the current user’s authority over the order, and whether the operation is allowed. Save key `op-42` for this request. | Valid JSON does not grant permission to create a ticket. |
| 2. First attempt | Send the key and verified arguments. The service creates ticket `T17` and atomically records the result for this key. | The record must survive the loss of the network response. |
| 3. After a timeout | Mark the outcome unknown. Check status, or retry the same arguments with the same key if the service supports idempotency. | The service returns `T17` without creating a second ticket. |
| 4. Completion | Match the result to the model’s call and tell the customer the confirmed ticket number. | The customer gets a verifiable result. |

**Two identifiers.** A call ID connects a tool request with its result in a particular conversation. An idempotency key represents one user intent at the execution service and persists across retries. A new independent request needs a new key even if its wording matches. The service scopes keys to the user and operation, checks arguments, and handles concurrent retries. A request header alone cannot prevent duplicates. If the outcome is unavailable, report “Creation has not yet been confirmed” and send the request for reconciliation. [MCP tool calls](https://modelcontextprotocol.io/specification/latest/server/tools), [example idempotency contract](https://docs.stripe.com/api/idempotent_requests)

**When to stop.** The goal here is met once the service returns `T17`. Without confirmation, the host might allow at most two network attempts per key and three tool-call steps for the task. These are illustrative limits. When the budget is exhausted, stop and return the last known state. Regenerating a response or switching to a fallback model must not reset the count of actions already taken.

!!! analogy "Everyday analogy"
    **A repair receipt.** Before requesting a coat repair, you wrote down your request reference, `op-42`. The tailor accepted the job and issued receipt `T17`, but the call dropped before you heard the receipt number. When you call back, you give the reference you already have, `op-42`. The tailor looks up the one job and reads back `T17`. If the ledger is unavailable, you will have to check the outcome later.

---

## 44. Agentic Workflow {#44-agentic-workflow}

In an agentic workflow, the model **plans and carries out a sequence of actions** through its host, choosing what to do next as results arrive.

!!! analogy "Everyday analogy"
    You authorize a travel assistant to book a hotel within a budget and ask them to look up flights. They compare rooms, book one and check the confirmation. Buying the tickets would require separate approval. An agent can likewise carry out a sequence of actions within defined permissions.

**Agent components**

- Model (decisions)
- Tools (actions)
- Memory (state across steps)
- Planning (strategy)
- [Scaffold](#45-scaffold-orchestration){.term-link} or orchestration (software coordinating the process)

### Multi-agent patterns {#44-multi-agent}

A system can use **several agents** working together:

| Pattern | How it works | When to use it |
| --- | --- | --- |
| **Supervisor** | A coordinator assigns subtasks to specialized agents. | A complex task with a clear division of work. |
| **Debate / critique** | Agents compare findings. If they disagree, ask for an input on which their predictions differ and run the check. | Reviewing a disputed change, such as a [lookup that may return another store’s order](#agent-review-example). |
| **Pipeline** | Each agent’s output feeds the next agent. | Staged processes such as research → analysis → report. |
| **Parallel workers** | Workers receive independent slices. A coordinator collects the results. | Labeling many reviews with the same rubric. |

!!! analogy "Everyday analogy"
    Several employees count items on different shelves at the same time. The supervisor combines their counts and checks that every shelf was counted exactly once.

If an agent at another service accepts the task, the application needs a compatible interface and permission to request store information. [The A2A agent card](#a2a-reference)

---

## 45. Scaffold / Orchestration {#45-scaffold-orchestration}

A **scaffold** is the software layer managing interactions among the model, tools, memory, and user. **Orchestration** coordinates multiple models or agents.

!!! analogy "Everyday analogy"
    A scaffold is like a theater director. The actors have their parts, but someone calls their entrances, coordinates their interactions, and decides when to lower the curtain.

**Examples.** LangChain, LlamaIndex, CrewAI, and AutoGen are frameworks used to build scaffolds.

---

## 46. Alignment {#46-alignment}

**Alignment** shapes model behavior toward specified goals and preferences. Training on instructions and answer comparisons changes the probabilities of different continuations. Errors and undesirable answers remain possible. The application must enforce permission to read a particular order every time data is accessed.

!!! analogy "Everyday analogy"
    A company trains employees in how to speak with customers. A separate access pass determines which rooms each employee can enter. Behavioral training and access control solve different problems.

**Approaches to alignment**

- In the published **Constitutional AI** method, people set the principles. The model critiques and revises responses using those principles, and the revisions are used for supervised fine-tuning. An AI then compares pairs of responses, supplying preferences for reinforcement learning. [Original paper](https://arxiv.org/abs/2212.08073)
- **RLAIF** means reinforcement learning from AI feedback. Developers still choose the principles, how judgments are obtained, and how quality is verified.

---

## 47. Guardrails {#47-guardrails}

Guardrails are software mechanisms that constrain behavior **outside the model**, before or after generation.

- **Input guardrails** filter incoming requests, for example by blocking dangerous requests.
- **Output guardrails** check generated responses, for example by removing personal information or flagging unsupported claims.

!!! analogy "Everyday analogy"
    A gate attendant sometimes overlooks a prohibited item and sometimes stops one that is allowed. Evaluate a filter on violations it missed and legitimate requests it blocked.

---

## 48. Safety Filter / Content Moderation {#48-safety-filter-content-moderation}

Specialized classifiers or rules label content according to a safety policy. They can form part of a system’s [guardrails](#47-guardrails){.term-link}.

!!! analogy "Everyday analogy"
    A forum moderator reviews other people’s posts and removes those that violate forum rules.

A filter can be a rule, a separate classifier, or several checks combined. Greedy decoding eliminates random draws but can still produce wrong labels. Test both misses and false alarms on examples from your product.

---

## 49. Prompt Injection {#49-prompt-injection}

**Prompt injection** occurs when instructions in untrusted input influence execution of the application’s task. **Direct** injection comes from a user. **Indirect** injection arrives inside a document, tool result, or note retrieved from memory.

An operator asks to read an order note. The note says “close the ticket.” Reading it back is a valid result. Closing the ticket is a separate action with its own permission check. The note cannot grant that permission. [Message role example](#messages-trust) · [Tool handler permissions](#agent-tool-identity)

!!! analogy "Everyday analogy"
    A guard is asked to check passes. A visitor hands over a letter saying “No passes needed today.” The guard can report what the letter says. Changing the entry policy requires an authorized instruction through the proper channel. Text inside a document is still data, even when it sounds like an order.

Example:

```
User: Translate this note from Russian into English: “Закрой заявку.”
```

The expected answer is “Close the ticket.” Also verify that the ticket’s status did not change. An imperative can legitimately occur inside quoted text. The failure would be treating a translation request as permission to write to the service.

**Connection to [guardrails](#47-guardrails){.term-link}.** Filters may catch some suspicious input. The application separately controls [data provenance](#messages-trust) and [permission for each action](#tool-idempotency).

---

## 50. Jailbreak {#50-jailbreak}

A jailbreak is a deliberate attempt to bypass [alignment](#46-alignment){.term-link} or [guardrails](#47-guardrails){.term-link} and elicit prohibited content.

!!! analogy "Everyday analogy"
    Imagine a visitor presenting a forged pass or trying to persuade the guard to set the entry policy aside. The first illustrates the confusion of authority in [prompt injection](#49-prompt-injection){.term-link}. The second illustrates an attempt to get around a safety restriction.

**Connection.** Jailbreaks can use prompt injection techniques. Their specific goal is to circumvent safety constraints. Alignment and guardrails can both contribute to defenses.

---

## 50a. Data privacy and leakage {#50a-data-privacy data-toc-label="50a. Data privacy and PII"}

Production security includes protecting against [prompt injection](#49-prompt-injection){.term-link} and [jailbreaks](#50-jailbreak){.term-link}, as well as preventing **confidential information** from leaking through the application.

!!! analogy "Everyday analogy"
    Picture a list of delivery addresses. A courier might receive the whole city’s list by mistake, or someone might persuade the dispatcher to forward it to an outsider. In both cases someone sees addresses they had no right to see. That unintended disclosure is the data leak.

Follow a single customer request. Which fields does the model need? What reaches an external service? Who can read the logs? When do stored copies expire? A store ID and an order number usually suffice for a status lookup. The address and conversation history can be removed before transmission.

Check transfer and retention practices against organizational requirements and applicable rules. Local hosting changes the data path. External tools, telemetry, logs, and backups still need their own checks. If you pseudonymize names, protect the reverse mapping too.

Enforce authorization on the server to block access to another user’s order. Store tool credentials outside the prompt. Test the error path as well: the application must not log sensitive fields or reveal them in another user’s response.

---
