# Using an agent to grow as an engineer {#agent-learning data-edition-fallback="agent-method-combine"}

Suppose you have to fix a failure when importing large files. To get the service running again today, you could give the agent a reproducible case and test the proposed fix. To maintain the importer next month, you’ll also need to understand how it reads data in chunks. The two goals have different tests. Does the import work now? Could you find a similar bug in a different handler on your own?

**Why is it useful to separate the process of obtaining results from the process of learning?** When an agent simultaneously chooses an approach, writes code, and explains the answer, the reader is left to determine whether the explanation is understandable. In the next task, there is still no ready explanation. The developer himself must identify a relevant condition, choose a hypothesis, and find observations that can test that hypothesis. It’s these actions that should be left for the developer to handle when learning the technology.

!!! use-cases "When this helps"
    - Explore an unfamiliar module with hints from an agent while choosing your own hypothesis and test.
    - After working through a bug with an agent, see whether you can find a similar one in another module unaided.

## When to ask an agent for an implementation and when to ask for a hint {#agent-learning-roles}

!!! principle "Engineering principle"
    The completed answer can be easily identified when reading it again. **First, decide which action you want to learn to perform independently. Leave that action aside, and inform the agent at which step you need help.** Then, you can see where you made mistakes in your own reasoning.

Imagine that, after adding the preliminary review, the importer skips the first line of the file. Select the role of the agent for this stage of the process.

| Agent’s role | Example assignment | What you do |
| --- | --- | --- |
| Implementer | “Reproduce the omission in the file, consisting of two lines. Show the test before and after the correction.” | You are comparing both of the uploaded lines with the original ones. This includes the order in which they are arranged. |
| Technical critic | “I suggest that you read the file from the beginning again. Find the data source in our project for which this solution won’t work.” | You are checking to see whether the project actually accepts such a source, for example, a stream that does not support rewinding. |
| Mentor | “Provide an example of three lines of text. Wait for my prediction. Indicate only the first step where my prediction differs from the actual outcome.” | You manually track the reading process and offer corrections yourself. |

