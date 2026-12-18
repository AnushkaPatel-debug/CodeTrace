from app.services.llm_service import LLMService

engine = LLMService()

prompt = """
CodeTrace detected the following results:

Changed function: payment
Direct impact: checkout
Indirect impact: place_order

The external CodeTrace risk engine calculated
a score of 50.5 and classified it as MEDIUM.

The application functions do not calculate
or modify this risk score.

Summarize these facts in four short sentences.
Do not introduce additional information.
"""

result = engine.generate(prompt)

print("AI Response:")
print(result)