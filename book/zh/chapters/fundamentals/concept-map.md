# 附录 本书各主题之间的联系 {#vi}

选择某个术语或工程任务，以打开相应的章节。

!!! map-legend ""
    - **架构**{.cat-arch}
    - **训练**{.cat-train}
    - **提示词工程**{.cat-prompt}
    - **生成**{.cat-gen}
    - **质量与安全**{.cat-quality}
    - **RAG 与数据**{.cat-rag}
    - **当前常用方法**{.cat-modern}
    - **生产环境实践**{.cat-prod}

!!! concept-group cat-arch "模型架构"
    - [1. Transformer](#1-transformer)
    - [2. 词元与子词](#2-token-subword)
    - [3. 分词器](#3-tokenizer-tokenization)
    - [4. BPE](#4-bpe-byte-pair-encoding)
    - [5. BOS / EOS / PAD](#5-bos-eos-pad-tokens)
    - [6. 嵌入向量](#6-embedding)
    - [7. 位置编码](#7-positional-encoding)
    - [8. 注意力](#8-attention-self-attention)
    - [9. 多头注意力](#9-multi-head-attention)
    - [10. KV 缓存](#10-kv-cache)
    - [11. 上下文窗口](#11-context-window)
    - [12. 困惑度](#12-perplexity)
    - [logit 与 softmax](#logits)

!!! concept-group cat-gen "生成与推理"
    - [13. 推理](#13-inference)
    - [14. 预填充与解码](#14-prefill-decode-phases)
    - [15. 延迟与 TTFT](#15-latency-ttft-time-to-first-token)
    - [16. 服务吞吐量](#16-throughput-tokenssec)
    - [17. 批处理与连续批处理](#17-batch-size-continuous-batching)
    - [18. 推测解码](#18-speculative-decoding)
    - [19. 束搜索](#19-beam-search)
    - [20. 词元概率](#20-token-probability-log-probability)
    - [采样](#sampling)

!!! concept-group cat-train "训练与适配"
    - [模型如何学会预测下一个词元](#pretraining-next-token)
    - [21. 指令微调](#21-instruction-tuning-instruction-following)
    - [22. RLHF / DPO / PPO](#22-rlhf-dpo-ppo)
    - [23. 微调与 LoRA](#23-fine-tuning-lora-qlora)
    - [24. 量化](#24-quantization-gguf-gptq-awq-exl2)
    - [25. 知识蒸馏](#25-distillation)
    - [26. 混合专家模型（MoE）](#26-mixture-of-experts-moe)
    - [27. 灾难性遗忘](#27-catastrophic-forgetting)
    - [28. 过拟合与欠拟合](#28-overfitting-underfitting)
    - [29. 基准测试](#29-benchmark-mmlu-humaneval-gsm8k)
    - [29a. 训练数据如何影响模型行为](#29a-training-data)

!!! concept-group cat-prompt "提示词工程实践"
    - [如何把需求转化为可验证的任务](#task-acceptance)
    - [如何区分发给模型的消息中的指令和数据](#messages-trust)
    - [30. 提示词模板](#30-prompt-template-chat-template)
    - [31. 系统提示词](#31-system-prompt)
    - [32. 少样本与零样本提示](#32-few-shot-zero-shot-one-shot)
    - [33. 上下文学习](#33-in-context-learning-icl)
    - [34. 思维链](#34-chain-of-thought-cot)
    - [34a. 进阶提示技巧](#34a-advanced-prompting)
    - [35. 多轮对话](#35-multi-turn-single-turn)
    - [35a. 如何管理长对话的上下文](#35a-context-management)
    - [36. 词元数限制与请求限速](#36-token-limit-rate-limit)
    - [37. 提示词缓存](#37-prompt-caching)

!!! concept-group cat-quality "质量与安全"
    - [38. 模型幻觉](#38-hallucination)
    - [39. 回答的依据](#39-grounding)
    - [42. 结构化输出](#42-structured-output)
    - [重试、幂等性与智能体的停止条件](#tool-idempotency)
    - [43. 工具调用](#43-tool-use-function-calling)
    - [44. 智能体工作流](#44-agentic-workflow)
    - [45. 模型的支撑框架](#45-scaffold-orchestration)
    - [46. 对齐](#46-alignment)
    - [47. 应用防护机制](#47-guardrails)
    - [48. 安全过滤器](#48-safety-filter-content-moderation)
    - [49. 提示词注入](#49-prompt-injection)
    - [50. 模型越狱](#50-jailbreak)
    - [50a. 数据隐私与个人身份信息（PII）泄露](#50a-data-privacy)

!!! concept-group cat-rag "RAG 与数据管理"
    - [如何排查 RAG 故障并核对引文](#rag-evidence)
    - [40. RAG](#40-rag-retrieval-augmented-generation)
    - [41. 文档分块](#41-chunking)
    - [41a. 嵌入模型与向量数据库](#41a-embedding-models-vector-db)
    - [41b. 重排序与混合检索](#41b-reranking)
    - [如何及时更新 RAG 索引并落实访问权限](#rag-document-lifecycle)
    - [上下文窗口](#11-context-window)
    - [54. 信息在上下文中的位置（Lost in the Middle）](#54-lost-in-middle)

!!! concept-group cat-modern "当前常用方法"
    - [51. 推理模型](#51-reasoning-models)
    - [52. 多模态模型](#52-multimodal)
    - [60. MCP](#60-mcp)

!!! concept-group cat-prod "生产环境实践"
    - [如何评估测试集本身的质量](#eval-verifier-quality)
    - [如何在留出数据集上配对比较提示词](#eval-paired-holdout)
    - [如何检查分类器的校准情况，何时转交人工处理](#calibration-abstention)
    - [上线后如何追查模型答错的原因](#observability-trace)
    - [53. 回答评估](#53-evals)
    - [55. 提示词链](#55-prompt-chaining)
    - [56. 词元成本](#56-token-economics)
    - [57. 选择模型](#57-model-selection)
    - [58. 提示词版本管理](#58-prompt-versioning)
    - [59. 失败处理与备用方案](#59-error-handling)
    - [如何逐步上线 AI 助手，何时应该回滚](#production-rollout)

!!! concept-group cat-prod topic-catalog "智能体辅助软件开发"
    <button class="topic-toggle-all" type="button" data-collapse="全部收起" hidden>全部展开</button>

    !!! topic-column ""
        !!! topic-category "明确任务与制订计划"
            - [模型、工具与智能体循环](#agent-loop)
            - [如何为智能体任务选择合适的开发方法](#agent-methods)
            - [规格驱动开发](#agent-spec)
            - [何时应让智能体先制订计划再改代码](#agent-research-plan)
            - [动手实现之前如何检查任务描述](#agent-spec-challenge)
            - [何时应该坚持自己的设计，何时应该重新考虑](#agent-design-decision)
            - [何时给出明确指令，何时请智能体提出备选方案](#agent-design-brief)
            - [坚持指定的实现方式为何可能导致设计缺陷](#agent-design-pressure)
            - [如何验证智能体的异议并说明决策依据](#agent-design-evidence)
            - [哪些决定可以交给智能体？](#agent-delegation-scope)

        !!! topic-category "需要保持的技能及练习方法"
            - [AI 时代，哪些工程技能仍需持续练习？](#agent-core-skills)
            - [哪些知识要记住，哪些可以查，哪些需要亲手练习](#agent-skill-priorities)
            - [如何为下一项任务选择要练习的技能](#agent-skill-practice)
            - [如何区分合理委派与丧失独立工作能力](#agent-independence)

        !!! topic-category "代码仓库、AGENTS.md 与智能体技能"
            - [如何为智能体准备代码仓库](#agent-harness)
            - [AGENTS.md 放在哪里，应写入哪些规则](#agent-repo-instructions)
            - [项目结构与智能体生成的工作成果](#agent-project-records)
            - [何时需要智能体技能，SKILL.md 里该写什么](#agent-skills)
            - [更新智能体技能前应检查什么](#agent-skill-provenance)

        !!! topic-category "项目文档"
            - [与智能体协作时如何保持项目文档与实现同步](#agent-docs)
            - [何时更新规格说明、操作指南和架构文档](#agent-docs-timing)
            - [如何用 AGENTS.md、智能体技能和 CI 分担文档维护工作](#agent-docs-rules)
            - [如何找出过时或相互矛盾的 Markdown 文件](#agent-docs-audit)

        !!! topic-category "从优秀实现中提炼项目规则"
            - [如何让智能体从现有项目中提炼工程规则](#agent-reusable-rules)
            - [如何让智能体为新代码寻找可借鉴的实现](#agent-rule-examples)
            - [如何区分项目惯例与历史遗留的特例](#agent-rule-exceptions)
            - [如何将代码示例转化为项目规则、技能和检查](#agent-rule-adoption)

        !!! topic-category "智能体工具环境（harness）、自动化与成本"
            - [如何为命令行程序编写自动化检查](#agent-script-workshop)
            - [如何用智能体的临时脚本搭建项目专用的工具环境（harness）](#agent-harness-growth)
            - [API 测试工具、UI 测试工具与其他系统测试方法](#agent-harness-interfaces)
            - [如何衡量 harness 节省了多少词元](#agent-harness-cost)
            - [如何衡量修改项目规则或智能体技能的效果](#agent-workflow-eval)
            - [如何计算团队从分配任务到验收的投入](#agent-team-effort)

        !!! topic-category "开发速度、持续集成与测试环境"
            - [如何缩短智能体从修改代码到在预发布环境中验证的周期](#agent-feedback-cycle)
            - [如何测量从修改代码到获得测试结果的时间](#agent-cycle-timing)
            - [如何为发生变更的组件选择测试](#agent-affected-tests)
            - [为什么容器镜像反复构建，依赖项反复下载？](#agent-cycle-cache)
            - [如何在本地、CI 和预发布环境中测试系统](#agent-test-environments)
            - [如何把增量改动部署到虚拟机上测试](#agent-stage-delivery)
            - [如何利用项目的 harness 加快检查](#agent-cycle-harness)

        !!! topic-category "词元、上下文与上下文压缩"
            - [智能体如何使用词元和上下文空间](#agent-context)
            - [何时压缩对话上下文（compact），何时开始新对话](#agent-compact)
            - [压缩前要保存什么，压缩后要核对什么](#agent-compact-check)

        !!! topic-category "工具、权限与故障"
            - [智能体可以执行哪些操作](#agent-action-permissions)
            - [外部服务如何识别调用方](#agent-tool-identity)
            - [练习 比较两种供智能体使用的订单查询工具](#agent-tool-evals)
            - [连接中断后如何查明操作结果](#agent-recovery)

        !!! topic-category "协作与任务交接"
            - [为什么多个智能体修改系统的速度会超过你理解系统的速度](#agent-review-capacity)
            - [如何把一个调查问题交给子智能体](#agent-delegate-research)
            - [智能体无法使用时如何继续工作](#agent-execution)
            - [每次智能体会话保留一份 Markdown 工作日志](#agent-work-journal)
            - [如何根据上次会话的日志恢复工作](#agent-resume-journal)
            - [没有智能体和聊天记录时如何独立继续工作](#agent-human-handoff)

        !!! topic-category "更换模型与智能体客户端"
            - [如何避免依赖特定模型或智能体客户端](#agent-portability)
            - [如何把智能体客户端的设置移入代码仓库](#agent-portable-workflow)
            - [如何试用新模型并为切回原模型做好准备](#agent-switch-trial)

        !!! topic-category "团队中的 AI 协作"
            - [如何在团队中组织 AI 辅助开发](#agent-team-policy)
            - [如何约定适用的任务、可用的数据和工具](#agent-team-data)
            - [智能体既写代码又做评审，谁来承担责任？](#agent-team-ownership)
            - [如何估算使用智能体时的交付周期并验证估算结果](#agent-team-deadlines)

    !!! topic-column ""
        !!! topic-category "测试覆盖率与智能体自主执行任务"
            - [如何用测试覆盖率提升代码质量](#agent-coverage)
            - [如何阅读行覆盖率与分支覆盖率报告](#agent-coverage-report)
            - [如何发现 coverage.py 报告 100% 覆盖率却未检出的缺陷](#agent-coverage-lab)
            - [如何设定覆盖率目标并评估新增测试的价值](#agent-coverage-target)
            - [何时适合让智能体长时间自主执行任务](#agent-autonomy)
            - [哪些任务可以由智能体在无人持续监督的情况下完成？](#agent-autonomy-fit)
            - [如何让智能体将测试覆盖率提高到目标值](#agent-autonomy-coverage)
            - [如何设定时间上限并恢复中断的任务](#agent-autonomy-run)

        !!! topic-category "调试、测试、验收与评审"
            - [智能体反复修改代码却没能修好问题，怎么办？](#agent-debug-hypotheses)
            - [如何从用户的角度进行验收测试](#agent-acceptance)
            - [验收测试能否发现订单查询中的缺陷？](#agent-independent-verification)
            - [智能体写的测试真能发现缺陷吗？](#agent-test-audit)
            - [如何根据风险安排独立代码评审](#agent-cross-review)
            - [智能体写的每一行代码都要读吗？](#agent-review-depth)
            - [如何验证自己是否理解了智能体的修复方案](#agent-review-prediction)

        !!! topic-category "图形用户界面（UI）与组件库"
            - [智能体辅助开发中如何保持图形用户界面（UI）的一致性](#agent-ui-consistency)
            - [为什么有了 UI 组件库，对话框风格仍然不统一？](#agent-ui-composition)
            - [如何让智能体创建符合应用风格的对话框](#agent-ui-brief)
            - [如何与智能体一起检查对话框的外观](#agent-ui-review)
            - [视觉回归测试如何使用基准截图](#agent-ui-golden)
            - [何时扩展 UI 组件库，如何检查应用的各个界面](#agent-ui-audit)

        !!! topic-category "增量开发与稳定性验证"
            - [如何跨多个智能体会话开发一项功能](#agent-multi-session)
            - [何时开始下一轮增量开发，何时停下来](#agent-entropy-routine)
            - [何时应暂停开发以弄清系统发生了哪些变化](#agent-pause)
            - [何时放慢开发节奏，如何恢复新功能开发](#agent-development-pace)
            - [即使交付时间紧迫，也必须满足哪些发布条件？](#agent-quality-gates)

        !!! topic-category "怎样才算足够好，何时应该停手"
            - [做到什么程度就够了？判断何时停止优化功能](#agent-good-enough)
            - [为什么“再改进一下”可能变成永无止境的任务](#agent-improvement-loop)
            - [如何根据实际运行条件确定功能需求](#agent-real-constraints)
            - [完成标准、KISS 与 YAGNI](#agent-done-criteria)
            - [边际收益递减，再迭代一次能带来什么？](#agent-diminishing-returns)
            - [智能体提出的哪些建议值得采纳？](#agent-improvement-triage)
            - [如何设定迭代预算并让智能体及时停手](#agent-iteration-budget)
            - [如何在 AGENTS.md 和任务说明中写清停止条件](#agent-good-enough-rules)

        !!! topic-category "保持对系统的理解"
            - [智能体快速修改系统时，如何跟上系统的变化](#agent-system-understanding)
            - [几次修改为何就能让架构变得难以理解](#agent-system-drift)
            - [如何判断自己是否已经跟不上项目的增长](#agent-understanding-signals)
            - [如何维护系统组件关系图和架构决策记录](#agent-architecture-map)
            - [如何让智能体协助盘点项目](#agent-system-inventory)
            - [如何重新读懂规模不断扩大的系统](#agent-rebuild-understanding)

        !!! topic-category "冗余代码与重构"
            - [如何控制代码库的熵增](#agent-code-entropy)
            - [如何识别不必要的复杂性](#agent-complexity)
            - [如何识别冗余代码并避免合并不同的业务规则](#agent-growth-duplicates)
            - [删除前如何确认代码已不再使用](#agent-dead-code)
            - [何时重构，何时继续开发功能](#agent-growth-timing)
            - [如何用 Git 历史找出修改成本高的代码](#agent-growth-history)
            - [如何判断重构是否值得](#agent-growth-lab)

        !!! topic-category "代码库增长与架构演进"
            - [如何与智能体一起维护从一万行增长到一百万行的代码库](#agent-codebase-growth)
            - [如何拆分模块并管理依赖关系](#agent-growth-boundaries)
            - [如何区分向后兼容需求和原型遗留代码](#agent-growth-legacy)
            - [如何协调多个团队迁移数据格式](#agent-growth-migration)
            - [如何通过项目检查落实架构决策](#agent-growth-checks)

        !!! topic-category "独立学习与工作"
            - [与智能体协作时如何保持工程能力](#agent-engineering-control)
            - [如何读懂陌生代码](#agent-trace-behavior)
            - [如何预测事件顺序变化时系统的行为](#agent-prediction-lab)
            - [如何借助智能体提升工程能力](#agent-learning)
            - [何时让智能体给出实现，何时只要提示](#agent-learning-roles)
            - [如何让智能体评审自己的解决方案](#agent-reverse-review)
            - [如何保持独立阅读技术文档的能力](#agent-reading-docs)
            - [如何把智能体的错误变成练习题](#agent-learning-lab)

        !!! topic-category "导师指导与职业成长"
            - [AI 时代，如何培养能独当一面的工程师](#agent-mentoring)
            - [导师如何设计任务并逐步减少指导](#agent-mentoring-steps)
            - [如何检验新技能能否用于其他任务](#agent-mentoring-assessment)
            - [AI 时代，工程师的专业价值何在？](#agent-professional-value)
            - [哪些决定仍应由工程师来做？](#agent-value-decisions)
            - [如何展示自己的贡献并选择成长方向](#agent-value-evidence)

[当智能体负责编写代码时，工程师要对什么负责？](#book-conclusion)

---