Suppose the agent points out that you can’t rewind a stream. If you insist on reading it from the beginning anyway, the agent may stop challenging your idea and start implementing it. [Check whether the objection still applies](#agent-design-evidence). If the importer supports both files and streams, a passing test with a file leaves the stream case open.

**How to learn an unfamiliar technology.** Pick one mechanism you need for the task. Ask the agent for a minimal example and the conditions it depends on. Write down what you expect before running it. Investigate the first discrepancy even if the final outcome is right. Try the next example without hints. If you’re mentoring a colleague, [agree on which steps they’ll take on their own](#agent-mentoring-steps). Finally, change the starting conditions yourself and explain where the approach breaks down.

The roles can be changed during the process of working on the problem. After making the necessary corrections, save the minimum possible example of the error. In a separate dialog box, ask the agent to perform a similar task with different data. Try to explain the error before opening the final edited file.

!!! result-check "How to verify the result"
    Complete the phrase “After the exercise, I can…” with a specific action. For example, “I will find the location where the program has already read the first line, and show what data the next handler will receive.” To test this, use another handler and write down the expected result in advance.

## Asking an agent to review your own solution {#agent-reverse-review}

!!! principle "Engineering principle"
    When reading the final corrected version, it’s easy to overlook the mistakes that you would have made differently. **Formulate your decision and the conditions under which it holds true. Ask the agent to find a test case to verify it.** This way, the reviewer’s comments can be either accepted or rejected based on the behavior of the program.

In such a **reverse review**, the developer acts as the author, and the agent checks the logic behind the developer’s ideas. This is convenient if you are learning about design or determining whether the code can be simplified. For analysis purposes, it’s sufficient to have a brief outline of the solution.

1. Before contacting the agent, specify the goal, the approach chosen, and the assumptions upon which it depends.
2. Ask for the conditions under which refusal applies, as well as the minimum example required. Leave the finalized correction for later, so that you can determine the cause of the error yourself.
3. Determine whether such conditions are possible in your project. Also, note separately whether the code has been verified, and what information is required regarding the environment in which it operates.
4. Correct your own solution, or justify the deviation in the comments. Suggest to the agent to repeat the original example and one adjacent case as well.

Consider the solution that the developer proposed for previewing the data. The program opens the file at `incoming/data.csv` twice. On the first opening, the program displays a few rows of data to the user. After confirmation, the program opens the file again and imports all the rows of data. This solution returns the first row of data back to the import process, but it assumes that the same file is still located at that path.

> Verify my proposal according to the requirement: “Import only those data for which the user has already seen a preview.” First, find out who in the project can modify the file between two different openings. Propose the shortest sequence of actions that violates this requirement. For now, leave the implementation to me.

The agent points out that a background job can refresh the export. Trace the events on paper. At 10:00, the user previews file `A`. At 10:01, the job replaces it with file `B`, which has the same name and row count. At 10:02, the user confirms the import. The row count check passes, even though the application imports the contents of file `B`.

If the application already stores a separate, unmodifiable copy for each download, and always opens that same copy each time, then the proposed scenario for replacing it is not applicable. Show in the code how the copy is related to the user’s confirmation. If there is no such connection, then the snapshot can be saved and its identifier can be passed to both handlers. Discuss when the snapshot can be deleted.

!!! result-check "How to verify the result"
    To verify this, prepare two versions of the file, each containing one line with different values. For example, `red` and `blue`. After reviewing the first version, replace the original file with `red`. If this solution is chosen, the line `red` should be imported into the file. Write down why checking the same number of lines would lead to an error.

## Staying comfortable reading technical documentation on your own {#agent-reading-docs}

!!! principle "Engineering principle"
    **Before reading the summary of the agent’s actions, choose a question for yourself.** Find the answer in the documentation for the installed version of the library. Then, predict the outcome based on your own short experiment. In this way, you can notice whether the agent has mixed similar methods together, overlooked any notes, or is relying on another version of the library.

Suppose the importer reads the file over the network. After replacing the library, sometimes small files are loaded only partially. The agent explains that if 8 bytes are requested, but only 3 bytes are received, then the file is considered incomplete. How can you check this? If you haven’t worked with this library before

**Exercise: Reading the contract.** Enough text is provided below. The library and both excerpts are fictional. The project is installed with version 2.4. The importer calls `stream.read(n)`, where `n` is a positive integer.

| Source | Method contract |
| --- | --- |
| Local file reading guide, version 1.8 | `file.read(n)` returns up to `n` bytes. Receiving fewer bytes means you have reached the end of the file. |
| Network stream reference, version 2.4 | `stream.read(n)` returns between one and `n` available bytes. At the end of the stream it returns `b""`, an empty byte string. If the wait times out, it raises `TimeoutError`. |

Describe the result before reading the analysis. The network stream returns `b"abc"`, `b"de"`, `b""` in sequence. Each time the program calls the method, it requests 8 bytes of data. How many times must the method be called to obtain all the data and to indicate the end of the stream?

**Analysis:** The first request sent three bytes. The documentation doesn’t provide any reasons to stop processing this request. The second request sent two more bytes. Only the third request confirmed that the process was complete. So, a total of five bytes were sent: `abcde`. If we follow the agent’s advice and stop processing after the first short block, then `de` will be lost. If a `TimeoutError` occurs during the third request, then the completion of the process will remain unconfirmed. It’s not possible to declare the file as fully loaded.

**How to use this documentation**

1. Determine which object and which method is called by the program. Compare the version of the library used in the environment where the bug was reproduced. In the project dependency file, a full range of versions can be specified.
2. Find the return value, possible errors and constraints on the arguments in the documentation. In this example the condition `n > 0` matters. The guarantee doesn’t cover a request for zero bytes.
3. Separate the author’s guarantee and the monitoring from a single execution. Even if full blocks are received ten times in a row, the contract still allows for short blocks to be processed.
4. Create a minimal example where two interpretations yield different results. If there are discrepancies with the documentation, keep track of the version, parameters, and results. Check whether there is any additional wrapping around your code or library that might change its behavior.

**What to ask the agent after reading the documentation yourself**

> I believe that, when the request size is positive, a short data block does not necessarily mean the end of the network stream. Find in the documentation of the version used by me a condition that contradicts my conclusion. Also specify the type of object, method, section, and reference. Additionally, propose a check to be performed on the test stream. If you don’t have any such descriptions, then list what remains unknown.

!!! result-check "How to verify the result"
    Suppose the agent finds an example in the documentation for version 2.4, where all blocks, except the last one, have a length of 8 bytes. Does this change the result regarding the short block? The example shows one valid exchange. To change the condition for stopping, we need to find a guarantee for the method being called. Check whether the result will still be valid when dividing those same five bytes into five blocks of one byte each.

## Turning an agent's mistake into an exercise {#agent-learning-lab}

!!! principle "Engineering principle"
    If the agent corrected the error that caused the first line of data to be lost when importing the file, then you have already seen one working solution. **Identify the mechanism that caused the error, remove the details related to that project, and test the same mechanism in another task.** The ability to find similar errors in a new environment shows what rules you have learned to apply.

**First, find the incorrect assumption.** Consider the mistake that the agent made when adding the preview feature to the data import process. For the preview purpose, it created a second name for the source of the lines of data, assuming that this would allow the data to be read independently. As a result, the first line of data disappeared from the import process. To understand the reason for this, we need to figure out where the current position of reading is stored.

In Python, an iterator is an object that keeps track of which element it has reached in the sequence being read. The `next` method retrieves the next element. Calling `list` on the iterator collects all the remaining elements. You can work through this example on paper or by running it in the interactive Python 3 environment using `python3`. Before reading the explanation, guess what will remain to be imported.

```python
rows = iter(["red", "green", "blue"])
preview = iter(rows)
print(next(preview))
print(list(rows))
```

The first line of output is `red` and the second is `['green', 'blue']`. Calling `iter` on an iterator returns that same iterator. Both names refer to one object with a shared read position. Check this with `preview is rows`.

**Then find the boundary of the rule.** Replace the first line with `rows = ["red", "green", "blue"]`, and repeat the same process for the remaining three lines. Now, `rows` is a list. A separate iterator is created to iterate through the list. The list still contains three elements. This experience helps in formulating questions for the review of a real importer. Does it receive a collection that can be iterated over again, or is it already a stream of data that has been processed?

**Finally, change the task.** Imagine that the service receives events one at a time. Before processing each event, it reads the first event to determine the format of the message. It’s not possible to skip the source of the events. How can we process all the events, including the first one, without loading the entire stream? Draw out the sequence of actions for an empty stream, with one event, and three events.

> Act as a mentor. Wait for my decision. If my decision is incorrect, provide me with the input data on which that decision is based, and ask me to predict the outcome. If my decision is correct, change one of the conditions and then ask me what needs to be re-evaluated. Do not send the corrected code to me until I have reviewed it.

!!! result-check "How to verify the result"
    If an event is received, save it for a later time when the format is determined. Then, pass it to the handler. After that, continue reading from the same stream. For an empty stream, the handler is not called. For events `A`, `B`, and `C`, expect calls in the order of `A`, `B`, `C`, each exactly once. Explain why creating a second name for the iterator will not return `A`.
