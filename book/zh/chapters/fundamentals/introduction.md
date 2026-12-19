# 写代码越来越快，我们还能理解自己写的系统吗？ {#- data-toc-label="如何阅读本书"}

“如果每一行代码都自己写，我怎么跟得上已经在用 AI 的同事？可要是把越来越多的工作交给智能体，**我又靠什么积累经验？**”

你有没有花一整天排查一个只需改一行代码就能修好的问题？假设你正在追查一个故障。用户每次保存个人资料，界面语言就会恢复默认设置。一天过去，你弄清了请求如何依次经过三个服务，用户的语言偏好在哪一步丢失，以及为什么三个服务都报告操作成功。

现在想象一下，AI 智能体只花了一分钟就找到了问题并修好了它。你刚开始一天的工作，就可以关闭这张工单了。省下了多少时间很容易算清，错过了什么却很难说。

**开发软件的过程会带来两种变化。软件本身在变，你对它如何运作的理解也在变。** 前一种变化可以在 Git 历史里看到。后一种也许要过一个月才显出价值。同事随口提到，用户设置的时区总是丢失，你马上就知道该从哪里查起。

刚入行时，你可能担心[简单的任务正在消失](#agent-mentoring)。恰恰是在做这些任务的过程中，你第一次学会了自己拿主意。经验丰富的工程师可能有另一层顾虑。有了智能体，团队一周改动的代码已经多到自己读不完。万一半夜接到故障电话，自己还能让系统恢复运行吗？

**省下来的时间，最后归谁了？** 如果每关掉一张工单，马上就有下一张补上，你能用来思考的时间可能反而更少。你也可以留出一部分时间做个实验，[请智能体当你的导师](#agent-learning-roles)。

> 请告诉我怎样在修复前的版本上复现界面语言被重置的问题。先别说原因。我想自己推测三个服务分别收到了什么数据，又传出了什么。然后请帮我逐一验证这些推测。

有些工作值得留给自己做，还有一个原因。猜错了好几次之后，突然想明白问题出在哪儿。也许你喜欢编程，恰恰是因为这样的瞬间。

决定把哪些工作交给智能体时，我们通常先看它今天能做什么。还有一个问题值得问自己。**一年后，我希望自己具备哪些能力？为了练出这些能力，今天的任务中哪一部分应该由我亲手完成？**

**如何阅读本书**

前三部分介绍语言模型如何生成回答，为什么调整指令顺序可能改变结果，以及怎样判断新提示词是否更好。

第四部分介绍如何用智能体开发软件。我们从一个应用反复重置菜单语言的问题入手，看看[编程智能体如何工作，工程师能控制哪些环节](#agent-development)。如果你已经在用智能体写代码，可以了解[智能体写的测试可能漏掉哪些缺陷](#agent-test-audit)，以及[项目不断扩大时如何保持对系统的理解](#agent-system-understanding)。

**第一次接触机器学习？** 可以先看五个短例子。只要能看懂表格和 JSON 就够了，所需数据都在书里。先试着预测结果，再对照讲解。

1. [为四条评论标注情感倾向](#task-acceptance)。哪些话表达了评论者本人对商品的看法？
2. [用 100 张客服工单比较两个提示词](#eval-paired-holdout)。新提示词纠正了多少错误？又引入了多少新错误？
3. [找出文档 P2 中没有传给模型的那段内容](#rag-evidence)。为什么引文准确，回答却错了？
4. [跟踪一个词元的选择过程](#greedy-sampling)。模型在什么情况下会选中概率排第二的词元？
5. [分析一段被截断的 JSON 回答](#11-temperature00-top_k1-grammar)。为什么开头符合语法也无法保证回答完整？

标为**必修课程**的章节组成了主线。读完五个例子后，可以从[模型的工作原理](#i)开始。点击“继续必修课程”即可跳过选读章节。**进阶阅读**可以留到第二遍，**参考资料**可以随用随查。进度条显示全书已完成的主题数。

**需要预留多少时间？** 读完必修课程并完成知识检查，预计需要 17-30 小时。通读全书，包括进阶阅读和参考资料，约需 22-38 小时。动手练习另需 4-8 小时。这些估算以俄文版为依据，考虑了阅读正文、表格和代码、答题及回读的时间。安装软件和下载模型需要另留时间。

**已经有具体任务了？** 可以从下表中选择合适的阅读路线。

| 你想做什么 | 从哪里开始，接着读什么 |
| --- | --- |
| 给模型布置任务并验证回答 | [明确正确回答的标准](#task-acceptance)，[检查请求能否放入上下文窗口](#11-context-window)，再[用同一批数据比较两个提示词](#eval-paired-holdout)。如果回答需要依据文档，还要[对照原文核实引文](#rag-evidence)。 |
| 控制文本生成过程 | 了解[解码器如何选择词元](#greedy-sampling)、[温度会改变什么](#21-temperature)以及[生成何时停止](#6)。用 JSON 示例[检验语法约束能保证什么](#11-temperature00-top_k1-grammar)。 |
| 决定提示词该怎么写 | 判断[是否应该用代码执行规则](#1-llm)，[比较提示词各部分的两种排列顺序](#2)，再试用[分类模板](#11_1)和[提示词核对清单](#14-)。 |
| 决定委派哪些工作并评审智能体提出的改动 | [检查任务描述](#agent-spec-challenge)，[明确谁来做哪些决定](#agent-delegation-scope)，再[跟踪数据流向](#agent-trace-behavior)。试着[预测修复会产生哪些影响](#agent-review-prediction)。 |
| 当智能体提出异议时，判断是否应坚持自己的方案 | [区分要求与假设](#agent-design-brief)，考虑[指定实现方式可能带来的影响](#agent-design-pressure)，再[验证双方的理由](#agent-design-evidence)。 |
| 使用 AI 时保持独立解决问题的能力 | 明确[哪些决定需要自己参与](#agent-skill-priorities)，找出[哪一步需要提示](#agent-independence)，再[选一项练习](#agent-skill-practice)。 |
| 把智能体当作导师 | [为智能体选择角色](#agent-learning-roles)，[请它评审你的方案](#agent-reverse-review)，再[换一道题检验自己的能力](#agent-learning-lab)。 |
| 培养能独立工作的工程师 | [选择任务并决定提供多少帮助](#agent-mentoring-steps)。请开发者[自己阅读方法的接口约定](#agent-reading-docs)，过一段时间再[检查能否独立运用所学技能](#agent-mentoring-assessment)。 |
| 整理项目结构，方便智能体参与开发 | 查看[项目目录结构](#agent-project-records)。写清[`AGENTS.md` 中的规则](#agent-repo-instructions)，在 [`S.md` 中说明阅读代码的顺序](#agent-session-warmup)。 |
| 把已有的优秀实现提炼成可复用的规则 | 让智能体[比较多个示例](#agent-rule-examples)，[区分现行约定与历史遗留的特例](#agent-rule-exceptions)，再[在新会话中验证规则](#agent-rule-adoption)。 |
| 给应用的图形用户界面（UI）添加对话框 | [比较两种布局](#agent-ui-composition)，[指定要使用的 UI 组件](#agent-ui-brief)，再[查看实际效果](#agent-ui-review)。最后[保存基准截图](#agent-ui-golden)。 |
| 找出项目中与设计系统不一致的界面 | [请智能体检查各个界面](#agent-ui-audit)，找出共用组件尚未涵盖的状态，修复后[验证对话框的行为](#agent-ui-review)。 |
| 让项目文档与实现保持同步 | 决定[何时更新规格说明和操作指南](#agent-docs-timing)，[把验证步骤写进项目规则](#agent-docs-rules)，再[查找 Markdown 文件中的矛盾](#agent-docs-audit)。 |
| 配置并验证智能体的工作环境（harness） | 准备[测试数据和命令](#agent-harness)，[限制智能体的权限](#agent-action-permissions)，了解[如何排查检查任务无法启动的原因](#agent-harness-levels)。 |
| 把智能体的临时脚本整合为项目专用的 harness | [找出常用操作](#agent-harness-growth)，[串联 API 检查和界面检查](#agent-harness-interfaces)，再[测量节省了多少词元](#agent-harness-cost)。 |
| 缩短每次修改后等待验证结果的时间 | [测量各阶段的耗时](#agent-cycle-timing)，[选择受影响组件的测试](#agent-affected-tests)，[查找重复执行的步骤](#agent-cycle-cache)，再[将快速检查集成到 harness 中](#agent-cycle-harness)。 |
| 在本地、CI 和预发布环境中测试同一版本 | [准备共用数据和测试场景](#agent-test-environments)，[把测过的镜像部署到虚拟机](#agent-stage-delivery)，再确认处理请求的是哪个版本。 |
| 让智能体长时间自主执行任务 | [选择合适的任务](#agent-autonomy-fit)，[设定可以验证的目标](#agent-autonomy-coverage)，再[限定运行时间和权限](#agent-autonomy-run)。 |
| 与智能体继续一段很长的对话 | [判断是否需要压缩上下文](#agent-compact)，再[检查智能体是否仍然记得各项约束](#agent-compact-check)。 |
| 练习与智能体一起修复缺陷 | [复现订单 A-17 的查询错误](#agent-first-observation)，[记录需求](#agent-spec-example)，再[将检查自动化](#agent-script-parity)。 |
| 分多次交付一项功能 | [选择一个使用场景](#agent-feature-milestones)，[从用户角度验证结果](#agent-order-criteria)，再决定[是否开始下一轮增量开发](#agent-entropy-routine)。 |
| 跟上智能体快速修改系统的节奏 | [对比几次改动](#agent-system-understanding)，[更新组件关系图](#agent-architecture-map)，与[智能体一起盘点项目](#agent-system-inventory)。决定[何时恢复新功能开发](#agent-development-pace)。 |
| 判断一项功能何时已经足够好 | [写清完成标准](#agent-done-criteria)，[权衡再迭代一次的收益](#agent-diminishing-returns)，[限制尝试次数](#agent-iteration-budget)。把[停止条件写进 AGENTS.md](#agent-good-enough-rules)。 |
| 稳定本轮改动，保持架构一致 | [找出同一规则的重复实现](#agent-entropy-signals)，[对比评审意见](#agent-review-example)，再[验证重构是否保留了原有行为](#agent-entropy-refactor)。 |
| 为不断扩大的项目开发下一项功能做准备 | [决定何时调整代码结构](#agent-growth-timing)，[划分模块边界](#agent-growth-boundaries)，[评估重构是否值得](#agent-growth-lab)。如果组件由不同团队发布，还要[规划分阶段迁移](#agent-growth-migration)。 |
| 判断哪些改动可以推迟 | [判断复杂性是否合理](#agent-complexity)，[明确对现有客户端的兼容承诺](#agent-growth-legacy)，再[设定恢复开发的条件](#agent-pause)。 |
| 评估智能体给团队带来的价值 | [计算从分配任务到验收的投入](#agent-team-effort)，检查[同事能否在没有聊天记录的情况下接手](#agent-human-handoff)。 |
| 组织团队使用 AI | [明确允许使用的数据和工具](#agent-team-data)，[分配责任](#agent-team-ownership)，再[将验证时间计入估算](#agent-team-deadlines)。 |
| 说明自己对项目的贡献 | [比较用户提出的请求和背后的目标](#agent-value-decisions)，再[验证你的决定带来了什么改变](#agent-value-evidence)。 |
| 用回归测试防止修好的问题重现 | [在代码副本中引入一个已知缺陷](#agent-independent-verification)，[补上缺失的测试](#agent-regression-suite)，再[核对测试的预期结果从何而来](#agent-verifier-audit)。 |
| 评审智能体编写的测试 | [找出漏掉缺陷的检查](#agent-test-audit)，查看智能体改动了哪些测试代码。 |
| 用有效的测试提高覆盖率 | [阅读覆盖率报告](#agent-coverage-report)，[找出覆盖率已达 100% 却仍然存在的缺陷](#agent-coverage-lab)，再[为项目设定目标](#agent-coverage-target)。 |
| 组织独立评审 | [选定评审角度，让智能体检查同一版本](#agent-review-input)，[对照同一个例子比较评审发现](#agent-review-example)，再[在合并前验证修复结果](#agent-review-decision)。 |
| 评审智能体提交的大规模改动 | [判断哪些代码需要逐行细读](#agent-review-depth)，用[新用例验证自己的预测](#agent-review-prediction)。 |
| 在新会话中恢复工作 | [保存智能体的工作日志](#agent-work-journal)，[重复日志中最后一次检查](#agent-resume-journal)，再[回到功能开发计划](#agent-next-milestone)。 |
| 更换模型或智能体客户端 | [把客户端中的检查迁入项目](#agent-portable-workflow)，[测试替代方案并准备回退](#agent-switch-trial)。 |

遇到陌生的术语，可以打开[概念关系图](#vi)。点击术语即可跳到相应的讲解。需要查询单个生成参数时，请查阅[解码参数速查表](#appendix-a)。

做订单 A-17 的查询练习需要 Python 3 和一个空目录。做[提示词顺序实验](#prompt-order-reproduction)时，可以先在没有模型的情况下准备数据，再启动本地模型服务。

书中所说的“模型知道”“模型选择”，都是在描述给定输入下可以观察到的行为。提示词实验保留原始英文指令。翻译指令就改变了实验条件。如果你的应用使用其他语言，请用那种语言和相同的数据重新比较。
