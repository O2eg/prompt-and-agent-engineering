# How an agent uses tokens and context space {#agent-context}

!!! principle "Engineering principle"
    Pasting a full test log into a model request can crowd the relevant code and requirements out of the context window. **Give the agent the command, the lines around the first failure and the path to the complete log.** That’s enough to start investigating. The agent can read more of the file if necessary.

Suppose a mobile application build starts failing in CI after a compiler upgrade. The log contains thousands of lines. The last hundred report that dependent stages were canceled. If you send the agent only the end of the log, it sees the consequences of the error. If you send the whole file, you may fill most of the context window before the agent even examines the relevant module.

Give the agent a command to execute, the version of the compiler, the first relevant piece of error information, and the path to the complete log file. Also, specify which versions of the build process were still carried out. The subsequent context depends on the hypothesis. For incompatible dependencies, files with the versions of the packages are needed. For errors in the generated code, it’s useful to see the input scheme and the command used for generation.

!!! distinction "Commonly confused terms"
    - **Context window size** limits the information available in one model call. Compare it with current input size plus room for the answer.
    - **Token usage per task** adds up across calls. An agent sending the same log five times can stay within the window every time while driving up costs.

## Budgeting tokens for a single model call {#agent-context-window}

The agent client assembles a new input for every model call. Instructions, tool descriptions, conversation history, source files and tool results can all occupy space in the model’s context window. Leave room for the response as well. In this example, the model has a shared window of 16,384 tokens and the client sends the full history without automatically shortening it.

| What takes up space | Tokens |
| --- | ---: |
| Instructions and tool descriptions | 1 600 |
| Current conversation history | 2 400 |
| Selected source files and results | 4 000 |
| Space reserved for the response | 2 048 |
| **Space left for new input** | **6 336** |

