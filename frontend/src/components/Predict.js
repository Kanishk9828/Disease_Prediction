// import { useEffect, useState } from "react";
// import { getSymptoms, predictDisease } from "../api/api";
// import { useNavigate } from "react-router-dom";

// export default function Predict({ token }) {
//   const [symptoms, setSymptoms] = useState([]);
//   const [selected, setSelected] = useState([]);
//   const [result, setResult] = useState("");
//   const nav = useNavigate();

//   useEffect(() => {
//     if (!token) {
//       nav("/login");
//     }
//   }, [token, nav]);

//   useEffect(() => {
//     if (token) {
//       getSymptoms()
//         .then(setSymptoms)
//         .catch((err) => {
//           console.error("Error fetching symptoms:", err);
//           setSymptoms([]);
//         });
//     }
//   }, [token]);

//   const toggleSymptom = (symptom) => {
//     setSelected((prev) =>
//       prev.includes(symptom)
//         ? prev.filter((s) => s !== symptom)
//         : [...prev, symptom]
//     );
//   };

//   const handlePredict = async () => {
//     try {
//       const token = localStorage.getItem("token");
//       const res = await predictDisease(token, selected);
//       const { disease, description, precautions, drugs } = res;

//       const resultText = `🧠 Disease: ${disease}\n📖 Description: ${description}\n\n🩺 Precautions:\n- ${precautions.join(
//         "\n- "
//       )}\n\n💊 Recommended Drugs:\n- ${drugs.join("\n- ")}`;

//       setResult(resultText);
//     } catch (err) {
//       console.error("Prediction failed:", err);
//       alert("❌ Prediction failed: " + (err?.response?.data?.detail || err.message));
//     }
//   };

//   return (
//     <div className="container mt-4">
//       <h3 className="mb-3">🩺 Symptom Checker</h3>

//       {/* Show how many symptoms selected */}
//       <div className="mb-2">
//         <span className="badge bg-info text-dark">
//           {selected.length} symptom{selected.length !== 1 ? "s" : ""} selected
//         </span>
//       </div>

//       <div className="d-flex flex-wrap gap-2 mb-4">
//         {symptoms.map((sym) => (
//           <button
//             key={sym}
//             type="button"
//             onClick={() => toggleSymptom(sym)}
//             className={`btn btn-sm rounded-pill shadow-sm fw-medium symptom-btn ${
//               selected.includes(sym) ? "btn-primary" : "btn-outline-primary"
//             }`}
//           >
//             {sym}
//           </button>
//         ))}
//       </div>

//       <button className="btn btn-success px-4 py-2 fw-bold shadow" onClick={handlePredict}>
//         🔍 Predict
//       </button>

//       {result && (
//         <div className="mt-5">
//           <h5 className="mb-3">🔬 Prediction Result</h5>
//           <pre className="bg-light p-3 rounded shadow-sm">{result}</pre>
//         </div>
//       )}

//       {/* Optional: Add some minimal CSS styling below */}
//       <style>{`
//         .symptom-btn:hover {
//           transform: scale(1.05);
//           transition: 0.2s ease-in-out;
//         }
//       `}</style>
//     </div>
//   );
// }

import { useEffect, useState } from "react";
import { getSymptoms, predictDisease } from "../api/api";
import { useNavigate } from "react-router-dom";

export default function Predict({ token }) {
  const [symptoms, setSymptoms] = useState([]);
  const [selected, setSelected] = useState([]);
  const [result, setResult] = useState(null);
  const nav = useNavigate();

  useEffect(() => {
    if (!token) {
      nav("/login");
    }
  }, [token, nav]);

  useEffect(() => {
    if (token) {
      getSymptoms()
        .then(setSymptoms)
        .catch((err) => {
          console.error("Error fetching symptoms:", err);
          setSymptoms([]);
        });
    }
  }, [token]);

  const toggleSymptom = (symptom) => {
    setSelected((prev) =>
      prev.includes(symptom)
        ? prev.filter((s) => s !== symptom)
        : [...prev, symptom]
    );
  };

  const handlePredict = async () => {
    try {
      const token = localStorage.getItem("token");
      const res = await predictDisease(token, selected);
      const { disease, description, precautions, drugs } = res;
      setResult({ disease, description, precautions, drugs });
    } catch (err) {
      console.error("Prediction failed:", err);
      alert("❌ Prediction failed: " + (err?.response?.data?.detail || err.message));
    }
  };

  return (
    <div className="container mt-4">
      <h3 className="mb-3">🩺 Symptom Checker</h3>

      <div className="mb-2">
        <span className="badge bg-info text-dark">
          {selected.length} symptom{selected.length !== 1 ? "s" : ""} selected
        </span>
      </div>

      <div className="d-flex flex-wrap gap-2 mb-4">
        {symptoms.map((sym) => (
          <button
            key={sym}
            type="button"
            onClick={() => toggleSymptom(sym)}
            className={`btn btn-sm rounded-pill shadow-sm fw-medium symptom-btn ${
              selected.includes(sym) ? "btn-primary" : "btn-outline-primary"
            }`}
          >
            {sym}
          </button>
        ))}
      </div>

      <button className="btn btn-success px-4 py-2 fw-bold shadow" onClick={handlePredict}>
        🔍 Predict
      </button>

      {result && (
        <div className="mt-5">
          <h5 className="mb-3">🔬 Prediction Result</h5>
          <div className="card shadow-sm p-4 bg-light">
            <h5 className="text-primary">🧠 Disease: {result.disease}</h5>
            <p className="mb-2"><strong>📖 Description:</strong> {result.description}</p>

            <h6 className="mt-3">🩺 Precautions</h6>
            <ul>
              {result.precautions.map((prec, i) => (
                <li key={i}>{prec}</li>
              ))}
            </ul>

            <h6 className="mt-3">💊 Recommended Drugs</h6>
            <ul>
              {result.drugs.map((drug, i) => (
                <li key={i}>{drug}</li>
              ))}
            </ul>
          </div>
        </div>
      )}

      <style>{`
        .symptom-btn:hover {
          transform: scale(1.05);
          transition: 0.2s ease-in-out;
        }
        .card ul {
          padding-left: 1.2rem;
        }
        .card li {
          margin-bottom: 4px;
        }
      `}</style>
    </div>
  );
}


