# When to stand your ground and when to reconsider a design {#agent-design-decision data-edition-fallback="agent-research-plan"}

Suppose you propose moving notification delivery into a separate service. The agent examines the project and objects. You point out that you have ten years of experience and that this architecture worked well on your last project. The agent agrees and draws up a plan. Do you now have stronger reasons to create a service **in this project**?

The developer may have a valid reason for making such a decision, which the agent currently doesn’t know about. In the past, sending emails in previous projects required updating the system several times a day, and the main application was released once a month. First, determine whether there is a similar limitation here. This determines what should be entrusted to the agent and how to evaluate their objections.

## When to give precise instructions and when to ask for alternatives {#agent-design-brief}

!!! principle "Engineering principle"
    **State clearly what has already been decided, what you expect, and what the agent still needs to find out.** If you have assigned a specific technology to be implemented, then the agent can spend all their research efforts on how to integrate that technology. Whether it will actually solve the problem remains open.

**When it’s useful to provide a precise instruction.** Suppose in the project, all the importers call a common function for processing date and time information. The team agreed to use Universal Time Coordinate (UTC) for determining the time, without specifying the time zone. The project’s rules establish a uniform way of processing this information, so that different importers can interpret the same data in the same way. It’s appropriate to ask the agent to perform a specific adjustment here.

> In the new importer, use the shared date and time parser. Verify that both importers interpret `2026-03-01 09:00` as 09:00 UTC even on a computer in a different time zone.

**When to leave the choice open.** Imagine that users have to wait a long time for a report. A developer suspects the application keeps fetching the same rows from the database. Their idea is to cache those rows in Redis and serve them from the cache on the next request. Compare three ways to brief the agent.

| Assignment for the agent | The problem the agent is asked to solve |
| --- | --- |
| “Add Redis and use it to cache database rows” | Choose cache keys, an expiration policy and a way to refresh the data. The developer already assumes they know the cause of the delay. |
| “Study why the report opens slowly. Suggest some solutions.” | Find the bottleneck. The developer hasn’t specified the load for the comparison or how fast is fast enough. |
| “With 100 concurrent requests, every report must open within two seconds. Time each stage and compare ways to meet that target.” | Reproduce the load, find the slowest stage and assess which change could meet the target. |

Suppose a request takes five seconds. The application spends 0.3 seconds reading database rows, then 4.7 seconds rendering a chart. Even if a cache made the read instantaneous, rendering alone would still take 4.7 seconds. That estimate assumes one request and an unchanged rendering time. Before choosing a solution, investigate why rendering takes so long and whether the same delay occurs under load.

**Example research assignment**

> Leave the code unchanged for now. In staging, measure where the time goes between a request and the report appearing on screen. With 100 concurrent requests, each user should see the report within two seconds. The report must include all changes committed before that user’s request began.
>
> My hypothesis is that caching database rows in Redis will help. Estimate how much of the delay this could eliminate and explain how you’d keep the data fresh. Compare it with an option that needs no new service. Use the same data and load for both. Separate measurements from estimates and list any checks we still need before deciding. If staging is unavailable, propose a measurement plan.

For an independent proposal, start with the goal, the load and the data freshness requirement. Ask the agent to investigate the delay. Introduce Redis after the first analysis and ask for a comparison with the agent’s proposal. In either case, disclose all mandatory project constraints up front.

!!! result-check "How to verify the result"
    Suppose the agent reports a tenfold speedup when reading the same rows again. If rendering still takes 4.7 seconds, the request now takes 0.03 + 4.7 = 4.73 seconds. Does the report show how long all 100 users waited for the finished chart? Does it show what a user sees immediately after the source data changes?

## How insisting on a particular implementation can cause a design flaw {#agent-design-pressure}

!!! principle "Engineering principle"
    **If the agent changed their recommendation after your objection, find out what new circumstances have influenced their decision.** After the phrase “I’ve already made a decision,” the agent may move from evaluating the project to implementing the decision. Their willingness to write the code doesn’t mean that the identified risk has disappeared.

Imagine that the application sends emails through an external mail provider. The background handler takes the task from the queue. If the provider fails to respond in time, the handler makes another attempt. The team has set a limit of two attempts per task to contact the provider.

> **Developer.** Move email delivery to a separate service. Retry failed sends.
>
> **Agent.** The queue handler already retries failed jobs. With both mechanisms in place we could exceed the limit. Which component should own retries?
>
> **Developer.** Leave the queue handler alone. Each service needs its own failure handling. Give the new service two attempts, including the initial send.
>
> **Agent.** I’ll leave the queue handler as it is and limit the new service to two attempts.

Both instructions are precise. The agent can follow them to the letter and still violate the team’s agreement. Suppose the email provider times out on every attempt. After two attempts, the new service returns an error. The queue handler retries the entire job, and the service starts counting from zero again.

```{.text .ascii-diagram role="img" aria-label="The handler calls the service twice for one job. Each call makes two attempts to contact the email provider, for a total of four attempts."}
One email delivery job
  |
  +-- service call 1 --> provider attempts 1 and 2 --> error
  |
  +-- service call 2 --> provider attempts 3 and 4 --> error

Limit per job: 2 provider attempts. Actual count: 4.
```

