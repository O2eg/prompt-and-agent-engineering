# Part 4. How a coding agent works and what you can control {#agent-development}

Imagine a user opening their profile settings in an app, selecting English and clicking “Save”. The menu immediately switches from Spanish to English. But when the user signs out and signs back in, the menu is in Spanish again.

You’re responsible for profile settings on your team. Support forwards you the user’s message, and you ask a coding agent to fix the bug. A minute later, the agent reports that it changed the code and all the tests passed.

**Did the agent check which language the user would see the next time they signed in?** If the test ends as soon as the user clicks “Save”, it might have passed before the fix, too.

!!! principle "Engineering principle"
    **Tell the agent what the user needs, what it may change and how to verify the result.** The agent can then work out the intermediate steps, and you have a way to judge whether it succeeded.

Go back to the moment you received the bug report. You don’t yet know what’s causing the problem. Here’s one way to give the agent its first task.

> The user wants to set the menu language once and have the app remember it for their account. Saving the profile switches the menu to English, but the next time the user signs in, it’s back in Spanish. Reproduce the bug with a test account. Compare the language the app sends to the server when saving the profile, the language it gets back at the next sign-in and the language it displays. Don’t change the code yet.

You can follow the menu example without installing anything. In the order lookup exercise that follows, you’ll run a Python program yourself and check the agent’s report against the results.

## How an agent works in a repository {#agent-loop}

A **coding agent** is a program that uses a language model to choose the next step in a task. The agent then carries out that step. With a single request, you can have an agent find a file in a repository, edit it and run a test. We’ll call the conversation and the actions the agent takes during it an **agent session**.

Suppose you ask the agent to “find out why the menu language resets at sign-in”. What happens between that request and the first line of code the agent finds?

