
import { ArrowRight, Sparkles } from "lucide-react";

function Hero() {
  return (
    <section className="hero">
      <div className="hero-content">
        <div className="hero-tag">
          <Sparkles size={15} />
          Discover Your Next Smartphone
        </div>

        <h1>
          Find the Perfect Phone.
          <span> Shop Smarter.</span>
        </h1>

        <p>
          Explore the latest smartphones from leading brands.
          Compare specifications, discover great prices, and
          find your perfect device with our AI shopping assistant.
        </p>

        <div className="hero-actions">
          <a href="#products" className="hero-primary">
            Explore Smartphones
            <ArrowRight size={18} />
          </a>

          <a href="#ai-assistant" className="hero-secondary">
            Try AI Assistant
          </a>
        </div>

        <div className="hero-stats">
          <div>
            <strong>150+</strong>
            <span>Smartphones</span>
          </div>

          <div>
            <strong>Top Brands</strong>
            <span>Explore collections</span>
          </div>

          <div>
            <strong>AI Powered</strong>
            <span>Smart recommendations</span>
          </div>
        </div>
      </div>

      <div className="hero-visual">
        <div className="hero-image-container">
          <img
            src="https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=900"
            alt="Modern smartphone"
          />
        </div>

        <div className="hero-floating-card">
          <span className="floating-icon">✦</span>
          <div>
            <strong>Smart Shopping</strong>
            <span>Powered by AI</span>
          </div>
        </div>
      </div>
    </section>
  );
}

export default Hero;
