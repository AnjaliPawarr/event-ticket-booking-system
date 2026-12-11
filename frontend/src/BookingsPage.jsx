import { useCallback, useEffect, useState } from "react";
import { api } from "./api.js";

const canCancel = (booking) =>
  booking.status === "confirmed" && new Date(booking.event_starts_at) > new Date();

export default function BookingsPage({ token }) {
  const [bookings, setBookings] = useState(null); // null while loading
  const [error, setError] = useState("");

  const load = useCallback(
    () => api("/api/bookings/me", { token }).then(setBookings).catch((err) => setError(err.message)),
    [token],
  );
  useEffect(() => { load(); }, [load]);

  async function cancel(id) {
    setError("");
    try {
      await api(`/api/bookings/${id}/cancel`, { method: "POST", token });
    } catch (err) {
      setError(err.message);
    }
    load();
  }

  return (
    <section>
      {error && <p role="alert" className="mb-4 text-red-600">{error}</p>}
      {bookings?.length === 0 && <p className="text-slate-500">You have no bookings yet.</p>}
      <ul className="space-y-3">
        {bookings?.map((booking) => (
          <li key={booking.id} className="flex flex-wrap items-center justify-between gap-3 rounded-2xl bg-white p-5 shadow">
            <div>
              <h2 className="font-bold">{booking.event_name}</h2>
              <p className="text-sm text-slate-600">{new Date(booking.event_starts_at).toLocaleString()}</p>
              <p className="text-sm">{booking.tickets} ticket(s) · ₹{booking.total_price} · {booking.status}</p>
            </div>
            {canCancel(booking) && (
              <button onClick={() => cancel(booking.id)} aria-label={`Cancel ${booking.event_name}`}
                className="rounded-lg border border-red-600 px-4 py-2 text-red-600 hover:bg-red-50">
                Cancel
              </button>
            )}
          </li>
        ))}
      </ul>
    </section>
  );
}
