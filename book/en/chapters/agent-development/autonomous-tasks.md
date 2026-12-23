# When to give an agent a long-running autonomous task {#agent-autonomy data-edition-fallback="agent-feature-milestones"}

Consider two tasks you might give an agent overnight. The first is to check whether the editor can still open 60 documents in older formats. The second is to simplify how the editor saves documents. In the morning, the first task might leave you with a list of files the editor can no longer open. The second might leave you without support for a legacy format because the agent found no examples of it in the current test data.

**What kind of solution is needed by the agent at three o’clock in the morning, when you aren’t there to assist?** If it’s sufficient to compare the results with the agreed standard for the next step, then the work can continue. However, if you need to decide which custom documents can be discontinued, then the boundary of the task should be determined earlier.

Here, autonomous work means completing several steps without waiting for a developer’s reply after each one.

!!! misconception "Common misconception"
    “An agent needs full project permissions to work overnight.”

    An agent can analyze logs for hours with read-only access. A single short command can irreversibly change shared data. Grant permissions based on the actions the task requires.

## Which tasks can an agent handle without constant supervision? {#agent-autonomy-fit}

!!! principle "Engineering principle"
    **Test a small portion of the task to see if the agent can independently choose the next step, detect errors, and stop at a useful result.** If the procedure is completely known and the same for all objects, then assign the agent the task of preparing the test script. After that, the repetition can be carried out using standard automation techniques.

