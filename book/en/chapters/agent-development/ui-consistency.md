# Keeping the graphical user interface (UI) consistent during agentic development {#agent-ui-consistency data-edition-fallback="agent-harness-interfaces"}

Suppose your users know the Create Folder dialog by heart. They know where to type the name and which button to press. You ask an agent to add a Create Group dialog. It uses the project’s own fields and buttons and saves the group correctly. Why do users still have to hunt for the familiar button?

**UI** (from English *user interface*) means “user interface”. Using two windows as examples, we’ll discuss how to describe the graphical interface of an application for an agent. Which elements should be taken from the project library? Where should they be placed? And how should they respond to user actions?

## Why a UI kit alone cannot make application dialogs consistent {#agent-ui-composition}

!!! principle "Engineering principle"
    **Provide the agent with a sample of the entire window, and explain the role of each element.** The UI kit library may provide several acceptable options for the button. Which option to use as the main button, and where to display the reason for the rejection, depends on the scenario.

**Try to conduct a review.** Below are two prototypes from the example application. In both cases, the user has already entered a name that is already taken. The team has agreed on the first prototype. In the second case, the agent used the same components. What differences will make it necessary for the user to find an alternative way to perform the same action again?

<div role="img" aria-label="In the approved Create folder dialog the title is on the left, the error is under the field and the lower right has Cancel followed by a highlighted Create button. The new Create group dialog centers the title, reverses the buttons on the left, highlights Cancel and puts the error below them.">
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,21rem),1fr));gap:1rem;margin:1rem 0">
  <div style="display:grid;gap:.45rem">
    <strong><code>A</code>. Approved dialog</strong>
    <div style="background:var(--panel);border:1px solid var(--line-strong);border-radius:.5rem;padding:1.2rem">
      <div style="font-size:1.15em;font-weight:700;margin-bottom:1rem">Create folder</div>
      <div style="font-size:.9em;color:var(--muted)">Name</div>
      <div style="margin-top:.25rem;padding:.45rem .7rem;border:1px solid var(--line-strong);border-radius:.3rem;background:var(--input-bg)">Materials</div>
      <div style="color:var(--quiz-incorrect);font-size:.9em;margin-top:.25rem">This name is already taken</div>
      <div style="display:flex;flex-wrap:wrap;justify-content:flex-end;gap:.6rem;margin-top:1rem">
        <span style="padding:.3rem .9rem;border:1px solid var(--line-strong);border-radius:.3rem">Cancel</span>
        <span style="padding:.3rem .9rem;border:1px solid var(--accent);border-radius:.3rem;background:var(--accent);color:var(--accent-contrast);font-weight:700">Create</span>
      </div>
    </div>
  </div>
  <div style="display:grid;gap:.45rem">
    <strong><code>B</code>. New dialog</strong>
    <div style="background:var(--panel);border:1px solid var(--line-strong);border-radius:.5rem;padding:1.2rem">
      <div style="font-size:1.15em;font-weight:700;margin-bottom:1rem;text-align:center">Create group</div>
      <div style="font-size:.9em;color:var(--muted)">Name</div>
      <div style="margin-top:.25rem;padding:.45rem .7rem;border:1px solid var(--line-strong);border-radius:.3rem;background:var(--input-bg)">Materials</div>
      <div style="display:flex;flex-wrap:wrap;gap:.6rem;margin-top:1rem">
        <span style="padding:.3rem .9rem;border:1px solid var(--line-strong);border-radius:.3rem">Create</span>
        <span style="padding:.3rem .9rem;border:1px solid var(--accent);border-radius:.3rem;background:var(--accent);color:var(--accent-contrast);font-weight:700">Cancel</span>
      </div>
      <div style="color:var(--quiz-incorrect);font-size:.9em;margin-top:.25rem">This name is already taken</div>
    </div>
  </div>
</div>
</div>

**What changed in dialog `B`?** Cancel moved to the right of Create and took on the primary action color. A user who corrects the name and clicks the highlighted button out of habit risks losing their input. The button group moved to the left, the title moved to the center and the error message now appears below the buttons, far from the field that needs attention.

