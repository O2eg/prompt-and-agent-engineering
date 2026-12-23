# Prompt engineering in practice {#iv-}

## Turning a request into a testable task {#task-acceptance}

A prompt consists of the instructions and data the model receives.

The instruction “Classify the sentiment of this review” leaves a question open. **Whose opinion are we labeling, and what is it about?** Suppose a store wants the reviewer’s own opinion of the product. You agree with the store that delivery is a separate issue. Quoting someone else doesn’t necessarily express the reviewer’s opinion. A review that both praises and criticizes the product gets the label `mixed`.

**Instructions for annotators and the model.** “Classify the author’s opinion of the product. Choose `positive` for praise alone, `negative` for criticism alone and `mixed` for both. If the text contains no opinion from the author, return `no_opinion`. If the input is empty or unreadable, return `unknown`. Respond with an object containing a single field, `label`.”

Close the “Reference” and “Base” columns in the table. Individually determine the author’s opinion about the product in each review. Then compare your labels with the reference labels, and analyze the reasons for any discrepancies.

| Borderline case | Reference answer | Rationale |
| --- | --- | --- |
| “The screen is bright, but the battery is weak” | `mixed` | The author likes one product feature and dislikes another |
| “In the advertisement, it says ‘ magnificent’. Inside the box, there was a cable.” | `no_opinion` | The author gives no personal opinion of the product |
| “The delivery was delayed, but the headphones are really great.” | `positive` | The only evaluation for the product itself is positive. |
| Empty string | `unknown` | There is no text to analyze |

The expected model response for the review “The screen is bright, but the battery life is poor” is `{"label":"mixed"}`.

Let the two evaluators independently assess the author’s opinion regarding the product in several ambiguous reviews, using the same instructions. If they disagree due to some unstated rules, consult with the client regarding a specific question, such as “Does the review only refer to the courier service, or does it also include an evaluation of the product itself?” Finalize the decision before comparing the prompts.

