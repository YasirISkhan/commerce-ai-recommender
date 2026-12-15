
import { pipeline } from "@huggingface/transformers";

const MODEL_ID = "Xenova/all-MiniLM-L6-v2";
const EMBEDDING_DIMENSION = 384;

// Shared promise prevents multiple model downloads or initializations.
let extractorPromise = null;

async function loadEmbeddingModel() {
  if (!extractorPromise) {
    extractorPromise = pipeline(
      "feature-extraction",
      MODEL_ID
    ).catch((error) => {
      // Allow another attempt if model loading fails.
      extractorPromise = null;
      throw error;
    });
  }

  return extractorPromise;
}

/**
 * Generate a normalized 384-dimensional embedding
 * for a user's search query.
 */
export async function generateEmbedding(text) {
  if (!text || typeof text !== "string" || !text.trim()) {
    throw new Error("Please provide a valid text query.");
  }

  try {
    const extractor = await loadEmbeddingModel();

    const output = await extractor(text.trim(), {
      pooling: "mean",
      normalize: true,
    });

    const embedding = output.tolist()[0];

    if (embedding.length !== EMBEDDING_DIMENSION) {
      throw new Error(
        `Expected ${EMBEDDING_DIMENSION} dimensions, received ${embedding.length}.`
      );
    }

    if (!embedding.every(Number.isFinite)) {
      throw new Error("Embedding contains invalid numerical values.");
    }

    return embedding;
  } catch (error) {
    console.error("Embedding generation failed:", error);
    throw error;
  }
}
