import { useEffect, useState } from "react";
import { myBookings, myMessages, sendSupportMessage } from "./api";

export default function Support({ events, onClose, onSent }) {
  const [bookings, setBookings] = useState([]);
  const [messages, setMessages] = useState([]);
  const [bookingId, setBookingId] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    myBookings()
      .then((data) => setBookings(data))
      .catch((err) => setError(err.message));
    myMessages()
      .then((data) => setMessages(data))
      .catch((err) => setError(err.message));
  }, []);

  function eventName(eventId) {
    const found = events.find((e) => e.id === eventId);
    return found ? found.name : `Event #${eventId}`;
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      await sendSupportMessage(message, bookingId ? Number(bookingId) : null);
      onSent();
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <h2>Contact support</h2>
        <p className="muted">Tell us what went wrong and we will reply.</p>

        <form className="support-form" onSubmit={handleSubmit}>
          <label htmlFor="support-booking">Which booking?</label>
          <select
            id="support-booking"
            value={bookingId}
            onChange={(e) => setBookingId(e.target.value)}
          >
            <option value="">Not about a booking</option>
            {bookings.map((booking) => (
              <option key={booking.id} value={booking.id}>
                #{booking.id} {eventName(booking.event_id)} ({booking.status})
              </option>
            ))}
          </select>

          <label htmlFor="support-message">Your message</label>
          <textarea
            id="support-message"
            rows={5}
            maxLength={2000}
            value={message}
            onChange={(e) => setMessage(e.target.value)}
          />

          {error && <div className="error">{error}</div>}

          <button className="primary" type="submit" disabled={busy || !message.trim()}>
            {busy ? "Sending..." : "Send message"}
          </button>
        </form>

        {messages.length > 0 && (
          <>
            <h3>Your messages</h3>
            <div className="review-list my-messages">
              {messages.map((item) => (
                <div className="review-item" key={item.id}>
                  <p>{item.message}</p>
                  {item.reply ? (
                    <p className="support-reply">
                      <strong>Our reply:</strong> {item.reply}
                    </p>
                  ) : (
                    <p className="muted">Waiting for a reply</p>
                  )}
                </div>
              ))}
            </div>
          </>
        )}

        <button className="link cancel" onClick={onClose}>
          Close
        </button>
      </div>
    </div>
  );
}