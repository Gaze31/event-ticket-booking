import { useEffect, useState } from "react";
import { clearToken, getMe, getToken, listEvents } from "./api";
import AuthModal from "./AuthModal";
import BookModal from "./BookModal";
import MyBookings from "./MyBookings";
import Assistant from "./Assistant";
import Support from "./Support";
import ReviewReplies from "./ReviewReplies";
import "./App.css";

function dateParts(isoString) {
  const date = new Date(isoString);
  return {
    month: date.toLocaleString("en-IN", { month: "short" }),
    day: date.getDate(),
    time: date.toLocaleTimeString("en-IN", { hour: "numeric", minute: "2-digit" }),
  };
}

function seatsText(seats) {
  if (seats === 0) return "Sold out";
  if (seats <= 10) return `Only ${seats} left`;
  return `${seats} seats left`;
}

function seatsClass(seats) {
  if (seats === 0) return "left out";
  if (seats <= 10) return "left low";
  return "left";
}

export default function App() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [slow, setSlow] = useState(false);
  const [filter, setFilter] = useState("all");
  const [showAuth, setShowAuth] = useState(false);
  const [showBookings, setShowBookings] = useState(false);
  const [showAssistant, setShowAssistant] = useState(false);
  const [showSupport, setShowSupport] = useState(false);
  const [showReview, setShowReview] = useState(false);
  const [isAdmin, setIsAdmin] = useState(false);
  const [bookingEvent, setBookingEvent] = useState(null);
  const [notice, setNotice] = useState("");
  const [userEmail, setUserEmail] = useState(() =>
    getToken() ? localStorage.getItem("email") || "" : ""
  );

  useEffect(() => {
    const timer = setTimeout(() => setSlow(true), 4000);

    listEvents()
      .then((data) => setEvents(data))
      .catch((err) => setError(err.message))
      .finally(() => {
        clearTimeout(timer);
        setLoading(false);
        setSlow(false);
      });

    return () => clearTimeout(timer);
  }, []);

  useEffect(() => {
    function onExpired() {
      setUserEmail("");
      setBookingEvent(null);
      setShowBookings(false);
      setShowAssistant(false);
      setShowSupport(false);
      setShowReview(false);
      setIsAdmin(false);
      setShowAuth(true);
    }
    window.addEventListener("auth-expired", onExpired);
    return () => window.removeEventListener("auth-expired", onExpired);
  }, []);

  useEffect(() => {
    if (!userEmail) return;
    getMe()
      .then((me) => setIsAdmin(me.role === "admin"))
      .catch(() => setIsAdmin(false));
  }, [userEmail]);

  function refreshEvents() {
    listEvents()
      .then((data) => setEvents(data))
      .catch(() => {});
  }

  function handleAuthSuccess(email) {
    localStorage.setItem("email", email);
    setUserEmail(email);
    setShowAuth(false);
  }

  function handleLogout() {
    clearToken();
    localStorage.removeItem("email");
    setUserEmail("");
    setIsAdmin(false);
    setShowReview(false);
    setShowBookings(false);
    setShowAssistant(false);
      setShowSupport(false);
  }

  function handleBookClick(event) {
    if (!userEmail) {
      setShowAuth(true);
      return;
    }
    setBookingEvent(event);
  }

  function handleAssistantClick() {
    if (!userEmail) {
      setShowAuth(true);
      return;
    }
    setShowAssistant(true);
  }

  function handleSupportSent() {
    setShowSupport(false);
    setNotice("Message sent. We will reply soon.");
    setTimeout(() => setNotice(""), 4000);
  }

  function handleBooked(booking, event) {
    setBookingEvent(null);
    setNotice(`Booked! Your tickets for ${event.name} are confirmed.`);
    setTimeout(() => setNotice(""), 4000);
    refreshEvents();
  }

  const categories = ["all", ...new Set(events.map((event) => event.category))];
  const visible =
    filter === "all" ? events : events.filter((event) => event.category === filter);

  return (
    <div>
      <div className="bg-grid" aria-hidden="true" />
      <div className="bg-blobs" aria-hidden="true">
        <span className="blob blob-orange" />
        <span className="blob blob-violet" />
        <span className="blob blob-pink" />
      </div>

      {notice && <div className="toast">{notice}</div>}

      <header className="hero">
        <nav className="nav">
          <span className="brand">Event Tickets</span>
          <div className="nav-right">
            {userEmail ? (
              <>
                <button className="ghost" onClick={() => setShowBookings(true)}>
                  My bookings
                </button>
                <button className="ghost" onClick={() => setShowSupport(true)}>
                  Contact support
                </button>
                {isAdmin && (
                  <button className="ghost" onClick={() => setShowReview(true)}>
                    Review replies
                  </button>
                )}
                <span className="who">{userEmail}</span>
                <button className="ghost" onClick={handleLogout}>
                  Log out
                </button>
              </>
            ) : (
              <button className="ghost" onClick={() => setShowAuth(true)}>
                Log in
              </button>
            )}
          </div>
        </nav>
        <h1>
          Live events. <span>Real seats.</span>
        </h1>
        <p>Pick an event, grab your tickets, and ask the assistant about the booking rules.</p>
      </header>

      <main className="container">
        {loading && slow && (
          <div className="banner">
            Waking up the server. The free plan sleeps when idle, so this can take up to a minute.
          </div>
        )}
        {loading && !slow && <p className="muted">Loading events...</p>}
        {error && <div className="error">{error}</div>}

        {!loading && !error && events.length === 0 && (
          <p className="muted">No events yet.</p>
        )}

        {events.length > 0 && (
          <div className="filters">
            {categories.map((category) => (
              <button
                key={category}
                className={filter === category ? "filter active" : "filter"}
                onClick={() => setFilter(category)}
              >
                {category}
              </button>
            ))}
          </div>
        )}

        <div className="tickets">
          {visible.map((event) => {
            const parts = dateParts(event.starts_at);
            return (
              <div className="ticket" key={event.id}>
                <div className="stub">
                  <span className="month">{parts.month}</span>
                  <span className="day">{parts.day}</span>
                  <span className="time">{parts.time}</span>
                </div>
                <div className="ticket-body">
                  <span className="pill">{event.category}</span>
                  <h3>{event.name}</h3>
                  <span className="venue">{event.venue}</span>
                  <div className="ticket-bottom">
                    <div>
                      <div className="price">₹{event.ticket_price}</div>
                      <div className={seatsClass(event.seats_available)}>
                        {seatsText(event.seats_available)}
                      </div>
                    </div>
                    <button
                      className="book"
                      disabled={event.seats_available === 0}
                      onClick={() => handleBookClick(event)}
                    >
                      Book
                    </button>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </main>

      <button className="assistant-fab" onClick={handleAssistantClick}>
        Ask the assistant
      </button>

      {showAuth && (
        <AuthModal onClose={() => setShowAuth(false)} onSuccess={handleAuthSuccess} />
      )}

      {bookingEvent && (
        <BookModal
          event={bookingEvent}
          onClose={() => setBookingEvent(null)}
          onBooked={handleBooked}
        />
      )}

      {showBookings && (
        <MyBookings
          events={events}
          onClose={() => setShowBookings(false)}
          onChanged={refreshEvents}
        />
      )}

      {showReview && <ReviewReplies onClose={() => setShowReview(false)} />}

      {showSupport && (
        <Support
          events={events}
          onClose={() => setShowSupport(false)}
          onSent={handleSupportSent}
        />
      )}

      {showAssistant && <Assistant onClose={() => setShowAssistant(false)} />}
    </div>
  );
}