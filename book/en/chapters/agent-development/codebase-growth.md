# Growing a codebase with an agent from 10,000 lines to a million {#agent-codebase-growth data-edition-fallback="agent-entropy-refactor"}

Imagine a desktop application that exports reports to Excel. The team wants to send the same report on a schedule. After reading the code, an agent proposes that the background job open an application window, select a tab and simulate a button click. How did file generation become tied to a screen? Is this the right time to separate them?

**One of the signs of a structural problem is the need to modify several external parts of the program to implement one function.** If the agent’s proposal is accepted, the background task will depend on the device’s capabilities. The designer will have to move the button to another tab, and the nightly reporting feature may no longer work.

Consider three examples of how the tasks change as the size of the code base increases. This is an important point to keep in mind when assigning tasks to agents.

- **Tens of thousands of lines of code.** In a build tool, one developer might know the entire path from reading the configuration to invoking the compiler. Ask the agent to trace one such path end to end. For example, have it find out why a local build and a build on the server interpret the same setting differently.
- **Hundreds of thousands of lines of text.** In the application with an editor, synchronization, and searching capabilities, one document is processed by several subsystems. Before changing the format of the document, the agent needs to find everyone who reads and writes data. This includes restoring data from backup copies and performing background indexing.
- **One million lines or more.** In a platform with client libraries and extensions from various teams, some users may be located outside the repository. The agent can prepare a dependency map and a transition plan, but it’s not possible to determine which versions of the main branch are currently in use by users.

The boundaries here are arbitrary. For the library, there can be thousands of independent consumers for each ten thousand lines of code. In a large monorepository, where several applications store their data together, corrections sometimes remain within one function. To determine the scale of refactoring, you need to figure out **how many parts determine one behavior, who is dependent on it, and whether these parts of the system can be updated simultaneously**.

## When to refactor and when to keep building features {#agent-growth-timing}

!!! principle "Engineering principle"
    Suppose the agent has found a large module, and they propose splitting it into several files. **First, identify the specific change that is being hindered by the current way in which the module is organized.** Based on this change, we can determine whether splitting the module into smaller files actually helps or not.

**Refactoring** refers to changes made to the internal structure of a program, while maintaining its observed behavior. For libraries, this may involve returning values and exception types. For background tasks, it’s also important to consider the records stored in the database and the number of notifications sent. If, after moving the code, one notification is sent twice, then simply having matching returned values isn’t enough.

Consider three requests that need to be made to the team responsible for developing the video editor.

