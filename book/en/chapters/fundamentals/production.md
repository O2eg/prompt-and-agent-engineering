# Language models in production {#vi-modern}

On your first pass, start by [comparing two versions of a prompt](#eval-paired-holdout). The remaining sections will help when you choose a model and prepare to release the application.

## 51. Reasoning models and token usage {#51-reasoning-models}

A reasoning model may use extra tokens for intermediate steps before producing a final answer. What the application can see depends on the service’s API. For example, in thinking mode the DeepSeek API returns `reasoning_content` and `content` separately. Other APIs may return only the answer or include a brief reasoning summary. [DeepSeek API thinking mode](https://api-docs.deepseek.com/guides/thinking_mode/) and [reasoning in the OpenAI API](https://developers.openai.com/api/docs/guides/reasoning/)

!!! use-cases "When this helps"
    - Find out why a short answer was billed for more tokens than its visible text contains.
    - Measure time to the first user-visible output when a service streams intermediate reasoning first.

If the API returns intermediate results and the final answer in separate fields, read the JSON from the field containing the final answer (for example, `content`). To evaluate the latency, measure how much time the user waits for this specific answer to be returned.

### Setting a reasoning token budget {#51-thinking-budget}

Some APIs let you specify a reasoning budget in tokens. Others offer an effort level or a mode switch. The model determines which values are valid, what they mean and how the service bills for them. Setting the value to 0 does not universally disable reasoning.

| What to vary in the experiment | What to measure |
| --- | --- |
| Lower and higher token budgets for reasoning | Accuracy on the same tasks, response time and token usage |
| Reasoning mode on and off, if both settings are available | Fraction of tasks solved, latency and number of incomplete answers |
| Output token limit | After reasoning tokens are counted, is there room for the final answer? |

### When to use a reasoning model {#51-when-reasoning}

| Task | How to compare modes |
| --- | --- |
| Math and code | Check the final result through calculations or tests, and compare the cost of the solution obtained. |
| Planning | Set limits in advance and to check whether the proposed plan actually meets those limits. |
| Extraction and classification | Let’s start with the simple mode. We’ll compare the errors and ambiguous examples to see if there’s any reason for the additional delay. |

The “prompt” should indicate the input data, the task to be performed, and the expected output. A lengthy explanation may deviate from the actual computation of the model. To verify the results, it is often more useful to obtain a specific intermediate result, such as the formula used or a quote from the documentation.

---

## 52. Multimodal models {#52-multimodal}

The multi-modal model can handle **several types of input data**, such as text and images. The type of data that the application can directly transmit depends on the model and the request format supported by the API of the service. When loading a PDF, the application can transmit models of the image pages, extracted text, or both representations.

### How images become tokens {#52-image-tokens}

The model receives numerical representations of the image. To calculate the load, one model may take into account the patches within the grid, while another model may consider the tiles after scaling and the level of detail. The cost of having the same screenshot can vary. [Examples of calculations for models from OpenAI](https://developers.openai.com/api/docs/guides/images-vision)

To evaluate the score for recognizing labels, take one photograph and one question regarding the small text. For the selected model version, compare the acceptable levels of detail. For each level of detail, record the image size in pixels and the number of tokens used according to the API statistics. Compare the recognized product label with the label on the tag. This will give an evaluation specifically for this camera and this task.

!!! analogy "Everyday analogy"
    To determine the color of the box, it’s sufficient to use a general image. To read the serial number, however, a close-up view of the label is necessary. The cost of processing depends on how the service processes the image. The level of detail required to read the serial number determines the complexity of the processing.

### Prompting for multimodal tasks {#52-multimodal-prompting}

Working with vision models calls for a few specific techniques.

- **Indicate where to look:** “There’s a table in the top-right corner of the image. Extract the data from it.” This is better than simply saying “Extract the data”.
- **Describe the expected content:** “In this screenshot, there’s an error in the code. Find the line with the error.” This model focuses on the code, not on the UI.
- **Specify the task in detail using text.** From a single label image, you can extract the product code, price, or expiration date. Indicate which field you need, and what you want to retrieve if the label text isn’t clear.
- **Consider the limitations:** Vision models may have difficulty reading small text, may confuse numbers, and may not accurately count objects in images. For OCR tasks that require high accuracy, it’s recommended to use specialized OCR tools.

Before performing batch processing, measure the consumption of tokens for typical images used in the application, with the same dimensions, detail levels, and model versions. This will provide a basis for [calculating the cost](#56-token-economics).

### Working with audio and video {#52-audio-video data-toc-label="Audio, video and vision encoders"}

The service can receive audio directly, or it can first recognize the speech and then transmit the text model. When processing video, factors such as duration, frame sampling, resolution, and the presence of a soundtrack are important. Episodes that are skipped between frames will not be recognized by the model.

For calculating costs, check the pricing units of the specifically chosen version, and compare them with the report for actual requests. Keep the version of the model, the date, and the parameters of the sample selected. There is no universal way to convert minutes of video or audio into text tokens.

---

## 53. Evaluating model responses {#53-evals}

Evals - a systematic assessment of the quality of prompts and the behavior of the model on a set of test examples. While [benchmarks](#29-benchmark-mmlu-humaneval-gsm8k){.term-link} evaluate the model “as a whole”, evals assess *your specific system* in *your specific tasks*.

Compare two prompts under the same customer inquiries. This way, you can see, for example, that the model is becoming more accurate in answering questions related to delivery, but it makes more mistakes when dealing with returns. Keep track of the expected responses for each inquiry, as well as the version of the test script and examples of errors.

### Paired prompt comparisons on a held-out dataset {#eval-paired-holdout}

Suppose you are determining the order of the blocks for the request classifier. On the **development set**(dev), you can study errors, modify instructions, and select examples. The **holdout set** should be opened after you have chosen the final options and the success criteria. Keep the sequence of messages from one client per request, along with their related copies, in one group during the division process. Otherwise, the prompt might seem successful due to cases that you have already handled. If you want to evaluate the performance on future requests, then use a later period for evaluation.

Before each release, run the same set of **regression tests**. Update these tests as you find any errors. For example, add an entry for the issue where the stores were confused yesterday. In the next iteration of the code, it will indicate whether the same error has been fixed again.

Suppose a model gives the status of an order from the wrong store on a held-out test. Once you investigate the error and revise the prompt, add the original request and correct status to your regression suite. The team has now used that result to choose a change. For an independent evaluation, use a fresh set of tickets that nobody involved in the revision has examined.

```{.text .ascii-diagram role="img" aria-label="Revise the prompt and check for regressions on the development set. Use the held-out set only after fixing the candidate versions."}
Group tickets with near duplicates before splitting
  |
  +--> Dev: refine the prompt <-----------+
  |          |                            |
  |          v                            |
  |    Regression tests passed? -- no ----+
  |          |
  |          v yes
  |    Freeze both prompts (A and B) and the success criterion
  |          |
  v          v
Holdout --> compare A and B on the same tickets
```

**Paired comparison.** Send each ticket to the same model twice, once with the old prompt and once with the new one. Keep the model settings fixed. Compare each answer with the reference. Decide in advance how to score a response the program cannot parse. In this example it counts as an error. Each of the 100 independent tickets belongs in exactly one row of the table.

| Results for two prompts on the same ticket | Number of tickets | Change in correct answers |
| --- | ---: | ---: |
| Both correct | 70 | 0 |
| Both incorrect | 10 | 0 |
| The new prompt fixed an error | 15 | +15 |
| The new prompt introduced an error | 5 | −5 |

Of 100 tickets, the old prompt got `70 + 5 = 75` right and the new one `70 + 15 = 85`. Accuracy rose from 75% to 85%, a gain of **10 percentage points**.

!!! misconception "Common misconception"
    “Ten more correct answers mean the new prompt fixed exactly ten errors.”

    Suppose the new prompt fixes 15 errors and introduces 5 on the same 100 tickets. Net gain is `15 − 5 = 10` correct answers. Inspect the five new errors separately. In moderation, false approvals may breach the [acceptance criterion](#task-acceptance).

**Quick tour · 2/5** · [Find out where the passage went missing →](#rag-evidence)

### How to evaluate the test set itself {#eval-verifier-quality}

A high score for a programming problem is useful only if the tests evaluate the behavior that is required by the task. Take several accepted and rejected solutions, write down what the task promised, and compare the solution with this promise, regardless of the score. Pay special attention to the two solutions that were rejected. The correct implementation might have been rejected due to requirements related to the internal structure of the system, which the task author did not mention. The incorrect solution might have been overlooked if all tests only consider one combination of input data (for example, one order number in two stores). [Experience with the same number in two stores](#agent-independent-verification)

This applies to public benchmarks as well. In the audit of the open-source version of SWE-bench Pro (with 731 tasks), the authors estimated that the proportion of problematic tasks was approximately 30%. The reasons included overly strict testing requirements and requirements that were difficult to meet. This assessment is applicable to the set of tasks that were investigated. For your own set of tasks, analyze specific cases, document the specifications, tests, and environments involved. If only the testing methods have changed, re-evaluate the existing versions of the solutions and indicate which evaluations have changed and why. [Audit SWE-bench Pro](https://openai.com/index/separating-signal-from-noise-coding-evaluations/)

!!! analogy "Everyday analogy"
    If the scales indicate an incorrect weight for the package, both the package itself and the scales need to be checked. They are equipped with weights of a known mass, including two weights combined. This allows us to identify the device that correctly weighs light weights, but miscalculates when dealing with heavier loads. In this set of test tools, these weights are solutions with pre-verified behavior.

For the first comparison of the prompts, it’s sufficient to compare the responses from both versions with the benchmarks. It’s also important to identify cases where only one version made a mistake. If the decision to release the product depends on the amount of advantage gained by one version, then [the score of the deviation](#eval-statistics) is useful. To assign scores to free answers, use the [criteria for the judge](#53-eval-rubrics).

### Ways to assess model responses {#53-eval-types}

First, decide what constitutes the correct answer. For the label of a category, you need to have an exact match with the reference standard. For the generated program, it’s often more important how it behaves on test data.

| Type | Method | When to use it | Everyday example |
| --- | --- | --- | --- |
| **Exact Match** | The response matches the reference exactly | Classification and fact extraction | Multiple-choice question with `B` as the correct answer |
| **NLP metrics** (BLEU, ROUGE, token-level F1) | Compare words or sequences of tokens with the reference standard. | Summarization, translation and extraction | In the phrases “return allowed” and “return not allowed”, there are many words that have opposite meanings. |
| **Code execution** | Run the code against a test suite | Code generation | The program must pass all unit tests |
| **LLM-as-a-Judge** | Another model evaluates the response | Open-ended questions and writing quality | An editor reviews a reporter’s article |
| **Human eval** | People rate the answers | Final validation and disputed cases | A focus group tries a product |

### Using a language model as a judge (LLM-as-a-judge) {#53-llm-as-judge}

You can ask a second language model, such as ChatGPT or Claude, to evaluate an answer. Give the judge the original question, the answer under review, reference facts and a scoring rubric. Ask it to apply the rubric and explain its verdict. This lets you compare answers from the same model under different prompts.

!!! use-cases "When this helps"
    - Compare two answers when many wordings work and exact matches tell you little.
    - Flag a reply for human review if the judge finds that what the reply promises the customer conflicts with the order record.

**Sources of bias in response evaluation**

- **Verbosity bias.** A judge may prefer a longer answer even when it adds no useful information.
- **Position bias.** A judge may favor the first or second answer regardless of quality. Randomize which answer comes first across pairs. If a release decision hinges on a comparison, show the judge the same pair in reverse order. Ask a human reviewer to investigate if the winner changes.
- **Self-preference.** In experiments by Panickssery and colleagues (2024), some models gave higher scores to their own answers even when human reviewers rated competing answers similarly. A shared model family alone does not establish this effect. For your own task, compare the judge’s verdicts with independent human ratings, grouping answers by the model that produced them.

!!! analogy "Everyday analogy"
    Suppose a tea taster picks the first of two cups. You swap the cups, and the taster picks the first cup again. Now a different tea has won. Before you switch suppliers, check how much the order of presentation affects the choice.

### Building an evaluation pipeline {#53-eval-practice}

1. **Collect the marked examples along with their expected responses.** Include frequent and edge cases, empty inputs, and critical types of errors. Choose the size of the sample based on the desired accuracy of the estimate and the frequency of rare cases.
2. **Determine the metrics.** For example, for filtering reviews, separately calculate the percentage of correct decisions across all reviews (accuracy), the percentage of justified blockings among all blockings (precision), and the percentage of detected violations among all violations (recall).
3. **Automate the execution of test examples.** Write a script that sends each request to the model, compares the response with the baseline, and calculates the metrics. Save both the final results and the responses for each example.
4. **Save the results for the original prompt and model.** After making changes to the prompt or model, run the same scenarios again and compare the responses pairwise.
5. **Keep the confirmed errors in the regression dataset.** After making corrections to the known examples, verify the results on other, delayed data sets as well.

## 54. How the position of evidence affects the answer (Lost in the Middle) {#54-lost-in-middle}

In the study *Lost in the Middle*, the position of the relevant document was changed in the task of answering questions, as well as the position of the desired pair in the task of finding values based on a key. For several models, transferring the necessary information to the middle of the long input reduced the accuracy. The extent of this effect depended on the model and the specific task. Such measurements describe the accuracy of the responses, but they do not themselves determine the cause at the level of individual attention units. [Liu et al., Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/)

!!! use-cases "When this helps"
    - Diagnose why the model answers correctly from one document but fails when others are added.
    - Test whether passage order matters when all retrieved passages fit.

**How to test your RAG pipeline.** Take a question with a known answer, along with a set of documents, where only one document contains the answer. Place the document with the answer at the beginning, then in the middle, and finally at the end of the list of documents in the prompt. Keep the question in the same position relative to the list of documents. Repeat this process for several questions and different contexts. Check whether each option fits into the window, and compare the proportion of correct answers for each position. For arranging instructions in the classifier, a [separate experiment](#2) is needed.

---

## 55. Breaking a task into a chain of prompts {#55-prompt-chaining}

Prompt chaining breaks a complex task into **a sequence of simple steps**. Each step runs in a separate model call. The output of one call becomes the input to the next.

!!! analogy "Everyday analogy"
    Imagine that one person measured the dimensions for the curtains, another person cut the fabric, and a third person sewed the edges together. If the measurements in the first record are incorrect, then the subsequent steps will result in the creation of inappropriate curtains. Checking the measurements before cutting saves work, but it also takes time.

**Why split a task into steps?**

- **Every step has its own result.** For example, before preparing the sales report, you need to compare the amounts that the model has extracted from the accounts with the amounts mentioned in the original documents.
- **Each step can be checked individually.** If the final result is incorrect, check which numbers the model received from the previous step, and see if they match the sums in the accounts. If an error occurs earlier, move back to the point where the first discrepancy occurred. Fix that issue, and then run the entire process again.
- **You can use different models.** The cheaper models are suitable for simple tasks, while the more powerful models are ideal for complex tasks.
- **Between model calls, you can check the intermediate data.** For example, before calculating the revenue, make sure that each amount is accompanied by the corresponding currency.

### Connecting several model calls {#55-patterns}

If the application solves the problem in a few model calls, the order of these calls depends on which steps use the results of previous calls. For example, you can determine the tone of the review and extract the names from it independently. To prepare a summary based on these results, you need to wait for both responses.

| Pattern | Description | Example |
| --- | --- | --- |
| **Sequential Chain** | Steps run in sequence | Extract data → Classify → Generate a response |
| **Conditional Chain** | The next step depends on the result of the previous step. | Determine the language → (if it’s Russian, then translate it) → Classify |
| **Parallel Chain** | Several steps are carried out simultaneously, and the results are combined. | Analysis of tonality + Extraction of essential elements → Final report |
| **Iterative Chain** | A step repeats with refinements | Prepare the draft → Check it against the requirements → Fix any omissions within the allowed number of attempts. |

### MapReduce for long documents {#55-map-reduce}

When the document cannot be placed in the [context window](#11-context-window){.term-link}, the Map-Reduce pattern is used.

1. **Splitting:** The document is divided into sections, which are placed within the context.
2. **Processing (Map):** Each channel is processed through a separate call (simultaneously).
3. **Combining (Reducing):** The results of all calls are aggregated in the final prompt.

```text
chapters → summarize each chapter with section numbers → do they fit together?
                                                         ├─ yes → combine and verify
                                                         │        against the original
                                                         └─ no  → summarize groups
                                                                  and repeat
```

!!! analogy "Everyday analogy"
    Count the occurrences of the word “budget” in a 500-page report. Distribute the pages to the readers so that they don’t overlap each other. Then ask each reader to count the occurrences of this word in their respective pages. After that, sum up these numbers together. The readers can work simultaneously. If you need to determine the reasons for over-spending, then in the last step, you need to compare the explanations from different chapters.

In a large book, even summaries of chapters may not fit into one request. They can be combined by level, with space reserved for the results at each step. If the conditions of the contract are stated at the beginning, while exceptions are specified in an appendix, the separate summaries may lose their connection. Keep track of the references to the original sources, ask questions about multiple sections, and set a budget for time and number of requests.

---

## 56. Token costs {#56-token-economics}

In this application, the costs depend on the tariff, the length of the input and output, the number of hits in the cache, and the number of repeated calls. It’s convenient to compare the cost of a single successful task.

!!! distinction "Commonly confused terms"
    - **Cost per call** covers processing one request and generating its response.
    - **Cost per solved task** includes failed attempts. Repeated calls to a cheaper model can raise the final cost of an accepted solution.

### Reducing the cost of model calls {#56-cost-optimization}

Consider the input and output separately, based on the tariff chosen for the model. If the provider considers the presence of cache tokens or reasoning tokens separately, use the detailed consumption information provided in the API response.

| What to change | Why costs change | What else to check |
| --- | --- | --- |
| Caching a shared prefix | Some inputs may be charged at a different rate. | Cache hit rate |
| Model or processing mode | Cost per unit of work | Accuracy and number of retries |
| Asynchronous batch requests | The service may offer a separate rate | Time to completion |
| Prompt and response length | The billable token count changes | Whether all required information is still present |
| Response format | Keys and syntax add tokens. Short fields can reduce the need for explanations. | Token count for the same content |
| Generation limit | Caps usage per call | Truncated responses and retry costs |

**For this exercise.** You need `llama-tokenize` from llama.cpp and the [Q6_K model file](#prompt-order-reproduction). In the directory containing the model, run `llama-tokenize -m Qwen3.5-4B-Q6_K.gguf --no-bos --ids -p 'Approved'`. In a `sh` shell, repeat the command with `'{"status":"Approved"}'` as the last argument. Compare the lengths of the two lists of token IDs. You can do this without starting a server.

**Counting tokens.** Using the Qwen3.5-4B tokenizer in `Qwen3.5-4B-Q6_K.gguf`, `Approved` takes 1 token and `{"status":"Approved"}` takes 5. We tokenized both strings without a chat template. Here the key and JSON syntax add four tokens. A few compact fields can, in turn, take fewer tokens than a detailed explanation.

**Estimating the cost of a request**

```
Cost = (input_tokens × input_price) + (output_tokens × output_price)

Hypothetical rates for this example (per million tokens):
  Input:  $2.50 / 1M tokens
  Output: $10.00 / 1M tokens

  Prompt of 2000 tokens + response of 500 tokens:
  = (2000 × $0.0000025) + (500 × $0.000010) = $0.005 + $0.005 = $0.01

  10,000 such requests/day = $100/day = $3,000/month
```

**What does it cost to solve one task?** Suppose 10 tasks took 12 calls at $0.01 each. Only 8 solutions passed the checks. First add up all calls, including retries and attempts to solve the two remaining tasks. That gives `$0.01 × 12 = $0.12`. Divide by the number of accepted solutions. The average cost per solved task was `$0.12 / 8 = $0.015`.

Compare the costs for solving one problem using the [alternative models](#57-model-selection), [breaking the request into steps](#55-prompt-chaining), and [caching prefixes](#37-prompt-caching). For each option, measure the proportion of correct answers again.

---

## 57. Choosing a model for your task {#57-model-selection}

Before choosing a model, define what passes at each step. Sorting emails may require only a correct topic. Resolving a complaint may also require finding the applicable contract clause and explaining the decision.

!!! misconception "Common misconception"
    “The most capable model is best for every step.”

    Suppose two models classify mail equally well, but the pricier one makes fewer contract errors. Try calling it only for complaints. Compare errors, latency and cost across all mail.

### Comparing models on your own data {#57-decision-framework}

Start by addressing the required requirements of the application. For example, if the user needs to receive a response within two seconds, compare the models under expected load and request lengths.

| What to compare | How to evaluate the shortlisted models |
| --- | --- |
| Quality | The same requests, standards, and acceptance criteria apply. Let’s see which groups of tasks are prone to errors. |
| Cost | For the API, calculate the cost of the completed task, taking into account any repetitions. For local execution, consider the equipment used, the loading process, and maintenance requirements. |
| Latency | Measure the time required to reach the first token and a complete response, at the target lengths and load conditions. |
| Privacy and availability | Follow the data path through the services and logs. Check the API limits or the availability of computing resources. |
| Configuration | Specify the available tools and resources that are applicable to the selected version: instructions, adapters, further training, tools. |

**Choosing a model for different kinds of requests**

1. Start with an inexpensive model and a set of requests your application will actually handle.
2. Run [evaluations (evals)](#53-evals){.term-link} on requests with known answers.
3. If the model does not meet the acceptance criteria (for example, it often mistakes similar products for each other), then test a more powerful model using the same examples.
4. If the models can handle different types of tasks well, then the application can distribute the requests among them (**routing**). For example, extracting the order number from a single line of text can be assigned to a smaller model, while processing long messages related to returns can be assigned to a more powerful model.

---

## 58. Prompt versioning and the prompt lifecycle {#58-prompt-versioning}

Suppose on Tuesday, you changed the model’s instructions. On Friday, you received a complaint regarding the response given on Monday. Based on the current text of the instructions, it’s difficult to determine which rule was applied at the time of the request. Keep each revision of the prompt under a separate identifier, and record it in the call log. This way, you can find the previous version of the instructions, compare the revisions, and, if necessary, revert to the working version.

!!! distinction "Commonly confused terms"
    - The **template version** identifies the instructions in effect at request time. One version can take thousands of different `{question}` values.
    - The **actual request** includes substituted values, selected chat history and retrieved passages. To replay it, you also need message assembly order.

Decide in advance what you may store and how to restrict access. If only the template ID survives, state how much of the request you could reconstruct.

### Prompt registries and CI/CD checks {#58-prompt-registry}

**Prompt Registry** - a centralized storage repository for prompts, along with their metadata.

- **Version** (v1.0, v1.1, v2.0 and so on)
- **Author and date** record who made the change and when.
- **Changelog** entries explain what changed and why.
- **Evaluation results** track the quality of each version.
- **Model** identifies the model the prompt targets.

**How to use scores during deployment.** Changing the prompt triggers a pair of comparisons on the [deployment regression set](#eval-paired-holdout). Determine in advance the acceptable range for the proportion of correct answers and the maximum proportion of critical errors. For example, if a confirmed order is issued from another store, deployment will be blocked, even if the proportion of correct answers increases. Consider the spread of scores and the size of the sample. Even if there are no errors in all ten requests, it’s still difficult to assess the risk of rare failures. In the report, specify the versions of the model and prompt, examples of new errors, and reasons for deciding to deploy. After CI, proceed to [testing on real traffic](#production-rollout).

!!! analogy "Everyday analogy"
    At the factory, before installing the part, its diameter is checked using a caliper. Parts that are too wide will be rejected. This kind of inspection may fail to detect cracks within the metal. Similarly, before releasing the prompt, errors are eliminated using appropriate checks in the set of tools.

The model name can refer to an updateable alias or a specific version of the model. Identify the actual revision that is returned when it’s available. Before switching between the old and new configurations, test them on the same examples. Compare the errors, latency, and costs involved.

**Tools.** For example, PromptLayer, LangSmith, Braintrust, or Git, which all have their own scripts for scoring.

---

## 59. Handling failed model calls and choosing a fallback {#59-error-handling}

Imagine that the buyer sees the message “Unable to obtain the order status”. To choose the next action, the application needs to know where the request failed, and whether the service has already completed the operation.

!!! distinction "Commonly confused terms"
    - A **retry** gives the same service another chance, for example by requesting order status again after a brief outage.
    - A **fallback** takes another route. If fresh status is unavailable, the app may offer to connect the customer to an operator.

### When to retry and what to tell the user {#59-retry-patterns}

When the request to the model or the tool it invokes fails, you should first determine whether the service has managed to perform its actions successfully. This is especially important for operations that modify data.

| What happened | What the application does |
| --- | --- |
| The service temporarily rate-limited requests | It takes into account the `Retry-After` value, if the server has sent it. Between attempts, it increases the delay and adds some randomness, so that clients don’t return at the same time. The number of attempts and the overall waiting time are limited. |
| The paid quota has been used up. The password is incorrect, or the user doesn’t have access to it. | End the request with a clear message. Retrying under the same conditions won’t fix the cause. For HTTP 429, some APIs require you to check the response body to find out why the request failed. |
| The request timed out after the command was sent | You can repeat the request for the order status within the limit of attempts and the waiting time. Before repeating the command that modifies the data (e.g., creating a support ticket), the application checks the result using the operation identifier or by using the provided idempotency key. [Example of an order request](#tool-idempotency) |
| The response was truncated or failed schema validation | It checks the cause of the stoppage and validates the object. For format-related errors, a limited number of re-generations is allowed. |
| The answer seems plausible, but the status of the order raises doubts. | Check the store, order number and reported value against the system of record. A regular expression can check the format of an order number. Even if two models agree, you still need evidence that the order exists. Report if the source is unavailable. |
| The model declined the request | It returns the response specified by the algorithm. If the task is indeed ambiguous, it asks the user to clarify it. A justified refusal ends this branch of processing. |
| The primary service is unavailable | The request can be directed to a pre-verified backup service, if such services are allowed to handle these data and operations, and if they support the required contract. Otherwise, the application will report a temporary outage. |

---

### Tracing an incorrect model response after release {#observability-trace}

Suppose a customer asks about pickup and the model gives the wrong deadline. A **trace** connects the stages of a request through a shared `trace_id`. Each stage, or span, has its own `span_id`. Its `parent_span_id` identifies the span that initiated it. We’ll use short, fictional IDs in this example.

| trace_id | span_id | parent_span_id | ms |
| --- | --- | --- | ---: |
| ex-42 | s1 | - | 360 |
| ex-42 | s2 | s1 | 35 |
| ex-42 | s3 | s1 | 310 |
| ex-42 | s4 | s1 | 8 |

Span `s1` covers the entire request. All three child spans refer to it. The longest, `s3`, takes 310 ms. Those 310 ms are already included in the parent’s 360 ms. To find the cause of the wrong answer, inspect each span.

- **s2. Delivery and pickup policy retrieval.** The `lookup_policy` tool found `P1@v3` and `P2@v4` in index `i7`.
- **s3. Generation.** Only `P1@v3` on courier delivery times reached the model. Prompt `pickup-v3` and model revision `m2` used 260 input and 18 output tokens. The first token arrived after 140 ms. Generation ended normally.
- **s4. Checking the answer.** The JSON matches the schema, but source `P1@v3` covers courier delivery and the customer asked about pickup. The application forwards the answer to an operator to check the pickup deadline.

The model finished within budget. Retrieval found `P2@v4` on how long orders stay at the pickup point, but context assembly dropped it. Use the trace to replay selection on a de-identified example and [check the answer against the source](#rag-evidence). HTTP status 200 alone couldn’t show this.

**What to track across requests.** A rise in the 95th percentile of time to first token (p95 TTFT) means latency rose at the boundary of the slowest 5% of requests. A growing share of truncated answers points to a completion problem. A falling share of answers supported by their sources on a labeled sample indicates a drop in quality. These measures have different denominators and causes. Compare them before and after release, separating results by model, prompt and index version.

!!! analogy "Everyday analogy"
    **Tracking a package.** For one package you can see which warehouse received it, where it went and where the address got mixed up. That’s a trace. Across all packages, you can count late deliveries and deliveries to the wrong address. If the truck arrived on time at the wrong address, a faster truck won’t help.

**Combining spans from different services into one trace.** Suppose one service retrieves documents and another calls the model. How can you tell which calls belong to the same customer request?

**OpenTelemetry (OTel)** is an open set of specifications, libraries and tools for collecting and transmitting data about application behavior. This data, called telemetry, includes [traces, metrics and logs](https://opentelemetry.io/docs/concepts/observability-primer/). OpenTelemetry lets you follow one request through both services.

1. Instrument the app and both services with OpenTelemetry libraries. Propagate trace and current span IDs in HTTP request headers so each service can create a child span in the same trace.
2. In retrieval code, attach retrieved passage IDs (`P1@v3`, `P2@v4`) to span `s2`. When calling the model, record the IDs actually in the prompt (only `P1@v3`) on span `s3`. Timings alone won’t reveal a missing passage.
3. Export spans to a trace backend such as Jaeger. Open the trace by `trace_id` and compare both lists. This check needs neither document text nor customer details.

Record attempt IDs for retries. Restrict trace access and set a retention period.

**Why use OpenTelemetry here?** Services written in Python and Go can follow the same conventions, including [field names](#otel-reference) for model and tool calls. Route spans through the OpenTelemetry Collector and you can usually switch compatible backends by changing Collector settings alone, leaving both services untouched.

**Alternatives to OpenTelemetry for tracing.** Teams already using Datadog can use Datadog APM libraries. To trace agent steps in Python, you can decorate retrieval and model functions with LangSmith’s `@traceable`. [Check what the decorator records](#langsmith-data) before using real data.

<span id="langsmith-data"></span>**What LangSmith records.** With tracing enabled, `@traceable` may capture arguments and return values including the customer’s question and retrieved text. If you only need passage IDs, set `LANGSMITH_HIDE_INPUTS=true` and `LANGSMITH_HIDE_OUTPUTS=true` before starting the app. Send approved IDs separately as metadata. Test with a fictitious order. The exported trace should contain both ID lists and omit the question and document text. Check metadata and error messages too.

### Rolling out an AI assistant and knowing when to roll back {#production-rollout}

Suppose you are updating an assistant that answers order status questions. In **shadow mode**, the new version receives copies of eligible requests. Customers still see the current version’s answers. The shadow version can read data, but notifications and other side effects are disabled. Check both answers against the selected store’s order record as it stood at the time of the request.

In a **canary release**, the new version handles a small, preselected share of live traffic. Before you start, agree on when to stop the rollout and how much traffic you need for a meaningful comparison. For example, stop immediately if a customer sees an order status from the wrong store. For latency and cost, wait for enough comparable requests. Measure p95 and p99 for both time to first token and total response time. Track the success rate and cost per successful request. Check whether the proportion of long requests has changed.

If a critical failure occurs during the canary release, such as an operator seeing another store’s orders, route traffic back to a known working combination of prompt, model and index. Repeat the reference requests. Check that the answers are correct again and that latency and success rate have recovered.

A rollback affects future calls. If the agent sent a ticket creation request during the canary release, check separately whether the support service created the ticket. Match the operation key in the log to the key in the ticket record. If the reply was lost, leave the outcome pending until you can confirm it. Close an existing ticket only if the service’s rules and your permissions allow it. [Recovering the outcome by operation key](#agent-recovery)

---

## 60. Connecting tools through the Model Context Protocol (MCP) {#60-mcp}

MCP (Model Context Protocol) defines the exchange of messages between applications and servers. The client reads a **resource**(e.g., a document), inserts parameters into the **prompt template**, or calls **tools** (e.g., searching in a calendar).

!!! use-cases "When this helps"
    - Connect project documentation search to several MCP-compatible agent clients.
    - Decide how to give an agent access to a command reference and a test runner.

### MCP architecture {#60-mcp-architecture}

- **Host** - An application, such as an IDE or a chat tool. It creates clients, manages permissions, and determines which data and tools are available to the models.
- **Client** - This is a component of the host that exchanges messages with one server. In each request, it sends the version of the protocol and the capabilities that the client supports.
- **Server** - provides the announced capabilities, such as tools and resources. One server can serve clients from different hosts.

```text
User → Host (IDE or chat) ↔ model
         ├── Client A ↔ Server A (documents)
         └── Client B ↔ Server B (calendar)
```

Suppose the model proposes searching a calendar. The host checks permissions and sends the request to the calendar server through client `B`. When the server responds, the host decides which parts of the result to pass to the model. In the July 28, 2026 revision of MCP, each request is self-contained. The client can first send a `server/discover` request to learn which capabilities the server supports. The server lists them in its response. [MCP architecture in the current specification](https://modelcontextprotocol.io/specification/latest/architecture)

**Why this matters for prompt engineering**

- **Standardization.** The client uses common operations for detecting and invoking tools. The server still needs a handler, which converts the tool’s request into actions that can be executed by the specific service.
- **Ecosystem:** The number of ready-to-use MCP servers is increasing. These include databases, GitHub, Slack, Google Drive, and file systems.
- **Description of tools.** The host selects the available tools and converts their descriptions from the MCP-server format into a format suitable for invoking the tools of a specific model. [System prompt](#31-system-prompt) helps the model decide when to propose an invocation. The permission to execute is verified by the application.

The team that connects the tool through the MCP determines who is using the service on behalf of. For example, it can be the store operator or a staff account. This process helps to verify permissions and what will happen in case of an error. The load and recovery are also checked on the selected service. [How to verify permissions when accessing the service](#agent-tool-identity)

---
