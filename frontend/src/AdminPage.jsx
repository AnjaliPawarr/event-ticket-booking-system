import { useCallback, useEffect, useState } from "react";
import { api } from "./api.js";

const input = "w-full rounded-lg border border-slate-300 px-3 py-2";
const button = "rounded-lg border border-slate-300 px-3 py-1";
const FIELDS = [
  ["code", "Code", "text"], ["name", "Event name", "text"], ["venue", "Venue", "text"],
  ["category", "Category", "text"], ["starts_at", "Starts at", "datetime-local"],
  ["price", "Price", "number"], ["seats_available", "Seats", "number"],
];

/** Convert a UTC time to the local format a datetime-local input expects. */
function toLocalInput(iso) {
  const date = new Date(iso);
  return new Date(date - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
}

export default function AdminPage({ token }) {
  const [events, setEvents] = useState([]);
  const [editing, setEditing] = useState(null);
  const [error, setError] = useState("");

  const load = useCallback(
    () => api("/api/events", { token }).then(setEvents).catch((err) => setError(err.message)),
    [token],
  );
  useEffect(() => { load(); }, [load]);

  /** Run one admin request, then refresh the list. Returns true on success. */
  async function send(path, method, body) {
    setError("");
    try {
      await api(path, { method, body, token });
      await load();
      return true;
    } catch (err) {
      setError(err.message);
      return false;
    }
  }

  async function save(e) {
    e.preventDefault();
    const form = e.target;
    const data = Object.fromEntries(new FormData(form));
    const body = {
      ...data,
      starts_at: new Date(data.starts_at).toISOString(),
      price: Number(data.price),
      seats_available: Number(data.seats_available),
    };
    const ok = editing
      ? await send(`/api/events/${editing.id}`, "PUT", body)
      : await send("/api/events", "POST", body);
    if (ok) {
      form.reset();
      setEditing(null);
    }
  }

  function addSeats(e, id) {
    e.preventDefault();
    const form = e.target;
    send(`/api/events/${id}/add-seats`, "POST", { seats: Number(new FormData(form).get("seats")) });
    form.reset();
  }

  function remove(event) {
    if (confirm(`Delete ${event.name}?`)) send(`/api/events/${event.id}`, "DELETE");
  }

  return (
    <section>
      <form key={editing?.id ?? "new"} onSubmit={save} className="mb-6 grid gap-3 rounded-2xl bg-white p-5 shadow sm:grid-cols-2">
        {FIELDS.map(([name, label, type]) => (
          <label key={name} className="text-sm font-medium">
            {label}
            <input name={name} type={type} required min={type === "number" ? 0 : undefined} className={input}
              defaultValue={editing ? (name === "starts_at" ? toLocalInput(editing[name]) : editing[name]) : ""} />
          </label>
        ))}
        <div className="flex gap-2 self-end">
          <button className="rounded-lg bg-indigo-600 px-4 py-2 font-semibold text-white">
            {editing ? "Save changes" : "Create event"}
          </button>
          {editing && <button type="button" onClick={() => setEditing(null)} className={button}>Stop editing</button>}
        </div>
      </form>
      {error && <p role="alert" className="mb-4 text-red-600">{error}</p>}
      <ul className="space-y-3">
        {events.map((event) => (
          <li key={event.id} className="flex flex-wrap items-center justify-between gap-3 rounded-2xl bg-white p-4 shadow">
            <p><b>{event.name}</b> ({event.code}) · {event.seats_available} seats</p>
            <div className="flex flex-wrap gap-2">
              <form onSubmit={(e) => addSeats(e, event.id)} className="flex gap-2">
                <input name="seats" type="number" min="1" required aria-label={`New seats for ${event.name}`}
                  className="w-20 rounded-lg border border-slate-300 px-2" />
                <button aria-label={`Add seats to ${event.name}`} className={button}>Add seats</button>
              </form>
              <button onClick={() => setEditing(event)} aria-label={`Edit ${event.name}`} className={button}>Edit</button>
              <button onClick={() => remove(event)} aria-label={`Delete ${event.name}`} className={`${button} text-red-600`}>Delete</button>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}
