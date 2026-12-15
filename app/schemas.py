
from pydantic import BaseModel, Field


class Product(BaseModel):
    product_id: str
    brand: str
    model: str
    name: str

    description: str | None = None

    gtin13: str | None = None
    mpn: str | None = None

    price: float
    currency: str
    availability: str

    ram_gb: float | None = None
    storage_gb: float | None = None

    network: str | None = None
    processor: str | None = None
    color: str | None = None

    image_filename: str | None = None


class Recommendation(BaseModel):
    product: Product
    score: float | None = None
    reason: str | None = None


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)

    query_embedding: list[float] | None = Field(
        default=None,
        min_length=384,
        max_length=384,
    )


class QueryUnderstanding(BaseModel):
    intent: str

    brand: str | None = None
    model: str | None = None

    min_price: float | None = None
    max_price: float | None = None
    currency: str | None = None

    min_ram_gb: float | None = None
    max_ram_gb: float | None = None

    min_storage_gb: float | None = None
    max_storage_gb: float | None = None

    network: str | None = None
    availability: str | None = None
    processor: str | None = None
    color: str | None = None

    usage: list[str] = Field(default_factory=list)
    preferences: list[str] = Field(default_factory=list)

    comparison_models: list[str] = Field(default_factory=list)

    requires_clarification: bool = False
    clarification_question: str | None = None


class ComparisonResponse(BaseModel):
    products: list[Product] = Field(default_factory=list)


class ChatResponse(BaseModel):
    answer: str

    recommendations: list[Recommendation] = Field(
        default_factory=list
    )

    comparison: ComparisonResponse | None = None

    remaining_queries: int
