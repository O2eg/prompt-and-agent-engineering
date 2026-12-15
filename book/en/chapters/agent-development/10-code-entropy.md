# Keeping codebase entropy under control {#agent-code-entropy}

!!! principle "Engineering principle"
    An agent can solve a local problem by copying a simplified version of an existing function into one module. **Before the edit, ask where the system already makes that decision. After the edit, trace how each affected client reaches it.** A discrepancy is easiest to fix while only one feature depends on the new implementation.

Consider a system for working with documents together. This system includes a web editor and a background process for importing documents. Both components can handle files with a size of up to 10 MB (1 MB = 1,048,576 bytes). For the editor, an agent was added to allow for dragging and dropping attachments. We tested this on a small file. The attachment appeared in the document. After a week, the team allowed files up to 20 MB to be uploaded. The import function and the “Select File” button were able to handle documents of 12 MB in size. However, when dragging and dropping the same document, it wasn’t imported properly. Where did this third method for determining the allowable file size come from?

## How duplicated rules complicate the next change {#agent-entropy-signals}

**The “entropy of the code base” is sometimes referred to as the accumulation of discrepancies and unnecessary connections, which makes it increasingly difficult to predict the consequences of any modifications.** In the example with the web editor, the agent recorded a limit on the size of attachments (10 MB) directly in the file dragging handler. When the team increased the limit to 20 MB, they changed the settings of the upload service and updated the form, which now reads this new limit. The dragging handler still retains the previous limit.

```{.text .ascii-diagram role="img" aria-label="After increasing the limit to 20 MiB, the button and import path send the document to the service. The drag-and-drop handler still enforces the old limit."}
12 MiB document
  File picker ------+
                    +--> Upload service (20 MiB) --> Accepted
  Background import +

  Drag and drop -------> Form validation (10 MiB) --> Rejected
```

Ask the agent to find all the locations in the project where the file might be rejected due to its size. Searching by function name will skip the comparison with the number of bytes, as well as the checks related to server configuration and library loading. Let the agent go through every way of loading the file, and for each failure, it should indicate the condition, the source of the problem, and a message to be sent to the user.

| Warning sign during review | What to establish before editing |
| --- | --- |
| One rule was changed in several tasks; each time, it was in a different file. | Is there a common limit for all methods of loading? Or, for example, is there a separate limit for mobile networks? |
| Similar functions have different names. They only share some similarities in their functionality. | Where is it determined what the allowable size is, and where are the text describing the errors and units of measurement chosen? |
| In the general function, there are parameters called `from_dialog`, `from_drop`, and `silent`. | What combinations are allowed? Can the service provide an explanation for the refusal, and can each client choose how to present that explanation? |
| The new test repeats the calculations from the function being tested. | How does the test determine the correct answer, when there is one error in both places? |

