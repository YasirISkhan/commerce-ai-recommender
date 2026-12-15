
import { useState } from "react";
import {
    ShoppingCart,
    Eye,
    X,
    Cpu,
    HardDrive,
    Radio,
    Palette,
    Smartphone,
    Camera,
    Battery,
    Monitor,
} from "lucide-react";
import { getProductImage } from "../services/api";

function ProductCard({ product }) {
    const [showDetails, setShowDetails] = useState(false);

    const imageUrl = getProductImage(product.image_filename);

    const isInStock =
        product.availability?.toLowerCase() === "in_stock";

    const specifications = [
        {
            label: "RAM",
            value: product.ram_gb != null
                ? `${product.ram_gb} GB`
                : null,
            icon: Smartphone,
        },
        {
            label: "Storage",
            value: product.storage_gb != null
                ? `${product.storage_gb} GB`
                : null,
            icon: HardDrive,
        },
        {
            label: "Network",
            value: product.network || null,
            icon: Radio,
        },
    ];

    const additionalSpecifications = [
        { label: "Processor", value: product.processor, icon: Cpu },
        { label: "Color", value: product.color, icon: Palette },
    ];

    const missingSpecifications = [
        { label: "Display", icon: Monitor },
        { label: "Camera", icon: Camera },
        { label: "Battery", icon: Battery },
    ].filter(
        (item) =>
            !product[item.label.toLowerCase()]
    );

    return (
        <>
            <article className="product-card">
                <div className="product-image">
                    {imageUrl ? (
                        <img src={imageUrl} alt={product.name} />
                    ) : (
                        <div className="product-placeholder">
                            No image available
                        </div>
                    )}

                    <span className="product-brand">{product.brand}</span>
                </div>

                <div className="product-info">
                    <h3>{product.name}</h3>

                    <div className="product-price">
                        {Number(product.price).toLocaleString()} {product.currency}
                    </div>

                    <div className="product-specs">
                        {specifications
                            .filter((spec) => spec.value)
                            .map((spec) => (
                                <span key={spec.label}>
                                    {spec.value} {spec.label}
                                </span>
                            ))}
                    </div>

                    <div className="product-availability">
                        <span className={isInStock ? "in-stock" : "out-of-stock"}>
                            {isInStock ? "In Stock" : product.availability}
                        </span>
                    </div>

                    <div className="product-actions">
                        <button
                            className="view-product"
                            onClick={() => setShowDetails(true)}
                        >
                            <Eye size={16} />
                            View Details
                        </button>

                        <button className="add-cart" aria-label="Add to cart">
                            <ShoppingCart size={17} />
                        </button>
                    </div>
                </div>
            </article>

            {showDetails && (
                <div
                    className="product-modal-overlay"
                    onClick={() => setShowDetails(false)}
                >
                    <div
                        className="product-detail-modal"
                        onClick={(event) => event.stopPropagation()}
                    >
                        <button
                            className="product-modal-close"
                            onClick={() => setShowDetails(false)}
                            aria-label="Close product details"
                        >
                            <X size={22} />
                        </button>

                        <div className="product-detail-layout">
                            <div className="product-detail-image">
                                {imageUrl ? (
                                    <img src={imageUrl} alt={product.name} />
                                ) : (
                                    <div className="product-placeholder">
                                        No image available
                                    </div>
                                )}
                            </div>

                            <div className="product-detail-content">
                                <span className="detail-brand">{product.brand}</span>

                                <h2>{product.name}</h2>
                                <div className="detail-price">
                                    {Number(product.price).toLocaleString()}{" "}
                                    {product.currency}
                                </div>

                                <span
                                    className={`detail-availability ${isInStock ? "in-stock" : "out-of-stock"
                                        }`}
                                >
                                    {isInStock ? "In Stock" : product.availability}
                                </span>

                                <div className="detail-divider" />

                                {product.description && (
                                    <div className="product-description">
                                        <h3>About This Phone</h3>
                                        <p>{product.description}</p>
                                    </div>
                                )}

                                {product.description && (
                                    <div className="product-highlight">
                                        <h3>Why Consider This Phone?</h3>
                                        <p>{product.description}</p>
                                    </div>
                                )}

                                <h3>Key Specifications</h3>

                                <div className="detail-spec-grid">
                                    {specifications
                                        .filter((spec) => spec.value)
                                        .map((spec) => {
                                            const Icon = spec.icon;

                                            return (
                                                <div className="detail-spec-card" key={spec.label}>
                                                    <Icon size={21} />
                                                    <strong>{spec.value}</strong>
                                                    <span>{spec.label}</span>
                                                </div>
                                            );
                                        })}
                                </div>

                                <div className="detail-additional-specs">
                                    {additionalSpecifications
                                        .filter((spec) => spec.value)
                                        .map((spec) => {
                                            const Icon = spec.icon;

                                            return (
                                                <div className="detail-spec-row" key={spec.label}>
                                                    <span>
                                                        <Icon size={18} />
                                                        {spec.label}
                                                    </span>
                                                    <strong>{spec.value}</strong>
                                                </div>
                                            );
                                        })}
                                </div>

                                {missingSpecifications.length > 0 && (
                                    <div className="missing-specifications">
                                        <h3>More Specifications</h3>
                                        <p>
                                            Some specifications are not available in our
                                            catalogue yet.
                                        </p>

                                        <div className="missing-spec-list">
                                            {missingSpecifications.map((spec) => {
                                                const Icon = spec.icon;

                                                return (
                                                    <span key={spec.label}>
                                                        <Icon size={16} />
                                                        {spec.label}
                                                    </span>
                                                );
                                            })}
                                        </div>
                                    </div>
                                )}
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </>
    );
}

export default ProductCard;
