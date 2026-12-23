# Training and adapting a model {#iii}

On a first pass, focus on [what a model learns during pretraining](#pretraining-next-token) and [how training on examples of instructions changes its responses](#21-instruction-tuning-instruction-following). Then move on to [defining your own task](#task-acceptance). Come back to the training and adaptation methods when you need to choose or fine-tune a model.

## How a model learns to predict the next token {#pretraining-next-token}

In autoregressive **pretraining**, the model learns to continue text. The text itself supplies the target tokens. This way of deriving training examples from the data is called *self-supervised learning*.

!!! use-cases "When this helps"
    - Prepare instruction and reference answer pairs for fine-tuning and decide which tokens contribute to the loss.
    - Check that the code pairs each input position with the next token.

Suppose “Snow falls tonight” splits into exactly three tokens. To compute the loss, we use the first two tokens (“Snow”, “falls”) as **inputs** and the next tokens (“falls”, “tonight”) as **targets**. The probabilities in the table are illustrative.

| Visible prefix | Actual next token | Probability assigned to it | Loss in bits |
| --- | --- | --- | --- |
| Snow | falls | 1/2 | −log₂(1/2) = 1 |
| Snow falls | tonight | 1/8 | −log₂(1/8) = 3 |

During training on “Snow falls tonight”, the model might prefer “melts” after “Snow”. When it predicts the third word, it still gets the actual prefix “Snow falls”. This is *teacher forcing*. A causal mask lets us compute both positions in one pass while keeping each position from seeing the next token.

With a single target token at each position in the training text, the loss at that position is `−log p`, where `p` is the probability assigned to the target token. The smaller the probability, the larger the loss. This is cross-entropy with a one-hot target, also known as negative log-likelihood (NLL).

**How does loss drive learning?** Model weights are adjustable numbers, such as the coefficients that transform an input vector into a query Q. The gradient tells us how small changes in those numbers would affect the loss. The optimizer uses the gradient to calculate weight updates intended to reduce the loss.

!!! distinction "Commonly confused terms"
    - **Model weights**, such as the coefficients that map an input vector to a query Q, change during training and are saved with the model.
    - The model recomputes **attention weights** (such as ¾ and ¼ in §8) for each input.

**From loss to [perplexity](#12-perplexity).** Using base-2 logarithms, the average loss in the table is `(1 + 3) / 2 = 2` bits. Raising 2 to this power gives 4. With natural logarithms, the average loss is `ln 4` nats. The inverse operation gives the same value, `exp(ln 4) = 4`. [Causal language modeling](https://huggingface.co/docs/transformers/tasks/language_modeling) and [perplexity](https://huggingface.co/docs/transformers/perplexity)

**What changes during SFT and generation?** Supervised fine-tuning can use instruction and reference answer pairs. For example, the target answer to “Name the precipitation in ‘Snow falls tonight’” is “snow”. In answer-only training the question supplies context and only answer tokens contribute to the loss. In ordinary inference there is no reference answer or weight update. The decoder selects a new token, which becomes part of the next prefix. [SFT modes](https://huggingface.co/docs/trl/sft_trainer)

```text
position        1                   2
input           Snow                falls
visible prefix  Snow                Snow falls
target in text  falls               tonight
loss            −log₂ P(falls)      −log₂ P(tonight)   (given each prefix)
```

!!! analogy "Everyday analogy"
    **Predicting a covered line of text.** A student sees “Snow” and divides a bet among possible continuations. The teacher reveals the actual word “falls”. The smaller the bet on that word, the greater the loss. The student places the next bet after seeing “Snow falls”. Later, when writing a story independently, the student must continue from the words they wrote themselves.

---

## 21. Teaching a model to follow instructions (instruction tuning) {#21-instruction-tuning-instruction-following}

A base model learns to continue text. Given a question, it might answer it, add another question to the list or produce some other plausible continuation. **Instruction tuning** gives the model additional training in following instructions.

!!! use-cases "When this helps"
    - Choose between the base and chat versions of a model for a support assistant.
    - Find out why a local model adds questions to a list instead of answering the first one.

**Connection to prompt engineering:** For models that are configured for dialogues, reproduce the message format used during their training. [How to apply the chat template](#30-prompt-template-chat-template)

---

## 22. Learning from human preferences (RLHF, DPO, and PPO) {#22-rlhf-dpo-ppo}

In human preference training, the model learns which of several answers a reviewer prefers.

!!! use-cases "When this helps"
    - Use support agents’ saved choices between pairs of answers for fine-tuning.
    - Decide whether you need to train a separate model to score answers.

Suppose a reviewer compares two answers to the same question and prefers the one that accurately describes the return policy. There are several ways to train a model using that pair.

- In classic **RLHF**, human preferences between pairs of responses provide the training data for a reward model. It scores new responses. A reinforcement learning algorithm such as **PPO** uses those scores to update the model that generates the responses.
- **DPO directly changes the relative preference given to the selected answer, compared to the rejected answers, taking into account the reference model.** For this purpose, it’s sufficient to have well-defined pairs of options. A separate reward model and the step of generating new answers through the RL loop are not required. [Work on DPO](https://arxiv.org/abs/2305.18290)

!!! analogy "Everyday analogy"
    According to the evaluations of the tasters, a judge can be trained to assign scores to new dishes. Another option is to show the chef a pair of recipes immediately, and then see which of the two recipes was preferred each time. Both procedures depend on what exactly the tasters valued.

Preference training influences the answers a model tends to give and the requests it tends to refuse. It can still make a mistake on any given request.

---

## 23. Fine-tuning and adapters (LoRA and QLoRA) {#23-fine-tuning-lora-qlora}

**Fine-tuning** adapts a pretrained model by training it further on a specialized dataset.

!!! use-cases "When this helps"
    - Teach the model to distinguish ticket categories it still confuses after clearer instructions and examples.
    - See whether GPU memory allows full fine-tuning or an adapter is worth trying.
    - Prepare interchangeable adapters for several tasks on one base model.

- **Full fine-tuning** updates all the base model’s weights. It takes memory to store the weights, gradients, optimizer state and intermediate results. You may be able to fine-tune a small model on one device. For larger models, the number of devices depends on the model size, numerical precision, sequence length and memory available.
- **LoRA (Low-Rank Adaptation)** teaches low-rank matrices how to make corrections to the selected layers, while keeping the frozen base weights unchanged. The size of the adapter depends on the rank, the number of layers, and the dimensions of the matrices.
- **QLoRA** trains adapters on top of frozen, quantized base weights. The authors demonstrated that they could train an adapter for a 65-billion-parameter model on one GPU with 48 GB of memory. Memory requirements also depend on sequence length and batch size. [Dettmers et al., QLoRA](https://arxiv.org/abs/2305.14314)

In a linear layer with a LoRA adapter, the input `x` takes two paths. The base matrix `W` stays frozen, while training updates `A` and `B`. To keep the example simple, we set the scaling factor for the update to 1. Disabling the adapter leaves only the upper path in the diagram.

```{.text .ascii-diagram role="img" aria-label="One branch applies the frozen matrix W to the input. The other applies A and then B. The two branches are added at the output."}
         +--> W (frozen) ------> W x ------+
         |                                 |
Input x -+                                 +--> (+) --> output
         |                                 |
         +--> A --> B ---------> B (A x) --+
          trainable matrices
```

**How many numbers need to be trained?** Suppose the layer receives and outputs a vector of 100 numbers. Then, in `W`, there are `100 × 100 = 10 000` coefficients stored. At the lower level, the matrix `A` converts these 100 numbers into 4 numbers, and matrix `B` converts these 4 numbers back into 100 numbers. As a result, the correction can be added to the output of the upper level.

The adapter has just `100 × 4 + 4 × 100 = 800` trainable parameters. The intermediate dimension of 4 limits the rank of the update. The layer still uses all 10,000 base weights to compute its output, but training the adapter leaves those weights unchanged.

**Estimating fine-tuning memory.** Suppose a model has 4 billion parameters and an adapter has 10 million. One GPU holds the weights and everything needed to update them. Each trainable parameter here needs four 4-byte FP32 numbers (weight, gradient and two Adam state values), or `4 × 4 = 16` bytes. For frozen parameters, count only the weights. Here 1 GB is one billion bytes.

| Training method | Frozen weights | Trainable parameters, gradients and Adam state | Total |
| --- | --- | --- | --- |
| Full FP32 fine-tuning | None | 4 billion × 16 bytes | 64 GB |
| LoRA, FP16 base | 4 billion × 2 bytes = 8 GB | 10 million × 16 bytes = 0.16 GB | 8.16 GB |
| QLoRA, 4-bit base | 4 billion × 4 bits / 8 = 2 GB | 10 million × 16 bytes = 0.16 GB | 2.16 GB |

With 8 GB free, only QLoRA is a candidate for a trial here. The table excludes quantization scales, layers at other precisions, intermediate results and buffers. Run several training steps including weight updates on a copy of the adapter. Check peak memory on the longest example at your chosen batch size. Recalculate bytes per trainable parameter if you change precision or optimizer.

!!! analogy "Everyday analogy"
    Imagine that a transparent layer has been applied to the paper map of the city, with temporary detours indicated on it. The route to the train station has changed, although nothing has been erased from the map itself. An outdated detour can even prolong the journey. Similarly, a separate LoRA adapter can worsen the results of a problem where the underlying weights remain unchanged.

Before further training the model, prepare the test questions and expected responses. If the model lacks relevant data, provide it with the necessary information (e.g., current return policies). If the response does not follow the required format, clarify the instructions and show an example of a correct response. When the model repeatedly makes the same error on the test data, you can assess whether further training is needed. The instructions and examples in the test questions are useful even after the model has been adapted.

---

## 24. Weight quantization, GGUF, GPTQ, AWQ, and EXL2 {#24-quantization-gguf-gptq-awq-exl2}

Quantization reduces the numerical precision of model weights to save memory and potentially speed up inference.

!!! use-cases "When this helps"
    - Pick a model variant that fits on your GPU alongside its KV cache.
    - Decide whether saving memory is worthwhile when copying order numbers from text into JSON must be error-free.

| Format or method | Purpose |
| --- | --- |
| GGUF | Container for weights and metadata. It can store tensors of various types, including F16 and quantized tensors. |
| GPTQ | Uses layer inputs from calibration examples to estimate how rounding weights affects the layer’s output. After rounding a weight, it adjusts remaining weights to reduce the error. |
| AWQ | Uses activation statistics to identify channels that are particularly sensitive to rounding errors and chooses channel scales before quantization. |
| EXL2 | Format: ExLlamaV2. For different parts of the model, you can choose different bit depths and specify the average number of bits per weight. |

**What is activation?** It refers to the values that a layer receives or calculates when processing a specific input. For example, in several examples, one of the input numbers often turns out to be larger than expected. When this number is multiplied by the weight, even a small rounding error can significantly affect the result. Both GPTQ and AWQ use examples of inputs. The distinctive feature of AWQ is that it determines the appropriate scale for individual components of the input vector.

The notations Q8, Q5, or Q4 describe families of algorithms with varying levels of precision. The actual size and speed also depend on various operational coefficients, the combination of tensor types, and the support provided by the computational cores.

**Will the model fit during generation?** Suppose 8 GiB of GPU memory is free. A trial log shows 4.5 GiB for quantized weights. Reserve 1 GiB for buffers and overhead. That leaves `8 − 4.5 − 1 = 2.5 GiB` for KV. With an FP16 cache using 1 GiB per 8192-position conversation (§10), two fit with 0.5 GiB to spare. Three would require 8.5 GiB total. Weight precision alone doesn’t determine cache precision.

!!! analogy "Everyday analogy"
    If the dimensions of the boards are stored with rounding to the nearest centimeter, the documentation becomes simpler. For a shelf, such precision may be sufficient. However, the joint between two components won’t be perfectly aligned. Check the specific task for which the measurements are required.

Give both original and quantized models the same emails containing order numbers. Parse the JSON and compare each number character by character with the reference, including hyphens and leading zeros. Count parse failures separately. If no number may be lost, investigate even a single failure. Measure peak memory and latency with two concurrent long requests.

---

## 25. Knowledge distillation {#25-distillation}

In distillation a student model learns to imitate a teacher model. For example, a small model can learn how a large one classifies support tickets by topic.

!!! use-cases "When this helps"
    - Cut bulk classification costs when a large model works well but each call is expensive.
    - Transfer document field extraction to a small model you can run locally.
    - Test whether a smaller model answers typical requests faster at the required accuracy.

In classical distillation the student learns from the teacher’s probability distribution. In sequence-level distillation the student learns from answers the teacher generates. Prompt and answer pairs suffice for the latter. [Kim and Rush, Sequence-Level Knowledge Distillation](https://aclanthology.org/D16-1139/)

!!! analogy "Everyday analogy"
    Suppose the teacher chooses `A`. Seeing only that letter, the student cannot tell whether the teacher assigned probabilities of 51% and 49% to `A` and `B`, or 99% and 1%. Both favor `A`, but only the first puts `B` close behind.

Before training the student, hold out tickets with known categories. Compare both models on errors, response time and processing cost. Examine separately where the student repeated the teacher’s mistakes.

---

## 26. Mixture of experts (MoE) {#26-mixture-of-experts-moe}

A mixture of experts (MoE) consists of several subnetworks called experts. In a sparse MoE layer, only a subset of experts processes each token. This lets a model have a large parameter count while keeping the computation per token manageable.

!!! analogy "Everyday analogy"
    Imagine a large hospital with dozens of specialists. When a patient arrives, they are referred to 2 or 3 doctors who are actually needed for that particular case, rather than all the doctors in the hospital. The overall expertise of the hospital is impressive, but each case is handled by a small team of experts.

In each MoE layer of Mixtral 8×7B, a router selects two of eight experts for each token. The shared layers also do work. The number of active parameters, the memory needed to store all the weights and the latency a user experiences measure different things. [Mixtral architecture](https://arxiv.org/abs/2401.04088)

!!! misconception "Common misconception"
    “If two of eight experts are active, a quarter of the memory will hold all the model weights.”

    The router may pick a different pair for the next token. Count every expert and the shared layers when sizing storage for all weights. The active count helps estimate computation per step.

---

## 27. Catastrophic forgetting during fine-tuning {#27-catastrophic-forgetting}

Catastrophic forgetting occurs when [fine-tuning](#23-fine-tuning-lora-qlora){.term-link} on new data substantially degrades performance on tasks the model previously handled well.

!!! use-cases "When this helps"
    - Identify skills you must retain before fine-tuning.
    - Investigate why an adapter improves topic classification but drops more order numbers.
    - Decide whether to deploy the updated model across all support tasks.

**What changes with [LoRA](#23-fine-tuning-lora-qlora)?** The base weights stay fixed during adapter training, but an active adapter changes the output of the layers it modifies. That can hurt performance on earlier tasks. If you store the adapter separately and leave the base model intact, you can disable the adapter to return to the original model. [Evidence from LoRA experiments](https://arxiv.org/abs/2405.09673)

Compare the same model with the adapter on and off, using two validation sets. One tests the new task of classifying orders. The other tests an existing skill, extracting an order number. If performance on the old task drops, include examples of that task in the training data and repeat the comparison on the same validation sets. Hold back separate examples of both tasks for the [final evaluation](#eval-paired-holdout).

---

## 28. Overfitting and underfitting {#28-overfitting-underfitting}

Suppose a classifier makes more mistakes after fine-tuning. Compare training examples, new tickets of the same kind and the previous task. Each check answers a different question.

!!! distinction "Commonly confused terms"
    - **Overfitting.** The model performs well on training examples but much worse on fresh examples from the same distribution.
    - **Underfitting.** The model has learned the patterns poorly and struggles even on training examples.
    - **Catastrophic forgetting (§27).** The model gets worse at a previous task. Compare it on identical examples of that task before and after fine-tuning.

**One task.** Correctly classifying 99 of 100 training tickets and only 68 of 100 new ones of the same kind gives a 31 percentage point gap. Diagnosing forgetting still requires before-and-after scores on the previous task.

!!! analogy "Everyday analogy"
    Imagine a student who can solve familiar practice problems but gets stuck whenever an examiner rephrases one. That gap resembles overfitting. A student who struggles even with the familiar problems may still need to learn the underlying method.

**Is it overfitting or a change in the data?** Suppose you [fine-tune a model](#23-fine-tuning-lora-qlora) on short support tickets in Russian and see errors in production. First test it on independent examples of the same kind with the same settings. A large gap between training and test performance suggests overfitting. If it does well on the test but struggles with long bilingual tickets, check how the languages and lengths of actual user requests have changed. Both problems can occur together. [Comparing training and test data](https://developers.google.com/machine-learning/crash-course/overfitting/overfitting)

---

## 29. Comparing models on benchmarks such as MMLU, HumanEval, and GSM8K {#29-benchmark-mmlu-humaneval-gsm8k}

Standardized tests of model capabilities

| Benchmark | What it measures |
| --- | --- |
| MMLU | Knowledge across 57 subjects, from physics to law |
| HumanEval | Python code generation |
| GSM8K | School math word problems |
| HellaSwag | Common sense |
| ARC | Scientific reasoning |
| TruthfulQA | Resistance to hallucinations |

!!! misconception "Common misconception"
    “The leaderboard winner will also perform best on our task.”

    Suppose you need to extract invoice details. A high MMLU score reflects performance on questions across many subjects. Compare candidates on identical invoices by the fraction of JSON fields filled correctly.

**Modern benchmarks (2024–2025):**

| Benchmark | What it measures |
| --- | --- |
| GPQA | Questions related to graduate studies in physics, chemistry, and biology |
| MATH / AMC | Complex mathematical problems (olympiad-level) |
| SWE-bench | Fixing real bugs in the GitHub repositories |
| LiveBench | It updates the tasks to reduce the risk of conflicts with the training data. |
| Chatbot Arena | It collects pairs of participants’ preferences regarding their responses to their queries. |
| IFEval | The accuracy of following instructions |
| BigCodeBench | Generating code that uses libraries and APIs |

**Benchmark saturation.** If almost all candidates solve 99 out of 100 tasks, then the final scores are not very useful for selecting a model. Look at which tasks the models make mistakes, and add more complex examples from your own service. There is no universal threshold for saturation at 90%. Consider the size of the sample, the variability of results, and any significant differences that are relevant to your task.

**Data contamination.** A familiar problem in training can lead to overestimating a person’s ability to solve new problems. Fresh tasks reduce this risk. In Arena, users can ask both familiar and unfamiliar questions. For your system, keep a separate sample for testing, and monitor the intersections with the data settings. [LiveBench](https://arxiv.org/abs/2406.19314), [Chatbot Arena](https://arxiv.org/abs/2403.04132)

---

## 29a. How training data affects model behavior {#29a-training-data data-toc-label="29a. Training data"}

Training data affects the languages, facts, methods of solution, and assumptions that the model tends to reproduce more often. The architecture, training objectives, preferences, available context, and decoding also influence the specific responses produced by the model.

!!! use-cases "When this helps"
    - Find out why processing support requests costs more in a different language.
    - Check whether copies of evaluation examples leaked into training.

**Key concepts:**

- **Knowledge cutoff** refers to the declared time limit for knowledge regarding training. It does not guarantee completeness of information regarding events that occurred earlier. Up-to-date information can be obtained through requests or from external sources.
- **Tokenization cost** - additional costs associated with breaking up comparable text using a specific tokenizer. Compare the number of tokens in the same messages during translation. The result depends on the language, the corpus, and the tokenizer used. The token count itself does not measure the quality of the response.
- **Data contamination** - The inclusion of test examples from the [benchmark](#29-benchmark-mmlu-humaneval-gsm8k) in the training data. Such overlap can inflate the score for the model’s ability to solve new problems. A single occurrence of such a discrepancy cannot be used to determine whether the model remembers the correct answer.
- **Bias in data** - If the training data contains more texts with certain political opinions, cultural contexts, or styles, then the model will replicate these patterns. This isn’t an “opinion” of the model - it’s a statistical reflection of the training data.

**For the prompt engineer:**

- Compare the options for the “prompt” in different programming languages for the same tasks. Record the input length, errors, and costs.
- If the answer depends on up-to-date data, submit the document along with the date of publication (e.g., a new price list). Then check the response based on that information. One mistake is not enough to determine whether the fact has been encountered during training.

An increase in the size of the dataset does not in itself confirm the truth of a particular answer. For facts that are important to the user, you need to link the answer to an accessible source of information, and to verify whether that source actually supports the conclusion reached. [ reliance on sources for verification](#39-grounding)

---