Check the size in the browser. This way, the user can immediately see the reason for the failure and won’t expect the file to be sent at all. The service must automatically verify the actual data received. If there’s a common limit for both components, agree on how the browser will obtain the current value and what will be displayed when the service fails after changing the settings. In the [refactoring guide](#agent-entropy-refactor), a similar problem is solved within one program. In this case, two modules can call one function.

!!! result-check "How to verify the result"
    In the test environment, change the limit in the synchronized source. For each supported method of loading, send the file exactly to the boundary, and make sure the file is one byte larger than the limit. Verify the response and whether the document is saved correctly. For a direct request to the service, repeat both checks separately.

## Recognizing unnecessary complexity {#agent-complexity data-edition-fallback="agent-entropy-signals"}

!!! principle "Engineering principle"
    Suppose the agent proposes making changes with a “buffer”. For each new way of configuration, we need to handle debugging and updates. **Specify the requirement that will no longer be applicable when each disputed component is removed.** This way, we can distinguish between necessary responsibilities and preparations for unverified scenarios.

If an agent keeps refining the same feature, [compare the gain from the last change with its cost](#agent-diminishing-returns). Engineers call this *overengineering* when the project’s goals no longer justify the added maintenance burden. Those costs start as soon as the team accepts the code. Someone has to understand which setting takes effect, what happens on failure and which components to update first. Even a feature nobody uses yet can complicate the next change.

**How to evaluate a developer’s or agent’s proposal.** If you have personally instructed the agent to “add support for plugins,” then the plan for integrating plugins indicates how to carry out this instruction. [Check your original decision](#agent-design-pressure) using the same criteria that would be applied to evaluating the agent’s proposal.

1. **Describe the minimum behavior that is required.** Indicate what the user is entitled to receive, and any remaining limitations that still apply (e.g., data size, response time, ability to recover after a failure).
2. **Show me the shortest path through the existing code.** Figure out which parts of the behavior are actually missing. The two functions may have different names, but they both perform the same task.
3. **Compare the two possible solutions when there are identical changes in the requirements.** Let the agent indicate where changes need to be made in the rules, how many components need to be produced together, and what needs to be tested. Take into account both normal operations and failures.
4. **Establish a foundation for expansion.** If it’s simpler to keep the solution local, then document what event will trigger a return to the original architecture. For example, what happens when a second independent provider of the format is introduced. If the complexity is indeed justified, then preserve an example that explains this complexity.

**Example from a reporting system project.** Users need to have one table exported in CSV format. The agent offers a list of available formats for connection, as well as the table settings and modifications to the application’s core code.

| Agent’s proposal | What to ask the agent for | When the proposal makes sense |
| --- | --- | --- |
| Add a plug-in mechanism for formats | Compare the normal call to the function with the loading of an external module. | External commands really should add formats without requiring a new version of the application to be released. |
| Store settings in a new table | Find out who is changing the settings, and between which runs they should be saved. | Different users keep their own sets of columns. The existing storage system doesn’t support this functionality. |
| Change the core to support export | Show which data cannot be obtained through the software interface of the kernel. | To generate a proper report, you need to have coordinated data from several modules. Only the kernel can provide such a consolidated view of the data. |
| Publish only fully written files | Show what happens when a write fails halfway through | The consumer automatically grabs every newly generated CSV file, and can read the uncompleted files as well. |

If the software interface of the kernel already returns the desired rows, with a uniform format, and the settings are not saved, then a local export module is sufficient. When reading a CSV file by another process automatically, it’s useful to prepare the file completely first, and then make it accessible to the recipient. This additional step helps prevent specific failures, even when there’s only one user involved.

> For each new module, name its function and its consumers. Show what will happen if the software interface of the kernel is kept unchanged. Compare the simplest possible option with the proposed one, where changes are necessary in terms of number of places, and also consider the consequences of partial failures. Indicate separately the assumptions regarding future functions.

!!! result-check "How to verify the result"
    In your mind’s eye, remove the format registry and repeat the analysis of the CSV export. Then, eliminate the file preparation step and assume that there are errors in the records in the middle. If in the first case, only the ability to connect to formats that aren’t yet supported is lost, while in the second case, the user receives incomplete data, then these two complexities have different values.

## When to start the next increment and when to stop {#agent-entropy-routine}

!!! principle "Engineering principle"
    Every new function can reinforce the assumptions made by the previous ones. **Before the next increment, verify the user-defined results, the boundaries of module responsibility, and the ability of tests to detect errors.** If even one of the results depends on unverified assumptions, identify it before the next piece of code starts relying on it.

**Continue with the development process when the [completed part of the function](#agent-spec-to-change) works properly, from user actions to the saved results.** The existing scenarios are still executed, and the code adheres to the [project rules](#agent-repo-instructions). For example, the developer has ensured that when a single document is uploaded using a button and dragged onto the web editor, the file size limit for one service is respected, and no attachments are left in the list. Now, you can proceed to the [next step](#agent-feature-milestones) - uploading multiple files.

**First, stabilize the current version.** If the agent suggests copying the handler for a single file for an entire folder, even though there are discrepancies in the size checks, fix this issue. Lock in the commit and local changes. Ask another agent to perform an [independent review](#agent-review-example) with specific instructions.

> Follow the loading process of one of the attachments using both methods. Show who sets the limit, where it is read, and what happens in case of a failure. Find a test that can detect any discrepancies. In a separate working copy, restore the old threshold to just one handler. Record which test failed and on which assertion it failed. Keep the code of the main working copy unchanged.

A test that supplies “File uploaded” in place of a service call and compares the button label with that response can verify rendering while missing an upload failure. Keep the rendering test and add an [independent check](#agent-independent-verification) that the attachment actually exists. Verify both upload paths after the fix. [Record the revision and the repeated checks in the review report](#agent-review-decision).

```{.text .ascii-diagram role="img" aria-label="Start the next feature after checking the new scenario, existing scenarios and architecture. Resolve doubts before continuing."}
  +--> Does the new scenario work from input to screen?
  |    Do the old scenarios pass?
  |    Does the test detect the defect in the control copy?
  |    Does the rule still live in the agreed module?
  |          |
  |          +-- all yes --> Next increment
  |          |
  |          v no or unclear
  |    Pause feature development
  |    Record the revision and run a review
  |    Verify findings and fix defects
  |          |
  +----------+ repeat checks
```

If, after a series of revisions, you are still unable to list the users who are affected by the changed rules, [conduct an inventory of this part of the project](#agent-system-inventory). If you yourself cannot figure out what will happen in case the service fails or if there are further attempts at implementing the changes, [determine which part of the development process should be suspended](#agent-pause).

**Expand the scope of checks when a problem recurs.** If you’ve already fixed the same limit twice in different places over a few changes, ask the agent to compare the change history, failure points and test results. Decide which check to [add to the harness](#agent-harness-reuse) and whether any [unused code paths remain](#agent-dead-code). For an isolated label change, checking the form itself may be enough. Auditing the entire project after every edit quickly consumes the team’s time.

!!! result-check "How to verify the result"
    Identify the solution that determines the next stage of development. For group-based uploads, this involves handling the failure for a single file. Show where the decision is made, how it is verified by certain tests, and what the user will see. Additionally, discuss the behavior of the group in case some files cannot be uploaded.

## Pausing development to understand what changed {#agent-pause data-edition-fallback="agent-entropy-routine"}

!!! principle "Engineering principle"
    The tests that have been conducted show the behavior in verified cases. The following function can reinforce the assumption that doesn’t exist in the tests. **Suspend the dependent parts of the development process if you cannot justify the significant consequences of the already made changes. Clearly state the conditions under which the work can be resumed.**

The more new functions a controversial solution uses, the more expensive it becomes to update it. For example, if the file loading is handled by a single screen, the developer can change the way repeated requests are processed in one place. After adding background synchronization and a mobile client, it becomes necessary to coordinate the repeated attempts between the three parties involved. Therefore, it’s especially important to test the behavior before introducing a second user.

**How to choose the depth of testing.** For local changes with clear results, it’s sufficient to test the affected scenario. If it’s not known how the change will affect neighboring components, investigate that relationship specifically. When repeated defects occur in multiple components, divide the review by risk levels.

| What the developer noticed | What to ask the agent to do | When to proceed |
| --- | --- | --- |
| After editing the form, the storage scheme changed unexpectedly. | Track the new field from input to display after a restart. | It’s clear why the field needs to be preserved, or that changing the scheme is not allowed. |
| One of the limitations was corrected during the second attempt. Now, it works on another client as well. | Identify all decision-making points and compare the behavior at those boundaries. | It has been determined where the rules are set, and how each way of referring to something is verified. |
| Tests are also successful even when a known defect is returned. | Check whether the modified function is called, and what the test compares the results with. | The check reveals this defect in a separate copy of the file. It is detected after the correction has been made. |
| The two agents propose different consequences for re-sending the file. | Find a consensus requirement and show both sequences of actions. | The owner of the function has chosen a certain behavior. This can be verified by the number of files that have been saved. |

**Example of a solution for a pause.** After a network failure, the loader repeats the request. The team wants to enable automatic synchronization of folders, but they don’t know yet whether the second request will create a duplicate of the document. Postpone the automatic sending. Choose one version of the original code for both review agents. Task the first agent to figure out how the service recognizes duplicates. Task the second agent to check whether the test considers the documents that have been saved after two requests as valid. While the checks are ongoing, you can independently refine the signatures in the window where you select the folder.

If the service already associates the repetition with the first download, and both verifications confirm that one saved document is valid, then proceed to synchronization. If there are two copies of the document, agree on a rule for repetitions, fix the processing, and repeat the same process. If there is no data available, record what observations are missing. A new round of reviews makes sense when it’s known which controversial findings need to be verified.

!!! result-check "How to verify the result"
    Express the solution in one sentence. For example: “The automatic sending was paused. In the test, after losing the response and repeating the same upload, only one document should remain. Two separate uploads, as intended by the user, should still result in two documents.” The second scenario prevents any corrections that would lead to multiple identical files being created.

## Exercise. Simplify the code while preserving its behavior {#agent-entropy-refactor}

!!! principle "Engineering principle"
    Support and the warehouse can compare the numbers of orders in the same way, but they may display the results differently. **Extract a common rule for comparing the numbers. Leave the format of the output to be determined by each module.** The support team only needs to know the status of the orders. For the warehouse’s labeling, you need to keep the original spelling of the numbers.

**For this exercise.** Take a copy of the working [orders.py](#agent-order-example) file and also [the five tests](#agent-regression-suite). Python 3 and the `patch` utility are required. Work within the directory where the files are located. To compare the results after each modification, apply patches in the order `case.patch`, followed by `warehouse.patch`.

Which operations need to change together? Support and warehouse code can share `number_key(text)` to compute a comparison key. The shipping label needs the original order number, including spaces and letter case. For example, when you look up `b-04`, the order number on the label should still be `' B-04 '`. Write the expected string literally in the test. Computing it with the function under test could reproduce the same error on both sides of the comparison. [Sandi Metz on the wrong abstraction](https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction)

!!! analogy "Everyday analogy"
    In the “MacDonald” and “macdonald” library catalog, both names can be searched for. For the exhibition table, you need to copy the surname from the cover, while preserving the capital letters. If the original entry is replaced with a search keyword, the correct spelling may be lost.

Save `warehouse.py` alongside `orders.py`. To print a label, the warehouse needs both the order number exactly as stored and the order status. The support team only needs the status.

```python
from orders import ORDERS


def warehouse_label(store, number):
    for order_store, raw_number, status in ORDERS:
        if order_store == store and raw_number.strip() == number.strip():
            return f"{raw_number}: {status}"
    return None
```

Run `python3 -c "from warehouse import warehouse_label; print(repr(warehouse_label('passage', ' a-17 ')))"`. The warehouse lookup returns `None`, even though support can find the order with the same input. Both lookups trim spaces, but only the support lookup ignores case.

Before fixing the warehouse code, run `python3 -m unittest -v test_orders`. All five tests pass even though you just reproduced the bug. Which function do they exercise?

**Fix the behavior first.** Save the patch as `case.patch` and run `patch -p0 < case.patch`. The warehouse lookup now handles spaces and letter case the same way on both sides of the comparison.

```diff
--- warehouse.py
+++ warehouse.py
@@ -4,5 +4,5 @@
 def warehouse_label(store, number):
     for order_store, raw_number, status in ORDERS:
-        if order_store == store and raw_number.strip() == number.strip():
+        if order_store == store and raw_number.strip().casefold() == number.strip().casefold():
             return f"{raw_number}: {status}"
     return None
```

**What do the five tests cover?** Run `python3 -m unittest -v test_orders` again. All five tests still pass. They run the command in `orders.py`. None calls `warehouse_label`, so the test results alone cannot tell you whether the warehouse lookup is fixed.

Before applying the second patch, rerun the command above with each call in the table inside `repr`. Record the actual output. The quotes make the leading space in `' B-04 '` visible. Look for the trailing space just before the colon on the label.

| Argument to `repr` | Expected output after `case.patch` |
| --- | --- |
| `warehouse_label('passage', ' a-17 ')` | `'A-17: Shipped'` |
| `warehouse_label('depot', 'b-04')` | `' B-04 : Being packed'` |
| `warehouse_label('passage', 'b-04')` | `None` |

**Share the comparison rule.** Save the next change as `warehouse.patch` and run `patch -p0 < warehouse.patch` on top of the first patch. Use the existing `number_key` function for comparison and keep printing the number exactly as stored.

```diff
--- warehouse.py
+++ warehouse.py
@@ -1 +1 @@
-from orders import ORDERS
+from orders import ORDERS, number_key
@@ -4,5 +4,6 @@
 def warehouse_label(store, number):
+    key = number_key(number)
     for order_store, raw_number, status in ORDERS:
-        if order_store == store and raw_number.strip().casefold() == number.strip().casefold():
+        if order_store == store and number_key(raw_number) == key:
             return f"{raw_number}: {status}"
     return None
```

Repeat the three calls in the table. The first change fixed the bug. The second should preserve all three results, including the spaces in the number printed on the label. Only the comparison rule is now shared. Both modules still iterate over orders. Whether to merge any other operations depends on [the changes you expect and the cost of refactoring](#agent-growth-lab).

1. In the working protocol for the agent in `md_protocols/`, record the search results in the support module and in the warehouse module, for both orders. Use a regular number, a number with spaces, and the order from the neighboring store. Also, separately record how the number is written on the check, and what it looks like on the warehouse label.
2. If the behavior is already incorrect, document the flaw and its correction. Then, take the agreed rule and apply it to the overall system. Repeat the checks as necessary. This way, you can distinguish between intentional changes to the results and the consequences of applying the agreed rules. [Definition of refactoring](https://martinfowler.com/bliki/DefinitionOfRefactoring.html)
3. Repeat the process for each user. Save the example, results, and solution in your [Markdown protocol](#agent-work-journal) in `md_protocols/`. If the combination resulted in multiple exceptions for different users, go back to the issue and determine whether their responsibilities actually coincided.

!!! result-check "How to verify the result"
    Compare lookup results before and after moving the rule into `number_key`. For `b-04` at Depot, support should see “Being packed”. The warehouse should also see the original spelling `" B-04 "` with both surrounding spaces preserved.

## Verifying that code is dead before deleting it {#agent-dead-code}

!!! principle "Engineering principle"
    Suppose a source search finds no direct calls to a function. **Before deleting it, check what might call it by name (for example, a plugin loader), discover it automatically or use it from another project.** A framework, a scheduled job or an external project may still call it.

“Dead code” refers to a branch that is unreachable, or a calculation that has no side effects and for which no one uses the result. The absence of direct calls in text-based searches is a reason to investigate the code. For example, in the [test files](#agent-script-parity), there isn’t any line that calls `test_same_number_in_passage()`. Nevertheless, `unittest` automatically finds methods with the prefix `test`. [How unittest loads test methods](https://docs.python.org/3/library/unittest.html#unittest.TestLoader.testMethodPrefix)

!!! analogy "Everyday analogy"
    At home, no one remembers when they last took the key off the shelf in the hallway. It turns out that once a year, they open the cabinet with the meters to check it. Before throwing away the key, it’s useful to ask those who come by regularly as well.

See how `unittest` discovers tests by method name. Copy the working `orders.py` and `test_orders.py` into a separate directory. Run `python3 -m unittest -v test_orders`. The [suite after acceptance](#agent-regression-suite) runs five tests. Rename `test_spaces_in_passage_input` to `example_spaces_in_passage_input` and repeat the command. The remaining four tests pass. Look for `test_same_number_in_passage` in the output. The suite still tests A-17 without spaces, but no longer checks input with spaces at Passage. Restore the `test_` prefix and confirm that all five tests run.

For the application code, also check the registration of handlers, plugins, public imports, scheduled tasks, and the old supported formats. Try to find a scenario where the function no longer works after it is removed (for example, opening a file in an old format). If the function can be called by another service, ask the developer of that service which calls need to be supported. Once the assignment is determined and the component is indeed unnecessary, remove it with a small modification and re-check through the usual entry points.

!!! result-check "How to verify the result"
    In a separate checkout, compare the list of tests that were run before and after the function was removed. Check the programs that might have called this function. If there’s any external service involved, ask its developers whether they use this function and what kind of responses they expect from it.


[How to review a change independently](#agent-cross-review)
