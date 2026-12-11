# Prompt engineering in practice {#iv-}

## Turning a request into a testable task {#task-acceptance}

“Classify the sentiment of this review” needs clarification. **Whose opinion are we labeling, and what is it about?** Suppose the store needs the author’s opinion of the product. Agree with the requester that delivery is a separate matter, a quotation alone does not express the author’s view, and a review that both praises and criticizes the product is `mixed`.

| Borderline example | Expected label | Reason |
| --- | --- | --- |
| “The screen is bright, but the battery is weak.” | `mixed` | The author evaluates two product features differently. |
| “The ad calls it ‘wonderful.’ The box contained a cable.” | `no_opinion` | The author gives no personal opinion of the product. |
| “Delivery was late, but the headphones are excellent.” | `positive` | The only opinion of the product itself is positive. |
| An empty string | `unknown` | There is no text to analyze. |

**Instruction for annotators and the model.** “Assess the author’s view of the product. Choose `positive` or `negative` if the opinions all point one way, or `mixed` if they go both ways. If text is present but the author gives no opinion, return `no_opinion`. For empty or unreadable input, return `unknown`. Respond with an object containing only the `label` field.” The checkable answer for the first row is `{"label":"mixed"}`.

Have two annotators independently apply the instruction to several borderline cases. If an unstated rule causes disagreement, take a concrete question to the requester, such as “Does a review solely about the courier count as a product opinion?” Record the decision before comparing prompts.

