import { useState } from "react";
import { ask, messageOf } from "../api/api";

const EXAMPLES = ["What is asthma", "What is dengue", "Tell me about headache", "Ibuprofen tablet"];
const clean = (text) => text.replace(/^[^\p{L}\p{N}]+/u, "").replace(/\n[^\p{L}\p{N}]+/gu, "\n");

export default function Ask() {
  const [input, setInput] = useState("");
  const [log, setLog] = useState([]);
  const [loading, setLoading] = useState(false);

  const send = async (query) => {
    if (!query.trim() || loading) return;
    setInput("");
    setLoading(true);
    let answer;
    try {
      answer = clean(await ask(query));
    } catch (err) {
      answer = messageOf(err, "Could not look that up. Try again in a moment.");
    }
    setLog((now) => [{ query, answer }, ...now]);
    setLoading(false);
  };

  return (
    <div className="page">
      <h1>Look something up</h1>
      <p className="lead">Short explanations of illnesses, symptoms and medicines, from Wikipedia and the US drug directory RxNorm.</p>
      <form className="ask" onSubmit={(e) => { e.preventDefault(); send(input); }}>
        <input value={input} maxLength={300} onChange={(e) => setInput(e.target.value)} placeholder="What is asthma" aria-label="Your question" />
        <button className="btn" disabled={loading || !input.trim()}>{loading ? "Looking" : "Look up"}</button>
      </form>
      <div className="chips">
        {EXAMPLES.map((e) => <button type="button" className="chip" key={e} disabled={loading} onClick={() => send(e)}>{e}</button>)}
      </div>
      <div aria-live="polite">
        {log.map((l, i) => (
          <article className="answer" key={log.length - i}>
            <h2>{l.query}</h2>
            <p>{l.answer}</p>
          </article>
        ))}
      </div>
    </div>
  );
}