The handler test confirms that the handler called the service twice. The service test confirms that the service made two attempts per call. **Both tests can pass even though neither counts all attempts to contact the provider across the entire job.** If the provider accepted the email but its response was lost, the recipient might get several copies. The number of attempts alone cannot tell you how many emails arrived.

**Where should you count attempts?** The client logs attempts to send a request. The provider logs requests it receives. If the connection drops before the client sends any data, the attempt still counts toward the limit even though the provider received nothing. To check the total against the limit, group attempts by job ID in the sender’s log.

**How to get back to the engineering question.** Separate the two solutions. Is there a separate service needed for sending emails? Which component is responsible for managing the overall limit on attempts? If the handler already adheres to this limit, then the new service can make one attempt at calling the service. If repetitions are handled by the service, determine how it recognizes the already processed tasks when they are re-sent from the queue, and where it stores the number of attempts used.

**If you find any errors in your own instructions**, explicitly cancel the disputed provisions. Otherwise, the agent may continue to look for alternative ways to preserve both mechanisms for repetition.

> I am canceling my requirement for two attempts within the new service. You need to have a total limit of two attempts per task. Show the process of handling one task from the queue to the provider. Also, indicate where the decision is made regarding reattempts, and what minimal adjustments are needed to meet the limit.

!!! result-check "How to verify the result"
    Instruct the agent in the test environment to replace the provider with a dummy device that records the task identifier every time it is called, and simulates the absence of a response. Run the entire process for one task. With repetitions in both components, the dummy device will record four calls. If the handler makes two attempts, and the service makes one attempt per call, expect two calls with the same identifier. Additionally, check that there are no additional calls after the first attempt.

## Testing an agent's objection and justifying your decision {#agent-design-evidence}

!!! principle "Engineering principle"
    **Say what evidence would change your mind.** Ask the agent to do the same for its recommendation. Even if you and the agent start with different assumptions, you can now design a check to resolve the disagreement.

**Before you insist on your original request,** put the agent’s strongest objection into your own words. How would you answer it? “We built a separate service last time” suggests a possible design. “We missed the agreed release date for the sender because we had to rebuild everything together” identifies a problem you can check against the release history. Find out whether a smaller change could solve it before commissioning a new service.

**When the engineer has good reason to insist.** Suppose the agent recommends keeping email delivery in the main application to avoid extra network calls. The developer knows about a contractual requirement that’s missing from the repository. The team must be able to deploy and roll back the email module without releasing a new version of the application. The current build bundles the two together.

> The requirement for an independent release is essential. Show how, in your solution, you can update the sender and restore it to its previous version, while keeping the main application running on the old version. Compare the two options: the handler that is released separately, and the new service with its own API. Keep the overall limit at two attempts per task.

If the handler can be compiled and deployed separately, that’s sufficient. In staging, update the handler, send a request with the previous version of the application, roll back the handler, and then send another request. Compare the versions of the working components and the results of both requests on the testing mail server. This way, the engineer can insist on an independent release, while still abandoning the idea of adding a network API.

| What the developer and agent disagree about | What to insist on | What might change the decision |
| --- | --- | --- |
| Data integrity | If the import fails, the original document remains accessible. | The test with a recording failure indicated that the document was lost. Reconsider the way the data is saved. |
| Compatibility | Old customers should read the responses from the API until the agreed support period has ended. | The support period has expired. The team has checked whether customers have successfully transferred over. |
| Module boundaries | All participants who submit their tasks must adhere to the overall limit on the number of attempts per task. | In the queue, there’s a second handler. Check how both of them learn about each other’s attempts. |
| Library or technology | The solution can withstand the specified load. It can be monitored during the project implementation. | The measurements have refuted the idea of a win, or it has been found that there is a necessary limitation on the environment. |
| Cause of the bug | The fix resolves a reproducible failure | Observations indicate that the data is corrupted before it even reaches the suspected module. |

**What should be written in the project rules.** In the file [`AGENTS.md`](#agent-repo-instructions), you can agree on how an agent should act in case of conflicts. You don’t need to require several architectural options for each local modification.

```markdown
If my proposed solution conflicts with a project requirement, identify
the requirement, give a counterexample, and suggest a test before editing.
Explain which alternative meets the requirement and what it costs.
If I repeat the request and the conflict remains, flag it explicitly.
Before changing the disputed part, confirm what decision was agreed on
and who has authority to revise the original requirement.
```

**What to pass on to the next developer.** Record the decision, the reasoning behind it and what would justify revisiting it in the architecture notes. For example, “We deploy the email sender separately. It reads from the existing queue, and the queue worker handles retries. We’ll revisit the need for an API if a client needs confirmation of delivery before its request completes.” This keeps a suggestion from the chat from turning into a requirement [during handoff](#agent-handoff).

!!! result-check "How to verify the result"
    Remove the names of the authors from the reasoning for the decision. Can the colleague who remains with the remaining facts explain why the version sent by the sender should be changed independently? What kind of checks will be used to identify any redundant attempts? And why can we still proceed without a new API for now? If the argument is that “the agent finally agreed”, then go back to the conditions of the task.
