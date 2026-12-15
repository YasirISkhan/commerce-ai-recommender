
import { Search, ShoppingCart, Smartphone } from "lucide-react";

function Navbar() {
  return (
    <header className="navbar">
      <div className="nav-container">
        <a href="/" className="brand-logo">
          <div className="logo-icon">
            <Smartphone size={23} />
          </div>
          <span>Commerce<span className="brand-highlight">AI</span></span>
        </a>

        <nav className="nav-links">
          <a href="/" className="active">Home</a>
          <a href="#products">Smartphones</a>
          <a href="#about">About</a>
        </nav>

        <div className="nav-actions">
          <button className="icon-button" aria-label="Search">
            <Search size={21} />
          </button>

          <button className="icon-button cart-button" aria-label="Shopping cart">
            <ShoppingCart size={21} />
            <span className="cart-count">0</span>
          </button>

          <button className="shop-button">
            Explore Store
          </button>
        </div>
      </div>
    </header>
  );
}

export default Navbar;
