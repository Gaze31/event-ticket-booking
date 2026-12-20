import { useState } from "react";
import { bookTickets } from "./api";

export default function BookModal({ event, onClose, onBooked }) {
  const [quantity, setQuantity] = useState(1);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const maxQuantity = Math.min(10, event.seats_available);
  const total = event.ticket_price * quantity;

  async function handleConfirm() {
    setError("");
    setBusy(true);
    try {
      const booking = await bookTickets(event.id, quantity);
      onBooked(booking, event);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <h2>Book tickets</h2>
        <p className="muted">
          {event.name} · {event.venue}
        </p>

        <div className="qty-row">
          <span>Tickets</span>
          <div className="qty">
            <button
              type="button"
              className="qty-btn"
              onClick={() => setQuantity(quantity - 1)}
              disabled={quantity <= 1}
            >
              −
            </button>
            <span className="qty-value">{quantity}</span>
            <button
              type="button"
              className="qty-btn"
              onClick={() => setQuantity(quantity + 1)}
              disabled={quantity >= maxQuantity}
            >
              +
            </button>
          </div>
        </div>

        <div className="total-row">
          <span>Total</span>
          <strong>₹{total}</strong>
        </div>

        {error && <div className="error">{error}</div>}

        <button className="primary" onClick={handleConfirm} disabled={busy}>
          {busy ? "Booking..." : "Confirm booking"}
        </button>
        <button className="link cancel" onClick={onClose}>
          Cancel
        </button>
      </div>
    </div>
  );
}