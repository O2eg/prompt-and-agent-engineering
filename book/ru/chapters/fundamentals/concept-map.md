# Приложение: Карта связей {#vi}

Выберите термин или практическую задачу, чтобы перейти к разделу учебника.

!!! map-legend ""
    - **Архитектура**{.cat-arch}
    - **Обучение**{.cat-train}
    - **Промпт-инженерия**{.cat-prompt}
    - **Генерация**{.cat-gen}
    - **Качество и безопасность**{.cat-quality}
    - **RAG / Данные**{.cat-rag}
    - **Современные парадигмы**{.cat-modern}
    - **Production-практики**{.cat-prod}

!!! concept-group cat-arch "Архитектура модели"
    - [1. Transformer](#1-transformer)
    - [2. Token / Subword](#2-token-subword)
    - [3. Tokenizer](#3-tokenizer-tokenization)
    - [4. BPE](#4-bpe-byte-pair-encoding)
    - [5. BOS / EOS / PAD](#5-bos-eos-pad-tokens)
    - [6. Embedding](#6-embedding)
    - [7. Positional Encoding](#7-positional-encoding)
    - [8. Attention](#8-attention-self-attention)
    - [9. Multi-Head Attention](#9-multi-head-attention)
    - [10. KV Cache](#10-kv-cache)
    - [11. Context Window](#11-context-window)
    - [12. Perplexity](#12-perplexity)
    - [Logits / Softmax](#logits)

!!! concept-group cat-gen "Генерация и Inference"
    - [13. Inference](#13-inference)
    - [14. Prefill / Decode](#14-prefill-decode-phases)
    - [15. Latency / TTFT](#15-latency-ttft-time-to-first-token)
    - [16. Throughput](#16-throughput-tokenssec)
    - [17. Batch / Continuous Batching](#17-batch-size-continuous-batching)
    - [18. Speculative Decoding](#18-speculative-decoding)
    - [19. Beam Search](#19-beam-search)
    - [20. Token Probability](#20-token-probability-log-probability)
    - [Sampling](#sampling)

!!! concept-group cat-train "Обучение и адаптация"
    - [Предобучение и функция потерь](#pretraining-next-token)
    - [21. Instruction Tuning](#21-instruction-tuning-instruction-following)
    - [22. RLHF / DPO / PPO](#22-rlhf-dpo-ppo)
    - [23. Fine-Tuning / LoRA](#23-fine-tuning-lora-qlora)
    - [24. Quantization](#24-quantization-gguf-gptq-awq-exl2)
    - [25. Distillation](#25-distillation)
    - [26. MoE](#26-mixture-of-experts-moe)
    - [27. Catastrophic Forgetting](#27-catastrophic-forgetting)
    - [28. Overfitting / Underfitting](#28-overfitting-underfitting)
    - [29. Benchmark](#29-benchmark-mmlu-humaneval-gsm8k)
    - [29a. Данные обучения](#29a-training-data)

!!! concept-group cat-prompt "Промпт-инженерия: практика"
    - [Постановка задачи и критерии приёмки](#task-acceptance)
    - [Роли сообщений и граница доверия](#messages-trust)
    - [30. Prompt Template](#30-prompt-template-chat-template)
    - [31. System Prompt](#31-system-prompt)
    - [32. Few-Shot / Zero-Shot](#32-few-shot-zero-shot-one-shot)
    - [33. In-Context Learning](#33-in-context-learning-icl)
    - [34. Chain-of-Thought](#34-chain-of-thought-cot)
    - [34a. Техники промптинга](#34a-advanced-prompting)
    - [35. Multi-Turn](#35-multi-turn-single-turn)
    - [35a. Управление контекстом диалога](#35a-context-management)
    - [36. Token / Rate Limit](#36-token-limit-rate-limit)
    - [37. Prompt Caching](#37-prompt-caching)

!!! concept-group cat-quality "Качество и безопасность"
    - [38. Hallucination](#38-hallucination)
    - [39. Grounding](#39-grounding)
    - [42. Structured Output](#42-structured-output)
    - [Идемпотентность вызовов](#tool-idempotency)
    - [43. Tool Use](#43-tool-use-function-calling)
    - [44. Agentic Workflow](#44-agentic-workflow)
    - [45. Scaffold](#45-scaffold-orchestration)
    - [46. Alignment](#46-alignment)
    - [47. Guardrails](#47-guardrails)
    - [48. Safety Filter](#48-safety-filter-content-moderation)
    - [49. Prompt Injection](#49-prompt-injection)
    - [50. Jailbreak](#50-jailbreak)
    - [50a. Приватность и утечки данных](#50a-data-privacy)

!!! concept-group cat-rag "RAG и данные"
    - [Диагностика RAG и цитаты](#rag-evidence)
    - [40. RAG](#40-rag-retrieval-augmented-generation)
    - [41. Chunking](#41-chunking)
    - [41a. Эмбеддинги для поиска](#41a-embedding-models-vector-db)
    - [41b. Повторное ранжирование и гибридный поиск](#41b-reranking)
    - [Версии документов и права доступа](#rag-document-lifecycle)
    - [Context Window](#11-context-window)
    - [54. Lost in the Middle](#54-lost-in-middle)

!!! concept-group cat-modern "Современные парадигмы"
    - [51. Reasoning Models](#51-reasoning-models)
    - [52. Мультимодальность](#52-multimodal)
    - [60. MCP](#60-mcp)

!!! concept-group cat-prod "Production-практики"
    - [Как проверить сам набор оценок](#eval-verifier-quality)
    - [Парное сравнение промптов](#eval-paired-holdout)
    - [Калибровка и ручная проверка](#calibration-abstention)
    - [Наблюдаемость и трассировка](#observability-trace)
    - [53. Evals](#53-evals)
    - [55. Prompt Chaining](#55-prompt-chaining)
    - [56. Token Economics](#56-token-economics)
    - [57. Model Selection](#57-model-selection)
    - [58. Prompt Versioning](#58-prompt-versioning)
    - [59. Error Handling](#59-error-handling)
    - [Теневой запуск, canary и откат](#production-rollout)

!!! concept-group cat-prod "Агентная разработка ПО"
    - [Как агент работает в репозитории](#agent-loop)
    - [Как разбираться с повторяющейся ошибкой](#agent-debug-hypotheses)
    - [Как выбрать подход к задаче](#agent-methods)
    - [Разработка по спецификации](#agent-spec)
    - [Исследование и план до первой правки](#agent-research-plan)
    - [Токены и контекст](#agent-context)
    - [Как подключить навык](#agent-skills)
    - [Проверка обновления навыка](#agent-skill-provenance)
    - [Рабочая среда агента — harness](#agent-harness)
    - [Как сравнить два варианта рабочего процесса](#agent-workflow-eval)
    - [Как разместить AGENTS.md и задать правила](#agent-repo-instructions)
    - [Каталоги для ТЗ, протоколов и независимых ревью](#agent-project-records)
    - [Как проверить предполагаемый мёртвый код](#agent-dead-code)
    - [Границы полномочий агента](#agent-action-permissions)
    - [От чьего имени вызывают внешний инструмент](#agent-tool-identity)
    - [Как сравнить два интерфейса поиска](#agent-tool-evals)
    - [Как объединять временные скрипты](#agent-script-workshop)
    - [Совместная работа и передача задачи](#agent-execution)
    - [Протокол сеанса в Markdown](#agent-work-journal)
    - [Как продолжить работу по журналу](#agent-resume-journal)
    - [Как вести изменение через несколько сеансов](#agent-multi-session)
    - [Как восстановить операцию после сбоя](#agent-recovery)
    - [Приёмка глазами оператора магазина](#agent-acceptance)
    - [Как проверить саму приёмку](#agent-independent-verification)
    - [Как сдерживать энтропию кодовой базы](#agent-code-entropy)
    - [Кросс-агентное ревью изменения](#agent-cross-review)
    - [Делегирование исследования субагенту](#agent-delegate-research)

Вернуться к практическому примеру можно в [заключении учебника](#book-conclusion).

---