| Task | Good candidates for long-running tasks | When to ask the developer to decide |
| --- | --- | --- |
| Checking older document formats | The script opens copies of the files. The agent groups the errors together, abbreviates the examples, and finds the first incompatible step. | There is no standard or description for the format. This leads to two possible outcomes: |
| Increasing test coverage | Separate the uncovered branches of one module. Add independent checks. Replicate the known defects. | The test revealed discrepancies between the actual implementation and the agreed behavior. |
| Finding flaky tests | In an isolated environment, you need to compare the order of execution, the time taken, the status of the database, and repeat the process to find any identified failure conditions. | To proceed, you need to disable the mandatory test or change the overall staging environment. |
| Migrating a client library | Update similar calls in small groups, according to the established template. Check for compatibility. | In the old challenge, there wasn’t a clear equivalent to this. The public guarantees have changed. |
| Reducing build time | Compare CI stages, measure repeated downloads and test the changes on a separate runner. | It was necessary to change the infrastructure of the entire team, or to reduce the number of inspections required. |
| Reviewing a large codebase | Find possible duplicates, identify their callers and show where their behavior differs | The business rules are similar, but there is no evidence to suggest that they should be combined. |
| [Graphical user interface (UI) audit](#agent-ui-audit) | Compare the screens with the approved templates. Collect the images and group the discrepancies based on a common cause. | It’s unclear what specific differences are intended to be made. Change the overall component or update the reference images. |

**When it’s sufficient for the usual CI task.** If you need to repeat the test a hundred times with different input files, save the list of files, the command, the results, and the exit codes. Involve an agent in analyzing the differences. There’s no need to maintain a long dialogue with the model just to ensure that each execution is successful.

**How to perform a trial run.** For a collection of documents, select one file that is definitely valid, and one file where the last page has been lost. Ask the agent to show you the command, the expected content, the actual differences, and the location where the results are stored. If the agent believes that simply opening the file is sufficient, adjust the criteria until all 58 checks are completed.

!!! result-check "How to verify the result"
    Suppose during the nightly check, the editor opened all 60 documents. For two of these documents, the test machine doesn’t have the desired font available. So, the editor used a different font instead. The text comparison was successful for all 60 documents. However, the visual inspection using the original fonts was only successful for 58 documents. Indicate the results separately. When the desired fonts become available again, repeat the visual inspection of those two documents.

## Asking an agent to raise test coverage to a target percentage {#agent-autonomy-coverage}

!!! principle "Engineering principle"
    **Give the agent a numerical target, a list of required scenarios, clear limits on what it may change and a stopping condition.** If the percentage is the only goal, the quickest way to reach it may be to exercise dozens of simple lines while leaving error handling untested.

Let’s take the [import module with a coverage of 82% of the lines](#agent-coverage-target) as an example. For the analysis, we assume that at the start, the team has already verified the execution of the entire set of commands. The application and the measurement configurations cannot be changed. The agent has its own separate working copy and a test database. The time and size of the groups are selected for this example.

**Example instructions for an autonomous run**

> The goal is to increase the number of lines covered by the `src/importer` package from 164 out of 200 to at least 180 out of 200. Before making any changes in a clean environment, re-measure the results using CI for the agreed revision. If the original results differ, find the reason for that difference before adding any tests.
>
> Be sure to check the preservation of the original document in case of errors on the last page. Also, ensure the order of the pages is correct, and that the import process does not result in duplicates. The expected results should be obtained from the specifications and source files. Make sure that the new tests detect any substitutions of the second page with the first page in the duplicate copy, to test for defects.
>
> In the working branch, you can add tests and small examples in `tests/importer/`. Keep the existing tests, coverage settings, exception lists, and application code as they are. Do not change the benchmarks just to match the current output. If any defects are found in the application, preserve the reproduction process and stop to analyze it further.
>
> After each scenario, run the associated tests. Do not combine more than two scenarios into one group. After each group has been tested, measure again using the original full set of scenarios, with the added tests. Record the commands used, any changes made to the parameters, the time taken, and any unverified cases. Work for up to 90 minutes. Save time for the final run and the report. If no new verified cases are found after two attempts, stop and explain the problem.
>
> Complete the task earlier if all the required scenarios have been fulfilled, the threshold has been reached, and the full set of requirements has been met. If you need additional rights or modifications beyond what is required for the task, send me the details. Leave any changes for review without merging or expanding them.

**How to read the intermediate report of the agent.** The table shows the conditional results of successive measurements on one version of the application.

| Stage | Lines | What the tests confirmed | Decision |
| --- | ---: | --- | --- |
| Baseline | 164/200 = 82% | The tests confirm that the file opens | Reproduce the failure on the last page |
| After the first group | 182/200 = 91% | It has been verified that the document is preserved after a failure occurs, and that it can be reloaded again. | The threshold has been reached. All that remains is to check the order and content of the pages. |
| After the second group | 182/200 = 91% | The new test detected a substitution of the page in the copy. In the original code, all the checks passed. | Submit the result for review |

The last step didn’t raise coverage. The new test still adds value because it verifies the result of code that other tests already execute. Now consider a different outcome. Suppose coverage stalls at 178 of 200 lines and the next two lines run only when an external library fails. Ask the agent to describe how to reproduce that failure. If no suitable test environment is available, record the 89% coverage and the reason for stopping.

!!! result-check "How to verify the result"
    Repeat the measurement from a clean copy, using the proposed tests. Compare the list of files, the denominator, the tests that were skipped, and any changes in the settings. In the one-time copy, reproduce the page replacement process and check whether the content comparison has been affected. Then run the entire set of tests on the original implementation. The report should show both the results of the defect checking and the final coverage.

## Setting time limits and resuming an interrupted task {#agent-autonomy-run}

!!! principle "Engineering principle"
    **Before the start, determine where the verified part of the work will be saved, what the limitations are, and what event will trigger the agent to stop working.** For long-term tasks, it’s useful to have an intermediate result that another developer can verify without any dialog history.

**Prepare the environment.** Check whether the selected agent client supports background execution, how long the process will last, and what will happen when the terminal is closed. Use a dedicated working copy, test data, and minimal necessary permissions for unattended operation. If possible, set time limits, cost constraints, and limits on the number of parallel tasks in the execution environment as well. The command itself will not stop a stalled process.

**Calculate the buffer for completion.** If the deadline for completing the task is 90 minutes, then the full execution of the task will take up to 15 minutes. For the report, five revisions are required. The last group of revisions should be completed by the 70th minute. If there isn’t enough time left, save the approved parts and assign the remaining tasks to another group. Don’t start a new group just to use up any remaining budget.

```{.text .ascii-diagram role="img" aria-label="After each small batch of changes the agent runs checks and records the result. It reports when it reaches the target or a limit, and asks for guidance if a requirement is unclear."}
Pilot task --> Acceptance method verified
                          |
                          v
                   Small batch <--------------------------------+
                          |                                     |
                          v                                     |
                  Run checks and log the result                 |
                          |                                     |
                          +--> Human decision needed --> Pause  |
                          +--> Goal or limit reached --> Report |
                          +--> Time left and next step known ---+
```

**What should be saved after the group’s work is completed.** In the [work log](#agent-work-journal), specify the original version of the project, the scenarios that have been executed, the identifiers of the tasks that were carried out, the link to the report, and the next question. Also, write down where the modified and new files are located. If the virtual machine is deleted after the task is completed, save the changes and the log in a shared project repository before shutting down the machine.

**Recovering from an interruption.** First check the revision and the changes in the working tree. Look up the last job by ID. If it’s still running, wait for the result or agree on how to stop it. If the report survived but the tested revision is unavailable, restore that revision and rerun the check. After [compacting the context](#agent-compact-check), also verify the constraints against the original instructions.

**Feature of useless continuation.** Suppose the agent modifies the tests, but the reports still contain the same unverified scenarios. Check what new assumptions were tested during the last execution. If the agent simply repeats the same command without a proper staging environment, then save the reason for blocking. Next, we need access to the staging environment or a solution provided by the developer.

!!! result-check "How to verify the result"
    In an isolated environment, interrupt a trial run after the first batch. Give another engineer or agent only the original assignment and the saved results. Can they find the changes, identify the last verified scenario and proceed to the next one without starting a duplicate job? Before merging, ask a colleague or another agent for an [independent review](#agent-cross-review) and decide based on verifiable results.
