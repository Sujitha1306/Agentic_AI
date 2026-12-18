# Workflow 2: Routing
#
# First call looks at the input and decides what kind it is.
# Then we send it to the prompt that is built for that kind.
# Each route can have its own instructions, so none of them
# has to be good at everything.
#
# Real world task: the help chat of a music streaming app.
#   router -> login / payment / app_problem
#   then the matching support prompt writes the reply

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


# one specialist prompt per route
routes = {
    "login": "You help users who cannot sign in. Tell them to tap 'Forgot password' "
             "on the login screen and check their email. Never ask for their password.",
    "payment": "You help with subscription and payment questions. Explain where to see "
               "the plan and bills in Settings > Subscription. Do not promise a refund, "
               "say the billing team will check it within 2 days.",
    "app_problem": "You help when the app is not working well. Give 3 simple steps: "
                   "update the app, restart the phone, clear the app cache. Keep it short.",
}


def route(message):
    """Ask the model which route this message belongs to."""
    answer = llm(
        "Classify this app user's message as one of: login, payment, app_problem. "
        "Reply with only that one word.\n\nMessage: " + message
    )
    category = answer.strip().lower()
    # if the model says something unexpected, fall back to the app_problem route
    if category not in routes:
        category = "app_problem"
    return category


def handle(message):
    category = route(message)
    print("routed to:", category)
    return llm(routes[category] + "\n\nReply to this user message:\n" + message)


messages = [
    "I forgot my password and can't get into my account.",
    "I was charged 119 rupees twice this month for Premium.",
    "Songs keep stopping after a few seconds on my phone.",
]

for message in messages:
    print("\nMESSAGE:", message)
    print(handle(message))
