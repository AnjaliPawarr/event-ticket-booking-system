import { useState } from "react";
import { api } from "./api.js";

const input = "mt-1 w-full rounded-lg border border-slate-300 px-3 py-2";

export default function AuthPage({ onLogin }) {
  const [isRegister, setIsRegister] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    const body = Object.fromEntries(new FormData(event.target));
    setError("");
    setBusy(true);
    try {
      if (isRegister) await api("/api/auth/register", { method: "POST", body });
      const { access_token } = await api("/api/auth/login", { method: "POST", body });
      onLogin(access_token);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center p-4">
      <div className="w-full max-w-sm rounded-2xl bg-white p-8 shadow-lg">
        <h1 className="mb-6 text-2xl font-bold text-indigo-700">Event Tickets</h1>
        <form onSubmit={handleSubmit} className="space-y-4">
          <label className="block text-sm font-medium">
            Email
            <input name="email" type="email" required className={input} />
          </label>
          <label className="block text-sm font-medium">
            Password
            <input name="password" type="password" required minLength={8} className={input} />
          </label>
          {error && <p role="alert" className="text-sm text-red-600">{error}</p>}
          <button disabled={busy} className="w-full rounded-lg bg-indigo-600 py-2 font-semibold text-white hover:bg-indigo-700 disabled:opacity-50">
            {isRegister ? "Register" : "Log in"}
          </button>
        </form>
        <button type="button" onClick={() => setIsRegister(!isRegister)} className="mt-4 text-sm text-indigo-600 underline">
          {isRegister ? "I already have an account" : "Create an account"}
        </button>
      </div>
    </main>
  );
}
