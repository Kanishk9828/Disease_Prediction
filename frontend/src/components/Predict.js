import { useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { Check, Search, X } from "lucide-react";
import { messageOf, predictDisease } from "../api/api";
import { GROUPS, URGENT, label } from "../lib/symptoms";
import Body from "./Body";
import Result, { Urgent } from "./Result";

const areaId = (name) => `area-${name.replace(/\W+/g, "-").toLowerCase()}`;
const show = (el, block) => el?.scrollIntoView({ block, behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });

export default function Predict({ token }) {
  const [selected, setSelected] = useState([]);
  const [search, setSearch] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const sheet = useRef(null);

  const groups = useMemo(() => {
    const words = search.toLowerCase().split(/\s+/).filter(Boolean);
    return GROUPS.map(([name, keys]) => [name, keys.filter((k) => words.every((w) => `${label(k)} ${k}`.toLowerCase().includes(w)))])
      .filter(([, keys]) => keys.length);
  }, [search]);

  const toggle = (key) => {
    setResult(null);
    setError("");
    setSelected((now) => (now.includes(key) ? now.filter((k) => k !== key) : [...now, key]));
  };

  const check = async () => {
    setLoading(true);
    setError("");
    try {
      setResult(await predictDisease(selected));
      requestAnimationFrame(() => show(sheet.current, "start"));
    } catch (err) {
      setError(messageOf(err, "Could not check your symptoms. Try again in a moment."));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="checker">
      <Body groups={GROUPS} selected={selected} onPick={(name) => {
        setSearch("");
        requestAnimationFrame(() => show(document.getElementById(areaId(name)), "start"));
      }} />
      <section>
        <h1>What are you feeling?</h1>
        <p className="lead">Pick everything that applies. Three or more gives a more useful match.</p>
        <label className="search">
          <Search size={18} strokeWidth={1.5} aria-hidden="true" />
          <input type="search" value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search symptoms" aria-label="Search symptoms" />
        </label>
        {groups.map(([name, keys]) => (
          <fieldset key={name} id={areaId(name)}>
            <legend>{name}</legend>
            <div className="chips">
              {keys.map((key) => {
                const on = selected.includes(key);
                return (
                  <button type="button" key={key} className="chip" aria-pressed={on} onClick={() => toggle(key)}>
                    {on && <Check size={16} strokeWidth={1.5} aria-hidden="true" />}
                    {label(key)}
                  </button>
                );
              })}
            </div>
          </fieldset>
        ))}
        {groups.length === 0 && <p className="empty">No symptom matches "{search}". Try a simpler word, like "pain" or "skin".</p>}
      </section>

      <aside className="sheet" ref={sheet} aria-live="polite">
        <div className="sheet-head">
          <span>Your symptoms</span>
          <span className="num">{selected.length || "None yet"}</span>
        </div>
        {selected.some((k) => URGENT.includes(k)) && !result && (
          <Urgent>Some of these can be an emergency. If they are sudden or severe, call your local emergency number now.</Urgent>
        )}
        <ol className="lines">
          {selected.map((key) => (
            <li key={key}>
              {label(key)}
              <button type="button" onClick={() => toggle(key)} aria-label={`Remove ${label(key)}`}><X size={16} strokeWidth={1.5} /></button>
            </li>
          ))}
          {Array.from({ length: Math.max(0, 4 - selected.length) }, (_, i) => <li key={i} aria-hidden="true" />)}
        </ol>
        {result ? (
          <>
            <Result result={result} />
            {result.saved ? <p className="note">Saved to your <Link to="/history">history</Link></p>
              : !token && <p className="note"><Link to="/signup">Create an account</Link> to keep a history of your checks</p>}
            <button type="button" className="btn quiet" onClick={() => { setSelected([]); setResult(null); setSearch(""); }}>Start over</button>
          </>
        ) : (
          <button type="button" className="btn" onClick={check} disabled={!selected.length || loading}>{loading ? "Checking" : "Check symptoms"}</button>
        )}
        {error && <p className="error" role="alert">{error}</p>}
      </aside>

      {selected.length > 0 && !result && (
        <div className="dock">
          <span className="num">{selected.length} picked</span>
          <button type="button" className="btn" onClick={check} disabled={loading}>{loading ? "Checking" : "Check symptoms"}</button>
        </div>
      )}
    </div>
  );
}
