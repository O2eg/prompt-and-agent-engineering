# Maintaining your engineering skills while working with agents {#agent-engineering-control data-edition-fallback="agent-methods"}

Suppose you ask an agent to add background previews to a diagram editor. As the user edits a document, the application generates a thumbnail. The demo goes smoothly. The next day, users report that after two quick edits they sometimes see the older diagram. Where would you start looking?

When delegating the implementation, the developer has several important decisions to make. What should the user be able to see on the screen? Where does the program choose the result it will display? How can one distinguish between an error in the miniaturization process and an error in choosing one of the two pre-existing images? **A good way to test your understanding is to predict how the program will behave in cases that the agent has not yet handled.** One can use the source code, a debugger, and the documentation to assist in this process.

**What does it mean to understand the system on which an agent operates?** In everyday development, there are three types of knowledge that are important. Each type of knowledge has its own way of being verified.

| What the developer understands | How to check it in the editor example |
| --- | --- |
| What the feature does and where its limits lie | Decide whether to show the previous thumbnail while the application generates the new one. |
| How it works | Show how the user’s edits are related to a specific background task and the user’s response. |
| Consequences of a change | Predict what the user will see if the answers are presented in reverse order. |

**How do gaps arise?** When implementing things independently, developers usually have to deal with intermediate solutions (for example, how to distinguish between two requests from the same window). When delegating tasks, developers may only see the final output. The next challenge then involves solving a problem that wasn’t discussed during the initial development process. After several such changes, it becomes difficult to even estimate the amount of work that remains. If gaps accumulate in multiple subsystems, [compare their behavior on a single scenario](#agent-system-understanding).

## Which decisions can you delegate to an agent? {#agent-delegation-scope}

!!! principle "Engineering principle"
    Even a minor change can have consequences for all users. **Before delegating the changes, evaluate the cost of making mistakes, the possibility of undoing the changes, and how to independently verify the results.** Reverting the code will return the program to its previous version, but it will not restore the data that was deleted by the original version of the program.

**Choosing how much autonomy to give an agent**

If the task is likely to take several hours, first check whether the agent can [evaluate intermediate results on its own](#agent-autonomy-fit). For instance, it can compare thumbnails with approved examples. Without a reference, the team still needs to decide how much distortion is acceptable.

- **The results can be easily verified.** The consequences are local in nature. Assign the task to the agent until the results are obtained. For example, to change the signature in the dialog, it’s sufficient to compare the window before and after the changes are made in the desired languages.
- **The right design depends on facts you don’t have yet.** Ask the agent to investigate up to the point where a decision is needed. If previews slow down on large documents, [ask for a comparison of approaches](#agent-design-brief). “Move thumbnail generation to a background thread” leaves an important question unanswered. How much time does the UI spend preparing data before the background job even starts?
- **The error will affect external users or the data will be difficult to recover.** Separate the preparation and execution steps. Request a list of the affected objects, perform a test run, and verify the recovery process. Make a decision regarding the execution after assessing the consequences.
- **The developer currently doesn’t know how to verify the proposed solution.** Please hire a specialist in this area of the system, or reduce the scope of the task to a manageable level for verification. The approval from the second agent alone doesn’t compensate for the lack of a verification criterion.

Suppose users of the diagram editor complain about the slow preview process. This is how a developer can distribute the workload between themselves and the agent.

| Task | What to ask the agent to do | What the developer still decides |
| --- | --- | --- |
| Measure latency | Add a log of the time it takes to send the task, complete the calculations, and display the images to the test build. | Select the relevant documents and determine at which stage the user waits for the longest. |
| Reuse existing thumbnails | Compare the images in the documents’ copies, both with and without the cache, after changing the theme. | Identify which changes to the document or settings invalidate a cached thumbnail. |
| Free up disk space | Create a list of candidates for deletion. Specify the purpose of the files, and estimate the size of the files. | Determine whether you can restore each type of file. Also, decide the fate of those revisions that weren’t saved. |

**How to notice a loss of understanding.** Before tackling a new task, write down which components you think need to be changed and why. Compare this prediction with the agent’s plan. For example, you expect the handler of the final image to be modified, while the agent suggests changing the format of the document on disk. Ask for an explanation of which fields are missing and which scenarios are impossible without those fields. It’s possible that the agent has identified a requirement that you overlooked. Alternatively, it might be sufficient to keep the request number in memory during the open window period.

If the changes in the area are unexpected several times in a row, and the consequences can only be explained by rephrasing the agent’s response, then take time to analyze one working scenario. Start from the point where your expectations differ from the code. Of course, ignorance of the name of a function can be easily resolved by searching.

!!! result-check "How to verify the result"
    Suppose the agent has found a directory where all the files have the `.tmp` extension. What actions can be taken at this point? Inventorying and checking the copies will provide information about the contents of those files. To delete the original files, it’s also necessary to determine whether there’s any copy of the unsaved document among those files.

## How to tell delegation from a loss of independence {#agent-independence}

!!! principle "Engineering principle"
    **Check whether you can start analyzing an unfamiliar case, choose the next step, and identify any incorrect decisions made.** The speed at which code is written, the habit of opening chats, and the willingness to respond immediately during meetings do not tell much about how a developer makes decisions.

Imagine that you’re informed that the miniaturized version of the document sometimes becomes outdated. The agent suggests that you clear the cache. You remember a similar error, but you don’t know yet whether it relates to this complaint. Try to conduct an investigation without answering the agent’s questions. You can use the source code, documentation, logs, and a debugger to do so.

**Before the first hint**, write down what exactly the user saw, what two reasons could lead to such a situation, and what result the testing would change in your plan. For example, the application might have received an old image from cache. It’s also possible that the image was new, but it was later replaced by an outdated response from a background task. In the second case, it’s useful to compare the numbers of edits with the order in which the images were displayed. Cleaning up the cache before compiling the log can prevent you from being able to reproduce the error under previous conditions.

**After the agent responds, indicate at which stage of the process you needed help.** The request to “help me understand” can mean different things depending on the difficulty level involved.

| What you managed on your own | How to identify the source of difficulty |
| --- | --- |
| You have chosen to perform the check, but you forgot to specify the command for outputting the log. | Find the command in the project instructions. If you can proceed with the experiment and read the results later on, it’s sufficient to keep the link. |
| You know what to look for, but the number of the revision is missing from the log. | Add the missing observation to the test build. Check whether the colleague can distinguish the reasons based on the new log. |
| You needed a hint to understand either version | In the second complaint, try to propose two reasons and a basis for verification that distinguish between them. |
| You agreed with two opposing suggestions given by the agent. | Write down the results of the experiment in which you will reject each of the suggestions. If such a result does not occur, clarify your assumptions. |

**How to get back to the difficult step.** If a blank editor window makes you want to immediately get a ready-made solution, start with one line describing what the user expects. Then find the first place where this expectation can be matched with the data. Ask the agent to provide just the missing piece of advice. In the next similar task, try to proceed one step further before seeking help again.

Compare several tasks of similar complexity in a familiar project. One unsuccessful attempt after a night shift or during the initial acquaintance with the subsystem does not necessarily mean that the skill has been lost. In case of a sudden failure, first try to restore the operation according to the established procedures. For training purposes, later reproduce the situation on a copy of the data.

!!! result-check "How to verify the result"
    Consider another complaint. This time, the user sees an outdated amount in the report. You can suggest checking the original operations and the time of the last calculation. But please ask the agent to create a database query. What have you already done? You’ve chosen a method to distinguish between the absence of data and delays in calculations. Now, check whether the query includes the correct reporting period and actually allows you to distinguish between these reasons.

## Making sense of unfamiliar code {#agent-trace-behavior}

!!! principle "Engineering principle"
    Return to the diagram editor. You can find the preview code from the directory structure, but that won’t tell you why a stale thumbnail sometimes stays on screen. **Trace one user action through to the visible result. At each step, find a value that connects the events.** That lets you tell two overlapping operations apart.

**How to restore the connections between modules.** Start by observing the effect, and then move in the opposite direction. Who was the last person to change the screen? Where did this component get its data from? Who passed it on earlier? Then, take the same path from the user’s actions in the forward direction. The reverse path helps to identify the participants involved, while the forward path helps to notice any deviations from the expected sequence of events. For example, a ready-made image from cache can override the order of tasks.

When analyzing the architectural solution, separate the three questions. The current code shows **how** the program behaves. The history of revisions and discussions about the task can help explain **why** this particular choice was made. The requirements and data of today’s users can help determine whether it’s **necessary** to keep it today. Even a detailed comment on the old commit only answers part of the questions.

Ask the agent to examine the current version of the editor in reading mode. Limit the investigation to just one complaint, and request details for each of the findings.

> Find out where the document editing process starts, what tasks it involves in the background, and who is responsible for changing the images on the screen. For each transition, provide the file, function, and parameters being used. Identify a test for two simultaneous tasks. Based on the history of Git, determine why the current validation mechanism exists. If the author hasn’t explained the reason, write down your own hypothesis.

Suppose the agent has created such a scheme based on the source code of the editor. Here, **“revision”** refers to the number of the state of the document that is being edited. Within an open document, each change is assigned the following number.

```{.text .ascii-diagram role="img" aria-label="The edit handler sends the document and its revision to a background job. The result handler decides whether to display the image."}
Edit in window      -->  Rendering job        -->  Thumbnail ready
editor.on_edit           queue.submit              worker.render
Document A, rev 7        Snapshot A, rev 7         Image A, rev 7
       |                                                 |
       v                                                 v
Current document    -->  Compare in preview.on_ready <-- Response
and revision                         |
                                     v
                         Update the displayed image?
```

**Check the most controversial part of the diagram.** Open `preview.on_ready`. Suppose that it only compares the document identifier. In the Git history, there’s a test for switching from document `A` to `B`. Check whether the test verifies that, after switching the tab, the delayed response for `A` doesn’t change the thumbnail of `B`. It doesn’t say anything about two changes within `A`.

**Compare the code with what actually runs.** In a test build, log the revision number when submitting the job, receiving the result and displaying the image. If the application receives two correct images and shows the older one last, start with the decision to display it. If the response for revision 8 already contains the image for revision 7, check the job payload and the cache lookup.

!!! result-check "How to verify the result"
    Close the agent’s diagram and identify in the source code the places where the program can still discard outdated results. Name the observation in which you move the investigation to an earlier stage. Record in the defect description the sequence of events and how it can be reproduced.

## Predicting system behavior when events occur in a different order {#agent-prediction-lab}

!!! principle "Engineering principle"
    The two background tasks may be completed in a sequence that differs from the order in which they were initiated. **You should clarify which event determines the validity of the result, and to determine where the program makes a decision regarding its application.** It’s not possible to determine from the time it takes to receive a response whether the desired version of the data was processed.

**Why is this important when working with an agent?** If the agent only checks one request, then the test will pass under two different rules: “Show the last image received” and “Show the image for the last modification”. The verification will be meaningful only when different responses are obtained for these two rules.

**How to construct your own test case**

1. Determine what constitutes the correct result. For preview purposes, you should consider the current state of the open document. For the log, it may be necessary to keep track of all events that have occurred.
2. Choose two operations that can be performed simultaneously. Determine their order of execution, and indicate how the results differ between them.
3. Keep the order of execution the same, but change only the order of completion. Write down the expected states after each event. If the intermediate state is visible to the user, it’s not enough to check just one of the outcomes.
4. Ask the agent to make the order of responses deterministic in the test. For example, the test harness can hold back the first response until the second arrives. Random delays make the failure harder to reproduce.

**Trace it on paper.** Suppose a user edits diagram `A` twice. The queue contains preview jobs for revisions 7 and 8. Revision 8 is open and the preview area is blank. The specification forbids showing a stale image. The agent proposes displaying each preview as soon as it arrives. Before reading the table, predict what the user sees for each possible order of completion.

| Response order | Proposed implementation | What the screen should show |
| --- | --- | --- |
| 7 first, then 8 | `A7` appears, followed by `A8` | Blank at first, then `A8` |
| 8 first, then 7 | `A8` appears, followed by `A7` | `A8` appears and stays on screen |

In the first case, a check of the final image misses the brief appearance of `A7`. The second case explains why users sometimes see a stale preview indefinitely. With a single document open, compare the response’s revision number with the current revision immediately before displaying the image. Checking the revision only when the job is queued misses later edits.

!!! result-check "How to verify the result"
    Suppose the agent’s code checks only the revision number. The user switches from document `A` to document `B`, which is also open at revision 8. Which stale preview will pass the check? `A8` has the right revision number but belongs to a different document. Check both document ID and revision. If the theme affects rendering, investigate how the application handles a theme change too.
