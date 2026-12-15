
from typing import Iterable

from datetime import date, datetime, timezone

from sqlalchemy import (
    create_engine,
    select,
    Date,
    Integer,
)

from sqlalchemy.dialects.postgresql import insert as pg_insert

from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    sessionmaker,
)

from app.config import DATABASE_URL


# --------------------------------------------------
# Database configuration
# --------------------------------------------------

engine_kwargs = {}

if DATABASE_URL.drivername.startswith("sqlite"):
    engine_kwargs["connect_args"] = {"check_same_thread": False}
else:
    engine_kwargs.update({
        "pool_pre_ping": True,
        "pool_recycle": 300,
        "pool_size": 3,
        "max_overflow": 2,
    })

engine = create_engine(DATABASE_URL, **engine_kwargs)

SessionLocal = sessionmaker(
    bind=engine,
    expire_on_commit=False,
)


# --------------------------------------------------
# Database models
# --------------------------------------------------

class Base(DeclarativeBase):
    pass


class ProductDB(Base):
    __tablename__ = "products"

    product_id: Mapped[str] = mapped_column(primary_key=True)

    brand: Mapped[str]
    model: Mapped[str]
    name: Mapped[str]

    description: Mapped[str | None] = mapped_column(nullable=True)

    gtin13: Mapped[str | None] = mapped_column(nullable=True)
    mpn: Mapped[str | None] = mapped_column(nullable=True)

    price: Mapped[float]
    currency: Mapped[str]
    availability: Mapped[str]

    ram_gb: Mapped[float | None] = mapped_column(nullable=True)
    storage_gb: Mapped[float | None] = mapped_column(nullable=True)

    network: Mapped[str | None] = mapped_column(nullable=True)
    processor: Mapped[str | None] = mapped_column(nullable=True)
    color: Mapped[str | None] = mapped_column(nullable=True)

    # Resolved from the local images directory during ingestion.
    image_filename: Mapped[str | None] = mapped_column(nullable=True)

# --------------------------------------------------
# Daily AI query usage model
# --------------------------------------------------

DAILY_QUERY_LIMIT = 5

class AgentDailyUsage(Base):
    __tablename__ = "agent_daily_usage"

    user_id: Mapped[str] = mapped_column(
        primary_key=True
    )

    usage_date: Mapped[date] = mapped_column(
        Date,
        primary_key=True,
    )

    query_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

# --------------------------------------------------
# Database initialization
# --------------------------------------------------

def init_db() -> None:
    """Create database tables if they do not already exist."""
    Base.metadata.create_all(bind=engine)


def reset_db() -> None:
    """
    Destructive database reset is intentionally disabled.
    Use a deliberate migration if a schema reset is ever required.
    """
    raise RuntimeError(
        "reset_db() is disabled to protect existing product data."
    )


# --------------------------------------------------
# Product insertion and updating
# --------------------------------------------------

def _optional_value(value):
    """Convert empty strings and pandas NaN values to None."""
    if value is None:
        return None

    try:
        if value != value:  # Detect NaN
            return None
    except (TypeError, ValueError):
        pass

    if isinstance(value, str):
        value = value.strip()
        return value if value else None

    return value


def upsert_products(products: Iterable[dict]) -> None:
    """
    Insert new products or update existing products
    using product_id as the primary key.
    """
    init_db()

    with SessionLocal() as session:
        for item in products:
            product_id = str(item["product_id"]).strip()

            values = {
                "product_id": product_id,
                "brand": str(item["brand"]).strip(),
                "model": str(item["model"]).strip(),
                "name": str(item["name"]).strip(),
                "description": _optional_value(item.get("description")),
                "gtin13": _optional_value(item.get("gtin13")),
                "mpn": _optional_value(item.get("mpn")),
                "price": float(item["price"]),
                "currency": str(item["currency"]).strip().upper(),
                "availability": str(item["availability"]).strip(),
                "ram_gb": _optional_value(item.get("ram_gb")),
                "storage_gb": _optional_value(item.get("storage_gb")),
                "network": _optional_value(item.get("network")),
                "processor": _optional_value(item.get("processor")),
                "color": _optional_value(item.get("color")),
                "image_filename": _optional_value(
                    item.get("image_filename")
                ),
            }

            if values["ram_gb"] is not None:
                values["ram_gb"] = float(values["ram_gb"])

            if values["storage_gb"] is not None:
                values["storage_gb"] = float(values["storage_gb"])

            existing = session.get(ProductDB, product_id)

            if existing:
                for key, value in values.items():
                    setattr(existing, key, value)
            else:
                session.add(ProductDB(**values))

        session.commit()


