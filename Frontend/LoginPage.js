import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import "../App.css";

const LoginPage = () => {
  const navigate = useNavigate();

  const [isSignup, setIsSignup] = useState(false);
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState(false);

  const API_BASE = "http://127.0.0.1:5000/auth";

  const handleLogin = async () => {
    setMessage("");
    setError(false);

    try {
      const response = await fetch(`${API_BASE}/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password })
      });

      const data = await response.json();

      if (response.ok) {
        localStorage.setItem("token", data.access_token);
        localStorage.setItem("username", data.username);  // ✅ FIXED
        localStorage.setItem("role", data.role);
        navigate("/dashboard");
      } else {
        setError(true);
        setMessage(data.error || "Invalid credentials");

        if (data.error === "Invalid credentials") {
          setMessage("User not registered? Click Sign Up below.");
        }
      }
    } catch (err) {
      setError(true);
      setMessage("Server not reachable.");
    }
  };

  const handleSignup = async () => {
    setMessage("");
    setError(false);

    try {
      const response = await fetch(`${API_BASE}/signup`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, email, password })
      });

      const data = await response.json();

      if (response.ok) {
        setError(false);
        setMessage("Registration successful. Please login.");
        setIsSignup(false);
      } else {
        setError(true);
        setMessage(data.error);
      }
    } catch (err) {
      setError(true);
      setMessage("Server not reachable.");
    }
  };

  return (
    <div className="login-container">
      <div className="login-card">
        <h1>QP Generator</h1>
        <p>Secure access to automated question paper generation</p>

        <input
          type="text"
          placeholder="Username"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
        />

        {isSignup && (
          <input
            type="email"
            placeholder="Email (@mlrit.ac.in)"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
        )}

        <input
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        {isSignup ? (
          <button onClick={handleSignup}>Sign Up</button>
        ) : (
          <button onClick={handleLogin}>Login</button>
        )}

        {message && (
          <div className={error ? "error-msg" : "success-msg"}>
            {message}
          </div>
        )}

        <p
          className="toggle-text"
          onClick={() => {
            setIsSignup(!isSignup);
            setMessage("");
          }}
        >
          {isSignup
            ? "Already have an account? Login"
            : "New teacher? Sign Up"}
        </p>
      </div>
    </div>
  );
};

export default LoginPage;