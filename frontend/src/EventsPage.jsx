import { useCallback, useEffect, useState } from "react";
import { api } from "./api.js";

const input = "w-full rounded-lg border border-slate-300 px-3 py-2";
const FILTERS = [
  ["name", "Name", "text"], ["venue", "Venue", "text"], ["category", "Category", "text"],
  ["date_from", "From", "date"], ["date_to", "To", "date"],
  ["min_price", "Min price", "number"], ["max_price", "Max price", "number"],
];

function EventCard({ event, onBook }) {
  const [tickets, setTickets] = useState("1");
  const soldOut = event.seats_available === 0;
  const started = new Date(event.starts_at) <= new Date();

  function submit(e) {
    e.preventDefault();
    onBook(event, Number(tickets));
  }

  return (
    <li className="rounded-2xl bg-white p-5 shadow">
      <p className="text-xs font-semibold uppercase text-indigo-600">{event.category}</p>
      <h2 className="text-lg font-bold">{event.name}</h2>
      <p className="text-sm text-slate-600">{event.venue}</p>
      <p className="text-sm text-slate-600">{new Date(event.starts_at).toLocaleString()}</p>
      <p className="my-2 font-semibold">
        ₹{event.price} · {soldOut ? "Sold out" : `${event.seats_available} seats left`}
      </p>
      <form onSubmit={submit} className="flex gap-2">
        <input type="number" min="1" max={event.seats_available} required value={tickets}
          onChange={(e) => setTickets(e.target.value)} disabled={soldOut || started}
          aria-label={`Tickets for ${event.name}`} className="w-20 rounded-lg border border-slate-300 px-2" />
        <button disabled={soldOut || started} aria-label={`Book ${event.name}`}
          className="flex-1 rounded-lg bg-indigo-600 py-2 font-semibold text-white disabled:opacity-40">
          Book
        </button>
      </form>
    </li>
  );
}

export default function EventsPage({ token }) {
  const [events, setEvents] = useState([]);
  const [path, setPath] = useState("/api/events");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const load = useCallback(
    () => api(path, { token }).then(setEvents).catch((err) => setError(err.message)),
    [path, token],
  );
  useEffect(() => { load(); }, [load]);

  function search(e) {
    e.preventDefault();
    const filled = [...new FormData(e.target)].filter(([, value]) => value);
    setError("");
    setPath(filled.length ? `/api/events/search?${new URLSearchParams(filled)}` : "/api/events");
  }

  async function book(event, tickets) {
    setMessage("");
    setError("");
    try {
      await api(`/api/events/${event.id}/book`, { method: "POST", body: { tickets }, token });
      setMessage(`Booked ${tickets} ticket(s) for ${event.name}`);
    } catch (err) {
      setError(err.message);
    }
    load(); // refresh the seat counts
  }

  return (
    <section>
      <form onSubmit={search} className="mb-6 grid gap-3 sm:grid-cols-4">
        {FILTERS.map(([name, label, type]) => (
          <label key={name} className="text-sm font-medium">
            {label}
            <input name={name} type={type} min={type === "number" ? 0 : undefined} className={input} />
          </label>
        ))}
        <button className="self-end rounded-lg bg-slate-800 py-2 font-semibold text-white">Search</button>
      </form>
      {message && <p role="status" className="mb-4 text-green-700">{message}</p>}
      {error && <p role="alert" className="mb-4 text-red-600">{error}</p>}
      {events.length === 0 && <p className="text-slate-500">No events found.</p>}
      <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {events.map((event) => <EventCard key={event.id} event={event} onBook={book} />)}
      </ul>
    </section>
  );
}
