import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { loginUser } from "../api/api";

export default function Login({ setToken }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const nav = useNavigate();

  const handleLogin = async () => {
    try {
      const form = new URLSearchParams();
      form.append("username", username);
      form.append("password", password);

      const res = await loginUser(form);
      if (res.access_token) {
        localStorage.setItem("token", res.access_token);
        setToken(res.access_token);
        nav("/predict");
      } else {
        alert("❌ Login failed. No token received.");
      }
    } catch (err) {
      alert("❌ Login failed: " + err?.response?.data?.detail || err.message);
    }
  };

  return (
    <div className="container mt-5">
      <h3>🔐 Login</h3>
      <input
        className="form-control mb-2"
        placeholder="Username"
        onChange={(e) => setUsername(e.target.value)}
      />
      <input
        type="password"
        className="form-control mb-3"
        placeholder="Password"
        onChange={(e) => setPassword(e.target.value)}
      />
      <button className="btn btn-primary" onClick={handleLogin}>
        Login
      </button>
    </div>
  );
}
