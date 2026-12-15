
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const VECTOR_BACKEND =
  import.meta.env.VITE_VECTOR_BACKEND || "chroma";

const USER_ID_KEY = "commerceai_user_id";

// Generate a persistent anonymous browser ID.
export function getUserId() {
  let userId = localStorage.getItem(USER_ID_KEY);

  if (!userId) {
    userId = crypto.randomUUID();
    localStorage.setItem(USER_ID_KEY, userId);
  }

  return userId;
}

// Retrieve the current daily allowance.
export async function getChatUsage() {
  const response = await fetch(`${API_BASE_URL}/chat/usage`, {
    headers: {
      "X-User-ID": getUserId(),
    },
  });

  if (!response.ok) {
    throw new Error("Unable to retrieve daily query usage.");
  }

  return response.json();
}

// Send a chatbot message.
export async function getProducts(message) {
  const requestBody = { message };

  // Production: generate query embeddings in the browser.
  if (VECTOR_BACKEND === "neon") {
    const { generateEmbedding } = await import("./embeddingService");

    requestBody.query_embedding = await generateEmbedding(message);
  }

  const response = await fetch(`${API_BASE_URL}/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-User-ID": getUserId(),
    },
    body: JSON.stringify(requestBody),
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const error = new Error(
      typeof data.detail === "object"
        ? data.detail.message
        : data.detail || "Unable to retrieve products."
    );

    error.status = response.status;
    error.remainingQueries = data.detail?.remaining_queries;

    throw error;
  }

  return data;
}

// Retrieve the complete product catalogue.
export async function getAllProducts() {
  const response = await fetch(`${API_BASE_URL}/products`);

  if (!response.ok) {
    throw new Error("Unable to load the product catalogue.");
  }

  return response.json();
}

// Retrieve product images.
export function getProductImage(imageFilename) {
  if (!imageFilename) {
    return null;
  }

  // Production images are served directly by Vercel.
  if (VECTOR_BACKEND === "neon") {
    return `/images/${encodeURIComponent(imageFilename)}`;
  }

  // Local images continue to be served by FastAPI.
  return `${API_BASE_URL}/images/${encodeURIComponent(imageFilename)}`;
}
