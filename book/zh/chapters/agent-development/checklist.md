# 高效开展智能体辅助开发的核对清单 {#agent-practice-checklist}

!!! principle "工程原则"
    仓库的 `AGENTS.md` 里可能写满了合理的规则，团队却从没照着做过。**请用最近完成的一项任务来评估每项实践。** 找出能够说明团队确实采用过这条规则的命令、结果记录或评审意见。

从刚完成的一项任务开始，逐项检查自己是否采用了下列做法。可以从执行过的命令、代码改动或检查记录中寻找依据。选择“经常使用”之前，再回顾几项同样适合这种做法的近期任务。每项可以选择<span data-rating="regular">经常使用</span>、<span data-rating="sometimes">偶尔使用</span>、<span data-rating="next">值得采用</span>或<span data-rating="unneeded">暂时不需要</span>。

| 我可以结合自己的任务检查什么？ | 相关阅读 | 自我评价 |
| --- | --- | --- |
| **选择开发方法。**{data-practice="agent-method-fit"} 我把需求与自己提出的实现方案分开了。对于已知缺陷，我有能复现问题的例子。对于有争议的设计，我能指出哪项检查支持或推翻了我的假设。如果新功能需要确认，我和相关人员商定预期行为，在 `md_specs/` 的 Markdown 规格说明中记录下来，并附上验证示例。 | [选择方法](#agent-method-fit) · [示例规范](#agent-spec-example) · [验证你的设计决策](#agent-design-decision) | |
| **开始与智能体协作。**{data-practice="agent-repo-instructions"} 新接手的智能体在 `AGENTS.md` 中找到了项目规则，并根据入门说明（例如 `S.md`）确定了先读哪些文件。我无须复述之前的对话就能分配任务。 | [项目规则](#agent-repo-instructions) · [启动说明](#agent-session-warmup) | |
| **环境与权限。**{data-practice="agent-harness-design"} 我知道智能体可以运行哪条命令来验证改动，也知道它能读取哪些数据。例如，排查 CI 故障时，我允许它查看特定项目的日志。是否重新构建需要另行决定。 | [项目环境](#agent-harness-design) · [允许的操作](#agent-action-permissions) | |
| **上下文的使用。**{data-practice="agent-context-window"} 我能指出修复问题需要查看哪些文件和日志行。在后续请求中，我给智能体提供相关片段和完整日志的路径。压缩上下文后，我会对照任务约束和之前的检查结果核对智能体的计划。 | [选择纳入上下文的词元](#agent-context-window) · [总词元使用量](#agent-context-cost) · [何时压缩对话内容](#agent-compact) | |
| **验收。**{data-practice="agent-order-criteria"} 我按用户实际操作的方式验证了结果。如果任务是修复缺陷，我有一项在修复前失败、修复后通过的测试。 | [从用户的视角测试](#agent-order-criteria) · [测试两个版本](#agent-independent-verification) · [审查智能体的测试](#agent-test-audit) | |
| **任务交接。**{data-practice="agent-work-journal"} 如果智能体用完额度，另一个智能体可以在 `md_protocols/` 的 Markdown 日志中找到确切的代码版本、最后执行的命令、结果和下一步。记录的信息足以重复检查。若创建请求中断，应用可以用预先保存的键向服务核实操作结果。 | [智能体会话日志](#agent-work-journal) · [继续工作](#agent-resume-journal) | |
| **独立评审。**{data-practice="agent-review-input"} 对于风险较高的改动，独立的评审智能体调查了可能触发故障的条件（例如 API 翻页时漏掉一行记录），并在 `md_reviews/` 中保存了 Markdown 报告。我能根据报告复现问题并验证修复结果。 | [向智能体进行说明](#agent-review-input) · [在查找函数中发现两个错误](#agent-review-example) | |
| **重复实现。**{data-practice="agent-entropy-routine"} 我查清了修改的规则（例如附件大小上限）在哪些地方实现。重构后，我能指出哪些内容只需改一处、哪些模块之间的差异仍然存在。如果合并了一次性脚本，我能证明新的测试套件仍然覆盖原来的全部用例。 | [查找重复实现](#agent-entropy-signals) · [把临时脚本整合为 harness](#agent-harness-growth) · [检查模块边界](#agent-growth-checks) | |
| **是否可以开始下一轮增量开发。**{data-practice="agent-increment-readiness"} 我从输入到结果验证了新场景，重新运行了之前的检查，并确认数据仍由约定的模块处理。例如，即使浏览器里的表单已经检查过文件大小，上传服务仍会逐个检查文件大小。 | [何时停止](#agent-entropy-routine) · [发现验收测试中的漏洞](#agent-independent-verification) | |
| **可重复执行的流程。**{data-practice="agent-skill-authoring"} 有一项检查以前每次都要重新说明，我把它写成了 `SKILL.md` 中的技能。在没有旧聊天记录的新会话中，智能体找到了说明，执行了检查并得到了预期结果。 | [编写技能](#agent-skill-authoring) · [衡量其效益](#agent-workflow-eval) | |

**验收重大改动前，试试自己能否用自己的话回答这些问题。**

- 这次改动解决了用户的什么问题？[我们考虑过哪些更简单的方案](#agent-complexity)？
- 程序在什么地方[做出关键判断](#agent-trace-behavior)？哪些客户端依赖这一判断？
- 如果我在评审中提过这个问题，[下一个智能体该去哪里找合适的示例，又该怎样验证这条规则](#agent-rule-adoption)？
- 这次新建的对话框采用了[组件库中的哪种设计模式](#agent-ui-brief)？我们比较过初始、加载中和输入错误这三种状态吗？除了核对截图，我们还验证了哪些[用户操作](#agent-ui-review)？
- [换一组数据](#agent-review-prediction)会怎样？什么结果能推翻我的预测？
- 同事怎样才能[在没有智能体的情况下复现问题](#agent-human-handoff)？他需要从仓库中找到什么？
- 多久才能拿到[第一个有用的测试结果](#agent-cycle-timing)？全套测试覆盖了哪些情况？[预发布环境实际运行的是哪个版本](#agent-stage-delivery)？
- [为提高覆盖率而新增的测试](#agent-coverage-target)能发现什么缺陷？如果故意在程序副本中引入这个缺陷，会发生什么？
- [任务中断后](#agent-autonomy-run)能保留哪些成果？在什么条件下，智能体会停下来把决定交给我？
- 我们用候选发布版本复现了[文档中的哪些示例](#agent-docs)？
- 哪个组件现在保存了[自己的数据副本](#agent-architecture-map)？用户下次修改数据时，副本会如何更新？
- 再改一次能带来什么收益？[智能体应该在什么时候停下来](#agent-iteration-budget)？
- 这次改动的哪些部分我[仔细读过](#agent-review-depth)？哪些部分我重新执行了生成流程并验证了实际行为？
- [谁决定是否发布](#agent-team-ownership)？哪些其他操作需要单独批准？
- 哪个[尚未验证的假设可能阻碍下一项任务](#agent-pause)？我们怎么验证它？

为下一项任务选一项改进，目标是避免一次具体的延误或错误。假设你用完了 Codex 的额度，换到 Claude Code 后又花了半小时重复调查。那就从改进交接日志开始。下次交接时，看看新智能体能否一次就复现日志中最后一项检查。

再分别想想，[你现在能独立做出什么决定](#agent-independence)？[同事能利用你留在项目中的成果完成什么工作](#agent-value-evidence)？

!!! result-check "如何验证结果"
    下次遇到类似任务时再评估一次。比较开发者需要纠正智能体方向的次数，以及团队在验收前发现了哪些问题。
