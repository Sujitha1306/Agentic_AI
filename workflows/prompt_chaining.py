# Workflow 1: Prompt Chaining
#
# One big job is split into small steps. The output of one step
# becomes the input of the next one. Between steps we can add a
# plain code check (a "gate") to stop early if something looks wrong.
#
# Real world task: an app team reading a review from the Play Store.
#   step 1 -> find the problem the user is talking about
#   step 2 -> decide if it is a bug or not
#   gate   -> stop if it is not a bug
#   step 3 -> write a short bug note for the developers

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
    print("-"*50)
    print(response)
    print("-"*50)
    # the reply is a list of blocks (thinking, text, ...), we only want the text
    return "".join(block.text for block in response.content if block.type == "text")


app_review = """
2 stars. I like this notes app but since the last update it crashes
every time I try to attach a photo to a note. I am on Android 14.
"""

# step 1: find the problem in the review
problem = llm(
    "Read this app review and write the user's problem in one short sentence. "
    "Nothing else.\n\n" + app_review
)
print("--- problem found in the review ---")
print(problem)

# step 2: decide if it is a bug, using the output of step 1
decision = llm(
    "Is this problem a bug in the app (something broken), or something else "
    "(a feature request, a price complaint, general feedback)?\n"
    "First line of your reply must be BUG or NOT_BUG. Then give one line of reason.\n\n"
    "Problem: " + problem
)
print("\n--- decision ---")
print(decision)

# gate: no point sending it to the developers if nothing is broken
if not decision.strip().upper().startswith("BUG"):
    print("Not a bug, no note sent to the developers.")
    raise SystemExit

# step 3: write the bug note, using the output of step 1
bug_note = llm(
    "Write a short bug note for the developers with these lines: "
    "Title, What happens, Device, When it started. "
    "Only use facts from the review. Reply with only the note.\n\n"
    "Review:\n" + app_review + "\n\nProblem:\n" + problem
)
print("\n--- bug note for the developers ---")
print(bug_note)
