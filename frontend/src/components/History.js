// import { useEffect, useState } from "react";
// import { getHistory } from "../api/api";

// export default function History({ token }) {
//   const [history, setHistory] = useState([]);

//   useEffect(() => {
//     if (!token) return; // ✅ Don’t fetch if token is missing
  
//     getHistory(token)
//       .then((res) => {
//         setHistory(res.history);
//       })
//       .catch((err) => {
//         console.error("❌ Failed to fetch history:", err);
//       });
//   }, [token]);
  
//   return (
//     <div className="container mt-4">
//       <h4>📜 Prediction History</h4>
//       {history.map((entry, i) => (
//         <div key={i} className="alert alert-secondary">
//           <pre>{entry}</pre>
//         </div>
//       ))}
//     </div>
//   );
// }
// import { useEffect, useState } from "react";
// import { getHistory } from "../api/api";
// import { useNavigate } from "react-router-dom";

// export default function History({ token }) {
//   const [history, setHistory] = useState([]);
//   const [search, setSearch] = useState("");
//   const nav = useNavigate();

//   useEffect(() => {
//     if (!token) {
//       nav("/login");
//     } else {
//       getHistory(token)
//         .then((res) => {
//           setHistory(res.history.reverse());
//         })
//         .catch((err) => {
//           console.error("❌ Failed to fetch history:", err);
//         });
//     }
//   }, [token, nav]);

//   const filteredHistory = history.filter((entry) =>
//     entry.toLowerCase().includes(search.toLowerCase())
//   );

//   return (
//     <div className="container mt-4">
//       <h4 className="mb-3">📜 Prediction History</h4>

//       <input
//         className="form-control mb-3"
//         placeholder="🔍 Search disease or symptom"
//         value={search}
//         onChange={(e) => setSearch(e.target.value)}
//       />

//       {filteredHistory.length === 0 ? (
//         <p>No matching records found.</p>
//       ) : (
//         filteredHistory.map((entry, i) => (
//           <div key={i} className="card mb-3 shadow-sm">
//             <div className="card-body">
//               <pre className="mb-0" style={{ whiteSpace: "pre-wrap" }}>{entry}</pre>
//             </div>
//           </div>
//         ))
//       )}
//     </div>
//   );
// }

import { useEffect, useState } from "react";
import { getHistory } from "../api/api";

export default function History({ token }) {
  const [history, setHistory] = useState([]);
  const [searchTerm, setSearchTerm] = useState("");

  useEffect(() => {
    if (!token) return;

    getHistory(token)
      .then((res) => {
        setHistory(res.history || []);
      })
      .catch((err) => {
        console.error("❌ Failed to fetch history:", err);
      });
  }, [token]);

  const filtered = history.filter((entry) =>
    typeof entry === "string"
      ? entry.toLowerCase().includes(searchTerm.toLowerCase())
      : JSON.stringify(entry).toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="container mt-4">
      <h4>📜 Prediction History</h4>

      <input
        type="text"
        className="form-control my-3"
        placeholder="🔍 Search history..."
        value={searchTerm}
        onChange={(e) => setSearchTerm(e.target.value)}
      />

      {filtered.length === 0 ? (
        <p className="text-muted">No history found.</p>
      ) : (
        filtered.map((entry, i) => (
          <div key={i} className="alert alert-secondary">
            <pre>{typeof entry === "string" ? entry : entry?.result || JSON.stringify(entry, null, 2)}</pre>
            {entry.timestamp && (
              <div className="text-end text-muted small">
                🕒 {new Date(entry.timestamp).toLocaleString()}
              </div>
            )}
          </div>
        ))
      )}
    </div>
  );
}


