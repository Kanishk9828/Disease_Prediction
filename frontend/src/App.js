import { useEffect, useState } from "react";
import { BrowserRouter, Link, NavLink, Navigate, Route, Routes } from "react-router-dom";
import Account from "./components/Account";
import Ask from "./components/Ask";
import DrugInteractions from "./components/DrugInteractions";
import History from "./components/History";
import Predict from "./components/Predict";

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem("token"));

  // kept here so picks survive the trip to the login page
  const [selected, setSelected] = useState([]);

  const signOut = () => {
    setSelected([]);
    localStorage.removeItem("token");
    setToken(null);
  };

  useEffect(() => {
    const onSignedOut = () => setToken(null);
    window.addEventListener("signed-out", onSignedOut);
    return () => window.removeEventListener("signed-out", onSignedOut);
  }, []);

  return (
    <BrowserRouter>
      <header className="top">
        <Link className="brand" to="/">AI Med</Link>
        <nav aria-label="Main">
          <NavLink to="/" end>Symptoms</NavLink>
          <NavLink to="/interactions">Medicines</NavLink>
          <NavLink to="/chatbot">Look up</NavLink>
          <NavLink to="/history">History</NavLink>
        </nav>
        {token ? <button type="button" className="link" onClick={signOut}>Log out</button> : <Link className="link" to="/login">Log in</Link>}
      </header>
      <main>
        <Routes>
          <Route path="/" element={<Predict key={token} token={token} selected={selected} setSelected={setSelected} />} />
          <Route path="/interactions" element={<DrugInteractions />} />
          <Route path="/chatbot" element={<Ask />} />
          <Route path="/history" element={<History key={token} token={token} />} />
          <Route path="/login" element={<Account key="login" mode="login" setToken={setToken} />} />
          <Route path="/signup" element={<Account key="signup" mode="signup" setToken={setToken} />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
      <footer>A student project, not medical advice. The match comes from a small model trained on example data. See a doctor about anything that worries you.</footer>
    </BrowserRouter>
  );
}