A 9,000-token log won’t fit in the remaining space. Save the full output in `md_protocols/artifacts/build-42.log`. In the Markdown log, record the command, the exit code, a few lines around the first error and a relative link to the `.log` file. The agent can locate the first error and read just that range of lines. In practice, the *chat template* also takes up space. Count the input with that formatting included and check the API limits. The model may have a separate output limit, and reasoning tokens may use part of the budget. [Context window](#11-context-window) · [Reasoning budget](#51-thinking-budget)

!!! result-check "How to verify the result"
    Multiply the length of the request to the model by the reserve. Compare this sum with the context window size. Then open the reference from the agent’s working log and find the first error that the agent reported in the full log.

## Counting tokens across an entire agent task {#agent-context-cost}

!!! principle "Engineering principle"
    A short answer may require dozens of expensive attempts. **Summarize the input and output tokens for all model calls, from the moment a task is assigned until the acceptance of the result, including calls to other agents.** This way, two approaches can be compared even when there are different numbers of attempts.

The context window limits a single call. Total usage grows with every call, including retries and calls from parallel agents. Suppose three attempts each use 1,900 input and 300 output tokens. That adds up to 6,600 tokens. A single well-prepared attempt with 3,600 input and 800 output tokens uses 4,400. These counts measure the amount of work. To calculate cost, apply the separate rates for input, output and cached input. A cache hit can speed up processing of a repeated prefix, but that prefix still occupies space in the window. [Token economics](#56-token-economics) · [Prompt caching](#37-prompt-caching)

**How to work with a large repository.** First, determine where the desired operation starts and which module produces the observed result. Then open the function that is being called, its implementation, and the nearest test. Continue searching when specific questions arise (for example, where the value of the parameter comes from when running in CI). A reference to the directory and an explanation of its role are sometimes more useful than a long list of details.

If the research is divided among different agents, then each agent should be given the overall criteria and the corresponding code sections. One agent might have questions regarding compiler modifications, while another agent might have questions regarding model generators. In the main dialog box, you should include the results that confirm the lines in the logs and the paths to the source code. Transferring the complete histories of both dialogues will once again take up a significant portion of the window space.

**How to avoid repetitive work.** If the agent has to find the build command again in each conversation, specify it in the project’s rules. If it has to write scripts to analyze the log every time, add a command to harness that displays the first error and the path to the complete log. Compare the costs before and after making these changes on tasks with the same acceptance criteria.

!!! result-check "How to verify the result"
    According to the statistics for model calls, check the total number of tokens used for a given task. If an agent sends one file three times, consider all three transmissions. If cached tokens are already included in the total input, subtract them from the calculated total input. For each category of input and output, use your own service’s tariff.

## When to compact a conversation and when to start a new one {#agent-compact data-edition-fallback="agent-context-window"}

!!! principle "Engineering principle"
    **Estimate how much room the next step will need and which parts of the conversation still matter.** A good time to compact is at the end of a stage, when you can summarize the findings in a few lines and the next step will bring in a lot of new code or test output.

In agents that support the command `/compact`, this command is entered in the dialog with the agent. The client compresses the history for subsequent model calls, while preserving the essential information about the current task. In some clients, this happens automatically as the window is filled with data. The exact content of the saved history depends on the client. Important restrictions should be noted in the project file in advance.

!!! use-cases "When this helps"
    - Make space to compare two API versions while keeping findings from a long build log.
    - Decide whether a summary can replace the chat when testing a hypothesis still requires exact lines from two logs.
    - Find out why the agent refills the window with the same data after each compaction.

**Example with the build log.** The agent has determined at which stage the client library stopped building. Now, you need to compare two versions of the API description. After several calls, the history has grown to 8,000 tokens. Suppose, after compacting, only 1,000 tokens remain. In this educational example, the instructions and necessary code snippets are preserved intact.

```{.text .ascii-diagram role="img" aria-label="In a 16,384-token window, replacing the conversation with a summary leaves 7,736 tokens for new data instead of 736. Both cases reserve 2,048 tokens for the response."}
16,384-token window            Before compact   After compact
Instructions and tools             1,600           1,600
Relevant source code               4,000           4,000
Conversation history               8,000  ------>  1,000  summary
Reserved for the response          2,048           2,048
                                --------        --------
Space for new data                   736           7,736
```

If all you need is to pass the agent 200 tokens from the last check and get its final answer, you have enough room. If comparing two schema versions takes another 3,000 tokens, the remaining 736 won’t suffice. After compaction, they will. **The same percentage of context in use can call for different decisions.**

| What’s happening in the task | What to do |
| --- | --- |
| The agent compares the exact lines in two logs. The next request will be placed in the window. | Complete the comparison in the current dialog window. Save the row numbers and output before shortening the history. |
| The research is complete. Now, the next step is to implement the same function. | If there’s too little room for code and tests, [record the decisions](#agent-compact-check) and run `/compact`. |
| After each abbreviation, the agent reads the entire log again. | Request only the relevant range of lines from the command. Otherwise the same log will fill the context window again. |
| The agent confuses the versions, or returns to the previously dismissed reason, even after clarifying the situation. | Start a new dialogue with verified facts. The summary may contain the same erroneous hypothesis. |
| It’s a disconnected task, or an independent review is required. | Open a new dialog box. Send the requirements, the version to be checked, and the methods for conducting the checks to the reviewer. |

!!! result-check "How to verify the result"
    In this example, compaction freed up 7,000 tokens. Can you now include a 9,000-token build log while keeping the reserve for the response? You have 7,736 tokens available. Ask for the lines around the first error instead.

## What to save before compaction and verify afterward {#agent-compact-check data-edition-fallback="agent-handoff"}

!!! principle "Engineering principle"
    **Before the editing of the story, keep the facts that are crucial for the subsequent editing in the non-dialogue section. After the editing is completed, compare the agent’s plan with these facts.** In a brief summary, it’s easy to overlook certain details or mistake the planned verification for something else.

**Example of the content written in `md_protocols/build-42.md`.** The team is investigating an error that occurs during the generation of the client library. Keep track of the boundaries of the tasks assigned, and to specify which versions have been compared so far.

```text
Goal - restore client generation without changing the public API.
Build 42, revision 829af17. No local changes yet.
The first error in md_protocols/artifacts/build-42.log concerns created_at.
Generation succeeds with the same compiler and the schema from build 41.
The cause is still unknown. We have not tested the effect of caching.
Next, compare the created_at field in api.yaml from builds 41 and 42.
```

**Instructions before compaction**

> Updates to the task protocol. Record the objectives, constraints, decisions made, and their reasons. Indicate the version of the code, the files that have been changed, the commands executed, and the results. Separate the rejected hypotheses from the unverified ones. Keep the links to the original data, and indicate the next step.

Read the text and check whether the mentioned files and versions are available to the agent. If important data exists only in the correspondence, save the relevant parts literally. After that, execute `/compact`. This command is necessary if the client supports it, and it helps to free up space for further operations.

**First task after compaction**

> Read the file `md_protocols/build-42.md`. Don’t make any changes yet. Compare the code version with the local edits made to the protocol. State that nothing needs to be changed, that the checks have already been carried out, and that what remains is still a hypothesis. Also, state what you will check further. If there are any discrepancies between the data, indicate those discrepancies.

**Measuring savings.** Freeing up 7,000 tokens tells you how much room you gained in the context window. To estimate the cost of the task, include the calls used to produce the summary, any files the agent rereads and changes in the share of cached input. If you lose access to the conversation, the same log can help you [hand the work to another agent](#agent-handoff).

!!! result-check "How to verify the result"
    Suppose after compressing the conversation history (compacting it), the agent immediately requests a change to the `created_at` field in the public API. Stop the editing process. The protocol prohibits changing the API, and the successful generation with the old schema doesn’t explain any errors. First, compare the description of the field in both versions of the schema.
