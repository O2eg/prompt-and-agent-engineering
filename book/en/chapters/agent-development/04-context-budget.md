# Budgeting tokens and context space {#agent-context}

To reproduce the South operator’s complaint, a colleague needs some task context. Start with the lookup function, its caller, and the two A-17 rows in the test data. Loading the entire support history costs much more. Before opening the next file, ask what decision its contents will help you make.

## The budget for one call {#agent-context-window}

Instructions, tool descriptions, history, code, and tool results can all take up context space. Leave room for output too. Suppose our model has a shared 16,384-token window and our application sends the entire accumulated history without automatically shortening it.

| What uses space | Tokens |
| --- | ---: |
| Instructions and tool descriptions | 1,600 |
| Current task history | 2,400 |
| Source excerpts and results already selected | 4,000 |
| Reserved for the answer | 2,048 |
| **Remaining for new input** | **6,336** |

A 9,000-token log won’t fit in the remaining space. Keep the whole log in a file and give the agent the command, exit code, and lines around the first meaningful error. Include the path so it can read further. In practice, the *chat template* adds tokens of its own. Use the formatted input length and the chosen API’s limits. A model may have a separate output limit, and reasoning tokens may use part of the budget. [Context window](#11-context-window) · [Reasoning budget](#51-thinking-budget)

!!! analogy "Everyday analogy"
    **A workbench with limited space.** To repair a hinge, put the cabinet door, a screwdriver, and the relevant instruction page on the bench. If the door hangs crooked, you may need the drawing of the entire cabinet. Keep the drawer of drawings within reach. A path to the full log serves the same purpose alongside a short excerpt.

## The budget for the whole task {#agent-context-cost}

The context window limits one call. Total usage grows with every call, including retries and parallel agents. Three attempts that each use 1,900 input and 300 output tokens consume 6,600 tokens. One prepared attempt with 3,600 input and 800 output tokens uses 4,400. These counts describe the work. Calculate monetary cost separately using the input, output, and cached-input rates. A cache hit can speed up processing a repeated prefix, but the prefix still occupies context space. [Token economics](#56-token-economics) · [Prompt caching](#37-prompt-caching)

Search for the function by name and read it alongside its caller. In our prototype, see which store `main` passes to `find_status`, then check what the lookup compares it with. At the end of the first stage, distinguish established facts from the open question in your note for the next session.

```text
Given: north and south have different orders numbered A-17.
Verified: the south operator gets “Ready for pickup,” expected “Shipped.”
Source: orders.py, the sample records and the call to find_status.
Next step: check whether find_status compares the store code.
```

Save the working revision and the full log path. When comparing ways to complete the same task, count tokens through to an accepted result, including retries. [Handing over work with a log](#agent-handoff)
