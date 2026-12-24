import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { loginUser, messageOf, signupUser } from "../api/api";

export default function Account({ mode, setToken }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const nav = useNavigate();
  const isNew = mode === "signup";

  const submit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const { access_token } = await (isNew ? signupUser : loginUser)(username.trim(), password);
      localStorage.setItem("token", access_token);
      setToken(access_token);
      nav("/");
    } catch (err) {
      setError(messageOf(err, isNew ? "Could not create the account. Try again in a moment." : "Could not log in. Try again in a moment."));
      setLoading(false);
    }
  };

  return (
    <div className="page narrow">
      <h1>{isNew ? "Keep your checks" : "Welcome back"}</h1>
      <p className="lead">{isNew ? "You need an account to check symptoms. It saves each result so you can look back or show a doctor. No email needed." : "Log in to check your symptoms and see your past checks"}</p>
      <form className="card" onSubmit={submit}>
        <label>Username<input value={username} onChange={(e) => setUsername(e.target.value)} required maxLength={50} autoComplete="username" autoFocus /></label>
        <label>Password<input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required minLength={isNew ? 8 : 1} maxLength={72} autoComplete={isNew ? "new-password" : "current-password"} />
          {isNew && <small>At least 8 characters. There is no reset, so note it down.</small>}
        </label>
        {error && <p className="error" role="alert">{error}</p>}
        <button className="btn" disabled={loading}>{isNew ? "Create account" : "Log in"}</button>
      </form>
      <p className="note">{isNew ? <>Already have one? <Link to="/login">Log in</Link></> : <>New here? <Link to="/signup">Create an account</Link></>}</p>
    </div>
  );
}