<details open>
  <summary style="cursor:pointer;color:var(--accent-fg);font-weight:700">Revised Create group dialog</summary>
  <div role="img" aria-label="Corrected dialog. The title is on the left, the error is below the field and the actions are at the bottom right. Create is highlighted." style="max-width:32rem;margin:1rem auto;background:var(--panel);border:1px solid var(--line-strong);border-radius:.5rem;padding:1.2rem">
    <div style="font-size:1.15em;font-weight:700;margin-bottom:1rem">Create group</div>
    <div style="font-size:.9em;color:var(--muted)">Name</div>
    <div style="margin-top:.25rem;padding:.45rem .7rem;border:1px solid var(--line-strong);border-radius:.3rem;background:var(--input-bg)">Materials</div>
    <div style="color:var(--quiz-incorrect);font-size:.9em;margin-top:.25rem">This name is already taken</div>
    <div style="display:flex;flex-wrap:wrap;justify-content:flex-end;gap:.6rem;margin-top:1rem">
      <span style="padding:.3rem .9rem;border:1px solid var(--line-strong);border-radius:.3rem">Cancel</span>
      <span style="padding:.3rem .9rem;border:1px solid var(--accent);border-radius:.3rem;background:var(--accent);color:var(--accent-contrast);font-weight:700">Create</span>
    </div>
  </div>
</details>

In this project, both windows create an object with a specific name. There’s a reason why a common template should be used. To ensure irreversible deletion, the set of actions required and the choice of the default safe action are determined separately.

**Decisions to record in the project’s design system**

| Level | What to look for in the project | How the agent might deviate |
| --- | --- | --- |
| Design tokens - named values for styling purposes | The color of the error message for the current theme, the typography of the title, and the standard spacing between fields. | Copy the color from the light-colored theme directly into the code. In the dark-colored theme, the text will be difficult to read. |
| UI Kit | The completed field with the signature and errors. Buttons with primary and secondary functions. | Create a local copy of the button, by skipping the waiting state. |
| Dialog pattern | The overall layout of the title, content, and action areas | Reorganize the window and change the order of familiar actions. |
| Interaction rules | Where does the focus go? What does “Enter” do? How can we preserve the input when there’s an error? | Visually replicate the shape, but two requests need to be sent when double-clicking. |

The names and positions of the elements in this example refer to one application. In projects for other platforms or languages with different writing styles, the order may vary. Compare windows with the same purpose under identical conditions.

!!! result-check "How to verify the result"
    Suppose a developer asks the agent to replace all the buttons with components from the UI kit. Would that fix dialog `B`? The buttons already come from the library. Restore the primary action, button order and error placement, then test what happens after the user corrects the name.

## Asking an agent to create a dialog that fits your application {#agent-ui-brief}

!!! principle "Engineering principle"
    **Ask the agent to find a window with similar user actions in the application during the editing process.** Let the agent show what can be taken from the existing template, and what needs to be added. If we start with an empty window, the agent will have to make dozens of minor decisions again, which the team has already made before.

Suppose the agent needs to create a window for creating groups. Which of the two existing windows should be chosen as a template? In the window for creating folders, there is only one field for the name, along with a check for uniqueness. In the window for managing group members, there is a table, search functionality, and batch actions. Based on the name, the agent can choose the second window. Regarding the user’s actions, the first window is more suitable.

**Example brief before writing code**

> Study the rules for formatting windows in the application. Examine the component library (UI kit), as well as two windows that have similar behaviors. Identify the common pattern used to create objects with the same name. Name the files, components, and states that it already supports. Check which of the old windows are considered exceptions.
>
> For the window used to create a group, show where you can enter the title, margins, fields, buttons, and error messages. Describe the process of entering data via the keyboard, waiting for a response from the server, and re-sending the request after correcting the name. Note the differences between this window and the window used to create a folder, and explain what requirements it fulfills.
>
> Don’t change the code yet. If there’s a component that’s missing, indicate the missing behavior and show where it is still needed.

In the example application, the agent found `CreateByNameDialog`. This component already manages the header, fields, errors, and the order of the buttons. For the object that is being created, you need to pass in the translated labels and the save operation. The group form can use the same component with its own API calls. Transferring the permission checks from the folder window would be a mistake.

**After agreeing on the plan, indicate which differences are acceptable.** Also, request that the new version be presented in the same conditions as the baseline version. A list of reused components helps to verify the code. Images and interaction scenarios help to test the results for the user.

