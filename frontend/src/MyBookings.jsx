import { useEffect, useState } from "react";
import { cancelBooking, myBookings } from "./api";

export default function MyBookings({ events, onClose, onChanged }) {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [busyId, setBusyId] = useState(null);
  const [cancelQty, setCancelQty] = useState({});

  function load() {
    return myBookings()
      .then((data) => setBookings(data))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }

  useEffect(() => {
    load();
  }, []);

  function eventName(eventId) {
    const found = events.find((e) => e.id === eventId);
    return found ? found.name : `Event #${eventId}`;
  }

  function qtyFor(booking) {
    return Math.min(cancelQty[booking.id] || 1, booking.quantity);
  }

  function changeQty(booking, delta) {
    const next = qtyFor(booking) + delta;
    setCancelQty({ ...cancelQty, [booking.id]: next });
  }

  async function handleCancel(booking) {
    setError("");
    setBusyId(booking.id);
    try {
      await cancelBooking(booking.id, qtyFor(booking));
      setCancelQty({ ...cancelQty, [booking.id]: 1 });
      await load();
      onChanged();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyId(null);
    }
  }

  return (
    <div className="modal modal-wide" onClick={(e) => e.stopPropagation()}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <h2>My bookings</h2>

        {loading && <p className="muted">Loading...</p>}
        {!loading && bookings.length === 0 && (
          <p className="muted">You have no bookings yet.</p>
        )}

        <div className="booking-list">
          {bookings.map((b) => {
            const cancelled = b.status === "cancelled";
            const qty = qtyFor(b);
            return (
              <div className="booking-row" key={b.id}>
                <div>
                  <strong>{eventName(b.event_id)}</strong>
                  <div className="muted">
                    {b.quantity} ticket{b.quantity > 1 ? "s" : ""} · {b.status}
                  </div>
                </div>

                {!cancelled && (
                  <div className="cancel-controls">
                    <div className="qty">
                      <button
                        type="button"
                        className="qty-btn"
                        onClick={() => changeQty(b, -1)}
                        disabled={qty <= 1}
                      >
                        −
                      </button>
                      <span className="qty-value">{qty}</span>
                      <button
                        type="button"
                        className="qty-btn"
                        onClick={() => changeQty(b, 1)}
                        disabled={qty >= b.quantity}
                      >
                        +
                      </button>
                    </div>
                    <button
                      className="ghost"
                      onClick={() => handleCancel(b)}
                      disabled={busyId === b.id}
                    >
                      {busyId === b.id
                        ? "Cancelling..."
                        : qty === b.quantity
                        ? "Cancel all"
                        : `Cancel ${qty}`}
                    </button>
                  </div>
                )}
              </div>
            );
          })}
        </div>

        {error && <div className="error">{error}</div>}

        <button className="link cancel" onClick={onClose}>
          Close
        </button>
      </div>
    </div>
  );
}