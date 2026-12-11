import { useState } from "react";
import AuthPage from "./AuthPage.jsx";
import EventsPage from "./EventsPage.jsx";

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
    <main className="mx-auto max-w-5xl p-4">
      <header className="mb-6 flex items-center justify-between">
        <h1 className="text-2xl font-bold text-indigo-700">Event Tickets</h1>
        <button onClick={logout} className="text-indigo-600 underline">Log out</button>
      </header>
      <EventsPage token={token} />
    </main>
  );
}
