# Приложение. Карта связей между темами учебника {#vi}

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
    - [10. KV-кэш](#10-kv-cache)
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

!!! concept-group cat-prod topic-catalog "Агентная разработка ПО"
    <button class="topic-toggle-all" type="button" data-collapse="Свернуть все" hidden>Развернуть все</button>

    !!! topic-column ""
        !!! topic-category "Постановка задачи и планирование"
            - [Модель, инструменты и цикл работы агента](#agent-loop)
            - [Как выбрать подход к задаче](#agent-methods)
            - [Разработка по спецификации](#agent-spec)
            - [Исследование и план до первой правки](#agent-research-plan)
            - [Как проверить постановку задачи до реализации](#agent-spec-challenge)
            - [Когда инженеру стоит настоять на своём](#agent-design-decision)
            - [Когда поручить реализацию, а когда запросить варианты](#agent-design-brief)
            - [Как настойчивость инженера приводит к ошибке проектирования](#agent-design-pressure)
            - [Как проверить возражение агента](#agent-design-evidence)
            - [Какие решения поручить агенту](#agent-delegation-scope)

        !!! topic-category "Какие навыки сохранять и как тренироваться"
            - [Инженерные навыки в эпоху ИИ](#agent-core-skills)
            - [Что помнить, что искать и что отрабатывать](#agent-skill-priorities)
            - [Как выбрать инженерный навык для тренировки](#agent-skill-practice)
            - [Делегирование и потеря самостоятельности](#agent-independence)

        !!! topic-category "Репозиторий, AGENTS.md и навыки"
            - [Как подготовить репозиторий и настроить harness](#agent-harness)
            - [Как разместить AGENTS.md и задать правила](#agent-repo-instructions)
            - [Структура проекта, ТЗ, протоколы и ревью](#agent-project-records)
            - [Когда нужен навык агента и что записать в SKILL.md](#agent-skills)
            - [Как проверить обновление навыка агента](#agent-skill-provenance)

        !!! topic-category "Документация проекта"
            - [Как поддерживать документацию проекта](#agent-docs)
            - [Когда обновлять ТЗ и инструкции](#agent-docs-timing)
            - [Проверка документации в AGENTS.md, навыках и CI](#agent-docs-rules)
            - [Как найти устаревшие Markdown-файлы](#agent-docs-audit)

        !!! topic-category "От удачной реализации к правилу проекта"
            - [Как извлечь правила из существующего кода](#agent-reusable-rules)
            - [Поиск эталонных реализаций](#agent-rule-examples)
            - [Действующее решение или историческое исключение](#agent-rule-exceptions)
            - [Как закрепить правило и проверить его на новой задаче](#agent-rule-adoption)

        !!! topic-category "Harness, автоматизация и затраты"
            - [Практикум по автоматизации проверки поиска заказов](#agent-script-workshop)
            - [Как развивать harness из временных скриптов агента](#agent-harness-growth)
            - [API harness и UI harness](#agent-harness-interfaces)
            - [Как измерить экономию токенов с harness](#agent-harness-cost)
            - [Как сравнить два варианта рабочего процесса](#agent-workflow-eval)
            - [Трудозатраты команды до приёмки](#agent-team-effort)

        !!! topic-category "Скорость разработки, CI и стенды"
            - [От изменения кода до проверки на стенде](#agent-feedback-cycle)
            - [Как найти задержки в цикле разработки](#agent-cycle-timing)
            - [Тесты затронутых компонентов](#agent-affected-tests)
            - [Кэш сборки образов и загрузки пакетов](#agent-cycle-cache)
            - [Локальное окружение, CI и тестовые данные](#agent-test-environments)
            - [Доставка инкремента на виртуальные машины](#agent-stage-delivery)
            - [Как ускорить проверки в harness](#agent-cycle-harness)

        !!! topic-category "Токены, контекст и compact"
            - [Расход токенов и контекстное окно модели](#agent-context)
            - [Когда сжать историю диалога (compact) или начать новый](#agent-compact)
            - [Что сохранить до compact и проверить после](#agent-compact-check)

        !!! topic-category "Инструменты, полномочия и сбои"
            - [Границы полномочий агента](#agent-action-permissions)
            - [От чьего имени вызывают внешний инструмент](#agent-tool-identity)
            - [Как сравнить два инструмента поиска заказов](#agent-tool-evals)
            - [Как восстановить операцию после сбоя](#agent-recovery)

        !!! topic-category "Совместная работа и передача задач"
            - [Как распределить параллельную работу агентов](#agent-review-capacity)
            - [Делегирование исследования субагенту](#agent-delegate-research)
            - [Как передать задачу другому агенту](#agent-execution)
            - [Протокол работы агента в Markdown](#agent-work-journal)
            - [Как продолжить работу по журналу](#agent-resume-journal)
            - [Как продолжить работу без агента](#agent-human-handoff)

        !!! topic-category "Смена модели и агентного клиента"
            - [Как избежать зависимости от поставщика](#agent-portability)
            - [Как перенести команды из агентного клиента в проект](#agent-portable-workflow)
            - [Проверка новой модели перед переходом](#agent-switch-trial)

        !!! topic-category "Использование ИИ в команде"
            - [Как договориться о работе с агентами](#agent-team-policy)
            - [Допустимые данные, задачи и инструменты](#agent-team-data)
            - [Кто принимает решения при ревью и выпуске](#agent-team-ownership)
            - [Как обосновать срок и провести пилотный запуск](#agent-team-deadlines)

    !!! topic-column ""
        !!! topic-category "Покрытие кода и автономная работа агента"
            - [Покрытие кода тестами (coverage)](#agent-coverage)
            - [Строки, ветви и покрытие изменений](#agent-coverage-report)
            - [Практикум с coverage.py](#agent-coverage-lab)
            - [Как выбрать порог покрытия](#agent-coverage-target)
            - [Длительная автономная работа](#agent-autonomy)
            - [Что можно поручить без постоянного надзора](#agent-autonomy-fit)
            - [Как поручить агенту повысить покрытие](#agent-autonomy-coverage)
            - [Бюджет, остановка и возобновление работы](#agent-autonomy-run)

        !!! topic-category "Диагностика, тесты, приёмка и ревью"
            - [Как разбираться с повторяющейся ошибкой](#agent-debug-hypotheses)
            - [Практикум по приёмке поиска заказов](#agent-acceptance)
            - [Как выявить пробелы в приёмочных тестах](#agent-independent-verification)
            - [Как заметить слабые тесты агента](#agent-test-audit)
            - [Независимое ревью по семи направлениям](#agent-cross-review)
            - [Нужно ли читать весь код агента](#agent-review-depth)
            - [Самостоятельная проверка исправления агента](#agent-review-prediction)

        !!! topic-category "Графический интерфейс (UI) и UI Kit"
            - [Как сохранить единообразие окон приложения](#agent-ui-consistency)
            - [Два окна из одних компонентов](#agent-ui-composition)
            - [Поручение на создание нового окна](#agent-ui-brief)
            - [Визуальное ревью с агентом](#agent-ui-review)
            - [Эталонные снимки и golden tests](#agent-ui-golden)
            - [Развитие UI Kit и аудит экранов](#agent-ui-audit)

        !!! topic-category "Инкременты и стабилизация"
            - [Как разделить функцию на несколько инкрементов](#agent-multi-session)
            - [Когда брать следующий инкремент](#agent-entropy-routine)
            - [Когда приостановить разработку](#agent-pause)
            - [Когда замедлить разработку и как вернуться к новым функциям](#agent-development-pace)
            - [Обязательные условия выпуска](#agent-quality-gates)

        !!! topic-category "Good Enough и критерии остановки"
            - [Good Enough. Когда улучшений достаточно](#agent-good-enough)
            - [Почему правки ходят по кругу](#agent-improvement-loop)
            - [Как учесть реальные условия эксплуатации](#agent-real-constraints)
            - [Критерии готовности, KISS и YAGNI](#agent-done-criteria)
            - [Убывающая отдача от следующих итераций](#agent-diminishing-returns)
            - [Как оценивать предложения агента](#agent-improvement-triage)
            - [Бюджет итераций и условия остановки](#agent-iteration-budget)
            - [Как записать правило остановки в AGENTS.md](#agent-good-enough-rules)

        !!! topic-category "Понимание устройства системы"
            - [Как не потерять понимание системы](#agent-system-understanding)
            - [Как меняется архитектура за несколько итераций](#agent-system-drift)
            - [Признаки потери понимания проекта](#agent-understanding-signals)
            - [Карта компонентов и решений](#agent-architecture-map)
            - [Инвентаризация проекта с агентами](#agent-system-inventory)
            - [Как восстановить понимание разросшейся системы](#agent-rebuild-understanding)

        !!! topic-category "Избыточный код и рефакторинг"
            - [Как сдерживать энтропию кодовой базы](#agent-code-entropy)
            - [Как распознать лишнюю сложность](#agent-complexity)
            - [Как искать избыточный код](#agent-growth-duplicates)
            - [Как проверить предполагаемый мёртвый код](#agent-dead-code)
            - [Когда начинать рефакторинг](#agent-growth-timing)
            - [Как исследовать совместные правки в Git](#agent-growth-history)
            - [Как оценить окупаемость рефакторинга](#agent-growth-lab)

        !!! topic-category "Рост кодовой базы и архитектура"
            - [Как развивать кодовую базу от 10 тысяч строк до миллиона](#agent-codebase-growth)
            - [Как разделить модуль и проверить зависимости](#agent-growth-boundaries)
            - [Обратная совместимость и наследие прототипа](#agent-growth-legacy)
            - [Как провести миграцию в системе с несколькими командами](#agent-growth-migration)
            - [Как автоматически проверять архитектуру](#agent-growth-checks)

        !!! topic-category "Обучение и самостоятельность инженера"
            - [Как сохранить инженерную компетентность](#agent-engineering-control)
            - [Как восстановить понимание кода](#agent-trace-behavior)
            - [Как проверить другой порядок событий](#agent-prediction-lab)
            - [Профессиональное развитие с агентом](#agent-learning)
            - [Исполнитель, оппонент или наставник](#agent-learning-roles)
            - [Ревью собственного решения](#agent-reverse-review)
            - [Самостоятельное чтение технической документации](#agent-reading-docs)
            - [Как учиться на ошибке агента](#agent-learning-lab)

        !!! topic-category "Наставничество и профессиональное развитие"
            - [Как вырастить самостоятельного инженера](#agent-mentoring)
            - [Как постепенно убрать подсказки](#agent-mentoring-steps)
            - [Как проверить навык ученика на другой задаче](#agent-mentoring-assessment)
            - [Профессиональная ценность инженера](#agent-professional-value)
            - [Какие решения остаются за инженером](#agent-value-decisions)
            - [Как показать свой вклад и выбрать направление развития](#agent-value-evidence)

[Итоги учебника. За что отвечает инженер, когда код пишут агенты](#book-conclusion)

---
