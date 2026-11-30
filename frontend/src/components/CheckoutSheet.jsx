import { CheckCircle2, ExternalLink, ShieldCheck } from "lucide-react";

export default function CheckoutSheet({ handoff, onClose }) {
  if (!handoff) return null;
  return (
    <div className="modal-backdrop" role="presentation">
      <section className="checkout-sheet" role="dialog" aria-modal="true" aria-labelledby="checkout-title">
        <div className="checkout-success"><CheckCircle2 size={35} /></div>
        <span className="eyebrow">HANDOFF SUMMARY</span>
        <h2 id="checkout-title">You're ready to continue</h2>
        <p>Your selected retailer is <strong>{handoff.retailer}</strong>.</p>
        {handoff.quote && <div className="handoff-total"><span>Simulated basket total</span><strong>₹{handoff.quote.total.toFixed(2)}</strong></div>}
        <div className="honesty-note"><ShieldCheck size={18} /><span>No cart was created, no order was placed, and no payment was taken. Complete checkout yourself in the retailer's app.</span></div>
        <button className="primary-button full-button" onClick={onClose}>Back to my basket <ExternalLink size={15} /></button>
      </section>
    </div>
  );
}
