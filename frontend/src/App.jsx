import { useEffect, useState } from "react";
import { clearToken, getMe, getToken, listEvents } from "./api";
import AuthModal from "./AuthModal";
import BookModal from "./BookModal";
import MyBookings from "./MyBookings";
import Assistant from "./Assistant";
import Support from "./Support";
import ReviewReplies from "./ReviewReplies";
import "./App.css";

const NUMBERS = ["No", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine"];

function headline(count) {
  if (count === 0) return "One counter for every show.";
  const number = NUMBERS[count] || count;
  return `${number} ${count === 1 ? "show" : "shows"}, one counter.\nPick your ticket.`;
}

function dateText(isoString) {
  const date = new Date(isoString);
  const weekday = date.toLocaleString("en-IN", { weekday: "short" });
  const month = date.toLocaleString("en-IN", { month: "short" });
  return `${weekday} ${date.getDate()} ${month}`;
}

function timeText(isoString) {
  return new Date(isoString).toLocaleTimeString("en-IN", {
    hour: "numeric",
    minute: "2-digit",
  });
}

function seatsText(seats) {
  if (seats === 0) return "Sold out";
  if (seats <= 10) return `Only ${seats}`;
  return `${seats} seats`;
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
    <div className="page">
      {notice && <div className="toast" role="status">{notice}</div>}

      <header className="nav">
        <span className="brand">Event Tickets</span>
        <nav className="nav-right">
          <button className="nav-link" onClick={handleAssistantClick}>
            Ask a question
          </button>
          {userEmail ? (
            <>
              <button className="nav-link" onClick={() => setShowBookings(true)}>
                My bookings
              </button>
              <button className="nav-link" onClick={() => setShowSupport(true)}>
                Contact support
              </button>
              {isAdmin && (
                <button className="nav-link" onClick={() => setShowReview(true)}>
                  Review replies
                </button>
              )}
              <span className="who">{userEmail}</span>
              <button className="nav-link underlined" onClick={handleLogout}>
                Log out
              </button>
            </>
          ) : (
            <button className="nav-link underlined" onClick={() => setShowAuth(true)}>
              Log in
            </button>
          )}
        </nav>
      </header>

      <div className="intro">
        <h1>{headline(events.length)}</h1>
        {events.length > 0 && (
          <div className="filters">
            {categories.map((category) => (
              <button
                key={category}
                className={filter === category ? "nav-link active" : "nav-link"}
                aria-pressed={filter === category}
                onClick={() => setFilter(category)}
              >
                {category === "all" ? "All" : category}
              </button>
            ))}
          </div>
        )}
      </div>

      <main>
        {loading && slow && (
          <div className="banner">
            Waking up the server. The free plan sleeps when idle, so this can take up to a minute.
          </div>
        )}
        {loading && !slow && <p>Loading events...</p>}
        {error && <div className="error">{error}</div>}
        {!loading && !error && events.length === 0 && <p>No events yet.</p>}

        <div className="tickets">
          {visible.map((event) => (
            <article className={`ticket paper-${events.indexOf(event) % 4}`} key={event.id}>
              <div className="ticket-body">
                <div className="ticket-top">
                  <span>{event.venue}</span>
                  <span>{event.category}</span>
                </div>
                <h2>{event.name}</h2>
                <dl>
                  <div>
                    <dt>Date</dt>
                    <dd>{dateText(event.starts_at)}</dd>
                  </div>
                  <div>
                    <dt>Time</dt>
                    <dd>{timeText(event.starts_at)}</dd>
                  </div>
                  <div>
                    <dt>Left</dt>
                    <dd className={event.seats_available <= 10 ? "low" : ""}>
                      {seatsText(event.seats_available)}
                    </dd>
                  </div>
                </dl>
              </div>
              <div className="stub">
                <span className="price">₹{event.ticket_price}</span>
                <span className="per">per person</span>
                <button
                  className="book"
                  aria-label={`Book ${event.name}`}
                  disabled={event.seats_available === 0}
                  onClick={() => handleBookClick(event)}
                >
                  Book
                </button>
              </div>
            </article>
          ))}
        </div>
      </main>

      <footer className="footer">
        <span>Up to 10 tickets in one booking. You can cancel any time.</span>
        <button className="nav-link underlined" onClick={handleAssistantClick}>
          Question about the rules? Ask here
        </button>
      </footer>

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