# Appendix. How the topics in this book fit together {#vi}

Select a term or an engineering task to open the corresponding section.

!!! map-legend ""
    - **Architecture**{.cat-arch}
    - **Training**{.cat-train}
    - **Prompt engineering**{.cat-prompt}
    - **Generation**{.cat-gen}
    - **Quality and safety**{.cat-quality}
    - **RAG/Data**{.cat-rag}
    - **Modern paradigms**{.cat-modern}
    - **Production practices**{.cat-prod}

!!! concept-group cat-arch "Model architecture"
    - [1. Transformer](#1-transformer)
    - [2. Token / Subword](#2-token-subword)
    - [3. Tokenizer](#3-tokenizer-tokenization)
    - [4. BPE](#4-bpe-byte-pair-encoding)
    - [5. BOS / EOS / PAD](#5-bos-eos-pad-tokens)
    - [6. Embedding](#6-embedding)
    - [7. Positional Encoding](#7-positional-encoding)
    - [8. Attention](#8-attention-self-attention)
    - [9. Multi-Head Attention](#9-multi-head-attention)
    - [10. The KV cache](#10-kv-cache)
    - [11. Context Window](#11-context-window)
    - [12. Perplexity](#12-perplexity)
    - [Logits / Softmax](#logits)

!!! concept-group cat-gen "Generation and inference"
    - [13. Inference](#13-inference)
    - [14. Prefill / Decode](#14-prefill-decode-phases)
    - [15. Latency / TTFT](#15-latency-ttft-time-to-first-token)
    - [16. Throughput](#16-throughput-tokenssec)
    - [17. Batch / Continuous Batching](#17-batch-size-continuous-batching)
    - [18. Speculative Decoding](#18-speculative-decoding)
    - [19. Beam Search](#19-beam-search)
    - [20. Token Probability](#20-token-probability-log-probability)
    - [Sampling](#sampling)

!!! concept-group cat-train "Training and adaptation"
    - [How a model learns to predict the next token](#pretraining-next-token)
    - [21. Instruction Tuning](#21-instruction-tuning-instruction-following)
    - [22. RLHF / DPO / PPO](#22-rlhf-dpo-ppo)
    - [23. Fine-Tuning / LoRA](#23-fine-tuning-lora-qlora)
    - [24. Quantization](#24-quantization-gguf-gptq-awq-exl2)
    - [25. Distillation](#25-distillation)
    - [26. MoE](#26-mixture-of-experts-moe)
    - [27. Catastrophic Forgetting](#27-catastrophic-forgetting)
    - [28. Overfitting / Underfitting](#28-overfitting-underfitting)
    - [29. Benchmark](#29-benchmark-mmlu-humaneval-gsm8k)
    - [29a. How training data affects model behavior](#29a-training-data)

!!! concept-group cat-prompt "Prompt engineering in practice"
    - [Turning a request into a testable task](#task-acceptance)
    - [Distinguishing instructions from data in model messages](#messages-trust)
    - [30. Prompt Template](#30-prompt-template-chat-template)
    - [31. System Prompt](#31-system-prompt)
    - [32. Few-Shot / Zero-Shot](#32-few-shot-zero-shot-one-shot)
    - [33. In-Context Learning](#33-in-context-learning-icl)
    - [34. Chain-of-Thought](#34-chain-of-thought-cot)
    - [34a. Advanced prompting techniques](#34a-advanced-prompting)
    - [35. Multi-Turn](#35-multi-turn-single-turn)
    - [35a. Managing context in long conversations](#35a-context-management)
    - [36. Token / Rate Limit](#36-token-limit-rate-limit)
    - [37. Prompt Caching](#37-prompt-caching)

!!! concept-group cat-quality "Quality and safety"
    - [38. Hallucination](#38-hallucination)
    - [39. Grounding](#39-grounding)
    - [42. Structured Output](#42-structured-output)
    - [Retries, idempotency, and when to stop an agent](#tool-idempotency)
    - [43. Tool Use](#43-tool-use-function-calling)
    - [44. Agentic Workflow](#44-agentic-workflow)
    - [45. Scaffold](#45-scaffold-orchestration)
    - [46. Alignment](#46-alignment)
    - [47. Guardrails](#47-guardrails)
    - [48. Safety Filter](#48-safety-filter-content-moderation)
    - [49. Prompt Injection](#49-prompt-injection)
    - [50. Jailbreak](#50-jailbreak)
    - [50a. Data privacy and leaks of personally identifiable information (PII)](#50a-data-privacy)

!!! concept-group cat-rag "RAG and data"
    - [How to diagnose a RAG failure and check a quotation](#rag-evidence)
    - [40. RAG](#40-rag-retrieval-augmented-generation)
    - [41. Chunking](#41-chunking)
    - [41a. Embedding models and vector databases](#41a-embedding-models-vector-db)
    - [41b. Reranking and hybrid search](#41b-reranking)
    - [Keeping a RAG index current and enforcing access permissions](#rag-document-lifecycle)
    - [Context Window](#11-context-window)
    - [54. Lost in the Middle](#54-lost-in-middle)

!!! concept-group cat-modern "Modern approaches"
    - [51. Reasoning Models](#51-reasoning-models)
    - [52. Multimodal models](#52-multimodal)
    - [60. MCP](#60-mcp)

!!! concept-group cat-prod "Production practices"
    - [How to evaluate the test set itself](#eval-verifier-quality)
    - [Paired prompt comparisons on a held-out dataset](#eval-paired-holdout)
    - [Checking classifier calibration and deciding when to ask a human](#calibration-abstention)
    - [Tracing an incorrect model response after release](#observability-trace)
    - [53. Evals](#53-evals)
    - [55. Prompt Chaining](#55-prompt-chaining)
    - [56. Token Economics](#56-token-economics)
    - [57. Model Selection](#57-model-selection)
    - [58. Prompt Versioning](#58-prompt-versioning)
    - [59. Error Handling](#59-error-handling)
    - [Rolling out an AI assistant and knowing when to roll back](#production-rollout)

!!! concept-group cat-prod topic-catalog "Agentic software development"
    <button class="topic-toggle-all" type="button" data-collapse="Collapse all" hidden>Expand all</button>

    !!! topic-column ""
        !!! topic-category "Defining and planning a task"
            - [The model, tools and the agent loop](#agent-loop)
            - [Choosing an approach for an agent task](#agent-methods)
            - [Spec-driven development](#agent-spec)
            - [When to ask for a plan before the first edit](#agent-research-plan)
            - [Checking the task description before implementation](#agent-spec-challenge)
            - [When to stand your ground and when to reconsider a design](#agent-design-decision)
            - [When to give precise instructions and when to ask for alternatives](#agent-design-brief)
            - [How insisting on a particular implementation can cause a design flaw](#agent-design-pressure)
            - [Testing an agent's objection and justifying your decision](#agent-design-evidence)
            - [Which decisions can you delegate to an agent?](#agent-delegation-scope)

        !!! topic-category "Skills to retain and how to practice them"
            - [Which engineering skills still need practice in the age of AI?](#agent-core-skills)
            - [What to remember, what to look up, and what to practice yourself](#agent-skill-priorities)
            - [Choosing a skill to practice on your next task](#agent-skill-practice)
            - [How to tell delegation from a loss of independence](#agent-independence)

        !!! topic-category "The repository, AGENTS.md, and skills"
            - [Preparing a repository for an agent](#agent-harness)
            - [Where to put AGENTS.md and which rules to include](#agent-repo-instructions)
            - [Project structure and the artifacts an agent produces](#agent-project-records)
            - [When to use an agent skill and what to put in SKILL.md](#agent-skills)
            - [What to check before updating an agent skill](#agent-skill-provenance)

        !!! topic-category "Project documentation"
            - [Keeping project documentation up to date when working with agents](#agent-docs)
            - [When to update specifications, instructions, and architecture documents](#agent-docs-timing)
            - [Dividing documentation work among AGENTS.md, agent skills, and CI](#agent-docs-rules)
            - [Finding outdated or contradictory Markdown files](#agent-docs-audit)

        !!! topic-category "From a good implementation to a project rule"
            - [Using an agent to extract engineering rules from an existing project](#agent-reusable-rules)
            - [Asking an agent to find good examples for new code](#agent-rule-examples)
            - [Distinguishing a project convention from a legacy exception](#agent-rule-exceptions)
            - [Turning a code example into a project rule, a skill, and a check](#agent-rule-adoption)

        !!! topic-category "Harnesses, automation, and costs"
            - [Automating checks for a command-line program](#agent-script-workshop)
            - [Building a project harness from an agent's temporary scripts](#agent-harness-growth)
            - [API harnesses, UI harnesses, and other ways to test a system](#agent-harness-interfaces)
            - [Measuring token savings from a harness](#agent-harness-cost)
            - [Measuring the impact of a change to project rules or an agent skill](#agent-workflow-eval)
            - [Measuring team effort from task assignment to acceptance](#agent-team-effort)

        !!! topic-category "Development speed, CI, and test environments"
            - [Speeding up agentic development from the first edit to testing on a staging server](#agent-feedback-cycle)
            - [Measuring the time from a code change to a test result](#agent-cycle-timing)
            - [Selecting tests for the components that changed](#agent-affected-tests)
            - [Why container images get rebuilt and dependencies get downloaded again](#agent-cycle-cache)
            - [Testing the system locally, in CI, and in a staging environment](#agent-test-environments)
            - [Deploying an increment to a virtual machine for testing](#agent-stage-delivery)
            - [Using the project harness to speed up checks](#agent-cycle-harness)

        !!! topic-category "Tokens, context, and compaction"
            - [How an agent uses tokens and context space](#agent-context)
            - [When to compact a conversation and when to start a new one](#agent-compact)
            - [What to save before compaction and verify afterward](#agent-compact-check)

        !!! topic-category "Tools, permissions, and failures"
            - [Which actions an agent may perform](#agent-action-permissions)
            - [How an external service identifies the caller](#agent-tool-identity)
            - [Exercise. Compare two order lookup tools for an agent](#agent-tool-evals)
            - [Recovering the outcome of an operation after a connection failure](#agent-recovery)

        !!! topic-category "Collaboration and handoff"
            - [Why several agents can change a system faster than you can learn it](#agent-review-capacity)
            - [Delegating one research question to a subagent](#agent-delegate-research)
            - [Continuing when the agent becomes unavailable](#agent-execution)
            - [One Markdown log per agent session](#agent-work-journal)
            - [Resuming work from a previous session log](#agent-resume-journal)
            - [Continuing on your own without the agent or the chat history](#agent-human-handoff)

        !!! topic-category "Switching models and agent clients"
            - [Avoiding dependence on a particular model or agent client](#agent-portability)
            - [Moving settings from the agent client into the repository](#agent-portable-workflow)
            - [Trying a new model and preparing to switch back](#agent-switch-trial)

        !!! topic-category "AI in a team"
            - [Organizing AI use across a team](#agent-team-policy)
            - [Agreeing on tasks, data, and tools for AI-assisted work](#agent-team-data)
            - [Who is accountable when agents write and review the code?](#agent-team-ownership)
            - [Estimating delivery time with an agent and testing that estimate](#agent-team-deadlines)

    !!! topic-column ""
        !!! topic-category "Test coverage and autonomous agent work"
            - [Using test coverage to improve code quality](#agent-coverage)
            - [Reading line and branch coverage reports](#agent-coverage-report)
            - [Finding a bug at 100% coverage with coverage.py](#agent-coverage-lab)
            - [Setting a coverage target and assessing the value of new tests](#agent-coverage-target)
            - [When to give an agent a long-running autonomous task](#agent-autonomy)
            - [Which tasks can an agent handle without constant supervision?](#agent-autonomy-fit)
            - [Asking an agent to raise test coverage to a target percentage](#agent-autonomy-coverage)
            - [Setting time limits and resuming an interrupted task](#agent-autonomy-run)

        !!! topic-category "Debugging, testing, acceptance, and review"
            - [What to do when an agent keeps making changes but the bug remains](#agent-debug-hypotheses)
            - [Acceptance testing from the user's perspective](#agent-acceptance)
            - [Checking whether acceptance tests catch an order lookup bug](#agent-independent-verification)
            - [Do the agent's tests actually catch bugs?](#agent-test-audit)
            - [Organizing an independent code review based on risk](#agent-cross-review)
            - [Do you need to read every line an agent writes?](#agent-review-depth)
            - [Checking your own understanding of an agent's fix](#agent-review-prediction)

        !!! topic-category "Graphical user interfaces (UI) and UI kits"
            - [Keeping the graphical user interface (UI) consistent during agentic development](#agent-ui-consistency)
            - [Why a UI kit alone cannot make application dialogs consistent](#agent-ui-composition)
            - [Asking an agent to create a dialog that fits your application](#agent-ui-brief)
            - [Reviewing a dialog's appearance with an agent](#agent-ui-review)
            - [How visual regression tests use reference screenshots](#agent-ui-golden)
            - [When to extend a UI kit and how to audit application screens](#agent-ui-audit)

        !!! topic-category "Increments and stabilization"
            - [Building a feature across multiple agent sessions](#agent-multi-session)
            - [When to start the next increment and when to stop](#agent-entropy-routine)
            - [Pausing development to understand what changed](#agent-pause)
            - [When to slow development and how to resume feature work](#agent-development-pace)
            - [Which release requirements must hold even under deadline pressure?](#agent-quality-gates)

        !!! topic-category "Good enough and when to stop"
            - [Good enough - knowing when to stop improving a feature](#agent-good-enough)
            - [Why “improve it again” can turn into an endless task](#agent-improvement-loop)
            - [Deriving feature requirements from real operating conditions](#agent-real-constraints)
            - [Completion criteria, KISS and YAGNI](#agent-done-criteria)
            - [Diminishing returns - what would one more iteration buy?](#agent-diminishing-returns)
            - [Which of the agent's suggestions should you implement?](#agent-improvement-triage)
            - [Setting an iteration budget and stopping the agent at the right time](#agent-iteration-budget)
            - [Writing a good enough rule in AGENTS.md and in an agent task](#agent-good-enough-rules)

        !!! topic-category "Understanding the system"
            - [Keeping up with a system as agents change it rapidly](#agent-system-understanding)
            - [How a few changes can obscure the architecture](#agent-system-drift)
            - [Recognizing when you are losing track of a growing project](#agent-understanding-signals)
            - [Maintaining a map of system components and architectural decisions](#agent-architecture-map)
            - [Using agents to take inventory of a project](#agent-system-inventory)
            - [Rebuilding your understanding of a system that has grown](#agent-rebuild-understanding)

        !!! topic-category "Redundant code and refactoring"
            - [Keeping codebase entropy under control](#agent-code-entropy)
            - [Recognizing unnecessary complexity](#agent-complexity)
            - [Finding redundant code without merging distinct rules](#agent-growth-duplicates)
            - [Verifying that code is dead before deleting it](#agent-dead-code)
            - [When to refactor and when to keep building features](#agent-growth-timing)
            - [Using Git history to find code that is expensive to change](#agent-growth-history)
            - [How to tell whether refactoring paid off](#agent-growth-lab)

        !!! topic-category "Codebase growth and architecture"
            - [Growing a codebase with an agent from 10,000 lines to a million](#agent-codebase-growth)
            - [Splitting a module and managing dependencies](#agent-growth-boundaries)
            - [Distinguishing backward compatibility requirements from prototype leftovers](#agent-growth-legacy)
            - [Coordinating a data format migration across teams](#agent-growth-migration)
            - [Enforcing architectural decisions in project checks](#agent-growth-checks)

        !!! topic-category "Learning and working independently"
            - [Maintaining your engineering skills while working with agents](#agent-engineering-control)
            - [Making sense of unfamiliar code](#agent-trace-behavior)
            - [Predicting system behavior when events occur in a different order](#agent-prediction-lab)
            - [Using an agent to grow as an engineer](#agent-learning)
            - [When to ask an agent for an implementation and when to ask for a hint](#agent-learning-roles)
            - [Asking an agent to review your own solution](#agent-reverse-review)
            - [Staying comfortable reading technical documentation on your own](#agent-reading-docs)
            - [Turning an agent's mistake into an exercise](#agent-learning-lab)

        !!! topic-category "Mentoring and professional growth"
            - [Helping engineers become independent in the age of AI](#agent-mentoring)
            - [How mentors can design a task and gradually withdraw support](#agent-mentoring-steps)
            - [Checking whether a new skill transfers to a different task](#agent-mentoring-assessment)
            - [What makes an engineer valuable in the age of AI?](#agent-professional-value)
            - [Which decisions still belong to the engineer?](#agent-value-decisions)
            - [Demonstrating your contribution and choosing where to grow](#agent-value-evidence)

[What are engineers responsible for when agents write the code?](#book-conclusion)

---
