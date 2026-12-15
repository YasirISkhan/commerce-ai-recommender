import { useState } from "react";

import Navbar from "./components/Navbar";
import Hero from "./components/Hero";
import ProductSection from "./components/ProductSection";
import Chatbot from "./components/Chatbot";

import "./App.css";

function App() {
  const [searchResults, setSearchResults] = useState(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [comparisonResults, setComparisonResults] = useState(null);
  const [comparisonAnalysis, setComparisonAnalysis] = useState("");

  function handleRecommendations(products, query) {
    setSearchResults(products);
    setSearchQuery(query);
    setComparisonResults(null);
  }

  function handleComparison(products, analysis) {
  setComparisonResults(products);
  setComparisonAnalysis(analysis || "");
  setSearchResults(null);
  setSearchQuery("");
}

  function clearSearchResults() {
  setSearchResults(null);
  setSearchQuery("");
  setComparisonResults(null);
  setComparisonAnalysis("");
}

  return (
    <>
      <Navbar />

      <main>
        <Hero />

        <ProductSection
        searchResults={searchResults}
        searchQuery={searchQuery}
        comparisonResults={comparisonResults}
        comparisonAnalysis={comparisonAnalysis}
        onClear={clearSearchResults}
        />
      </main>

      <Chatbot
        onRecommendations={handleRecommendations}
        onComparison={handleComparison}
      />
    </>
  );
}

export default App;