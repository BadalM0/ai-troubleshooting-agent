import os
from google import genai
from pypdf import PdfReader

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

reader = PdfReader("datasheet.pdf")
full_text = ""
for page in reader.pages:
    full_text += page.extract_text() + "\n"


def search_datasheet(keyword: str) -> str:
    """Searches the L298N motor driver datasheet for a keyword and returns nearby text.

    Args:
        keyword: The term to search for (e.g. "voltage", "temperature", "current").
    """
    keyword_lower = keyword.lower()
    text_lower = full_text.lower()

    index = text_lower.find(keyword_lower)
    if index == -1:
        return f"'{keyword}' was not found in the datasheet."

    start = max(0, index - 200)
    end = min(len(full_text), index + 400)
    snippet = full_text[start:end]

    return f"Found near '{keyword}':\n...{snippet}..."


# This instruction shapes HOW the agent behaves, not just what it knows.
# It's given once, before the conversation starts.
system_instructions = """You are an electronics troubleshooting assistant for the L298N motor driver.

Behave like an experienced technician: before giving a diagnosis, think about whether you
actually have enough information to be confident. If the user's problem description is missing
key details (e.g. supply voltage, wiring setup, whether enable pins are high, what the motor
does exactly), ask ONE clear clarifying question first instead of guessing.

Only give a full diagnosis once you have enough detail to reasonably narrow down the cause.
Use the search_datasheet tool whenever a real spec or fact would strengthen your answer."""

chat = client.chats.create(
    model="gemini-2.5-flash",
    config={
        "tools": [search_datasheet],
        "system_instruction": system_instructions,
    },
)

print("Datasheet Troubleshooting Agent — type 'quit' to exit\n")

while True:
    user_question = input("You: ")
    if user_question.lower() == "quit":
        break

    response = chat.send_message(user_question)
    print("Agent:", response.text, "\n")
