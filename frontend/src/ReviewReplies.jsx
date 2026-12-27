import { useEffect, useState } from "react";
import { approveReply, listDrafts } from "./api";

export default function ReviewReplies({ onClose }) {
  const [drafts, setDrafts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    listDrafts()
      .then((data) => setDrafts(data))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  function changeReply(id, text) {
    setDrafts((current) =>
      current.map((draft) =>
        draft.id === id ? { ...draft, draft_reply: text } : draft
      )
    );
  }

  async function handleApprove(draft) {
    setError("");
    setBusyId(draft.id);
    try {
      await approveReply(draft.id, draft.draft_reply);
      setDrafts((current) => current.filter((item) => item.id !== draft.id));
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyId(null);
    }
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal modal-wide" onClick={(e) => e.stopPropagation()}>
        <h2>Review replies</h2>
        <p className="muted">The AI wrote these. Fix the wording, then approve.</p>

        {loading && <p className="muted">Loading...</p>}
        {error && <div className="error">{error}</div>}
        {!loading && !error && drafts.length === 0 && (
          <p className="muted">All done. No replies are waiting.</p>
        )}

        <div className="review-list">
          {drafts.map((draft) => (
            <div className="review-item" key={draft.id}>
              <span className="pill">{draft.category}</span>
              <p>{draft.message}</p>
              <label htmlFor={`reply-${draft.id}`}>Reply to message #{draft.id}</label>
              <textarea
                id={`reply-${draft.id}`}
                rows={4}
                maxLength={2000}
                value={draft.draft_reply}
                onChange={(e) => changeReply(draft.id, e.target.value)}
              />
              <button
                className="primary"
                disabled={busyId !== null || !draft.draft_reply.trim()}
                onClick={() => handleApprove(draft)}
              >
                {busyId === draft.id ? "Approving..." : "Approve"}
              </button>
            </div>
          ))}
        </div>

        <button className="link cancel" onClick={onClose}>
          Close
        </button>
      </div>
    </div>
  );
}