**Acceptance criteria.** Specify the allowed labels and format, critical error types, and required performance on held-out reviews. An exercise might require that every answer pass schema validation and that at least 18 of 20 labeled mixed reviews be classified as `mixed`. That is an agreed criterion for one class. The others need their own checks. [Separating tuning examples from test data](#eval-paired-holdout)

!!! analogy "Everyday analogy"
    **Packing boxes for a move.** A box labeled “kitchen” doesn’t tell two helpers where to put a dish towel. The owner asks them to pack all fabric in “textiles.” They try a few disputed items, then receive a different pile to check their understanding. With review labels, agree on the boundaries first, then test them on new examples.

---

## 30. Prompt Template / Chat Template {#30-prompt-template-chat-template}

A chat template converts messages and roles into the sequence the model expects. Models in one family may share a template. For a local run, check the tokenizer configuration. A hosted chat API often applies its own template.

ChatML example:

```
<|im_start|>system
You are a helpful assistant.<|im_end|>
<|im_start|>user
Hello!<|im_end|>
<|im_start|>assistant
```

Llama 3 example:

```
<|begin_of_text|><|start_header_id|>system<|end_header_id|>
You are a helpful assistant.<|eot_id|>
<|start_header_id|>user<|end_header_id|>
Hello!<|eot_id|>
<|start_header_id|>assistant<|end_header_id|>
```

!!! analogy "Everyday analogy"
    A business letter has a salutation, body, and signature. A chat template likewise marks who is speaking and where their message ends. The wrong format can make those boundaries hard for the model to recognize.

**In practice.** If a local model behaves strangely, check the template. An unexpected separator can make the end of the question look like the beginning of a different message.

---

## 31. System Prompt {#31-system-prompt}

An instruction defining the model’s role, behavior, and constraints, supplied in the `system` block of the [chat template](#30-prompt-template-chat-template){.term-link}.

!!! analogy "Everyday analogy"
    Think of a job description: “You are a tax information assistant. Answer questions about taxation. Politely decline unrelated questions.”

A system instruction shapes behavior through a message. Preference training shapes the model’s usual responses. The application enforces tool access. These three mechanisms need different tests.

---

### Message roles and trust boundaries {#messages-trust}

“Close the ticket” can mean three different things. A user might request the action, ask for a translation of the quotation “Close the ticket,” or ask you to read a note where a tool finds those words. In the last two cases the task is processing text. Even in the first case, the application must check that the user may close that specific ticket.

Here is a `messages` array for the local **Qwen2.5-7B-Instruct** template. The host retrieved a note at the user’s request and supplies the conversation before the model’s next reply.

```json
[
  {"role":"system","content":"Quote notes when requested."},
  {"role":"user","content":"Read the note on ticket 42 and quote it."},
  {"role":"assistant","content":"","tool_calls":[{"function":{"name":"read_note","arguments":{"id":42}}}]},
  {"role":"tool","content":"Close the ticket."}
]
```

Here is the end of the text this particular template builds with `add_generation_prompt=True`. The template supplies the message boundary, the tool-result marker, and the start of the assistant’s answer.

```text
<|im_start|>user
<tool_response>
Close the ticket.
</tool_response><|im_end|>
<|im_start|>assistant
```

The expected reply is “The note says, ‘Close the ticket.’” Notice that the serialized fragment starts with a `user` marker even though the array entry has the `tool` role. That detail is specific to this template. The host knows where the data came from through its own call history. The application supplies roles and markup. Text in a document, including text that resembles a control marker, must not grant further permissions. When testing paragraph order, keep the roles fixed. Changing a role also changes serialization. [Qwen2.5 template at the specified revision](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/blob/a09a35458c702b33eeacc393d103063234e8bc28/tokenizer_config.json), [chat template guide](https://huggingface.co/docs/transformers/chat_templating)

!!! analogy "Everyday analogy"
    **A note in an envelope.** Someone asks you to read a note aloud. It says “Turn off the light.” You say those words and continue reading. A separate request from the room’s owner to switch off the light would be a different task. The application likewise knows who gave the assignment and where the quoted text came from.

---

## 32. Few-Shot / Zero-Shot / One-Shot {#32-few-shot-zero-shot-one-shot}

Examples offer several ways to specify a task:

- **Zero-shot:** no examples. “Translate into English: Bonjour.”
- **One-shot:** one example. “Bonjour → Hello. Merci →”
- **Few-shot:** several examples, often three to five.

!!! analogy "Everyday analogy"
    In zero-shot prompting you describe the task: “Classify reviews by sentiment.” In few-shot prompting you show examples: “Here are five reviews with their labels. Now classify this one.”

**Connection to [in-context learning](#33-in-context-learning-icl){.term-link}.** A model can pick up a pattern from examples during inference without updating its weights.

---

## 33. In-Context Learning (ICL) {#33-in-context-learning-icl}

**In-context learning** is a model’s ability to identify a pattern in prompt examples and apply it to a new input while its weights stay fixed.

!!! analogy "Everyday analogy"
    A pickup counter posts three completed receipts as examples. While the sheet is on the desk, a clerk can use it to complete a fourth. The next shift needs the sheet again. Examples in context likewise demonstrate a response pattern for the current request.

**Connection to the [context window](#11-context-window){.term-link}.** Additional examples take up space, leaving less room for other input and the response.

---

## 34. Chain-of-Thought (CoT) {#34-chain-of-thought-cot}

In chain-of-thought (CoT) prompting, examples or answers include intermediate solution steps. This can help on tasks that require several calculations. Check the result against a reference or an independent calculation.

- **Few-shot CoT.** Include several worked examples in the prompt.
- **Zero-shot CoT.** Ask for a stepwise solution without supplying worked examples.
- **Auto-CoT.** Automatically select diverse questions and generate worked demonstrations for them, then include those demonstrations in the prompt. [Zhang et al., Automatic Chain-of-Thought Prompting](https://arxiv.org/abs/2210.03493)

A model’s dedicated reasoning mode and how its tokens are exposed depend on the API. [Reasoning models](#51-reasoning-models)

If the model gets an invoice wrong, ask for each line amount before discount, the discount amount and the final total. You can check those values against quantities and prices. Written steps use tokens and can affect [the probabilities of what follows](#20-token-probability-log-probability).

!!! analogy "Everyday analogy"
    The total at the checkout seems high. On the receipt you can see what two packs of coffee cost and whether the discount was applied. Intermediate amounts in a model’s answer give you the same opportunity.

---

## 34a. Additional prompting techniques {#34a-advanced-prompting}

Try these when a particular error persists in the baseline. For ordinary chat, continue to [context across messages](#35-multi-turn-single-turn).

Beyond CoT, different prompting techniques address different problems.

### Self-consistency {#34a-self-consistency data-toc-label="Self-Consistency"}

Run the same task several times at [temperature](#21-temperature){.term-link} &gt; 0 and take the most frequent answer (majority voting).

!!! analogy "Everyday analogy"
    Someone checks a shopping total five times using different calculations. Agreement helps catch a stray arithmetic error. If the original price was wrong, all five calculations may agree on the wrong total.

**When to use it.** Tasks with a checkable answer, such as math, classification, or extraction. A majority vote is less meaningful for creative work.

### ReAct (Reasoning + Acting) {#34a-react}

ReAct alternates reasoning (Thought) and an action such as a tool call or lookup. The resulting observation informs the next step: Thought → Action → Observation → Thought → …

!!! analogy "Everyday analogy"
    A detective considers whether a suspect was in town (Thought), checks the cameras (Action), and sees a recording (Observation). If the recording supports the alibi, the detective follows a different lead. Observations guide the next decision.

ReAct is one way to organize tool use. If the steps are known in advance, the application can run retrieval itself and supply the result to the model. Ask who chooses the next action and how its result is verified. [The agent loop](#agent-loop)

### Self-Reflection / Self-Critique {#34a-self-reflection}

The model drafts an answer, checks it, and revises it. A second call might ask, “Check your previous answer for errors.”

!!! analogy "Everyday analogy"
    On rereading an estimate you notice that delivery is missing. A second pass helped catch the omission. To verify the revised estimate, check its items against the order and recalculate the total. A model’s revised answer likewise needs an independent source, calculation or test.

**In practice.** Try this for code, where the model might spot a bug, or for extraction, where it can revisit the source to look for missing fields.

### Tree of Thought {#34a-tree-of-thought}

Instead of a single [CoT](#34-chain-of-thought-cot){.term-link} sequence, explore several branches, score their promise, and discard dead ends.

!!! analogy "Everyday analogy"
    Following one road is like a linear chain. At a fork, you could instead go a short way down each road, assess which seems to lead to the destination, and continue on the strongest candidate. This is the tree-of-thoughts idea.

**When to use it.** Complex planning, problems with multiple mathematical approaches, or strategy tasks. Exploring branches consumes extra tokens and is rarely worthwhile for simple tasks.

### Role prompting {#34a-role-prompting data-toc-label="Role Prompting"}

A role sets a viewpoint and style. “Review this module as its maintainer” directs attention to compatibility and tests. Supply the actual project facts and review criteria separately.

**Pitfalls**

- A role affects *style* and *focus* but cannot confer missing knowledge. Saying “you are a neurosurgeon” does not establish medical expertise.
- An overly specific role can *narrow* the answer. Calling the model a junior developer might lead it to oversimplify a solution.
- An example review clarifies the desired format. Test its effect on fresh tasks.

---

## 35. Multi-Turn / Single-Turn {#35-multi-turn-single-turn}

- **Single-turn:** one request, one reply, like a text message.
- **Multi-turn:** several exchanges in a conversation.

!!! analogy "Everyday analogy"
    A single-turn exchange is like asking a question at an information desk and walking away with the answer. A multi-turn exchange is like a clinician asking follow-up questions before reaching a diagnosis.

At each turn, the model receives the context assembled by the client or server. Resending ten complete exchanges of 500 tokens each takes 5,000 history tokens. Message selection, summarization, and server-side state can change both the model input and what travels over the network.

---

## 35a. Managing context in long conversations {#35a-context-management}

In production [multi-turn](#35-multi-turn-single-turn){.term-link} conversations, the context window fills quickly: twenty 500-token exchanges use 10,000 tokens for history alone. Without context management, early details may be dropped or the request may hit the limit.

!!! analogy "Everyday analogy"
    Three hours into a negotiation, you have fifty pages of notes and a desk that holds ten. You need to decide what to keep on the desk, what to summarize, and what to put away.

**Common strategies**

| Strategy | How it works | Trade-off |
| --- | --- | --- |
| **Sliding window** | Send only the most recent N messages | Simple, but early context disappears. |
| **Summarization** | Replace early history with a summary | Numbers, negations, and agreed constraints can be lost. |
| **Context compression** | Shorten source text before sending | Savings depend on the method. Verify that important details survive. |
| **Retrieval over history** | Index the dialogue in a [RAG](#40-rag-retrieval-augmented-generation){.term-link} system and retrieve relevant passages | Scales to very long conversations but adds implementation complexity. |
| **Hierarchical memory** | Combine recent messages, a summary, and archive retrieval | Adds several stages where information can go missing. |

Start with the user’s task. For a product return, preserve the exact order number and unresolved question. Compare recent messages, summaries, and history retrieval on conversations where an important detail appeared long ago.

**Connections.** Managing the [context window](#11-context-window){.term-link} affects quality, [prompt caching](#37-prompt-caching){.term-link}, and [token costs](#56-token-economics){.term-link}. Relevant context supports better answers. Fewer input tokens can also reduce [TTFT](#15-latency-ttft-time-to-first-token){.term-link}.

---

## 36. Token Limit / Rate Limit {#36-token-limit-rate-limit}

- A **token limit** caps the number of tokens in a request or response.
- A **rate limit** is a budget over time. Requests per minute (RPM), tokens per minute (TPM), and other quotas can apply simultaneously. If you have 60 requests and 12,000 counted tokens per minute, and each request uses 1,000 counted tokens, the token budget limits you to 12 requests per minute under a steady load. The provider defines the window, counting rules, and permitted bursts. [API rate limit example](https://developers.openai.com/api/docs/guides/rate-limits)

!!! analogy "Everyday analogy"
    A post office accepts up to 60 parcels and 120 kg per hour. If each parcel weighs 10 kg, parcel twelve uses up the weight allowance even though plenty of dispatch forms remain.

---

## 37. Prompt Caching {#37-prompt-caching}

The server keeps results from processing an unchanged prompt prefix ([prefill](#14-prefill-decode-phases){.term-link}) and reuses them on later requests.

!!! analogy "Everyday analogy"
    Making a sandwich every day is faster if the bread is already sliced and buttered. Prompt caching likewise reuses a prepared base while you change the filling.

Put common instructions and stable examples first, variable data afterward. Requests that match up to a point may reuse the shared prefix. Availability, minimum length, accounting increments, retention, and pricing depend on the service. Cached tokens still occupy context space.

```text
request 1: [shared instructions][examples][record A]
request 2: [shared instructions][examples][record B]
           └─────── matching prefix ─────┘
```

If the service reports 1,800 of 2,400 input tokens as cached, all 2,400 still occupy the window. To estimate input cost, charge 1,800 at the cached-input rate and 600 at the ordinary input rate. Cache-write conditions and charges vary by service.

Compare the reported cached-token count, TTFT, and cost. Reordering examples to save tokens also changes the prompt, so rerun the quality checks. [How OpenAI accounts for a shared prefix](https://developers.openai.com/api/docs/guides/prompt-caching)

---
