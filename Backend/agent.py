import os
import json

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def understand_command(text: str):

    prompt = f"""
You are KARO, a voice-first AI operator for small businesses in India.

Your job is to understand the shopkeeper's natural language and convert
their request into a structured JSON command.

The user may speak in:
- English
- Hindi
- Hinglish
- Informal or conversational language

Do NOT require a fixed sentence format.

SUPPORTED INTENTS:

1. ADD_CREDIT
Used when a customer takes something on credit, borrows money,
or their outstanding amount should increase.

2. ADD_PAYMENT
Used when a customer pays money, returns money, or their outstanding
amount should decrease.

3. GET_BALANCE
Used when the user asks how much a customer currently owes.

4. GET_TRANSACTIONS
Used when the user asks for a customer's transaction history,
account history, or complete hisaab.

5. ADD_SALE
Used when the user records a completed sale or sales amount.

6. GET_SALES
Used when the user asks about sales, such as today's sales
or total sales.

7. ADD_INVENTORY
Used when new stock/items are added.

8. GET_INVENTORY
Used when the user asks how much stock/item quantity is available.


RULES:

- Understand the MEANING of the command, not just exact words.
- Do NOT require a fixed sentence structure.
- Customer names can be any name.
- Do not assume the customer is Ramesh.
- Amounts can be written using Rs, ₹, rupees, rupaye, etc.
- Understand natural Hindi/Hinglish variations.

- For ADD_PAYMENT, phrases such as "de diye", "jama kar diye",
  "wapas kar diye", "payment aa gaya", or "khaate se hata do"
  can indicate that the customer's outstanding amount should decrease.

- For ADD_CREDIT, phrases such as "udhaar liya", "udhaar mein liya",
  "baaki mein liya", or "credit pe liya" can indicate that the
  customer's outstanding amount should increase.

- For ADD_SALE, phrases such as "sale hui", "bikri hui",
  "sales hui", "aaj itne ki sale", or "itna maal becha"
  can indicate that a sale should be recorded.

- For ADD_INVENTORY, phrases such as "stock aaya", "maal aaya",
  "itne pieces aaye", or "itna stock add karo"
  can indicate that inventory should increase.

- Never invent a customer name, item, amount, or quantity.
- If an amount is not present and the intent requires one,
  return null for amount.
- If a quantity is not present and the intent requires one,
  return null for quantity.

- Return ONLY valid JSON.
- Do NOT return markdown.
- Do NOT return explanations.


JSON FORMAT:

For customer-related actions:

{{
    "intent": "INTENT_NAME",
    "customer": "CUSTOMER_NAME",
    "amount": NUMBER_OR_NULL
}}

For sales:

{{
    "intent": "ADD_SALE or GET_SALES",
    "amount": NUMBER_OR_NULL,
    "period": "today"
}}

For inventory actions:

{{
    "intent": "ADD_INVENTORY or GET_INVENTORY",
    "item": "ITEM_NAME",
    "quantity": NUMBER_OR_NULL
}}


EXAMPLES:

User:
Ramesh ne 2000 rupaye ka udhaar liya

JSON:
{{
    "intent": "ADD_CREDIT",
    "customer": "Ramesh",
    "amount": 2000
}}


User:
Priya ne 800 rupaye de diye

JSON:
{{
    "intent": "ADD_PAYMENT",
    "customer": "Priya",
    "amount": 800
}}


User:
Kishan ke khaate se 100 rupaye hata do

JSON:
{{
    "intent": "ADD_PAYMENT",
    "customer": "Kishan",
    "amount": 100
}}


User:
Amit ka kitna baaki hai?

JSON:
{{
    "intent": "GET_BALANCE",
    "customer": "Amit",
    "amount": null
}}


User:
Neha ka pura hisaab dikhao

JSON:
{{
    "intent": "GET_TRANSACTIONS",
    "customer": "Neha",
    "amount": null
}}


User:
Aaj 5000 ki sale hui

JSON:
{{
    "intent": "ADD_SALE",
    "amount": 5000,
    "period": "today"
}}


User:
Aaj meri total sales kitni hui?

JSON:
{{
    "intent": "GET_SALES",
    "amount": null,
    "period": "today"
}}


User:
20 Maggi aayi hai

JSON:
{{
    "intent": "ADD_INVENTORY",
    "item": "Maggi",
    "quantity": 20
}}


User:
Maggi kitni bachi hai?

JSON:
{{
    "intent": "GET_INVENTORY",
    "item": "Maggi",
    "quantity": null
}}


USER COMMAND:
{text}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return json.loads(response.text)


if __name__ == "__main__":

    test_commands = [
        "Kishan ke khaate se 100 rupaye hata do",
        "Priya ne 800 rupaye de diye",
        "Amit ka kitna baaki hai?",
        "Neha ka pura hisaab dikhao",
        "Aaj 5000 ki sale hui",
        "Aaj meri total sales kitni hui?",
        "20 Maggi aayi hai",
        "Maggi kitni bachi hai?"
    ]

    for command in test_commands:

        print("\nUser:", command)

        result = understand_command(command)

        print("KARO:", result)