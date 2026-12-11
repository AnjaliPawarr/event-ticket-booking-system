import { useState } from "react";
import AuthPage from "./AuthPage.jsx";

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem("token"));

  function login(newToken) {
    localStorage.setItem("token", newToken);
    setToken(newToken);
  }

  function logout() {
    localStorage.removeItem("token");
    setToken(null);
  }

  if (!token) return <AuthPage onLogin={login} />;
  return (
    <main className="p-8">
      <p className="mb-4">You are logged in. Events are coming next.</p>
      <button onClick={logout} className="text-indigo-600 underline">Log out</button>
    </main>
  );
}