# --------------------------------------------------
# Product retrieval
# --------------------------------------------------

def get_product(product_id: str) -> ProductDB | None:
    

    with SessionLocal() as session:
        return session.get(ProductDB, product_id)

def get_all_products() -> list[ProductDB]:

    with SessionLocal() as session:
        stmt = select(ProductDB).order_by(ProductDB.brand, ProductDB.model)
        return list(session.scalars(stmt).all())


# --------------------------------------------------
# Structured product filtering
# --------------------------------------------------

def filter_product_ids(
    brand: str | None = None,
    model: str | None = None,
    currency: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    min_ram_gb: float | None = None,
    max_ram_gb: float | None = None,
    min_storage_gb: float | None = None,
    max_storage_gb: float | None = None,
    network: str | None = None,
    availability: str | None = None,
    processor: str | None = None,
    color: str | None = None,
) -> list[str]:


    with SessionLocal() as session:
        stmt = select(ProductDB.product_id)

        if brand:
            stmt = stmt.where(ProductDB.brand.ilike(brand))

        if model:
            stmt = stmt.where(ProductDB.model.ilike(model))

        if currency:
            stmt = stmt.where(
                ProductDB.currency.ilike(currency.upper())
            )

        if min_price is not None:
            stmt = stmt.where(ProductDB.price >= min_price)

        if max_price is not None:
            stmt = stmt.where(ProductDB.price <= max_price)

        if min_ram_gb is not None:
            stmt = stmt.where(ProductDB.ram_gb >= min_ram_gb)

        if max_ram_gb is not None:
            stmt = stmt.where(ProductDB.ram_gb <= max_ram_gb)

        if min_storage_gb is not None:
            stmt = stmt.where(
                ProductDB.storage_gb >= min_storage_gb
            )

        if max_storage_gb is not None:
            stmt = stmt.where(
                ProductDB.storage_gb <= max_storage_gb
            )

        if network:
            stmt = stmt.where(ProductDB.network.ilike(network))

        if availability:
            stmt = stmt.where(
                ProductDB.availability.ilike(availability)
            )

        if processor:
            stmt = stmt.where(
                ProductDB.processor.ilike(f"%{processor}%")
            )

        if color:
            stmt = stmt.where(
                ProductDB.color.ilike(f"%{color}%")
            )

        return list(session.scalars(stmt).all())

# --------------------------------------------------
# Daily AI query limit
# --------------------------------------------------

def consume_daily_query(user_id: str) -> int | None:
    """
    Atomically consume one daily AI query.

    Returns:
        Remaining queries if allowed.
        None if the daily limit has been reached.
    """


    today = datetime.now(timezone.utc).date()

    statement = (
        pg_insert(AgentDailyUsage)
        .values(
            user_id=user_id,
            usage_date=today,
            query_count=1,
        )
        .on_conflict_do_update(
            index_elements=[
                AgentDailyUsage.user_id,
                AgentDailyUsage.usage_date,
            ],
            set_={
                "query_count": AgentDailyUsage.query_count + 1
            },
            where=(
                AgentDailyUsage.query_count < DAILY_QUERY_LIMIT
            ),
        )
        .returning(AgentDailyUsage.query_count)
    )

    with SessionLocal() as session:
        with session.begin():
            result = session.execute(statement).scalar_one_or_none()

            if result is None:
                return None

            return DAILY_QUERY_LIMIT - result
        
def get_daily_query_status(user_id: str) -> int:
    """Return the number of AI queries remaining today."""

    today = datetime.now(timezone.utc).date()

    with SessionLocal() as session:
        usage = session.get(
            AgentDailyUsage,
            (user_id, today),
        )

        used = usage.query_count if usage else 0

        return max(0, DAILY_QUERY_LIMIT - used)