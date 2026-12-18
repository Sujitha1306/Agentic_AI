# Workflow 3: Parallelization
#
# Several LLM calls run at the same time and we combine the results
# in code. Two common flavours:
#   sectioning -> split the job into independent parts (used here)
#   voting     -> run the same prompt a few times and compare answers
#
# Real world task: a developer asking for a quick review of a small function.
# Three reviewers read it at once, each caring about one thing only:
# bugs, edge cases, and readability.

from concurrent.futures import ThreadPoolExecutor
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


code = '''
def avg(m):
    t = 0
    for x in m:
        t = t + x
    return t / len(m)

# used to show a student's average mark
print(avg([78, 85, 91]))
'''

# each reviewer gets the same code but a different focus
focuses = {
    "bugs": "Look only for bugs: anything that gives a wrong result or crashes.",
    "edge_cases": "Look only at unusual inputs: empty list, text instead of numbers, None.",
    "readability": "Look only at readability: names, comments, simpler ways to write it.",
}


def review(focus):
    return llm(
        "You are reviewing this Python code for a beginner developer. "
        + focuses[focus] + " "
        "Give at most 3 short bullet points on what to change. "
        "If you find nothing, say so.\n\n" + code
    )


# run the three reviews at the same time instead of one after another.
# the calls are just waiting on the network, so threads are enough.
with ThreadPoolExecutor() as pool:
    results = list(pool.map(review, focuses))

# combine the results in plain code, no extra LLM call needed
for focus, result in zip(focuses, results):
    print("\n===", focus.upper(), "===")
    print(result)
