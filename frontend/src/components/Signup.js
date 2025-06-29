import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { signupUser } from "../api/api";

export default function Signup({ setToken }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const nav = useNavigate();

  const handleSignup = async () => {
    if (!username || !password) {
      alert("Please enter both username and password.");
      return;
    }

    try {
      const payload = { username, password };
      const res = await signupUser({ username, password });

      if (res?.access_token) {
        localStorage.setItem("token", res.access_token);
        setToken(res.access_token);
        alert("Signup successful!");
        nav("/predict");
      } else {
        alert("Signup failed. No access token received.");
      }
    } catch (error) {
      console.error("Signup error:", error);
      const msg =
        error?.response?.data?.detail || "Something went wrong during signup.";
      alert(`❌ Signup failed: ${msg}`);
    }
  };

  return (
    <div className="container mt-5">
      <h2 className="mb-4">Create Account</h2>
      <div className="mb-3">
        <label>Username</label>
        <input
          className="form-control"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          placeholder="Enter username"
        />
      </div>
      <div className="mb-3">
        <label>Password</label>
        <input
          className="form-control"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="Enter password"
        />
      </div>
      <button className="btn btn-primary" onClick={handleSignup}>
        Sign Up
      </button>
    </div>
  );
}
