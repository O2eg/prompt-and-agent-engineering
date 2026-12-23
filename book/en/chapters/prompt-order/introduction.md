# Part 3. How prompt order affects the answer {#llm}

## Which photo moderation prompts will we compare? {#_11}

Suppose your moderation policy prohibits publishing photos of famous people. A classifier occasionally approves one anyway. Would moving the rule ahead of the photo description change its decision? For a first pass, start with the [four-way comparison](#2), try the [classification template](#11_1) and work through the [checklist](#14-).

!!! use-cases "When this helps"
    - Check whether moving instructions to the start changed classification accuracy.
    - Isolate what helped when a colleague both moved a rule and removed part of a description.

To isolate the effect of block order, prepare two requests for each photo. Place the rule prohibiting publication of photos of famous people before the photo description in the first request and after it in the second. Keep the model, message roles, separators and wording of both blocks unchanged. Compare each decision with the moderator’s decision recorded in advance.

## When to enforce a photo publication rule in code {#1-llm}

If the presence of a famous person is the only reason to block a photo, a verified Boolean `famous_person` flag is enough. In Python, first map `YES` to `True` and `NO` to `False`. Then compute `can_be_used = not famous_person`. Applying `not` directly to either `"YES"` or `"NO"` gives `False` because both strings are nonempty. Send the photo for review if the value is missing or unknown.

!!! distinction "Commonly confused terms"
    - **Feature extraction.** The model infers from a photo description whether a famous person appears. Check the `famous_person` field.
    - **Applying the rule.** Test the function without calling the model. For `famous_person = True`, expect `can_be_used = False` (block). For `famous_person = False`, expect `can_be_used = True` (allow).

In the [next example](#2), we ask the model to decide for itself whether the image can be published or not. This way, we can check whether the model’s decision changes when the rules and descriptions of the image are rearranged.