**“Rename the menu item.”** The menu definition spans two thousand lines, but the label is defined in one place. A local change is enough. Splitting the file would add review work and risk conflicts with concurrent changes. If you already told an agent to split it, [clarify whether that’s a requirement](#agent-design-brief). “Find out which menu changes currently require edits in several places. Splitting the code into modules is one option to consider.”

**“Add the video export from the command line.” Currently, the encoding parameters are collected by the button handler.** It reads the values from the fields in the window, selects the codec settings, and starts the encoding process. The agent suggests copying the last two steps into the console command. After that, each new codec setting needs to be implemented twice. It makes sense to first specify the encoding operations with explicit parameters, check the previous export from the window, and then add the command line.

**“Correct the sound loss during export.” This is a defect.** First, a short source video is needed, in which the program loses the soundtrack. Then, you need to check whether sound is present in the resulting output. Correcting this defect intentionally changes the behavior of the program. If testing is required, make sure that after the correction, the sound can still be reproduced. Correct it separately. Then, the review agent will see which changes have brought back the sound.

**How to choose the right moment.** Before developing a new feature, ask the agent to show you which solutions need to be repeated. During the review process, compare the predictions with the actual changes made. If the work frequently involves the same modules, return to their boundaries when planning the next task. When the transition affects multiple independently developed applications, designate it as a separate [migration plan](#agent-growth-migration).

!!! result-check "How to verify the result"
    Formulate the testable prediction. For example, “The rule for choosing the codec can be changed in one place. The window and console commands will only pass the parameters for export.” If the agent can only specify the desired file size for now, ask it to find examples of unnecessary work in recent changes.

## Using Git history to find code that is expensive to change {#agent-growth-history}

!!! principle "Engineering principle"
    In a large repository, even a well-designed module might change every week. **Look at how often it changes, why it changes and what happens as a result.** Pay particular attention to places where the team keeps making the same edit, overlooks one of the callers or fixes recurring regressions.

As an example, let’s take a service for collaborative document editing with a separate index for full-text searching. When a user edits a document, the background program (indexer) updates the text of the document in the index, as well as information about who is allowed to access the document.

In the given month, the team completed 20 tasks. In 12 cases, the code for the API documents was changed. In 5 cases, the code for the indexer was changed. In 4 of these cases, both components were changed. Consider from which perspective the developer starts their research.

- If you need to change the **indexer**, then in the past, we changed the API in 4 out of 5 cases, which means in 80% of cases.
- If you need to make changes to the **API**, then it means that the indexer needs to be changed in 4 out of 12 tasks. In other words, this represents approximately 33% of the tasks that require modification.

The **frequency of concurrent modifications** indicates which second module should be opened in the next task. With just four concurrent modifications, it’s still not possible to determine which components should be combined.

Suppose the agent has made changes to each of the four tasks. In one case, the developers changed the name of the package. In the other three cases, they changed the rules regarding the visibility of the document. The API determines who can open the document, and the indexer decides who is allowed to see the title of the document in the search results. Now, there’s a specific question regarding the requirements. Can a user see the title of the document that they are not allowed to open? The answer will determine which parts of the rules are actually common.

**How to assign such analysis to an agent.** Limit the research to one operation and a period during which the team has been able to complete several similar tasks. Ask the agent to combine the commits related to these tasks or requests for merging them. Otherwise, ten corrections for one defect will turn into ten seemingly independent reasons for refactoring. Separate formatting, renaming, and updating of generated files from the main process.

> Study the changes in access rights to documents over the past three months. For each task, indicate where the calculations for visibility in the API and search functions have changed. Provide examples of situations where one component was not updated properly. Compare these findings with the current version of the code. Include links to the changes made, and identify the users who haven’t been checked yet. Leave the original code unchanged.

In the report, it’s useful to see an alternative explanation as well. For example, the code for the API and the indexer changed simultaneously, because the developers added new fields to the common event format. If both components use the same access control library, combining them might only complicate their independent development process.

!!! result-check "How to verify the result"
    For a candidate who is responsible for refactoring, find the previous tasks that involved repeated actions by the developer, and identify the places in the current code where this same action needs to be repeated. If the team has already moved this rule to one library during this time, the historical statistics will describe the previous state of the system.

## Finding redundant code without merging distinct rules {#agent-growth-duplicates}

!!! principle "Engineering principle"
    The search for similar lines identifies copied fragments. However, it may overlook two different ways of performing the same operation. **Pay attention to where the same decision is made and how these implementations interact with each other.** Then find a situation where the differences between them are justified.

Consider three cases in which it is necessary for the agent to determine why different parts of the program perform similar actions.

**The same work happens more than once.** Suppose a background job uploads a file to cloud storage. The queue allows up to three runs of the same job, including the first. On each run, the client library can make up to three upload attempts, including the first. If the same error keeps triggering retries at both layers, the library can make up to `3 × 3 = 9` attempts to upload one file. That count doesn’t tell you how many requests reached the storage service. The connection could drop before the client sends a request.

**How can an agent spot both retry mechanisms?** The queue and the library may implement retries in completely different ways. Ask the agent to compare the retry settings with the logs. Use the job ID to find all runs of that job in the queue log. For each run, count upload attempts in the client library’s log. Multiple runs of the same job indicate a queue retry. Multiple attempts within one run indicate a library retry.

Both mechanisms can be useful. The library handles brief network interruptions, while the queue can restart a job after a longer outage. Agree on a time limit and a maximum number of attempts for the whole job. Check what happens if the storage service accepts the file but the acknowledgment is lost and the client retries.

**The same condition serves different purposes.** The editor checks the size of the file before sending it, and immediately explains to the user why the file is too large. The server also checks the limits when accepting files, including from other clients. Eliminating one of these checks could worsen feedback, or leave some requests without proper control. You can agree on the source of the limit values and keep both checks in place.

**The common function has become a source of unnecessary dependencies.** Suppose there’s a common function for formatting dates in an application. Initially, it was used on two screens. Later, modes like `for_csv`, `for_log`, and `for_filename` were added. The format of the date on the screen should take into account the user’s language. The log should store a single time stamp, while the file name should be valid in the file system. When changing regional settings, developers now have to check all combinations of flags. It’s often simpler to divide the formatting by purpose and keep the common function only for handling the current moment.

**What else should be assigned to the agent?** When analyzing a long chain of calls, ask each node to specify what data it processes, what guarantees it provides, and who refers to it. The internal function that simply redirects the call to a single client can sometimes be removed. Such a one-line function, under its old public name, can still maintain compatibility with external extensions.

!!! result-check "How to verify the result"
    Describe what you expect to change if you remove the suspected duplication and which behavior must stay the same. For example, simulate the same prolonged outage before and after changing the retry policy. Check the client log for fewer upload attempts and verify that the upload still succeeds once the connection recovers. If the agent hasn’t tested what happens when an acknowledgment is lost, that risk remains open.

## Splitting a module and managing dependencies {#agent-growth-boundaries}

!!! principle "Engineering principle"
    Suppose after splitting the large file, the developer still has to modify five modules just to make one adjustment. **Group the code by the reasons for the changes, and determine which implementation details can be hidden from the rest of the system.** This helps to keep the operations that need to be changed in sync.

The **internal coherence of the module** indicates how closely the various functions within it are related in terms of their purpose. For example, the calculation of the total sums and the rounding of individual values must be done in accordance with financial reporting standards. Changing the color of the download button does not have any impact on these standards.

**The dependency between modules depends on how many assumptions need to be made about the neighboring module to use its functions.** If the report generator receives a complete object representing the application window, it can read the selected tab, the current selection, and the table settings. Even when there is only one call between modules, this dependency makes it difficult to reuse the report generator.

**Example of exporting reports.** In a desktop application, the button handler reads the date range from the form, exports the data, calculates the results, and writes the file to an Excel file. To export reports according to a schedule, almost the same actions are required. The background process does not have the form open. This requirement helps to determine where to set the boundary for the process.

```{.text .ascii-diagram role="img" aria-label="Initially the application window handles the whole export. After separation, the window and scheduler call one operation that retrieves data, calculates totals and writes the file."}
Before the split
Dialog button -> Read form -> Fetch data -> Calculate -> File
Background job   Where does it get a form?

After the split
Application dialog --+
                     +--> Report parameters --> Report generation
Scheduler -----------+                            |
                                                  v
                                     Data -> Calculation -> File
```

The window collects parameters from the form, while the scheduler reads them from the saved task. In both cases, preparing the report involves selecting a period, departments, and currency. This process returns a ready-made file. The application offers to save this file to the disk, and the background task sends the file to the email service. Access to the data is verified for the user under whose account the export operation is performed, including during scheduled executions.

**How to choose the boundaries for code transfer.** Ask the agent to describe the input data, output results, and external actions for each operation. For example, document writing or email sending. Then check the proposed division into several independent changes.

| Future task | Where you expect to make the change | How to spot a poor module boundary |
| --- | --- | --- |
| Replace the date range selector with two date fields | In the date range dialog | This also requires changing how totals are calculated |
| Change how the report rounds values | In the totals calculation | The window code and the scheduler separately round the same amounts. |
| Add CSV export | In file generation and format selection | For the second format, you need to copy the requests for data and formulas. |

**How to perform the step-by-step division.** First, the agent calculates the results within the current module. It then compares these results with known sums in the reports. After that, the calculations are transferred to a separate module, while maintaining the same way of calling from the window. When the file generation is already working without opening any windows, you can connect the scheduler. In this order, it’s easy to identify the cause of the discrepancies. If the sums change after the first step, there’s no need to investigate the code of the scheduler yet.

**How to read the dependency graph.** In this graph, the vertices represent modules, and the arrow from A to B indicates that A uses B. If the final result depends on twenty modules, you should ask the agent to find all the places where this function is called, before changing the parameters or the results of the calculation. If the calculation itself depends on these twenty modules, you need to understand why each of them is needed for the calculation. The dependency on rounding rules is straightforward. However, the dependency on the mail client requires further explanation.

**How dependencies arise.** The window module calls the report generator, and the report generator imports the window module to read the current currency. Now, to verify the calculations, you need to load the graphical interface module of the application. If the currency is passed as an explicit parameter, then the inverse dependency disappears. However, if both parts exchange almost all their internal states with each other during every modification, then it’s worth checking the opposite hypothesis. It’s possible that one of the responsibilities was divided between them too early.

**What relationships can the agent miss?** Consider three examples of dependencies between modules that do not import each other. The background export reads a column directly from the table of the neighboring module. The “File is ready” event handler assumes that the file is already available for download. The new version of the application expects a field that doesn’t exist in the old API. In these cases, different checks are needed: querying the table, reproducing the events in a different order, and comparing the working versions of the client and server.

Separating a dedicated service adds network calls, separate releases, and availability scenarios. If the team simply needs to execute one operation from the window and at a scheduled time, then a regular module is sufficient. It’s worth discussing a separate service when generating reports, which requires significant resources, needs to be scaled out, and should be released independently of the application.

!!! result-check "How to verify the result"
    Ask the agent to show you which modules need to be changed when replacing the way dates are selected. If the period can still be specified using two dates, then replacing the calendar with two input fields should keep the planner and the calculation of the results the same as before. Also, check the reverse situation. Any changes to the formula should be reflected in both reports equally.

## How to tell whether refactoring paid off {#agent-growth-lab}

!!! principle "Engineering principle"
    Eliminating thousands of lines still doesn’t indicate whether the development process has become simpler. **Evaluate separately the preservation of behavior, the cost of the actual migration process, and the complexity of subsequent changes.** Each evaluation requires its own evidence.

**Did the program’s behavior stay the same?** Suppose a team moved configuration parsing from two applications into a shared library. One reads a file and the other reads environment variables. Both used to interpret `30s` as 30 seconds. When the setting was missing, one used 30 seconds and the other disabled the timeout. If both now use the same default timeout, the refactoring changed their behavior.

To catch this problem, give the agent examples for each caller. In addition to an ordinary value such as `30s`, test a missing setting, an empty string, zero and an unknown time unit. Establish what each application promises its users in each case. If the test computes the expected value with the same new library, the same bug can affect both the actual result and the expected value.

**Has it become cheaper to change the rules?** Suppose the next requirement is to allow the time to be represented in minutes, for example, `2m`. Previously, it would have been necessary to modify the code for processing each line of text in each application. After the migration, it’s sufficient to modify just one function in the library, and then test both applications. In this way, each application still chooses its own default value. What remains the same is only the interpretation of the passed value.

**When will the costs be recovered?** For a preliminary evaluation, we’ll use arbitrary numbers. The team spent 12 hours on migrating, testing, and reviewing the application. In comparison, the same task used to take 5 hours before the migration, and now it takes only 3 hours, including the time spent updating both applications. By saving two hours, the migration will be worth it after `12 / (5 − 3) = 6` such modifications.

If only one similar task is expected to be carried out during the remaining lifetime of the product, it’s difficult to justify saving time in this case. However, if there are discrepancies in the settings, which have already caused data processing to stop, then reducing the risk of further failures could be a sufficient reason for moving the project elsewhere. This risk should be noted separately. Re-evaluate the time required for this task based on several completed tasks, taking into account the costs involved in coordinating and releasing the entire library.

**Has the delivery speed changed?** Suppose after moving the rules to the library, the team spends five person-hours on making changes, instead of eight. Now, the delivery needs to be approved by two other teams, and the client is waiting for three days instead of one. To estimate the amount of work involved, add up the working hours of all participants. To determine when the client will receive the results, compare the calendar time from the start of the comparable tasks until the delivery is completed, including the waiting time for approval.

**Brief for the review agent**

> Compare the versions before and after the library configuration was marked. Determine which solutions are now handled in one place, and which remain under the applications. Check the default values through the input points of both applications. To add a new time unit, list the changes in the source code, tests, and dependencies. Separate the actual results from the projected costs.

!!! result-check "How to verify the result"
    After the next changes are made, compare the predictions with the actual results. If one correction in the library requires extensive coordination and simultaneous release of several applications, include those costs in the calculations. A smaller number of corrections to the source code may be associated with a more expensive release.

## Distinguishing backward compatibility requirements from prototype leftovers {#agent-growth-legacy}

!!! principle "Engineering principle"
    In the prototype, there could be three ways to open the document. During refactoring, the agent can preserve all three methods and transfer their limitations to the new architecture. **For each of the old methods, determine who uses them, what data depends on them, and what the team has promised to maintain.** These three criteria for compatibility are checked separately.

Backward compatibility is necessary when a new version needs to continue to work with existing clients or data. The obligation can be maintained even without current calls being made. For example, a user opens the archive report once a year, and the log of requests is kept for a month. In this case, the internal class that previously read the report can be replaced, provided that the new implementation correctly reads all the supported versions of the file.

**Moving from a prototype to a maintainable system**

1. **List the behaviors visible outside the system.** Ask the agent to find entry points (APIs, commands and file imports), stored data formats and background jobs. Request a sample input or request for each.
2. **Compare the sources of information.** Check the places where calls were made in the code, the released versions of the clients, the documentation, the logs for a specific period of time, and the agreements with the owners of integrations. Indicate which requests are not covered by the logs.
3. **Separate decisions regarding reading, writing, and storage of data.** You can stop creating files in the old format and continue opening archives. Abandoning the old API doesn’t necessarily mean that the data should be deleted.
4. **Select a location for the remaining compatibility.** If the old format can be converted to the new format without any losses, then mark the conversion point as the input location. In this case, the main module will still have one representation of the document. If the old data lacks certain required values, then coordinate the behavior in such cases.
5. **Determine the conditions for deletion.** Write down who needs to approve this decision, what tests need to be carried out, and how to restore functionality in case a forgotten user is discovered. If there is insufficient information, leave the issue open and limit the changes to the parts of the project that have been approved.

**Example of a prototype revision of the editor.** The team is preparing for the first commercial release, after several pilot deployments.

| What the agent found | What the team confirmed | Team decision |
| --- | --- | --- |
| Old API endpoint for opening a document | One pilot installation is updated only once per quarter. | Keep the same API address for this installation, and agree on a date for the transition. |
| `pageWidth` in older files | The agreement ensures that the archives will be opened. The width of these archives is specified in millimeters. | Read the old field when importing, and check the page size after conversion. |
| Demo mode switch | It was only used on the internal staging environment. The staging environment has been disabled, and this mode was not included in the delivery process, nor did it generate any own data. | Delete the code after checking the build and running the regular mode. |
| A scheduled nightly import uses the old command | There are no calls in the repository. The execution team has not yet checked the external schedules. | Keep the command until you check the schedules |

> Before transferring the code, list the behaviors that users of older versions will see. For each restriction, specify the consumers or the data that needs to be preserved, as well as any confirmation and spacing in the information. Propose a way to preserve the necessary behaviors beyond the main module. Do not delete anything yet.

!!! result-check "How to verify the result"
    Open a non-identical copy of the archive document in the supported version. Compare the page sizes before and after the transformation. Verify the new document separately. If it was necessary to add a file version check to all drawing operations to read the old field, then reconsider where the transformation should be performed.

## Coordinating a data format migration across teams {#agent-growth-migration}

!!! principle "Engineering principle"
    Suppose the service team has already adopted the new data format, while some users still run an older version of the application. **Split the migration into compatible steps that you can release and test independently.** An error in one client should not force you to take all the applications offline at once.

In a large system, the complexity of migration often involves boundaries of responsibility. The developers of the platform change the format of events, while the analytics team reads them in the background. The authors of external extensions update their code according to their own schedule. Even a full search through the single repository won’t reveal all the installed extensions.

**Example of format change.** The collaboration service publishes an event related to document editing. Previously, the `author` field contained the displayed name. Now, a stable identifier for the author is required to create a history of changes. Two different people can have the same name, and one person can change their name. It’s not possible to restore the identifier from the name string alone.

Replacing the `author` field with an object will break those clients who are expecting this field. If old clients allow for unfamiliar fields, you can keep the `author` field active during the transition period, and add a separate `author_id` field. If any client refuses to accept unfamiliar fields, it will be necessary to update their handler or offer a new version of the form through a separate channel.

```{.text .ascii-diagram role="img" aria-label="Old events contain only a name. During migration, events contain a name and an ID. Update readers in stages. Check compatibility and rollback before removing the old field."}
Old event               author
                          |
Transition format       author + author_id
                          |
           +--------------+---------------+
           v              v               v
      Web client      Analytics      Extensions
           |              |               |
           +--------------+---------------+
                          v
          Tested historical data and rollback?
          Does anyone still rely on author?
                          |
                          v
           Decide how long to support author
```

**How to assign tasks among the agents.** Indicate the version of the event schema, the revisions of the repositories, and several real-world methods for processing data. Assign one agent to find all the event publishers, another agent to check the reading in the applications, and a third agent to investigate background tasks and re-processing of the history. For a small team, these tasks can be handled sequentially by one agent. The results can be easily summarized for the consumers.

| Event consumer | What the agent checks | What to establish before switching |
| --- | --- | --- |
| Web client | Display the name, with or without the `author_id` parameter. | What versions of the client are still available for users? |
| Analytics | Reading about old events while completely recalculating statistics | How to handle entries where the identifier is unknown |
| External extension | The behavior of the published version when a new field appears | What versions have actually been installed, and what is the support period for those versions? |

**How to trigger the transition.** First, check how the existing readers handle the new format, and how the new readers handle the old data. Then, update one user. Compare the results with the expected outcomes for the same set of events. For example, for analysis purposes, check two users with the same name, and the records without an identifier. To compare the handlers that send notifications, isolate the sending process; otherwise, one user may receive two messages.

**How to stop the transition.** If, after updating the analytics, all the old events without an identifier end up in the profile of one fictional author, then stop translating the rest of the users’ data. Save the example and check whether the previous version of the analytics can still read the already recorded events. Simply rolling back the application won’t correct the incorrect aggregates that have been saved. It may be necessary to recalculate the original events separately.

**When should the old format be removed?** The absence of any support tickets over a week indicates that the monthly tasks are not being completed. Check the schedule, logs for the entire cycle, the versions that are still supported, and your obligations towards external developers. Stop recording the `author` field in new events, and stop reading historical records. These are two different solutions. The old format may be needed to restore from a backup after one year.

!!! result-check "How to verify the result"
    For each user, find in the migration plan a working version, a compatibility check result, conditions for stopping use, and methods for restoring the system. If the agent has only examined the current source code, note that the versions of the software for users are still unknown. Before disabling the old format, determine who can confirm that its support has ended.

## Enforcing architectural decisions in project checks {#agent-growth-checks}

!!! principle "Engineering principle"
    Suppose the agent noticed that direct access to environment variables was used in several old scripts. The agent replicated this approach in the new module. **Show the agent how to obtain configuration settings through the general module configuration function. Also, add an automatic check that will detect any new ways of handling this issue.** This way, the old exceptions won’t serve as examples for future functions.

**Example of an architectural rule.** In the project, there’s a configuration module that combines values from the file, environment variables, and startup parameters. The command-line argument has priority. For example, if the environment variable `WORKERS=4` is set, and when running the background task, the developer specifies `--workers 8`. If the task reads the variable directly, it will run four worker processes instead of eight.

The background task bypassed the overall configuration module and ignored the parameter `--workers 8`. There are two checks that need to be performed. One will detect whether variables in the environment are read directly, and the other will show how many processes the user will receive.

| What to preserve | Suitable check | What the check cannot prove |
| --- | --- | --- |
| Only the configuration module reads environment variables directly. | Static analysis of calls to environment reading functions in the application code | That the settings module chose the right value |
| An explicit command-line argument takes precedence | The test runs the program with different values for one of the parameters, both in the environment and in the command line. | All the other entry points also use the same common module. |
| The old workaround won’t return under a different name | An independent reviewer tracks the process of setting up from the source to actual implementation. | That you found every possible execution path |

**How to introduce a rule in a long-running project.** Suppose there are two old scripts that still allow direct access to the environment. Define allowable exceptions based on the module name, the location where the call occurs, and the settings being read. For each exception, specify who can remove it with what changes. If one script is corrected, and a new module adds its own handling, the number of violations will remain two. Comparing the lists will show which specific exception has been introduced.

Before applying this rule to another package, [compare its requirements with those of the standard implementation](#agent-rule-exceptions). For example, the initial setup script can be executed even before installing the overall library. Determine how it receives its parameters and whether the command requirement applies to it as well.

**What to leave for the next agent.** In `AGENTS.md`, name the public function for reading configuration, show how to call it and include the verification command. Add repeatable dependency analysis and tests of configuration precedence to CI before merging. If agents often investigate similar discrepancies, [turn the investigation and verification steps into a skill](#agent-skills).

!!! result-check "How to verify the result"
    Ask the review agent in a separate copy of the project to return the direct reading of the environment variables. Check whether the analysis report indicates a new approach. Then restore the correct invocation and only change the order of value selection within the configuration module. Now, the behavior test should be able to detect the error. This way, it becomes clear which regression each test is protecting against.
