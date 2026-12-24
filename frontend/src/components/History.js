import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Trash2 } from "lucide-react";
import { deleteHistory, getHistory, messageOf } from "../api/api";
import { label } from "../lib/symptoms";
import Result, { isClear } from "./Result";

const when = (t) => new Date(t).toLocaleString(undefined, { day: "numeric", month: "short", year: "numeric", hour: "numeric", minute: "2-digit" });

export default function History({ token }) {
  const [items, setItems] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (token) getHistory().then(setItems).catch((err) => setError(messageOf(err, "Could not load your history. Try again in a moment.")));
  }, [token]);

  const remove = async (id) => {
    try {
      await deleteHistory(id);
      setItems((now) => now.filter((i) => i.id !== id));
    } catch (err) {
      setError(messageOf(err, "Could not delete that check."));
    }
  };

  return (
    <div className="page">
      <h1>Your past checks</h1>
      {!token && <p className="empty"><Link to="/login">Log in</Link> or <Link to="/signup">create an account</Link> and your checks will be kept here</p>}
      {error && <p className="error" role="alert">{error}</p>}
      {token && !items && !error && <p className="empty">Loading</p>}
      {items?.length === 0 && <p className="empty">Nothing here yet. <Link to="/">Check some symptoms</Link> and the result will be saved.</p>}
      {items?.map((item) => (
        <details className="entry" key={item.id}>
          <summary>
            <span className="entry-name">{(item.details && (isClear(item.details) ? item.details.disease : "No clear match")) || item.result.match(/Disease: (.*)/)?.[1] || "Earlier check"}</span>
            <span className="entry-what">{item.details?.symptoms.map(label).join(", ")}</span>
            <time className="num">{item.created_at ? when(item.created_at) : "Earlier"}</time>
          </summary>
          {item.details ? <Result result={item.details} /> : <pre>{item.result}</pre>}
          <button type="button" className="btn quiet" onClick={() => remove(item.id)}><Trash2 size={16} strokeWidth={1.5} aria-hidden="true" />Delete this check</button>
        </details>
      ))}
    </div>
  );
}
