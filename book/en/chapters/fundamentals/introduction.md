# How to use this book {#-}

This book is for engineers who read code and work with tests. Pick a task below and follow the links across its row.

| What you want to do | A path through the book |
| --- | --- |
| Give a model a task and check its answer | [Define success](#task-acceptance), learn [what fits in the context window](#11-context-window), then [compare two prompts on the same inputs](#eval-paired-holdout). If you need facts from documents, [verify a citation](#rag-evidence). |
| Control generation | Learn [how a token is chosen](#greedy-sampling), [what temperature changes](#21-temperature), and [when generation stops](#6). Use a JSON example to see [what a grammar guarantees](#11-temperature00-top_k1-grammar). |
| Choose how to phrase a prompt | See [when a rule belongs in ordinary code](#1-llm), examine [an experiment that reorders prompt blocks](#2), and try the [template](#11_1) and [checklist](#14-). |
| Ask an agent to fix a bug | [Fix the lookup for order A-17](#agent-loop), [write down the requirements](#agent-spec-example), [run the tests](#agent-script-parity), [check the acceptance tests themselves](#agent-independent-verification), and [hand off the work using a log](#agent-work-journal). |

If you come across an unfamiliar term, open the [concept map](#vi). It links each term to the section that explains it. To look up a particular generation setting, use the [decoding reference](#appendix-a).

Turn to the deeper sections when a specific question comes up, such as [how to estimate uncertainty in a result](#eval-statistics) or [how to recover when a service response goes missing](#agent-recovery).

Phrases such as “the model knows” or “the model chooses” describe observable behavior for a particular input. The prompt experiments retain the instructions used in the original comparisons. Translating a prompt changes the experiment. If your working interface is in Russian, for example, repeat the comparison with Russian instructions on the same records.
