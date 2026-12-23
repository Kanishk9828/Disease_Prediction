// import { BrowserRouter, Routes, Route, Link } from "react-router-dom";
// import { useState } from "react";
// import Login from "./components/Login";
// import Signup from "./components/Signup";
// import Predict from "./components/Predict";
// import History from "./components/History";

// function App() {
//   const [token, setToken] = useState(localStorage.getItem("token"));

//   const logout = () => {
//     localStorage.removeItem("token");
//     setToken(null);
//   };

//   return (
//     <BrowserRouter>
//       <nav className="navbar navbar-expand navbar-dark bg-dark px-3">
//         <Link className="navbar-brand" to="/">🧠 AI Med</Link>
//         <div className="navbar-nav">
//           {token ? (
//             <>
//               <Link className="nav-link" to="/predict">Predict</Link>
//               <Link className="nav-link" to="/history">History</Link>
//               <span className="nav-link" style={{ cursor: "pointer" }} onClick={logout}>Logout</span>
//             </>
//           ) : (
//             <>
//               <Link className="nav-link" to="/">Login</Link>
//               <Link className="nav-link" to="/signup">Signup</Link>
//             </>
//           )}
//         </div>
//       </nav>
//       <Routes>
//         <Route path="/" element={<Login setToken={setToken} />} />
//         <Route path="/signup" element={<Signup setToken={setToken} />} />
//         <Route path="/predict" element={<Predict token={token} />} />
//         <Route path="/history" element={<History token={token} />} />
//       </Routes>
//     </BrowserRouter>
//   );
// }

// export default App;

import { useState } from "react";
import { BrowserRouter, Link, Route, Routes, useNavigate } from "react-router-dom";
import DrugInteractions from "./components/DrugInteractions";
import History from "./components/History";
import Login from "./components/Login";
import Predict from "./components/Predict";
import Signup from "./components/Signup";
import Chatbot from "./components/ChatBot";






function AppWrapper() {
  const [token, setToken] = useState(localStorage.getItem("token"));

  return (
    <BrowserRouter>
      <App token={token} setToken={setToken} />
    </BrowserRouter>
  );
}

function App({ token, setToken }) {
  const navigate = useNavigate();

  const logout = () => {
    localStorage.removeItem("token");
    setToken(null);
    navigate("/"); // ✅ Redirect to home (or you can do navigate("/login"))
  };

  return (
    <>
      <nav className="navbar navbar-expand navbar-dark bg-dark px-3">
        <Link className="navbar-brand" to="/">🧠 AI Med</Link>
        <div className="navbar-nav">
          {token ? (
            <>
              <Link className="nav-link" to="/predict">Predict</Link>
              <Link className="nav-link" to="/history">History</Link>
              <Link className="nav-link" to="/interactions">Drug Interactions</Link>
              <Link className="nav-link" to="/chatbot">Chatbot</Link>


              <span className="nav-link" style={{ cursor: "pointer" }} onClick={logout}>Logout</span>
            </>
          ) : (
            <>
              <Link className="nav-link" to="/">Login</Link>
              <Link className="nav-link" to="/signup">Signup</Link>
            </>
          )}
        </div>
      </nav>
      <Routes>
        <Route path="/" element={<Login setToken={setToken} />} />
        <Route path="/login" element={<Login setToken={setToken} />} />
        <Route path="/signup" element={<Signup setToken={setToken} />} />
        <Route path="/predict" element={<Predict token={token} />} />
        <Route path="/history" element={<History token={token} />} />
        <Route path="/interactions" element={<DrugInteractions />} />
        <Route path="/chatbot" element={<Chatbot />} />

      </Routes>   
      <p className="text-center text-muted small mt-4">A student project, not medical advice. Please don't enter real health information.</p>

    </>
  );
}

export default AppWrapper;
