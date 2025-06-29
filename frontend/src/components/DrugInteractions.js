import { useState } from "react";
import { checkDrugInteractions } from "../api/api";

export default function DrugInteractions() {
  const [inputDrugs, setInputDrugs] = useState("");
  const [interactions, setInteractions] = useState([]);
  const [error, setError] = useState("");

  const handleCheck = async () => {
    const drugs = inputDrugs
      .split(",")
      .map((d) => d.trim())
      .filter((d) => d.length > 0);

    if (drugs.length < 2) {
      setError("Please enter at least 2 drugs to check interactions.");
      return;
    }

    try {
      setError("");
      const res = await checkDrugInteractions(drugs);
      setInteractions(res.details);
    } catch (err) {
      console.error("Error checking interactions:", err);
      setError("Failed to check drug interactions.");
    }
  };

  return (
    <div className="container mt-4">
      <h3>💊 Drug Interaction Checker</h3>
      <p>Enter drug names separated by commas (e.g. Aspirin, Ibuprofen)</p>

      <input
        type="text"
        className="form-control mb-3"
        placeholder="Enter drug names..."
        value={inputDrugs}
        onChange={(e) => setInputDrugs(e.target.value)}
      />

      <button className="btn btn-danger mb-3" onClick={handleCheck}>
        Check Interactions
      </button>

      {error && <div className="alert alert-warning">{error}</div>}

      {Array.isArray(interactions) && interactions.length > 0 && (
        <div className="mt-4">
          <h5>🚨 Interactions Found: {interactions.length}</h5>
          {interactions.map((item, idx) => (
            <div key={idx} className="alert alert-danger">
              <strong>{item.drug_1}</strong> + <strong>{item.drug_2}</strong>:{" "}
              {item.warning}
            </div>
          ))}
        </div>
      )}

      {typeof interactions === "string" && (
        <div className="alert alert-success mt-4">{interactions}</div>
      )}
    </div>
  );
}