**What to leave to the next agent.** After accepting the group window, ask the agent to [formulate a rule for the project](#agent-rule-adoption). This rule can be added to the `AGENTS.md` file in the code directory of the application’s windows.

> For creating objects with a single name, use `CreateByNameDialog`. Make sure to check the dialogs for creating folders and groups as well. The order of the buttons and the layout of the errors are determined by the template. When a name is already taken, make sure that the entered text has been saved and can be corrected. While the server is processing the request, double-clicking the Enter key should not send a second request. If additional fields are needed for creation, first find a form in the project that has a similar set of fields.

!!! result-check "How to verify the result"
    Give the agent the task of creating a window for renaming a group. What’s the difference between this and creating a group? Show the current name, determine what will happen when the renaming is confirmed without any changes, and check the cancellation option. If the scenario for creating a group doesn’t answer these questions, then the agent should find an example of how to rename a group or clarify the requirements.

## Reviewing a dialog's appearance with an agent {#agent-ui-review}

!!! principle "Engineering principle"
    **For reviewing the new window of the application, carefully check the selection of components, their placement, and how the program responds to user actions.** From the source code, it’s clear where the color comes from. From the screenshot, it’s clear whether the text is readable. To test the keyboard functionality, you need to run the application.

| Check | What to ask the agent to do | What defect it catches |
| --- | --- | --- |
| Static analysis | In the code of the screens, identify direct calls to prohibited components, local colors, and padding methods that are used in place of tokens. Take into account the allowed exceptions. | The new window uses a fixed color instead of the error color from the theme. |
| Architecture review | Compare the new form with the general template, and identify the actions that are implemented repeatedly. | The selection of the main button and the blocking of repeated sends are now supported in two locations. |
| Visual comparison | Through the [UI harness](#agent-harness-interfaces), open two windows in the same state. Save the paired snapshots. | In the new format, the long error message covers the buttons or moves the window beyond the boundaries of the screen. |
| Interaction test | Complete the form using the keyboard. Wait for a response from the test server. Send the request again, and count the requests. | The focus has been lost. The entered name disappears, or two groups are created instead. |

**Comparison scenarios.** Prepare test data in which both the folder and the group have the same long name. Open each form empty. Enter the assigned name, wait for an error message, correct the name, and save it. Repeat this process in both light and dark themes, with the window minimized, and using long captions in another supported language. Also, check the status when the response is delayed. For a specific product, choose combinations where errors have already occurred.

**Instructions for an independent review agent**

> Open the windows for creating a folder and group on the same version of the application, with the same window size and text scaling. Compare the headers, fields, error messages, buttons, and the order of focus. For any discrepancies, provide a pair of screenshots or a log of actions taken. Indicate the component involved, its impact on the user, and the rule that was used for comparison. List the allowable differences separately. Keep the code and the reference screenshots unchanged.

If the agent client does not allow the application to be opened, or if the model cannot process the images, request a script review and submit the images for review by the developer. In the report, clearly separate the results of the source code verification from the visual comparison that was performed.

!!! result-check "How to verify the result"
    Suppose the agent showed a screenshot of the window with the “Create” button inactive during the waiting period for a server response. Ask the agent to try sending the Enter key again during the waiting period. By checking the log entries and the identifiers of the created groups, you can verify that repeated presses did not result in the creation of a second group. The screenshot does not confirm this.

## How visual regression tests use reference screenshots {#agent-ui-golden}

!!! principle "Engineering principle"
    **First, agree on the appearance of the new window.** Then save the approved version as a reference for future versions. Automatic comparison may reveal that the window has changed. The decision regarding whether changes are allowed remains with the command.

The visual regression test compares the current image with a captured image of the same window in the same state. This captured image is called a *golden image*, and the process of checking it is called a *golden test*. For a new window in the group, the window of the folder can be used as an example for layout comparison. Comparing them pixel by pixel is meaningless, as their headers are different.

1. **Prepare a reproducible state.** Save the data, language, theme, fonts, scale, and window size. Wait for the content to be loaded and the animation to complete. If there are clocks in the image, set a test time for them. For different platforms, save separate reference images if necessary.
2. **Save the first baseline after the review.** For the error that occupies that name, it could be the file `create-group/duplicate-name.dark.ru.png`. Save the command to run along with the information about the environment. For comparison purposes, you can use [Playwright snapshots](https://playwright.dev/docs/test-snapshots) or [matchesGoldenFile in Flutter](https://api.flutter.dev/flutter/flutter_test/matchesGoldenFile.html).
3. **If there are any discrepancies, examine the three images.** Open the reference image, the current image, and the image showing the differences. If all the labels have shifted, check the fonts and scale. If only one line has been cut off, verify the size of its container and the translation. Increasing the tolerance for discrepancies may hide the actual defect.
4. **Separate the correction and updating of the baseline.** In case of accidental changes, restore the aligned state. In case of intentional changes, indicate the affected states in the review, and update the approved baselines along with the implementation. Do not ask the agent to automatically re-record all images whenever the test fails.

!!! result-check "How to verify the result"
    In a separate copy of the application, swap the positions of the main and secondary buttons. The comparison should detect this rearrangement. Put the buttons back in their original positions, and only change the handler for the Enter key. The snapshot may match the baseline. The error should be detected by the keyboard handling script.

## When to extend a UI kit and how to audit application screens {#agent-ui-audit}

!!! principle "Engineering principle"
    **Before making mass changes to the screens, figure out why developers and agents tend to skip using the ready-made components from the application library (UI kit).** If the library doesn’t support the desired state, forbidding local solutions will leave each team with the same unsolved problem.

| Finding across several screens | What to check before changing the UI kit |
| --- | --- |
| The appropriate component exists, but the agent doesn’t find it. | Is there an example in the catalog with the name of a user script, along with a link to the project’s rules? |
| To use this component, you need to write the same wrapping code every time. | Is it possible to simplify the invocation or to move the general behavior into a template? |
| The form doesn’t know how to display any errors from the server related to the field. | Does this requirement apply to other forms as well? Is it possible to add a state without changing the existing behavior? |
| The instructions point to an obsolete component | Does the new agent find the working version without hints after fixing the link? |
| The required component really is missing | For what purposes does this new element be needed? What states and ways of control does it need to support? |

**How to expand the library.** For example, in three forms, developers independently added a “Retry” button in case of an error during the loading of the list. First, determine whether you can safely retry the reading process in all three cases. If yes, pass the operation of retrying the loading to a common component as an optional parameter. Show the normal state and the failure state with retrying in the directory. Transfer one form to the component, check the previous forms without the new parameter, and then transfer the rest of them. For the operation that creates a record, carefully consider the consequences of retrying the process separately.

**Task for independent audit.** Suppose there are 150 screens in the application. At first, pick five different windows. Among these windows, there should be a consistent example, a known violation, and a justified exception. Compare the findings of the agent with those of the interface developer. Only after that, proceed with the [long-term verification](#agent-autonomy-fit).

> Create a list of the screens that are part of the application’s workflow. Additionally, identify the dialogs that are opened from the code. Compare each of these screens with their corresponding templates. Work in read mode; run the scenarios using test data. After processing each of the ten screens, save the report. There are two hours allocated for this audit task. Stop earlier if you lose access to the application or if the rules in place conflict with each other.
>
> For each observation, indicate the screen, file, component involved, the violated rule, and the confirmation. Indicate separately those screens that were only understood through the code alone. Group repetitions by common causes. Save the list of unverified states. Do not change the implementations or benchmarks.

**How to read the report.** In our example, the agent found 150 screens and reviewed the code on each of them. We were able to open 120 of these screens. On 18 of these screens, a long signature covers the main button. If 15 of these screens use the same template, start by reproducing the error in that template. The remaining three screens need to be checked separately. For the 30 inaccessible screens, visual inspection remains necessary.

After agreeing on the details, correct the overall template for each branch. Demonstrate the changes in the typical case as well as in the complex scenario with a long translation. Before transferring to other windows, check the existing users, including those who have no complaints. Fix any identified limitations in the UI kit and automatic verification processes.

!!! result-check "How to verify the result"
    Repeat the audit on the same set of windows. Check the list of specific deviations and the previously agreed exceptions. If the agent now opens only 90 screens instead of 120, then the reduction in the number of issues does not necessarily mean an improvement. Indicate which problems have been fixed, which have arisen, and which cases are no longer being checked.
