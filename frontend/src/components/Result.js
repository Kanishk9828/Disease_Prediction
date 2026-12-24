import { TriangleAlert } from "lucide-react";
import { URGENT_RESULTS } from "../lib/symptoms";

const percent = (n) => (n >= 0.995 ? "over 99%" : `${Math.round(n * 100)}%`);

export function Urgent({ children }) {
  return (
    <p className="urgent" role="alert">
      <TriangleAlert size={18} strokeWidth={1.5} aria-hidden="true" />
      <span>{children}</span>
    </p>
  );
}

// below this the top match is only a guess, so it is not presented as an answer
export const isClear = (result) => result.score == null || result.score >= 0.5;

export default function Result({ result }) {
  const clear = isClear(result);
  return (
    <div className="result">
      <svg className="pulse" viewBox="0 0 350 40" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" d="M0 20h110l8-8 8 8h12l6 6 10-24 10 34 8-16h14l10-10 10 10h144" /></svg>
      {URGENT_RESULTS.includes(result.disease) && (
        <Urgent>This can be life-threatening. If it might be happening now, call your local emergency number.</Urgent>
      )}
      <p className="muted">{clear ? "Closest match" : "Result"}</p>
      <h2>{clear ? result.disease : "No clear match"}</h2>
      {!clear && <p className="about">These symptoms fit many illnesses. Adding more can narrow it down. The nearest ones:</p>}
      {result.score != null && (
        <div className="matches">
          {[result, ...(result.others || [])].map((m) => (
            <div className="match" key={m.disease}>
              <span>{m.disease}</span>
              <span className="bar"><i style={{ transform: `scaleX(${m.score})` }} /></span>
              <span className="num">{percent(m.score)}</span>
            </div>
          ))}
          <p className="note">How well your symptoms fit the model's examples, not the chance that you have it.</p>
        </div>
      )}
      {clear && <p className="about">{result.description}</p>}
      {clear && result.precautions?.length > 0 && (
        <>
          <h3>What people usually do</h3>
          <ul>{result.precautions.map((p) => <li key={p}>{p[0].toUpperCase() + p.slice(1)}</li>)}</ul>
        </>
      )}
      {clear && result.drugs?.length > 0 && (
        <>
          <h3>Medicines linked to it</h3>
          <p className="drugs">{result.drugs.join(", ")}</p>
          <p className="note">For discussion with a doctor. Don't start any of these on your own.</p>
        </>
      )}
    </div>
  );
}
