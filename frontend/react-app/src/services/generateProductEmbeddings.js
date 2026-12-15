
import { generateEmbedding } from "./embeddingService";

export async function generateAllProductEmbeddings() {
  console.log("Loading exported product documents...");

  const response = await fetch("/product_documents.json");

  if (!response.ok) {
    throw new Error("Could not load product_documents.json");
  }

  const products = await response.json();

  console.log(`Found ${products.length} products.`);
  console.log("Generating embeddings. Please keep this browser tab open...");

  const results = [];

  for (let i = 0; i < products.length; i++) {
    const product = products[i];

    const embedding = await generateEmbedding(product.document);

    results.push({
      product_id: product.product_id,
      embedding: embedding,
    });

    if ((i + 1) % 10 === 0 || i + 1 === products.length) {
      console.log(`Processed ${i + 1}/${products.length} products`);
    }
  }

  console.log("All product embeddings generated.");

  const output = JSON.stringify(results);

  const blob = new Blob([output], {
    type: "application/json",
  });

  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");

  link.href = url;
  link.download = "product_embeddings.json";

  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);

  URL.revokeObjectURL(url);

  console.log("Downloaded product_embeddings.json");
  console.log(`Total embeddings: ${results.length}`);
  console.log(`Dimensions per embedding: ${results[0]?.embedding.length}`);
}
