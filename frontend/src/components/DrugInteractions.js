import { useState } from "react";
import { X } from "lucide-react";
import { checkDrugInteractions, messageOf } from "../api/api";

const TEXT = {
  not_mentioned: "Neither FDA label names the other drug. Labels often warn about whole groups of medicines instead, so this does not mean the pair is safe.",
  unavailable: "The FDA label service did not answer. Try again in a moment.",
};

export default function DrugInteractions() {
  const [drugs, setDrugs] = useState([]);
  const [input, setInput] = useState("");
  const [pairs, setPairs] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const add = (text) => {
    const names = text.split(",").map((d) => d.trim()).filter(Boolean);
    const next = [...drugs];
    names.forEach((n) => { if (!next.some((d) => d.toLowerCase() === n.toLowerCase())) next.push(n); });
    setInput("");
    setPairs(null);
    setDrugs(next.slice(0, 5));
    return next.slice(0, 5);
  };

  const check = async (e) => {
    e.preventDefault();
    const list = add(input);
    if (list.length < 2) return setError("Add at least two medicines");
    setError("");
    setLoading(true);
    try {
      setPairs(await checkDrugInteractions(list));
    } catch (err) {
      setError(messageOf(err, "Could not check these medicines. Try again in a moment."));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">
      <h1>Do these medicines mix?</h1>
      <p className="lead">Looks for each medicine in the other one's official FDA label. Up to five at a time.</p>
      <form onSubmit={check}>
        <div className="tokens">
          {drugs.map((d) => (
            <span className="token" key={d}>{d}
              <button type="button" aria-label={`Remove ${d}`} onClick={() => { setDrugs(drugs.filter((x) => x !== d)); setPairs(null); }}><X size={16} strokeWidth={1.5} /></button>
            </span>
          ))}
          <input value={input} maxLength={60} aria-label="Medicine name" placeholder={drugs.length ? "Add another" : "Warfarin, ibuprofen"}
            onChange={(e) => (e.target.value.endsWith(",") ? add(e.target.value) : setInput(e.target.value))}
            onKeyDown={(e) => { if (e.key === "Backspace" && !input && drugs.length) { setDrugs(drugs.slice(0, -1)); setPairs(null); } }} />
        </div>
        <button className="btn" disabled={loading}>{loading ? "Reading labels" : "Check medicines"}</button>
      </form>
      {error && <p className="error" role="alert">{error}</p>}
      <div aria-live="polite">
        {pairs?.map((p) => (
          <article className={`pair ${p.status}`} key={p.a + p.b}>
            <h2>{p.a} and {p.b}</h2>
            <p className="status">{{ mentioned: "Named on the label", not_mentioned: "Not named on either label", unknown: "Not found", unavailable: "Could not check" }[p.status]}</p>
            {p.status === "mentioned" && <blockquote>{p.quote}<cite>FDA label for {p.label_of}</cite></blockquote>}
            {p.status === "unknown" && <p>The FDA has no label for {p.missing.join(" or ")}. Check the spelling, or try the generic name.</p>}
            {TEXT[p.status] && <p>{TEXT[p.status]}</p>}
          </article>
        ))}
        {pairs && <p className="note">Always ask a doctor or pharmacist before combining medicines.</p>}
      </div>
    </div>
  );
}
