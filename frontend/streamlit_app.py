
import sys
from pathlib import Path

import requests
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.config import API_BASE_URL


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="AI Shopping Assistant",
    page_icon="🛍️",
    layout="wide",
)

st.title("🛍️ AI Shopping Assistant")

st.caption(
    "Describe what you need in natural language and get product recommendations."
)


# --------------------------------------------------
# Session state initialization
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "recommendations" not in st.session_state:
    st.session_state.recommendations = []


# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def format_battery_hours(value) -> str:
    """Format battery hours while handling missing values."""

    if value is None:
        return "Not specified"

    try:
        return f"{float(value):g} hours"
    except (TypeError, ValueError):
        return "Not specified"


def format_price(price, currency) -> str:
    """Format product price safely."""

    if price is None:
        return "Price not available"

    try:
        return f"{float(price):,.2f} {currency or ''}".strip()
    except (TypeError, ValueError):
        return "Price not available"


def format_yes_no(value) -> str:
    """Safely format boolean product attributes."""

    if isinstance(value, bool):
        return "Yes" if value else "No"

    if value is None:
        return "Not specified"

    normalized = str(value).strip().lower()

    if normalized in {"true", "1", "yes", "y"}:
        return "Yes"

    if normalized in {"false", "0", "no", "n"}:
        return "No"

    return "Not specified"


# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:
    st.header("About")

    st.write(
        "This demo combines semantic product retrieval, structured filters, "
        "LangChain tool calling, SQLite, ChromaDB, FastAPI, and Streamlit."
    )

    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.session_state.recommendations = []
        st.rerun()


# --------------------------------------------------
# Display conversation history
# --------------------------------------------------

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# --------------------------------------------------
# Render product recommendations
# --------------------------------------------------

def render_recommendations(recommendations):

    if not recommendations:
        return

    st.subheader("Recommended products")

    columns = st.columns(min(3, len(recommendations)))

    for column, recommendation in zip(columns, recommendations):

        product = recommendation.get("product", {})

        with column:

            with st.container(border=True):

                st.markdown(
                    f"### {product.get('name', 'Unknown product')}"
                )

                st.write(
                    f"**Product ID:** "
                    f"{product.get('product_id', 'N/A')}"
                )

                st.write(
                    f"**Brand:** {product.get('brand', 'N/A')}"
                )

                st.write(
                    f"**Price:** "
                    f"{format_price(product.get('price'), product.get('currency'))}"
                )

                st.write(
                    f"**Category:** {product.get('category', 'N/A')}"
                )

                st.write(
                    f"**Connectivity:** "
                    f"{product.get('connectivity') or 'Not specified'}"
                )

                st.write(
                    f"**Microphone:** "
                    f"{format_yes_no(product.get('has_microphone'))}"
                )

                st.write(
                    f"**Battery:** "
                    f"{format_battery_hours(product.get('battery_hours'))}"
                )

                st.write(
                    f"**Noise cancellation:** "
                    f"{format_yes_no(product.get('noise_cancellation'))}"
                )

                description = product.get("description")

                if description:
                    st.write(description)


# --------------------------------------------------
# Chat input and API communication
# --------------------------------------------------

prompt = st.chat_input(
    "Example: I need wireless headphones under $100 with a microphone"
)

if prompt:

    # Display and store user message
    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    history_for_api = st.session_state.messages[:-1]

    try:

        with st.chat_message("assistant"):

            with st.spinner("Searching the product catalog..."):

                response = requests.post(
                    f"{API_BASE_URL}/chat",
                    json={
                        "message": prompt,
                        "history": history_for_api,
                    },
                    timeout=120,
                )

                response.raise_for_status()

                payload = response.json()

                answer = payload.get(
                    "response",
                    "I couldn't generate a response. Please try again.",
                )

                recommendations = payload.get(
                    "recommendations",
                    [],
                )

            st.markdown(answer)

    except requests.RequestException as exc:

        answer = (
            "I could not connect to the FastAPI backend or complete "
            "the request.\n\n"
            f"Make sure the API is running at `{API_BASE_URL}`.\n\n"
            f"Error: `{exc}`"
        )

        recommendations = []

        with st.chat_message("assistant"):
            st.error(answer)

    except (ValueError, KeyError, TypeError) as exc:

        answer = (
            "I received an unexpected response from the backend. "
            "Please try again.\n\n"
            f"Error: `{exc}`"
        )

        recommendations = []

        with st.chat_message("assistant"):
            st.error(answer)

    # Store assistant response
    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )

    st.session_state.recommendations = recommendations

    # Display recommendations
    render_recommendations(recommendations)


# --------------------------------------------------
# Preserve recommendations across Streamlit reruns
# --------------------------------------------------

elif st.session_state.recommendations:

    render_recommendations(
        st.session_state.recommendations
    )
