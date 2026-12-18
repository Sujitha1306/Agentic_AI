# Workflow 5: Evaluator-Optimizer
#
# One call writes something, a second call judges it against clear rules.
# If it fails, the feedback goes back to the writer and it tries again.
# The loop ends when the evaluator is happy or we run out of tries.
#
# Real world task: writing the error message an app shows when a
# photo upload fails.

from pathlib import Path

import anthropic
from dotenv import load_dotenv

# read ANTHROPIC_API_KEY from the .env file sitting next to this script
load_dotenv(Path(__file__).parent / ".env")

client = anthropic.Anthropic()  # uses the key we just loaded
MODEL = "claude-haiku-5-5"


def llm(prompt):
    """Send one prompt to Claude and return the text of the reply."""
    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        messages=[{"role": "user", "content": prompt}],
    )
    # the reply is a list of blocks (thinking, text, ...), we only want the text
    return "".join(block.text for block in response.content if block.type == "text")


situation = (
    "A user tried to upload a 25 MB photo as their profile picture. "
    "The server rejected it with error 413 because the limit is 10 MB."
)

# the rules the evaluator checks. the writer sees them too.
rules = """
1. Under 25 words.
2. Says what went wrong in plain words (the photo is too big).
3. Mentions the 10 MB limit.
4. Tells the user what to do next.
5. No technical words like error 413, server or payload, and does not blame the user.
"""

MAX_TRIES = 3
feedback = ""
message = ""

for attempt in range(1, MAX_TRIES + 1):
    # generator: write it (or rewrite it using the last feedback)
    prompt = (
        "Write the error message the app shows to the user.\n\n"
        "What happened: " + situation + "\n\nRules:" + rules
    )
    if feedback:
        prompt += (
            "\nYour previous attempt:\n" + message +
            "\n\nIt was rejected for this reason:\n" + feedback +
            "\n\nWrite an improved version."
        )
    prompt += "\nReply with only the message text."
    print("-"*100)
    print("Prompt:", prompt)
    print("-"*100)
    message = llm(prompt)
    print("\n--- attempt", attempt, "---")
    print(message)

    # evaluator: a separate call that only judges, it does not rewrite
    verdict = llm(
        "Check this app error message against the rules.\n\n"
        "What happened: " + situation + "\n\n"
        "Rules:" + rules + "\nMessage:\n" + message + "\n\n"
        "First line of your reply must be PASS or FAIL. "
        "If FAIL, say on the next lines which rules are broken and how to fix them."
    )
    print("evaluator:", verdict)

    if verdict.strip().upper().startswith("PASS"):
        print("\nAccepted after", attempt, "attempt(s).")
        break

    # keep the feedback for the next round
    feedback = verdict
else:
    # the loop finished without a PASS
    print("\nStill failing after", MAX_TRIES, "tries, using the last version.")
