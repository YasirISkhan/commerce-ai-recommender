
import json
from app.tools.product_tools import execute_product_search
from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_groq import ChatGroq
from app.database import get_all_products
from app.agent.prompts import SYSTEM_PROMPT
from app.agent.query_understanding import QueryUnderstandingEngine
from app.config import LLM_MODEL, GROQ_API_KEY
from app.schemas import Product, Recommendation, ComparisonResponse
from app.tools.tool_registry import TOOL_MAP, TOOLS


class EcommerceChatbot:

    def __init__(self):
        if not GROQ_API_KEY:
            raise RuntimeError(
                "GROQ_API_KEY is missing. "
                "Add your Groq API key to the .env file."
            )

        self.llm = ChatGroq(
            model=LLM_MODEL,
            temperature=0,
            api_key=GROQ_API_KEY,
        )

        self.model = self.llm.bind_tools(TOOLS)

        self.query_understanding = QueryUnderstandingEngine()

    @staticmethod
    def _history_to_messages(
        history: list[dict[str, str]],
    ):
        messages = []

        for item in history:
            role = item.get("role")
            content = item.get("content", "")

            if role == "user":
                messages.append(HumanMessage(content=content))

            elif role == "assistant":
                messages.append(AIMessage(content=content))

        return messages

    @staticmethod
    def _collect_recommendations(
        tool_name: str,
        tool_result: str,
        collected: dict[str, dict],
    ) -> None:

        try:
            payload = json.loads(tool_result)
        except (TypeError, json.JSONDecodeError):
            return

        if not isinstance(payload, dict):
            return

        if tool_name == "search_products":

            items = payload.get("products", [])

            for item in items:
                if item and item.get("product_id"):
                    collected[item["product_id"]] = item

        elif tool_name == "get_product_details":

            item = payload.get("product")

            if item and item.get("product_id"):
                collected[item["product_id"]] = item

    @staticmethod
    def _classify_product(
        item: dict,
        filters: dict,
    ) -> str:
        """
        Validate a product against the structured search filters.

        Missing specifications are classified as unknown,
        not as confirmed matches or confirmed mismatches.
        """

        checks = {}

        def check_range(
            field: str,
            minimum_key: str,
            maximum_key: str,
        ):
            value = item.get(field)

            minimum = filters.get(minimum_key)
            maximum = filters.get(maximum_key)

            if minimum is None and maximum is None:
                return

            if value is None:
                checks[field] = "unknown"
                return

            value = float(value)

            if minimum is not None and value < minimum:
                checks[field] = "mismatch"

            elif maximum is not None and value > maximum:
                checks[field] = "mismatch"

            else:
                checks[field] = "match"

        # Brand
        if filters.get("brand"):
            value = item.get("brand")

            checks["brand"] = (
                "match"
                if value and value.lower() == filters["brand"].lower()
                else "mismatch"
            )

        # Exact Model
        if filters.get("model"):
            value = item.get("model")

            checks["model"] = (
                "match"
                if value and value.strip().lower()
                == filters["model"].strip().lower()
                else "unknown" if value is None else "mismatch"
            )

        # Currency
        if filters.get("currency"):
            value = item.get("currency")

            checks["currency"] = (
                "match"
                if value and value.upper() == filters["currency"].upper()
                else "mismatch"
            )

        # Price
        check_range("price", "min_price", "max_price")

        # RAM
        check_range("ram_gb", "min_ram_gb", "max_ram_gb")

        # Storage
        check_range(
            "storage_gb",
            "min_storage_gb",
            "max_storage_gb",
        )

        # Network
        if filters.get("network"):
            value = item.get("network")

            checks["network"] = (
                "match"
                if value and value.lower() == filters["network"].lower()
                else "unknown" if value is None else "mismatch"
            )

        # Availability
        if filters.get("availability"):
            value = item.get("availability")

            checks["availability"] = (
                "match"
                if value and value.lower() == filters["availability"].lower()
                else "unknown" if value is None else "mismatch"
            )

        # Processor
        if filters.get("processor"):
            value = item.get("processor")

            checks["processor"] = (
                "match"
                if value and filters["processor"].lower() in value.lower()
                else "unknown" if value is None else "mismatch"
            )

        # Color
        if filters.get("color"):
            value = item.get("color")

            checks["color"] = (
                "match"
                if value and filters["color"].lower() in value.lower()
                else "unknown" if value is None else "mismatch"
            )

        unknown = [
            field for field, result in checks.items()
            if result == "unknown"
        ]

        mismatches = [
            field for field, result in checks.items()
            if result == "mismatch"
        ]

        if mismatches:
            return (
                "Does not satisfy all requested filters: "
                + ", ".join(mismatches)
            )

        if unknown:
            return (
                "Partial match: specifications unavailable for "
                + ", ".join(unknown)
            )

        if checks:
            return "Confirmed match: all checked filters are satisfied."

        return "Relevant product retrieved from the catalog."

    @staticmethod
    def _to_recommendations(
        collected: dict[str, dict],
        filters: dict | None = None,
    ) -> list[Recommendation]:

        filters = filters or {}
        recommendations = []

        for item in collected.values():

            product = Product(
                product_id=str(item["product_id"]),
                brand=str(item["brand"]),
                model=str(item["model"]),
                name=str(item["name"]),
                description=item.get("description"),
                gtin13=item.get("gtin13"),
                mpn=item.get("mpn"),
                price=float(item["price"]),
                currency=str(item["currency"]),
                availability=str(item["availability"]),
                ram_gb=(
                    float(item["ram_gb"])
                    if item.get("ram_gb") is not None
                    else None
                ),
                storage_gb=(
                    float(item["storage_gb"])
                    if item.get("storage_gb") is not None
                    else None
                ),
                network=item.get("network"),
                processor=item.get("processor"),
                color=item.get("color"),
                image_filename=item.get("image_filename"),
            )

            recommendations.append(
                Recommendation(
                    product=product,
                    score=item.get("recommendation_score"),
                    reason=EcommerceChatbot._classify_product(
                        item,
                        filters,
                    ),
                )
            )

        return recommendations

    
    @staticmethod
    def _to_comparison(
        collected: dict[str, dict],
        comparison_models: list[str],
    ) -> ComparisonResponse:
        """
        Build a comparison response using the products
        explicitly requested by the customer.
        """

        products = []

        for model_name in comparison_models:

            for item in collected.values():

                item_model = item.get("model")

                if (
                    item_model
                    and item_model.strip().casefold()
                    in model_name.strip().casefold()
                ):
                    products.append(
                        Product(
                            product_id=str(item["product_id"]),
                            brand=str(item["brand"]),
                            model=str(item["model"]),
                            name=str(item["name"]),
                            description=item.get("description"),
                            gtin13=item.get("gtin13"),
                            mpn=item.get("mpn"),
                            price=float(item["price"]),
                            currency=str(item["currency"]),
                            availability=str(item["availability"]),
                            ram_gb=(
                                float(item["ram_gb"])
                                if item.get("ram_gb") is not None
                                else None
                            ),
                            storage_gb=(
                                float(item["storage_gb"])
                                if item.get("storage_gb") is not None
                                else None
                            ),
                            network=item.get("network"),
                            processor=item.get("processor"),
                            color=item.get("color"),
                            image_filename=item.get("image_filename"),
                        )
                    )
                    break

        return ComparisonResponse(products=products)

    def chat(
        self,
        message: str,
        history: list[dict[str, str]] | None = None,
        query_embedding: list[float] | None = None,
    ) -> tuple[str, list[Recommendation], ComparisonResponse | None]:

        history = history or []

        # Step 1: Understand the customer's query.
        understood_query = self.query_understanding.understand(message)

        query_filters = understood_query.model_dump()

        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            *self._history_to_messages(history),
            HumanMessage(content=message),
        ]

        collected: dict[str, dict] = {}
        search_filters: dict = {}
        comparison_models = understood_query.comparison_models

        # Step 2: Handle explicit product comparison requests.
        if (
            understood_query.intent == "comparison"
            and comparison_models
        ):
            # Resolve each requested product against the catalog first.
            # This supports cross-brand comparisons where
            # understood_query.brand may be None.
            catalog_products = get_all_products()

            for model_name in comparison_models:
                catalog_match = next(
                    (
                        product
                        for product in catalog_products
                        if product.name
                        and product.name.strip().casefold()
                        == model_name.strip().casefold()
                    ),
                    None,
                )

                if catalog_match is None:
                    print(f"Product not found in catalog: {model_name}")
                    continue

                tool_args = {
                    "query": model_name,
                    "brand": catalog_match.brand,
                    "model": catalog_match.model,
                    "limit": 1,
                }

                tool = TOOL_MAP.get("search_products")

                if tool is None:
                    print("search_products tool is not registered.")
                    continue

                try:
                    tool_result = execute_product_search(tool_args, query_embedding=query_embedding,)

                    if isinstance(tool_result, str):
                        result = tool_result
                    else:
                        result = json.dumps(
                            tool_result,
                            default=str,
                        )

                    self._collect_recommendations(
                        "search_products",
                        result,
                        collected,
                    )

                except Exception as exc:
                    print(
                        f"Comparison retrieval error for "
                        f"{model_name}: {exc}"
                    )
                    continue

            # Build comparison cards from the products retrieved above.
            comparison = self._to_comparison(
                collected,
                comparison_models,
            )

            # Generate detailed comparison analysis using ONLY
            # the products retrieved above.
            comparison_context = json.dumps(
                list(collected.values()),
                ensure_ascii=False,
                default=str,
            )

            comparison_prompt = f"""
            You are the comparison analyst for CommerceAI.

            Compare ONLY the requested products using ONLY the
            catalog data provided below.

            Requested products:
            {comparison_models}

            Catalog data:
            {comparison_context}

            Rules:
            - Do not search for other products.
            - Do not mention products that are not in the supplied catalog data.
            - Compare price, RAM, storage, network, processor, color,
              availability, and other available specifications.
            - Clearly explain the strengths and weaknesses of each product.
            - End with a concise recommendation about which product is
              better for different types of buyers.
            - If a specification is missing, say "Not specified in the catalog".
            """

            try:
                analysis_response = self.llm.invoke(
                    [
                        SystemMessage(
                            content=(
                                "You are an expert e-commerce product "
                                "comparison analyst."
                            )
                        ),
                        HumanMessage(content=comparison_prompt),
                    ]
                )

                analysis = analysis_response.content

                if not isinstance(analysis, str):
                    analysis = str(analysis)

            except Exception as exc:
                print(f"Comparison analysis error: {exc}")
                analysis = ""

            return (
                analysis,
                [],
                comparison,
            )

        # Step 2: Allow the model to perform multiple tool calls.
        for _ in range(6):

            response = self.model.invoke(messages)

            messages.append(response)

            # Return the final assistant response.
            if not response.tool_calls:

                content = response.content

                if not isinstance(content, str):
                    content = str(content)

                return (
                    content,
                    self._to_recommendations(
                        collected,
                        search_filters,
                    ),
                    (
                        self._to_comparison(
                            collected,
                            comparison_models,
                        )
                        if understood_query.intent == "comparison"
                        else None
                    ),
                )

            # Step 3: Execute requested tools.
            for tool_call in response.tool_calls:

                tool_name = tool_call["name"]
                tool_args = dict(tool_call.get("args", {}))

                # Enforce requirements extracted by query understanding.
                if tool_name == "search_products":

                    filter_fields = [
                        "brand",
                        "model",
                        "currency",
                        "min_price",
                        "max_price",
                        "min_ram_gb",
                        "max_ram_gb",
                        "min_storage_gb",
                        "max_storage_gb",
                        "network",
                        "availability",
                        "processor",
                        "color",
                    ]

                    for field in filter_fields:

                        value = query_filters.get(field)

                        if value is not None:
                            tool_args[field] = value

                    search_filters = dict(tool_args)

                tool = TOOL_MAP.get(tool_name)

                if tool is None:

                    result = json.dumps({
                        "error": f"Unknown tool: {tool_name}"
                    })

                else:

                    try:
                        if tool_name == "search_products":
                            tool_result = execute_product_search(tool_args,query_embedding=query_embedding,)
                        else:
                            tool_result = tool.invoke(tool_args)

                        if isinstance(tool_result, str):
                            result = tool_result
                        else:
                            result = json.dumps(
                                tool_result,
                                default=str,
                            )

                    except Exception as exc:

                        result = json.dumps({
                            "error": f"Tool execution failed: {exc}"
                        })

                # Collect products returned by tools.
                self._collect_recommendations(
                    tool_name,
                    result,
                    collected,
                )

                # Add tool result to conversation.
                messages.append(
                    ToolMessage(
                        content=result,
                        tool_call_id=tool_call["id"],
                    )
                )

        return (
            "I could not complete the product search. Please try again.",
            self._to_recommendations(
                collected,
                search_filters,
            ),
            (
                self._to_comparison(
                    collected,
                    comparison_models,
                )
                if understood_query.intent == "comparison"
                else None
            ),
        )
