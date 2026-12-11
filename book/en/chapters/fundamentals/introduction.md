# How to use this book {#-}

This book is for engineers who read code and work with tests. Pick a task below and follow the links across its row.

| What you want to do | A path through the book |
| --- | --- |
| Give a model a task and check its answer | [Define success](#task-acceptance), learn [what fits in the context window](#11-context-window), then [compare two prompts on the same inputs](#eval-paired-holdout). If you need facts from documents, [verify a citation](#rag-evidence). |
| Control generation | Learn [how a token is chosen](#greedy-sampling), [what temperature changes](#21-temperature), and [when generation stops](#6). Use a JSON example to see [what a grammar guarantees](#11-temperature00-top_k1-grammar). |
| Choose how to phrase a prompt | See [when a rule belongs in ordinary code](#1-llm), examine [an experiment that reorders prompt blocks](#2), and try the [template](#11_1) and [checklist](#14-). |
| Ask an agent to fix a bug | [Fix the lookup for order A-17](#agent-loop), [write down the requirements](#agent-spec-example), [run the tests](#agent-script-parity), [check the acceptance tests themselves](#agent-independent-verification), and [hand off the work using a log](#agent-work-journal). |

For example, a shop assistant should ask for the order number if the customer leaves it out. To choose how to phrase that instruction, give both prompts the same customer messages, some with an order number and some without. Mark in advance which messages need a follow-up question. If the software shows an order status from the wrong store, start by repeating the lookup from the complaint and comparing the result with the selected store’s record.

Follow the deeper sections when you have a specific question, such as [how to estimate uncertainty in a result](#eval-statistics) or [how to recover when a service response goes missing](#agent-recovery). For a definition or parameter, use the [concept map](#vi) or the [decoding reference](#appendix-a).

Phrases such as “the model knows” or “the model chooses” describe observable behavior for a particular input. The prompt experiments retain the instructions used in the original comparisons. Translating a prompt changes the experiment. If your working interface is in Russian, for example, repeat the comparison with Russian instructions on the same records.
