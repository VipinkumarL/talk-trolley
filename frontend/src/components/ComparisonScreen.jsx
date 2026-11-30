import { ArrowRight, Check, Clock, Package, ShoppingBag } from "lucide-react";

function PlatformCard({ quote, recommended, onChoose, selected }) {
  return (
    <article className={`platform-card ${recommended ? "platform-recommended" : ""} ${selected ? "platform-selected" : ""}`}>
      <div className="platform-topline">
        <div><span className="platform-name">{quote.retailer}</span><span className="sim-tag">SIMULATED</span></div>
        {recommended && <span className="recommended-tag"><Check size={13} /> Recommended</span>}
      </div>
      <div className="platform-total">₹{quote.total.toFixed(2)}</div>
      <p className="platform-caption">Estimated basket total</p>
      <div className="quote-meta"><span><Clock size={14} /> {quote.eta}</span><span><ShoppingBag size={14} /> {quote.items.length} items</span></div>
      <div className="fee-breakdown">
        <div><span>Items subtotal</span><b>₹{quote.subtotal.toFixed(2)}</b></div>
        <div><span>Delivery</span><b>{quote.delivery_fee ? `₹${quote.delivery_fee}` : "Free"}</b></div>
        <div><span>Handling</span><b>₹{quote.handling_fee}</b></div>
        {quote.small_cart_fee > 0 && <div><span>Small cart fee</span><b>₹{quote.small_cart_fee}</b></div>}
      </div>
      {quote.missing_items.length > 0 && <div className="missing-note"><Package size={14} /> Unavailable: {quote.missing_items.join(", ")}</div>}
      <details className="quote-details"><summary>View item breakdown</summary>
        {quote.items.map((item) => <div className="quote-line" key={item.name}><span>{item.display_name} · {item.packs} × {item.pack}</span><b>₹{item.line_total.toFixed(2)}</b></div>)}
      </details>
      <button className={`choose-button ${recommended ? "primary-button" : "secondary-button"}`} onClick={() => onChoose(quote.platform)}>
        {selected ? "Selected" : "Choose this retailer"} <ArrowRight size={15} />
      </button>
    </article>
  );
}

export default function ComparisonScreen({ comparison, onChoose, selectedRetailer }) {
  if (!comparison) return null;
  return (
    <section className="panel comparison-panel">
      <div className="panel-heading"><div><span className="eyebrow">BASKET COMPARISON</span><h2>Compare the whole basket</h2></div><span className="sim-tag large">DEMO DATA</span></div>
      <p className="recommendation-copy">{comparison.recommendation_reason}</p>
      <div className="platform-grid">
        {comparison.platforms.map((quote) => <PlatformCard key={quote.platform} quote={quote}
          recommended={quote.platform === comparison.recommended_platform} selected={selectedRetailer === quote.platform} onChoose={onChoose} />)}
      </div>
      <p className="data-disclaimer">Prices, availability, fees and delivery estimates are simulated for this demo. No live retailer APIs are connected.</p>
    </section>
  );
}
