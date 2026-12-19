# Good enough - knowing when to stop improving a feature {#agent-good-enough data-edition-fallback="agent-entropy-routine"}

Suppose you ask an agent to improve CSV export. It fixes a bug that dropped rows and makes exports faster. At the next review, it suggests caching reports. One more round adds a configurable expiration time and a background job to clear the cache. Now you have to investigate why users sometimes download an outdated report after correcting the data. When should you have stopped?

**“Good enough” gives you a reason to stop iterating.** Users can complete the task under real operating conditions. You’ve checked every mandatory requirement. The likely benefit of another change no longer justifies its cost and risk. That judgment applies to the current release. A new workload, a new group of users or a newly discovered bug can change it.

Ask two separate questions. **Can we accept this version? Is another round of changes worth requesting?** Sometimes the answer to both is no. Suppose the export still drops rows, but the agent has exhausted its budget and keeps trying the same fix. Stop the automated edits. Leave the bug open.

## Why “improve it again” can turn into an endless task {#agent-improvement-loop}

!!! principle "Engineering principle"
    The instruction “find five more improvements and implement them” specifies the number of sentences required. It leaves open the question of what properties of the product need to be changed. **Before making any new changes, you must specify a specific deficiency in the current version, and determine how to ensure that it is fixed.**

Imagine that the agent is given two instructions in a row. First, “make the export more flexible.” The agent chooses to set the delimiter for CSV fields in its settings. Then, “simplify the report processing.” Another agent removes this setting, because the only program that can read the report accepts only commas as delimiters. If we ask to increase the flexibility again, we can go back to the first option.

```{.text .ascii-diagram role="img" aria-label="A request for flexibility adds a setting. A request to simplify the form removes it. Without a real use case to decide between them, the cycle repeats."}
     +----> “Make exports more flexible” ----> Add delimiter picker
     |                                              |
     |                                              v
     +----- Remove delimiter picker <---- “Simplify the export form”
```

**How does excessive complexity arise?** If every sentence is accepted, then the previously added capabilities themselves become a source of new challenges. To configure this, there needs to be a way to store the values. For the stored values, you need to choose between user settings and project settings. For incompatible separators, error handling is required. All three tasks seem reasonable, until someone asks whether you need to choose a separator at all.

