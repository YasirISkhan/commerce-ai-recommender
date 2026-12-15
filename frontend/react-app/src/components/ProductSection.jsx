
import { useEffect, useState } from "react";
import { getAllProducts } from "../services/api";
import ProductCard from "./ProductCard";

function ProductSection({
  searchResults,
  searchQuery,
  comparisonResults,
  comparisonAnalysis,
  onClear,
}) {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadProducts() {
      try {
        const data = await getAllProducts();
        setProducts(data.products || []);
      } catch (err) {
        setError(err.message || "Unable to load products.");
      } finally {
        setLoading(false);
      }
    }

    loadProducts();
  }, []);

  useEffect(() => {
    if (searchResults !== null || comparisonResults !== null) {
      document.getElementById("products")?.scrollIntoView({
        behavior: "smooth",
        block: "start",
      });
    }
  }, [searchResults, comparisonResults]);

  const isComparing = comparisonResults !== null;
  const isSearching = searchResults !== null && !isComparing;

  const displayedProducts = searchResults ?? products;

  return (
    <section className="products-section" id="products">
      <div className="section-heading">
        <div>
          <span className="section-tag">
            {isComparing
              ? "AI PRODUCT COMPARISON"
              : isSearching
                ? "AI RECOMMENDATIONS"
                : "OUR COLLECTION"}
          </span>

          <h2>
            {isComparing
              ? "Compare Smartphones"
              : isSearching
                ? "Recommended For You"
                : "Explore Smartphones"}
          </h2>

          <p>
            {isComparing
              ? "Compare the selected smartphones side by side."
              : isSearching
                ? `Results for: "${searchQuery}"`
                : "Discover smartphones from leading brands."}
          </p>
        </div>

        {(isSearching || isComparing) && (
          <button
            className="clear-results-button"
            onClick={onClear}
          >
            Show All Products
          </button>
        )}
      </div>

      {loading && !isSearching && !isComparing && (
        <div className="catalogue-message">
          Loading smartphones...
        </div>
      )}

      {error && !isSearching && !isComparing && (
        <div className="catalogue-message error-message">
          {error}
        </div>
      )}

      {isComparing && comparisonResults.length === 0 && (
        <div className="catalogue-message">
          No comparison products were found in the catalogue.
        </div>
      )}

      {isComparing && comparisonResults.length > 0 && (
  <>
    <div className="comparison-grid">
      {comparisonResults.map((product) => (
        <ProductCard
          key={product.product_id}
          product={product}
        />
      ))}
    </div>

    {comparisonAnalysis && (
      <div className="comparison-analysis">
        <div className="comparison-analysis-header">
          <span className="section-tag">
            AI ANALYSIS
          </span>

          <h3>Detailed Comparison</h3>

          <p>
            AI-generated analysis based on the available
            product catalogue information.
          </p>
        </div>

        <div className="comparison-analysis-content">
          <pre>{comparisonAnalysis}</pre>
        </div>
      </div>
    )}
  </>
)}

      {!isComparing &&
        !loading &&
        !error &&
        displayedProducts.length === 0 && (
          <div className="catalogue-message">
            No matching products were found in the catalogue.
          </div>
        )}

      {!isComparing && displayedProducts.length > 0 && (
        <div className="products-grid">
          {displayedProducts.map((product) => (
            <ProductCard
              key={product.product_id}
              product={product}
            />
          ))}
        </div>
      )}
    </section>
  );
}

export default ProductSection;