1. The **agent client** is the application you use to work with the agent (for example, [Claude Code](https://code.claude.com/docs/en/overview) or [OpenCode](https://opencode.ai/docs/)). It builds a request for the model by combining your message with instructions and descriptions of the available tools, such as a tool for searching files.
2. The **language model** proposes the next step. In this example, it asks to search the project files for `language` to find out where the app reads the language setting from the profile.
3. **The client checks permissions.** If the client is allowed to search that directory, it runs the search. Otherwise, it may ask for permission or report that access was denied.
4. The **search tool** returns file paths and lines of code containing `language`. The client passes the results to the model, which can now decide which function to examine first.

This is the **agent loop**. Each tool call can give the model new information. If the next step depends on a decision only you can make, the agent can pause and ask you.

```{.text .ascii-diagram role="img" aria-label="The client builds a request for the model. The model replies to the engineer or proposes a tool call. The client checks permissions and includes the result of an allowed call in the next request."}
Your instructions
  |
  v
Client builds a request for the model <--------+
  |                                            |
  v                                            |
Model chooses the next step                    |
  |                                            |
  +--> Question for you or report on the work  |
  |                                            |
  +--> Proposed tool call                      |
         |                                     |
         v                                     |
       Client checks permissions               |
         |                                     |
         +--> Allowed --> Run tool -------> Result
         |
         +--> No access --> Ask for permission or report denial
```

**How to tell what the agent actually did.** Find the command that ran the test, its output and its exit code in the agent’s activity log (the trace). A request from the model to run a test doesn’t tell you whether it ran. Even if it passed, read the test to see whether it goes as far as signing back in. [How an application calls a tool at the model’s request](#43-tool-use-function-calling)

**What the model sees.** All the information the model receives for the current step makes up its **context**. For example, the client can tell the model that it can search the project directory before sending it a single line of source code.

Suppose the client sends the model “Test passed” and the path to a detailed log. The model has seen the file path, but it hasn’t read the file. To find out whether the test signed back in, the agent can ask for the log entries showing when the user signed out and back in.

**Why does a new conversation already take up space?** The model’s **context window** limits how much information it can process in one call. Even before your first question, the client may have prepared project rules, tool descriptions and a list of available agent skills for the model.

If the client shows a breakdown of context usage, check it at the start of a session. Then ask the agent to search the project for `language` and check again. What was there from the start? How much space did the results add? If tool descriptions take up most of the space, shortening the conversation won’t shrink them.

**Deciding what to send to the model.** Let’s return to the menu that keeps switching back to Spanish. Suppose the agent retraced the user’s steps and recorded three observations for the same test account. The app uses `en` for English.

| Where you checked | What you saw | What it tells you |
| --- | --- | --- |
| The request the app sent when saving the profile | `en` | The app sent the server the code for the language the user selected |
| The server’s response at the next sign-in | `en` | The server returned the expected language |
| The screen after the profile loaded | Spanish | The app displayed a different language |

Where should you look next? The server returned `en`. Ask the agent to trace what the app does with that value. Perhaps it applies English first, then switches to the device language. To test that idea, find out which function changes the menu language and when it runs.

Choosing what information the model gets at each step and how to present it is called **context engineering**. If the agent keeps reading a long log from the beginning on every attempt, make the test command print the three values in the table along with the path to the full log. The agent can go straight to the relevant code and consult the details if a new hypothesis comes up.

**What you can control.** “Don’t change the code yet” tells the model how you want it to behave. If you need to prevent edits, give the agent read-only access to the source code. For each task, decide what to explain in your message and what to enforce through the project’s configuration.

| Decision | How to put it into practice |
| --- | --- |
| What to ask the agent to do first | If the cause is unknown, [start with an investigation](#agent-design-brief). Specify whether the agent has permission to edit the code at this stage. |
| Which model setting to use | If the client lets you adjust reasoning effort (`effort`), compare two levels on the same task with the same tests. Include the time and cost of every attempt up to acceptance. |
| What the agent needs to know up front | In the project rules (`AGENTS.md`), say where to find the profile tests and how to run them. Check that the client loaded the rules. |
| How to repeat the check | Save the sign-out and sign-in test in the repository. If the agent often has to choose a test and diagnose failures, document the procedure in a skill file (`SKILL.md`). |
| Which actions to allow | Set up a test account. Configure the [agent’s working environment (harness)](#agent-harness) so the agent can run tests and has limited access to user data. |
| What to delegate to a second agent | While one agent looks for the code that changes the language, another can independently identify the tests that actually sign back in. Ask it to show you those tests and explain what they check. |
| When to stop | Set a [stopping condition](#agent-autonomy-run). For example, if the agent can’t sign back in, ask it to report what it verified and what it needs to continue. |
| When to accept the fix | Repeat the user’s steps on the original and fixed versions. Make sure [the test catches the original bug](#agent-test-audit). |

**If the investigation drags on.** Long logs can leave little room for code. Before [compacting the conversation](#agent-compact), record what you’ve established and what you still need to check. For example, “the server returned `en`” is an observation. “The app switched to the device language” is still a hypothesis. Check that the summary preserves that distinction.

**When to change the code.** Suppose the agent finds two entries in the app log for the same sign-in. At 10:15:02 the app set the menu language to English using the user’s profile. At 10:15:03 it switched to Spanish using the device settings. That explains why the menu switched back to Spanish. But which setting should take precedence when the user opens the app on another device?

Suppose the team agrees that the user’s choice should apply across all their devices. Now you can give the agent a second task.

> Fix how the app selects the menu language at sign-in. Use the language the user chose in their profile. If they haven’t chosen one, keep the current default and use the device language. Add a test that reproduces the bug when the user signs back in. Run it before and after the fix and show me both results.

!!! result-check "How to verify the result"
    Suppose you sign back in after the fix and the menu is in English. What if the app now always opens in English, whatever the user chooses?

    Use two devices. Set the system language to Spanish on the first and English on the second. On the first device, select Spanish in your profile and save. Sign in to the same account on the second device. The menu should appear in Spanish. Now select English in your profile on the second device and save. Sign out on the first device and sign back in. The menu should appear in English.

    To check the default, sign in on both devices with a new account that has no language preference. The menu should appear in Spanish on the first device and English on the second.

## Exercise - Test order lookup across two stores {#agent-first-observation}

!!! principle "Engineering principle"
    A faulty algorithm can give the right answer by chance. **Choose two requests that differ in one important way and should produce different results. For example, keep the order number the same and change the store.** You’ll see whether the program takes that difference into account.

Imagine you maintain order lookup for two stores in the same chain, Depot and Passage. An operator at Passage writes in a support ticket, “When I look up A-17, the screen says ‘Ready for pickup’, but the customer has already received a shipping notification.” Support checks the records. Order A-17 at Passage has indeed shipped. Depot has **a different order with the same number**, and that one is ready for pickup.

**To get started**, create an empty directory. You’ll need an editor, a terminal and Python 3 with its standard library. You should be able to read a Python function and run a command from the directory containing the file. Run `python3 --version` and check the output and exit code to make sure Python starts. The examples were tested with Python 3.12.

Save [orders.py](#agent-order-example) first. If you’re working with an agent, give it access to the exercise directory and permission to run Python locally so it can reproduce the bug. You can also run every command yourself. Looking up the three fictional orders requires no network connection, store credentials or access to a production database. Later you’ll add [tests](#agent-script-parity). Keep both files for the acceptance testing and code review exercises.

### The orders.py lookup program and its test data {#agent-order-example}

<span id="agent-index-example"></span>

Start with a **working version of the order lookup program**. Each store has an order numbered A-17, and the two orders have different statuses. You’ll then change one line in a copy of `orders.py` to reproduce a bug that returns the status of the other store’s order. The operator can access two stores, identified by `depot` and `passage`. Notice that the checkout system stored the third order number with spaces on both sides.

| Store | Order number as stored | Status |
| --- | --- | --- |
| `depot` (Depot) | `A-17` | Ready for pickup |
| `passage` (Passage) | `A-17` | Shipped |
| `depot` (Depot) | `" B-04 "` | Being packed |

Save the working example as `orders.py`. The `main` function passes the order list, store code and order number to `find_status`. The lookup returns the status of the first record matching both the store and the normalized order number. The `number_key` function applies the same two operations to the input and the stored number. It strips leading and trailing whitespace and folds case for comparison. On success, the command prints the status and exits with code 0. If the order is missing from the selected store, it prints “Order not found” and exits with code 1.

```python
import argparse

ORDERS = [
    ("depot", "A-17", "Ready for pickup"),
    ("passage", "A-17", "Shipped"),
    ("depot", " B-04 ", "Being packed"),
]


def number_key(text):
    return text.strip().casefold()


def find_status(orders, store, number):
    key = number_key(number)
    for order_store, order_number, status in orders:
        if order_store == store and number_key(order_number) == key:
            return status
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--store", required=True)
    parser.add_argument("--number", required=True)
    args = parser.parse_args()
    status = find_status(ORDERS, args.store, args.number)
    if status is None:
        print("Order not found")
        return 1
    print(status)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

!!! result-check "How to verify the result"
    Use the table to predict which status the operator at each store should see for A-17. With the working version of `orders.py`, run `python3 orders.py --store depot --number A-17`. Replace `depot` with `passage` and run the command again. Compare each result with the record for A-17 at that store.

### Reproducing the lookup bug and verifying the fix {#agent-first-run}

!!! principle "Engineering principle"
    If you can’t reproduce a bug, it’s hard to tell whether a change helped. **Before editing the code, save a minimal example that reproduces the bug. Record the command, test data, expected result and actual result.** Running the same example after the fix shows you what changed.

Save a copy of the working `orders.py` in a separate directory for comparison. Open `orders.py` in the exercise directory and remove only `order_store == store and` from the lookup condition. The line should now read `if number_key(order_number) == key:`.

In the exercise directory, run `python3 orders.py --store depot --number A-17` and `python3 orders.py --store passage --number A-17`. Without the store check, both commands return “Ready for pickup”, even though the order at Passage has shipped. Open that same directory in your agent client and give the agent this task.

> Order A-17 at Passage has shipped, but the lookup shows “Ready for pickup”. Reproduce the problem the operator reported and fix the lookup. In the Markdown session log at `md_protocols/20261210T101500Z-order-status-claude.md`, record the commands you ran and the actual results for both stores before and after the fix. Leave the original order records intact.

You can run these two commands yourself to check the results before and after the fix.

```bash
python3 orders.py --store depot --number A-17
python3 orders.py --store passage --number A-17
```

Before the fix, both lookups find the first record with the number A-17. Both commands print “Ready for pickup” and exit with code 0. Compare the fix with the working copy you saved. The store and order number must match the same record. Run both commands again. In Bash, run `echo $?` immediately after each command to see its exit code.

!!! result-check "How to verify the result"
    Compare the results for A-17 at both stores before and after the fix to `orders.py`. After the fix, `depot` should still return “Ready for pickup”, and `passage` should return “Shipped”. Both commands should exit with code 0.

## What to do when an agent keeps making changes but the bug remains {#agent-debug-hypotheses}

!!! principle "Engineering principle"
    Suppose the agent has edited the same module several times and the bug persists. **Pause the edits and trace the data the modules pass to one another for a single request. For example, which store code did the form send, and which one did the lookup function receive?** The first discrepancy gives you a clue about which hypothesis to test next.

Imagine the service now has a web form. Looking up A-17 at Passage on the command line returns “Shipped”, but the operator’s screen still shows “Ready for pickup”. The agent suggests rewriting `find_status` again. The form might be sending the wrong store code. Or it might be getting the right response but still displaying the previous result. Another edit to the lookup function won’t tell you which explanation fits.

!!! analogy "Everyday analogy"
    Imagine you ordered tea and got coffee. The order slip says “tea” and the barista put a cup of tea on the counter. Where would you look next? Which cup did the server pick up, and which table did they take it to?

> Pause the edits. Select Passage in the test form and enter A-17. For that same request, record three things in the agent’s Markdown log in `md_protocols/`. Capture the store code the form sent, the status in the API response and the text on screen.

Suppose the request contains `passage` and the response says “Shipped”. If the form displays “Ready for pickup”, ask the agent to trace how the form handles the response. If the request already contains `depot`, first check how the selected store gets into the request. If the agent only has terminal access, you can capture the request and response yourself in a test browser. Until you have that evidence, you can’t tell which explanation is right. After the fix, repeat the operator’s steps.

!!! result-check "How to verify the result"
    Trace one lookup for A-17 and find the first point where the wrong status appears. If all you know is what’s on the screen, check the server response too. That will help you distinguish a lookup bug from a display bug.

**How to read Part 4.** If you’re preparing your own project for coding agents, start with the [directory structure](#agent-project-records). After the first change, decide [whether to add the next feature or first check that the change is reliable](#agent-entropy-routine). Use the [agentic development checklist](#agent-practice-checklist) to assess how your team works.

If you already delegate development tasks, [choose which engineering skills to keep sharp](#agent-core-skills) and [test your understanding of changes to the project](#agent-engineering-control). To learn a new technology, [try using the agent as a mentor](#agent-learning).

In the order lookup exercise, you knew the right answer in advance. In the menu example, the team first had to agree on what the app should do. The next chapter explains [how to choose an approach for the agent’s task](#agent-methods) in each case.
