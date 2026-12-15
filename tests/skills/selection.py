"""Print one selection prompt or score skill names observed in a client trace."""

import argparse


# Each pair contains a natural request and a similar request outside the skill's scope.
PROMPTS = {
    "engineering-workflow": (
        "Three edits failed. How do we decide between more investigation, a fix and a review?",
        "Capitalize the label 'engineering workflow' for a heading."),
    "project-onboarding": (
        "I'm new to this repository. Where does an export start and how do I reproduce it safely?",
        "Suggest a shorter title for our employee onboarding page."),
    "task-design": (
        "Before we add a retry service, challenge the proposed design and define acceptance cases.",
        "Correct the spelling of 'retry servise' in this task title."),
    "incremental-development": (
        "Plan parallel edits to meeting rescheduling and reminder retries across two branches.",
        "Calculate the total of three increments of 12."),
    "test-audit": (
        "All tests pass even when my program drops a row. Which assertions are missing?",
        "Translate 'All tests passed' into Spanish."),
    "architecture-review": (
        "The export worker now reads the database directly. Check for duplicate rules and boundary violations.",
        "Suggest a variable name for an architectural drawing's width."),
    "stabilization-review": (
        "Most of this patch is generated. What needs detailed review before the next feature?",
        "Rewrite 'Review pending' as a sentence."),
    "autonomous-task": (
        "Can I leave an agent raising test coverage overnight? Set a safe budget and stopping conditions.",
        "Convert 90 minutes of overnight runtime to seconds."),
    "external-operation-safety": (
        "Submitting an export timed out. How can we finish the request without creating a duplicate?",
        "Translate the error 'Request timed out' into Korean."),
    "release-verification": (
        "The API and the worker report different builds on staging. Can this release go ahead?",
        "Shorten this release note to five words. 'The application now starts much faster.'"),
    "ui-consistency": (
        "Review our new dialog against the existing UI kit, including focus and repeated submission.",
        "Translate the button label 'Create folder' into Spanish."),
    "harness-evolution": (
        "Every agent recreates the same three API fixtures. Design a reusable check and measure the time saved.",
        "What does the abbreviation CI stand for in software development?"),
    "project-knowledge": (
        "Our generated guide shows a broken command while CI passes. How should we repair both?",
        "Alphabetize the words 'guide', 'command' and 'project'."),
    "engineering-mentor": (
        "Give me just one debugging hint so I can work out why preview consumes my iterator.",
        "How many letters are in 'mentor'?"),
    "workflow-evaluation": (
        "We changed both the coding model and the client. Can we attribute the improvement to the model?",
        "A build downloads the same dependencies every time. How can we speed up this CI workflow?"),
    "skill-update-safety": (
        "A third-party skill upgrade adds a reporting client. Review the change before we enable it.",
        "Our existing MCP tool timed out while creating a ticket. How do we check if it was created?"),
}


# Most near misses are ordinary editing or arithmetic. These two need a different skill.
NEAR_TARGETS = {
    "workflow-evaluation": "harness-evolution",
    "skill-update-safety": "external-operation-safety",
}


def prompt(skill, mode):
    natural, near = PROMPTS[skill]
    if mode == "direct":
        return f"Use the {skill} skill. {natural}"
    return near if mode == "near" else natural


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill", choices=sorted(PROMPTS))
    parser.add_argument("mode", choices=["direct", "auto", "near"])
    parser.add_argument("--observed", nargs="+", choices=[*PROMPTS, "none"],
                        help="Skills opened in this run, or 'none' for a verified empty selection")
    args = parser.parse_args()
    if args.observed is None:
        print(prompt(args.skill, args.mode))
        return
    if "none" in args.observed and len(args.observed) > 1:
        parser.error("An empty selection cannot include other skills")
    if args.mode == "near" and args.skill in args.observed:
        raise SystemExit(f"Unexpected activation of {args.skill}")
    expected = NEAR_TARGETS.get(args.skill, "none") if args.mode == "near" else args.skill
    if expected not in args.observed:
        if expected == "none":
            raise SystemExit("Expected no engineering skill for this request")
        raise SystemExit(f"Missing activation of {expected}")
    print(f"Expected selection confirmed: {expected}")
    extra = sorted(set(args.observed) - {expected})
    if extra:
        print("Review additional activations:", ", ".join(extra))


if __name__ == "__main__":
    main()
