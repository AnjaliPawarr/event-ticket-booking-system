import { useState } from "react";
import AdminPage from "./AdminPage.jsx";
import AuthPage from "./AuthPage.jsx";
import BookingsPage from "./BookingsPage.jsx";
import EventsPage from "./EventsPage.jsx";

const pages = ["Events", "My Bookings"];

/** Read the role to decide what to show; the backend still enforces access. */
function roleOf(token) {
  try {
    return JSON.parse(atob(token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/"))).role;
  } catch {
    return "user";
  }
}

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem("token"));
  const [page, setPage] = useState("Events");

  function login(newToken) {
    localStorage.setItem("token", newToken);
    setToken(newToken);
  }

  function logout() {
    localStorage.removeItem("token");
    setToken(null);
    setPage("Events");
  }

  if (!token) return <AuthPage onLogin={login} />;
  return (
    <main className="mx-auto max-w-5xl p-4">
      <header className="mb-6 flex items-center justify-between">
        <h1 className="text-2xl font-bold text-indigo-700">Event Tickets</h1>
        <button onClick={logout} className="text-indigo-600 underline">Log out</button>
      </header>
      <nav className="mb-6 flex gap-2">
        {[...pages, ...(roleOf(token) === "admin" ? ["Admin"] : [])].map((name) => (
          <button key={name} onClick={() => setPage(name)}
            className={`rounded-lg px-4 py-2 ${page === name ? "bg-indigo-600 text-white" : "bg-white"}`}>
            {name}
          </button>
        ))}
      </nav>
      {page === "Events" && <EventsPage token={token} />}
      {page === "My Bookings" && <BookingsPage token={token} />}
      {page === "Admin" && <AdminPage token={token} />}
    </main>
  );
}