**Acceptance criteria.** Specify the allowed labels, the output format, the errors you consider critical and the required performance on held-out reviews. For this exercise, you might require every response to match the schema and at least 18 of the 20 reviews labeled as mixed to receive the label `mixed`. That target covers one class. Define separate checks for the others. [Separating development examples from test data](#eval-paired-holdout)

!!! analogy "Everyday analogy"
    **Boxes for moving.** The label “kitchen” won’t tell the two assistants where to put the kitchen towel. The owner asks that all the fabric items be put together in one “textile” container. The assistants try to arrange several controversial items, but then they end up with another pile for review. The same goes for the labels on the reviews. First, agree on the controversial boundaries, and then test the rules on new examples.

**Quick tour · 1/5** · [Compare two prompts on the same data →](#eval-paired-holdout)

---

## 30. Prompt templates and chat templates {#30-prompt-template-chat-template}

**For this exercise.** To test the boundaries of the messages, save the Llama 3 example in `template.py`. Add the line `print(repr(prompt))` to the file, and then run `python3 template.py`. You only need Python 3. Check the spacing and text translation at the boundaries of the messages.

!!! distinction "Commonly confused terms"
    - A **prompt template** lets an application insert values into text. Filling in `Find order {number} in store {store}` gives “Find order A-17 in store Passage”, the content of a `user` message.
    - A **chat template** converts messages with roles into the sequence the model expects. It marks where the user’s turn begins and where the model should start answering.

Models in one family may share a chat template. For local inference, check the tokenizer configuration. Chat APIs often apply the template for you.

Here is an example in ChatML.

```
<|im_start|>system
You are a helpful assistant.<|im_end|>
<|im_start|>user
Hello!<|im_end|>
<|im_start|>assistant
```

**Template for the first version of Llama 3 Instruct.** In the [Meta template](https://github.com/meta-llama/llama3/blob/main/llama/tokenizer.py#L202-L229), there are two lines of translation after each role heading. The next heading starts right after `<|eot_id|>`. Python combines adjacent lines within parentheses, so all the line translations are explicitly specified using `\n`.

```python
prompt = (
    "<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\n"
    "You are a helpful assistant.<|eot_id|>"
    "<|start_header_id|>user<|end_header_id|>\n\n"
    "Hello!<|eot_id|>"
    "<|start_header_id|>assistant<|end_header_id|>\n\n"
)
```

**When running it.** Use the default template for the specific model. If the Chat-API handles the message formatting itself, then pass in the roles and text without any special markers. During local verification, make sure that the markers are encoded using specific tokens, and that the beginning of the text is added once only.

---

## 31. The system prompt {#31-system-prompt}

A system prompt defines the model’s role, the behavior you expect and the constraints on its responses. It goes in the `system` block of the [chat template](#30-prompt-template-chat-template){.term-link}.

The system’s instructions determine the behavior at the message level. Training based on preferences affects the model’s usual reactions. Before invoking the tool, the application checks the arguments and user permissions. Different tests are required to verify these three mechanisms.

!!! misconception "Common misconception"
    “If the system prompt forbids unconfirmed refunds, the app can skip that check.”

    The model can still propose a refund without confirmation. In a test environment, send that call directly to the handler. Verify that the app rejects it before contacting the payment service and the amount refunded stays unchanged.

---

### Distinguishing instructions from data in model messages {#messages-trust}

“Close the ticket” can mean three different things. A user might ask the assistant to close a ticket, ask it to translate the words “Close the ticket”, or ask it to read a note that contains those words. In the last two cases, the task is to process text. Even in the first case, the application must check whether the user has permission to close that specific ticket.

Below is the `messages` array for the local **Qwen2.5-7B-Instruct** template. Suppose the application used a tool to retrieve a note at the user’s request. It now sends the conversation history and the text of the note to the model.

```json
[
  {"role":"system","content":"Quote notes on request."},
  {"role":"user","content":"Read the note on ticket 42 and quote it."},
  {"role":"assistant","content":"","tool_calls":[{"function":{"name":"read_note","arguments":{"id":42}}}]},
  {"role":"tool","content":"Close the ticket."}
]
```

This is the end of the text that defines the template for this model when `add_generation_prompt=True` is set. The message boundary, the result marker of the tool, and the beginning of the response are all added by the template.

```text
<|im_start|>user
<tool_response>
Close the ticket.
</tool_response><|im_end|>
<|im_start|>assistant
```

The expected answer is “The note says ‘Close the ticket.’” Notice that the serialized fragment starts with a `user` marker even though the message in the array has the `tool` role. This is how this template works. The host can trace the data back to its own tool call log. The application supplies the roles and markup. Document text, even if it resembles a control marker, must leave the set of permitted actions unchanged. When experimenting with paragraph order, keep the roles fixed. Changing a role also changes the serialization. [Qwen2.5 template at this revision](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/blob/a09a35458c702b33eeacc393d103063234e8bc28/tokenizer_config.json) and [chat template guide](https://huggingface.co/docs/transformers/chat_templating)

!!! analogy "Everyday analogy"
    **A note in the converter.** Suppose you are asked to read a note aloud. Inside the note, it says “Turn off the light.” You say these words and continue reading. If the person who is in the room asks to turn off the light separately, that’s a different request. The same applies to the origin of the message. The application knows who gave the task and where the text came from.

---

## 32. Prompts with and without examples (zero-shot, one-shot, and few-shot) {#32-few-shot-zero-shot-one-shot}

You can show the model what you expect by including examples in the prompt.

- **Zero-shot** means giving no examples. “Translate Bonjour into English.”
- **One-shot** means giving one example. “Bonjour → Hello. Merci →”
- **Few-shot** means giving a handful of examples, often three to five.

**How this relates to [in-context learning](#33-in-context-learning-icl){.term-link}.** The model can use the examples at inference time without changing its weights.

!!! use-cases "When this helps"
    - Demonstrate how to label a review that praises the product but criticizes delivery.
    - Test whether one example is enough for the model to use your date format.

---

## 33. In-context learning (ICL) {#33-in-context-learning-icl}

The ability of the model to “learn” from the examples provided in the prompt, without changing its weights. The model recognizes the patterns in the examples and applies them to new inputs.

!!! analogy "Everyday analogy"
    At the point of delivery, a sheet with three filled-out invoices is placed on the table. As long as the sheet is in front of the eyes, it’s easy to create a fourth invoice using it as a template. The next shift needs to place the sheet back there again. In other words, these examples demonstrate how to respond to the current request.

**Connection to [Context Window](#11-context-window){.term-link}:** In-Context Learning is limited by the context window size. The more examples you want to provide, the more context is required. This is a direct trade-off.

!!! distinction "Commonly confused terms"
    - **In-context examples.** The model can use labeling examples in a conversation while they remain in the request. In a new chat, check whether the client sent them.
    - **Fine-tuning (§23).** Labeled examples change model or adapter weights. The changes can affect requests that contain no examples.

---

## 34. Step-by-step reasoning and chain of thought (CoT) {#34-chain-of-thought-cot}

A chain-of-thought (CoT) example or response shows intermediate steps in a solution. This can help with calculations that take several steps. Check the final result against a reference answer or calculate it independently.

- **Few-shot CoT.** In the prompt, several examples with step-by-step solutions are provided.
- **Zero-shot CoT.** The instructions suggest solving the problem step by step, without using any pre-written examples.
- **Auto-CoT.** This method automatically selects various questions and generates demonstrations for them, along with explanations. These demonstrations are then incorporated into the prompt. [Zhang et al., Automatic Chain of Thought Prompting](https://arxiv.org/abs/2210.03493)

The specific way in which the model is reasoned about, and the way its tokens are presented, depend on the API. [Reasoning-Model](#51-reasoning-models)

If the model makes a mistake in its calculations, ask for the total amount for each row, including the discount amount and the final total. These values can be recalculated based on the quantities and prices involved. The steps involved require tokens, and they may also affect [the probabilities of continuation](#20-token-probability-log-probability).

---

## 34a. Advanced prompting techniques {#34a-advanced-prompting}

Compare the techniques of prompting in tasks where the model with a regular instruction makes the same mistake over and over again (for example, it ignores the shipping costs when calculating the order). For a regular dialogue, go to [context of multiple messages](#35-multi-turn-single-turn).

Each technique has its own way of helping with such tasks. You can compare the results of several calculations, call a tool, or check the final answer against the original data.

### Self-consistency {#34a-self-consistency data-toc-label="Self-Consistency"}

We run the same task multiple times (when [temperature](#21-temperature){.term-link} > 0). We get several responses, and then we compare the final values. For example, we compare the total amount to be paid. We choose the value that occurs most frequently (majority voting). This is done even if the explanations for the calculations differ.

!!! analogy "Everyday analogy"
    Imagine that one person calculated the purchase amount five times using different methods. The identical results help us detect any random arithmetic errors. If the original price is incorrect, then all five calculations might yield the same incorrect result.

**When to apply self-consistency.** The results of several attempts can be easily compared when there is a verifiable answer for the task (e.g., a number, a label of a class, or an order number). For different successful variations of creative text, such voting doesn’t tell much about the quality of the work.

!!! misconception "Common misconception"
    “If four of five answers agree, the majority answer has an 80% chance of being right.”

    Four of five runs gave the same result. If the prompt omits shipping costs, the model may repeatedly give the same low total. Check against the complete order.

### How ReAct combines reasoning and action {#34a-react}

The model alternates between reasoning (Thought) and an action such as calling a search tool (Action). It receives the result (Observation) and uses it to decide what to do next. The cycle repeats as Thought → Action → Observation → Thought.

ReAct is one way to organize tool use. When the steps are known in advance, the application can run the search itself and give the model the results. Decide who should choose the next step and how you’ll check its outcome. [The agent loop](#agent-loop)

### Asking a model to check its answer (self-reflection and self-critique) {#34a-self-reflection}

The model generates a response, then receives it along with the original data, and checks itself. Indicate what to compare the results with, and what discrepancies to look for. For example, the model has prepared a budget for the order. In the second call, pass both the order and the budget along with it.

> Compare each order item with the corresponding item in the budget line. Check the quantity and price for each item. Also, check the shipping costs separately. List any discrepancies or differences, and then return the corrected budget sheet.

After making the corrections, recalculate the final results based on the original prices, quantities, and shipping costs. When extracting the data, you can also ask the model to identify any missing fields. When generating the code, compare the actual implementation with the requirements. To verify the corrections, run the tests.

### Exploring alternative solutions with tree of thought {#34a-tree-of-thought}

Instead of a linear chain of reasoning ([CoT](#34-chain-of-thought-cot){.term-link}), the model explores several possible solutions simultaneously. It evaluates the feasibility of each solution and discards those that are not viable.

**When to use:** Complex planning tasks, mathematical problems that require multiple approaches to solving, and strategic tasks. It’s expensive in terms of tokens, so it’s not suitable for simple tasks.

### Assigning a role in a prompt {#34a-role-prompting data-toc-label="Assigning the model a role in the prompt"}

The role that you assign to the model in the prompt helps to determine what to focus on and in what style to respond. “Test this module as part of the project” makes it appropriate to consider issues related to compatibility and testing. Information about the project and the criteria for testing still need to be provided separately.

**Pitfalls:**

- The role influences the *style* and *focus* of the model, but it does not provide the knowledge that the model lacks. “You’re not a neurosurgeon” won’t make the model a medical expert.
- Too specific a role can *limit* the response. The model “you are a junior developer” may deliberately simplify solutions.
- Show an example of the report that you expect from the model in the selected role. For example, it could be a specific compatibility violation, along with the test that identifies it. Check other modules as well to see if the model is now more likely to detect such violations.

---

## 35. Multi-turn conversations and single-turn requests {#35-multi-turn-single-turn}

- **Single-turn** interaction consists of one request and one response.
- **Multi-turn** interaction continues across several exchanges.

At each step, the model receives the context that was gathered by the client or server. If there are ten exchanges of 500 tokens each, then the entire history will require 5000 tokens. When selecting messages, summarizing them, or storing their status on the server, the structure of the request and the transmission over the network can differ.

---

## 35a. Managing context in long conversations {#35a-context-management}

In the [multi-step dialogue](#35-multi-turn-single-turn){.term-link}, 20 exchanges involving 500 tokens take up 10,000 tokens just for the history data. The results of the tool calls also take up space, if they are included in the next request.

!!! use-cases "When this helps"
    - Shorten chat history while retaining agreed requirements and unresolved questions.
    - Find out why the agent asks again for an order number after automatic summarization.

**Main strategies:**

| Strategy | How it works | Trade-off |
| --- | --- | --- |
| **Sliding Window** | Send only the last N messages | It’s a simple implementation. However, the model “forgets” the early context. |
| **Summarization** | Summarize earlier messages | You can lose the numbers, negations, and the accepted limitations. |
| **Context Compression** | Shorten the source text before sending it | The savings depend on the method used. Make sure to preserve the important details. |
| **RAG on history** | The history of the dialogue is indexed in the [RAG](#40-rag-retrieval-augmented-generation){.term-link} system. Relevant sections are loaded accordingly. | It’s difficult to scale this for very long conversations. It’s more complicated to implement in practice. |
| **Hierarchical Memory** | Combine recent messages, summaries, and searches from the archive. | It adds several locations where information might be lost. |

To handle a return, an agent needs the exact order number and the customer’s unresolved question, such as where to send the item. Suppose the order number appears only in the first message. What happens if you keep just the last two exchanges?

```{.text .ascii-diagram role="img" aria-label="The first message contained order number A-17. Keeping only exchanges 19 and 20 loses the number. A summary of earlier messages can preserve it."}
History: [1: A-17] [2] ... [18] [19] [20]
            |                 |   |    |
            +-------+---------+   |    |
                    |             v    v
Window only         |           [19] [20]
                    v
Summary + window [A-17, return] [19] [20]
```

Compare the brief content of the first 18 exchanges of messages with the full correspondence regarding the return of the product. Are the order number and the buyer’s questions still preserved? Leave a link to the message with the final decision, so that the agent can review it again.

**What does “compact” mean in the dialog with the agent?** The agent client can compress the history that it will send to the models during the next interaction. For example, instead of sending the first 18 exchanges, it will send a summary, while keeping the last two exchanges intact. This kind of compression is called *compaction*. The context window size remains the same. This allows more space to be allocated for new information. However, the model may lose access to the exact wording of the exchanges that occurred earlier in the conversation.

If you ask the agent to summarize the conversation, its reply may simply join the existing messages in the chat. To free up space, the client has to change what it sends in the next request. Part 4 covers [when to use `/compact`](#agent-compact).

**Checking the savings.** Shortening the input can free up space in the [context window](#11-context-window), cut [costs](#56-token-economics) and reduce [time to first token](#15-latency-ttft-time-to-first-token). But if you change the [cached prefix](#37-prompt-caching), a shorter request can cost more than a longer one. Compare answer quality, cost after cache discounts and time to first token on the same conversations.

---

## 36. Token limits and rate limits {#36-token-limit-rate-limit}

- **Token Limit** - limits the number of tokens in a request/response.
- **Rate limit** - the budget for a certain period of time. It’s possible that there are limits on the number of requests (RPM), tokens (TPM), and other quotas at the same time. For example, if 60 requests and 12,000 tokens are allowed per minute, and each request requires 1,000 tokens, then the first limit would be 12 requests per minute. This calculation is based on evenly distributed load. The provider determines the window, rules for counting, and acceptable spikes. [Example of API limits](https://developers.openai.com/api/docs/guides/rate-limits)

!!! analogy "Everyday analogy"
    Suppose the post office can receive up to 60 packages in one hour. The total weight of these packages can reach up to 120 kilograms. For packages weighing 10 kilograms each, the weight limit is exhausted after the twelfth package is received. Of course, there are still some available space left in the boxes.

---

## 37. Prompt caching {#37-prompt-caching}

The mechanism by which the server saves the results of processing the unmodified part of the prompt ([Prefill](#14-prefill-decode-phases){.term-link}), and reuses those results for subsequent requests.

!!! distinction "Commonly confused terms"
    - The **KV cache (§10)** stores keys and values for processed tokens. The model uses them to generate the continuation.
    - **Prompt caching** reuses computation for a prefix shared by different requests. The server may retain part of the KV cache for this.
    - **Response caching** lets the app return a stored answer to a repeated request. For order status, check freshness first.

Place the general instructions and stable examples at the beginning, while placing the variable data after them. When the requests coincide in the middle, an earlier common prefix can be reused. The availability of the record, the minimum length of the prefix, the counting interval, the storage period, and the tariff depend on the service. cached tokens still occupy space in the context window.

!!! analogy "Everyday analogy"
    The cashier writes down the intermediate amount after each line of the receipt. If milk is added to the list at the end, one can start with the final total. If the price in the third line is changed, it’s only safe to use the first two totals. This is how the repeated use of the initial amount of the request works.

```text
request 1: [shared instruction][examples][record A]
request 2: [shared instruction][examples][record B]
            └────── identical prefix ───┘
```

Suppose the service reports a cache hit for 1,800 of 2,400 input tokens. All 2,400 still count toward the context window. To calculate the input cost, charge 1,800 tokens at the cached rate and the other 600 at the regular rate. Cache policies and prices vary by service.

Compare the number of tokens that are actually cached, TTFT, and the cost in terms of query statistics. The reordering of examples also affects the prompt. Therefore, recheck the quality. [How OpenAI accounts for the overall prefix?](https://developers.openai.com/api/docs/guides/prompt-caching)

---
