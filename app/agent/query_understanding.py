
from langchain_groq import ChatGroq

from app.config import LLM_MODEL, GROQ_API_KEY
from app.schemas import QueryUnderstanding


QUERY_UNDERSTANDING_PROMPT = """
You are an expert query-understanding component for a
mobile phone recommendation system.

Your task is to extract structured information from a
customer's natural-language message.

Extract the following information whenever available:

- intent: recommendation, comparison, product_search,
  product_details, or general_question
- brand
- model
- minimum and maximum price
- currency
- minimum and maximum RAM
- minimum and maximum storage
- network
- availability
- processor
- color
- usage requirements
- preferences
- comparison models

IMPORTANT RULES:

1. Extract only information explicitly stated or clearly
   implied by the customer's message.

2. Preserve exact product model names.
   For example, "iPhone 17 Pro Max" must remain
   "iPhone 17 Pro Max".

3. Do not confuse a product model with a brand.
   For example:
   - Brand: Apple
   - Model: iPhone 17 Pro Max

4. Convert price requirements into numeric values.

5. Normalize storage and RAM values into GB.
   For example:
   - 8 GB RAM = 8
   - 256 GB storage = 256
   - 1 TB storage = 1024

6. Normalize currency codes where possible:
   - SAR for Saudi Riyal
   - USD for US Dollar
   - EUR for Euro

7. If the customer asks for a specific model only,
   extract that exact model. Do not broaden the request.

8. If the customer compares multiple models, place
   their names in comparison_models.

9. If essential information is missing and clarification
   is genuinely necessary, set requires_clarification
   to true and provide a concise clarification_question.

10. Do not invent requirements or specifications.

11. Use empty lists when no usage requirements,
    preferences, or comparison models are provided.
"""


class QueryUnderstandingEngine:

    def __init__(self):

        self.llm = ChatGroq(
            model=LLM_MODEL,
            temperature=0,
            api_key=GROQ_API_KEY,
        )

        self.structured_llm = self.llm.with_structured_output(
            QueryUnderstanding
        )

    def understand(self, message: str) -> QueryUnderstanding:

        return self.structured_llm.invoke(
            [
                ("system", QUERY_UNDERSTANDING_PROMPT),
                ("human", message),
            ]
        )