If you have requested to have the separator settings changed several times, [give the agent the opportunity to review the original idea](#agent-design-pressure). Ask them to find a program that requires a different separator, and a file example that it cannot read. Make sure to note that if there is no such user who requests this, then the settings can be left unchanged for this release.

**How to break out of a loop.** Separate the identification of flaws from the decision to modify the code. Ask the agent to first show us who is facing the problem, under what conditions it occurs, and what will happen if the program remains unchanged. Allow the agent to complete the review without any objections. If two recommendations conflict with each other, note which property is more important to the user and why.

If you want to **compare several options**, ask the agent to consider them on a single original version. For example, compare three ways of speeding up the export process using the same files. Based on the results, you can choose one option or keep the original version. When applying all three modifications in sequence, it will be difficult to determine which one was more effective.

!!! result-check "How to verify the result"
    Suppose the agent offers to revert the choice of the separator, so that the user can open the report in another program. Determine whether this program is among the supported users, and which files it cannot read. If there is no such need for now, save the option to revert to the previous choice and conclude the discussion regarding the setting.

## Deriving feature requirements from real operating conditions {#agent-real-constraints}

!!! principle "Engineering principle"
    The function can have many technically possible applications. **Select the scenarios in which the team is responsible, and describe the consequences of failing to fulfill those responsibilities in each of them.** The frequency of use helps to assess the benefits that can be gained, while the severity of the consequences helps to identify rare situations that cannot be ignored.

To evaluate the task, you need to observe the user’s behavior, use anonymized sample files, data on load, and contact support for assistance. Specify for which period the data will be collected. A weekly sampling may not provide any useful information for preparing the annual report.

| What to find out before optimizing | How the answer affects the decision |
| --- | --- |
| Who receives the result and what do they do next? | If a program is used to automatically read CSV files, then the format is limited by the requirements of that program. |
| How often is this operation performed, and who is waiting at that time? | In an interactive report, you should have a delay before the next action is taken by the person. For overnight processing, it’s crucial to ensure that it’s ready by the start of the next stage. |
| What is the usual volume, and what maximum volume is promised to be supported? | Check both the characteristic set of data and the upper limit. Write down the forecast for growth separately from the measured volumes. |
| What will happen in case of an error, and is it possible to fix it? | Re-downloading the file and restoring the lost data require different measures. |
| Who will be responsible for supporting this additional mechanism? | For a new batch of tasks, someone will have to go through the pauses, repetitions, and unfinished operations. |

**Example project.** Five analysts export a report once a week. It usually contains about 200 rows and can reach 500 at quarter end. Each analyst loads the CSV into a reconciliation tool. The team has agreed to support reports of up to 500 rows. So far, the only mention of a million rows is in the agent’s proposal.

Now consider another project. Its daily report contains a million rows and won’t fit in the process’s memory. Reading and writing in chunks fixes a reproducible failure. The first team would need a reason of its own to make the same change. For instance, measurements might show that even 500 rows exceed available memory when the text fields are large.

!!! result-check "How to verify the result"
    Ask why the team chose a limit of 500 rows. Here it reflects both quarter-end volumes and an agreement with customers. If all you know is the average file size, ask about peak volumes. Agree on what users should see when they exceed the limit.

## Defining completion criteria before the first edit {#agent-done-criteria}

!!! principle "Engineering principle"
    If the team clarifies the goal after each report from the agent, the work can continue even after the initial task is completed. **Write down the required results, testing conditions, and boundaries for the current release in advance.** Consider the new requirements separately, even if they can be implemented easily together with the main revision.

When working with agents, it’s convenient to combine several engineering rules together.

- **Definition of Done (criteria for the team’s readiness).** Discuss what needs to be done for any accepted changes (for example, passing mandatory tests, obtaining reviews, and updating the relevant documentation). Add these criteria to the list of acceptance criteria for a specific function.
- **KISS - Keep it simple.** Among the options that meet the requirements, choose the one that is easiest to explain, verify, and maintain. A short function that silently loses some of its data doesn’t qualify as a good choice.
- **YAGNI (Postpone what isn’t necessary for now).** Document the events that will require expansion in the future. For example, you can return to the choice of format when there is a second user with different requirements for the file.

**Example of acceptance of export.** Suppose the analysts agree to wait for the finished file for up to five seconds. They confirmed that they can continue the verification process without any significant interruptions. This threshold applies to this workflow. For another team, the acceptable time may be different.

| Requirement for this release | How to demonstrate compliance |
| --- | --- |
| The CSV contains every selected row exactly once, up to and including 500 rows. | Load sample exports into the reconciliation tool. Compare IDs and field values with the original data, including commas, quotation marks and embedded line breaks. |
| An oversized report cannot pass for a complete one | Select 501 rows. This project requires a clear message explaining the limit. No truncated file should be published. |
| The complete file is available for download within 5 seconds. | Run five trials in the agreed staging environment with the same 500 rows and no pregenerated report. In each trial, time the interval from the request until the complete file is available. |
| Recipients cannot download a partially written file | Interrupt a write halfway through in a test environment. Check that the incomplete export never appears in the list of available files. |

**What’s out of scope?** This release supports one CSV format. Scheduled delivery and user-defined formats are separate tasks. Five successful runs establish timing only under the conditions you tested. If several analysts export reports simultaneously, add a load test for that scenario.

!!! result-check "How to verify the result"
    Suppose the first four runs of the export process took 4.1 seconds, 4.3 seconds, 4.2 seconds, and 4.4 seconds respectively. The fifth run took 5.5 seconds. The average time is 4.5 seconds. Can we accept this speed of export? The team has limited the duration of each test run. Therefore, the last result needs to be analyzed further. We cannot simply change the criterion to the average over the last few runs.

## Diminishing returns - what would one more iteration buy? {#agent-diminishing-returns}

!!! principle "Engineering principle"
    The first adjustments can eliminate the most expensive part of the operation. **To decide whether to proceed with the next iteration, compare its expected benefits with those of the last verified version.** The savings that have been achieved through previous adjustments will continue to be available even if you decide to stop now.

**Decreasing returns** occurs when, for comparable costs, each subsequent change brings a smaller additional benefit. The overall improvement may still seem significant. Ask the agent the following question: “If we keep the last verified version, what exactly will be lost for the user?”

Consider the conditional results of the acceleration for one report. On the horizontal axis, the successive changes in implementation are shown. On the vertical axis, the practical benefits for the expected user are indicated in seconds of time saved per export. The original version took 20 seconds. The points after the fourth iteration show what would happen if the optimization continued.

```{.text .ascii-diagram role="img" aria-label="Time saved relative to the original 20 seconds rises quickly to 15 seconds at iteration four and then barely changes."}
Time saved per export, seconds
   ^
16 |
15 |                               *-------*-------*-------*
14 |                       *------/
   |                   ___/
12 |               *--/
   |             /
10 |           /
   |         /
 8 |       *
   |      /
 6 |     /
   |    /
 4 |   /
   |  /
 2 | /
   |/
 0 *-------+-------+-------+-------+-------+-------+-------+--> Iteration
   0       1       2       3       4       5       6       7
                                   |
                         Export time 20 - 15 = 5 s
```

| Iteration | Export time | Total time saved | Time saved by the last change |
| --- | ---: | ---: | ---: |
| 0. Baseline | 20 s | 0 s | - |
| 1 | 12 s | 8 s | 8 s |
| 2 | 8 s | 12 s | 4 s |
| 3 | 6 s | 14 s | 2 s |
| 4 | 5 s | 15 s | 1 s |
| 5 | 4.8 s | 15.2 s | 0.2 s |
| 6 | 4.7 s | 15.3 s | 0.1 s |
| 7 | 4.7 s | 15.3 s | 0 s |

For each version, the time taken for the slowest of the five tests is indicated in the table. On the graph, the values are rounded to whole seconds. On the fourth iteration, the time taken for the slowest test falls within the acceptable range. If all other requirements are also met, then you can stop here. In a real experiment, repeat the measurements under comparable conditions. If the variation in time is similar to what is expected from the proposed improvement, then it’s too early to claim any improvement.

**How to evaluate the fifth iteration.** In our example, each of the five analysts exports one report per week. We will use 50 working weeks for the calculation. Over the year, that amounts to 250 exports. From the table, we know that the slowest execution time has improved by 0.2 seconds. To evaluate the annual savings, we need to calculate the average improvement in characteristic data. Suppose a series of measurements shows that the improvement is also 0.2 seconds per execution time.

```{.text .ascii-diagram role="img" aria-label="Saving 0.2 seconds per run saves 50 seconds over 250 runs a year. Over 90,000 runs the same improvement saves five hours."}
                Savings per run: 0.2 s
                         |
             +-----------+-----------+
             |                       |
       250 runs/year          90,000 runs/year
             |                       |
        250 x 0.2 s            90,000 x 0.2 s
             |                       |
             v                       v
      50 seconds/year          5 hours/year
```

In the right branch, another project is considered. This project has more frequent exports. The savings over one year amount to 18,000 seconds, or five hours of total waiting time. To evaluate the savings in working time, you need to determine whether the waiting time interrupts the person’s work. If the exports occur in the background, it’s also important to see whether the next stage starts earlier and whether the computational costs decrease.

**Weighing the benefits against the cost.** Suppose a developer spends an hour implementing and maintaining this optimization in the first year. At 0.2 seconds saved per run, it takes `3,600 / 0.2 = 18,000` runs to save an hour of waiting. That only compares time. To estimate the financial benefit, account for labor costs, infrastructure costs and how much of the saved time people can actually put to use.

**Why the overall value can decrease.** Suppose an agent offers to save another 0.2 seconds by using the cache of already generated reports. If, after updating the original data, the cache still returns the same values, analysts will have to spend time rechecking the data. But if the current values are mandatory, then this option won’t even be considered for acceptance. The chart shows just one possible scenario. Sometimes, a subsequent fix can correct a serious flaw and bring more benefits than all previous fixes combined.

!!! result-check "How to verify the result"
    In our example, the export process was accelerated by 14 seconds for the first three iterations. However, it still takes one more second to reach the threshold. The fourth improvement is justified by the agreed requirements. For the fifth iteration, with 250 exports per year, a separate improvement is needed. If cache management requires monthly checks, explain what real problems this will solve, beyond saving 50 seconds in waiting time per year.

## Which of the agent's suggestions should you implement? {#agent-improvement-triage}

!!! principle "Engineering principle"
    The reviewer’s report may contain violations of the contract, ideas for the future, and comments regarding style. **For each sentence, determine what would happen if no corrections were made in this edition.** Based on the feedback, it’s easier to decide whether to make corrections, conduct additional reviews, or complete the work.

| What the agent reported | What the developer should verify | What to do |
| --- | --- | --- |
| Confirmed bug | On what data is it reproduced, and what are the consequences for the user? | Fix the blocking defect before acceptance. For the rest, make a clear decision regarding their priority. |
| Violation of a mandatory requirement | Which condition was not met during the acceptance process, up to a specific value. | Leave the task open and re-check it after making any corrections. |
| Plausible failure with serious consequences | Under what conditions can a failure occur, and what measures are already in place to address such situations? | Run a targeted check before deciding to release |
| Measurable improvement | How much does the change help under a typical workload, and what will it cost to maintain? | Accept the change if the benefit justifies the cost and all other requirements are met. |
| A feature for a possible future user | Whether a confirmed need and a deadline exist | If you don’t need to specify the condition for returning to the original idea, then |
| Different code structure or style | Is there any violation of the project’s rules, or is there a specific challenge in terms of support? | In cases where the options are equivalent, it’s better to keep the current setting, so as to avoid unnecessary rechecks that wouldn’t bring any real benefit. |

**Example from a mobile application.** The team is working on improving the search functionality for the address book. The agent suggests searching by part of the phone number, taking into account any spaces in the number, and creating a separate search service. It’s known from support requests that users often copy the number with spaces, resulting in users not being able to find the contact information. This issue can be addressed by correcting the handling of spaces in the search results. To solve the problem with a separate service, you need to determine what’s missing from the existing search functionality (for example, at what point the number of contacts becomes too large for the current system to handle).

**How to account for the benefits of the team’s efforts.** If eliminating duplicates allows for changes to the rule in one place next time, then the user may not notice any difference today. The basis for such adjustments is based on the history of discrepancies and repeated corrections. Evaluate [how many future changes will be required to make the refactoring worthwhile](#agent-growth-lab).

!!! result-check "How to verify the result"
    Suppose the agent found a violation of the project’s mandatory rules in the code, and suggested that the currently used library should be replaced. Explain why it’s not possible to follow those rules using the current library. A confirmed problem doesn’t necessarily justify the entire proposed solution.

## Which release requirements must hold even under deadline pressure? {#agent-quality-gates}

!!! principle "Engineering principle"
    The average response time, or the percentage of successful operations, may seem good when there’s only one serious violation. **Check the mandatory restrictions separately. Winning on one criterion does not compensate for violating another mandatory condition.**

For a specific project, list the violations that prevent its release from happening. Indicate who makes the decisions when data-related risks are insufficient. The list can include aspects such as data integrity, access control, confidentiality, accuracy of calculations, mandatory security requirements, and compatibility with existing clients.

**Example:** The service generates calculation reports for several departments. Each recipient should only see their own department’s report, and the completed file should be delivered within no more than five seconds. After optimization, the report can be generated in just one second. However, there is a row from another department in the exported file. Even if all other files are correct, this violates the required access conditions. The release of this flawed file should be stopped. Also, check how the service selects rows during a re-question and when delivering a previously generated file.

```{.text .ascii-diagram role="img" aria-label="Report acceptance. A shows another department’s rows in one second. B shows the correct department in seven seconds. C shows only the correct rows in four seconds and passes both checks."}
                   Does every row belong to the right department?
                                Yes                   No
                       +---------------------+---------------------+
 Up to 5 s             | C. 4 s              | A. 1 s              |
 inclusive             | Both criteria met   | Other team's rows   |
                       +---------------------+---------------------+
 More than 5 s         | B. 7 s              | Both criteria       |
                       | Over time limit     | violated            |
                       +---------------------+---------------------+
```

**If the necessary conditions haven’t been checked yet.** Identify which evidence is missing. For example, the test set contains only one subgroup. With such data, it’s impossible to distinguish between a valid sample and an error-prone result. Add a second subgroup, and determine in advance which rows should be included in the file. This can be done using fictional data.

!!! result-check "How to verify the result"
    Version `C` meets both conditions in the diagram. Does that prove every amount was calculated correctly? To check the arithmetic you need an independent example with a known result. If accurate calculations are a release requirement, acceptance remains open until you have that evidence.

## Setting an iteration budget and stopping the agent at the right time {#agent-iteration-budget}

!!! principle "Engineering principle"
    **Specify the maximum number of attempts and separate conditions for early termination of the process.** In the instruction “up to N iterations,” the number N defines the upper limit on the number of attempts. Proofs that the task has been solved are required for acceptance. If the conditions are met from the first attempt, the remaining attempts can be skipped.

**What counts as an iteration?** It’s convenient to consider the testing of one hypothesis as an iteration for refining a single function. The agent proposes a hypothesis regarding the cause of the problem, makes limited adjustments, repeats the agreed tests, and compares the results with the previous version. Running five tests with one adjustment in this process constitutes part of one iteration. If the costs are significant, additionally limit the working time and [the cost of all model calls](#agent-context-cost).

**How to make a decision after another review.** First, evaluate the current version according to the agreed criteria, including the mandatory review. If an important review has not been carried out, the readiness remains unconfirmed. In the case where only assumptions about defects exist, the next step could be collecting data without changing the code.

```{.text .ascii-diagram role="img" aria-label="Check the mandatory conditions first. When they hold, close the original task and evaluate any further improvements separately."}
           Are all mandatory conditions verified?
                    /                    \
                  yes                     no
                  |                        |
                  v                        v
        Finish the task           Budget left and a
        Log new ideas separately  testable next step?
                                      /         \
                                    yes          no
                                    |             |
                                    v             v
                            Test the step    Stop trying
                            Reassess         Leave task open
```

**When to stop before reaching the limit.** If the agent repeats the same changes over and over again, or alternates between already tested options, or suggests weakening the test to ensure successful execution, ask for a new reason for the next attempt. If no such reason exists, keep the results and decide which data or assistance is needed to continue. Going beyond the agreed limits requires a separate decision from the developer.

**Example with a limit of five iterations.** The importer loses the last line of the file. On the first iteration, the agent corrected the processing of files with line breaks within quotes. There was still an error in the file during the subsequent checks, without any final translation of the lines. On the second iteration, the agent corrected this issue. Both previous and new checks have been passed, and the results have been confirmed during the review. To replace the import library, separate justification is required. The remaining three attempts can be skipped.

If, after the second revision, the error still persists, and the agent suggests returning to the first version with the same data, then stop the loop. Save the original file, the tested hypotheses, the results of each run, and the last version without any further regressions. Also, indicate that the original defect remains.

!!! result-check "How to verify the result"
    Read the final report. Can you distinguish between the function that was adopted and the operation that was interrupted due to the known defect? There’s also a third possible outcome. Its readiness is currently unknown, as the necessary checks are not available. The number of attempts made doesn’t determine any of these outcomes.

## Writing a good enough rule in AGENTS.md and in an agent task {#agent-good-enough-rules}

!!! principle "Engineering principle"
    **In the repository’s rules, establish the order in which decisions are made.** In a specific task, specify the data, thresholds, and budget involved. This way, the stopping rule will apply both to exports and to searches, as well as to background tasks with different requirements.

Below is an example of a `AGENTS.md` file for a team that accepts changes after independent reviews.

```markdown
## When to stop refining a feature

- Before editing, identify the problem, the affected scenario, and how to test it.
- Compare each attempt with the last verified version.
  Report regressions and skipped checks as well.
- Once the criteria are met, stop editing and submit the result for review.
- If there is no new testable hypothesis or the budget runs out, stop.
  State what remains unresolved and what you need to continue.
- Never weaken checks to make the tests pass. If requirements change,
  agree on new criteria with the developer before editing tests.
- List ideas outside the scope of the task separately. For each, name the
  beneficiary, the expected benefit, and when to revisit the idea.
- A review may end with no findings. List what you verified.
```

**Example instructions for an agent.** When asking an agent to speed up CSV report exports, include the acceptance criteria and constraints in the request.

> Speed up the export of 500 rows in the agreed staging environment. Measure the baseline first. Run five trials before and after each change without using a pregenerated report. In every trial the full file must be available within five seconds of the request. Repeat the checks in the specification for content, oversized reports and interrupted writes. Try up to four iterations, one hypothesis at a time. After each one, report the result and the unresolved problem. If you run out of hypotheses or attempts, stop editing and list the unmet requirements. If all requirements pass, stop and submit the revision for review. Leave other formats and background processing out of this task.

**Example of assigning a reviewer agent.** Please specify the version to be reviewed, and request that any obstacles related to acceptance be separated from any further requirements.

> Check the submitted export feature against the agreed specification. For each violation, give the requirement, input, expected result and actual result. Explain any checks you couldn’t run. Leave the code unchanged. If you find no violations, list the checks you ran and close the review.

**When to reopen the task.** Give the team a trigger it can observe. “Revisit chunked processing if we agree to export more than 500 rows or if measurements show that a supported report exceeds available memory.” When that happens, reproduce the problem first. The workload and implementation may both have changed.

!!! result-check "How to verify the result"
    Read the instructions from the perspective of the new agent. Is it clear when work can be completed without further revisions? What should be considered a failed attempt, and when should the decision be handed over to a human being? If the only instruction is “do better”, start with the user’s goals in mind. If the agent suggests new components, [check whether the complexity is justified](#agent-complexity).
