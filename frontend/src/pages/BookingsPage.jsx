import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";
import { useToast } from "../context/ToastContext";
import { formatDateTime, formatPrice } from "../utils";

export default function BookingsPage() {
  const [bookings, setBookings] = useState(null);
  const [error, setError] = useState("");
  const toast = useToast();

  const load = useCallback(async () => {
    try { setBookings(await api.myBookings()); } catch (e) { setError(e.message); }
  }, []);
  useEffect(() => { load(); }, [load]);

  const cancel = async (b) => {
    if (!window.confirm(`Cancel ${b.tickets} ticket(s) for ${b.event_name}?`)) return;
    try {
      await api.cancelBooking(b.id);
      toast.success("Booking cancelled. Your seats were released.");
      load();
    } catch (e) { toast.error(e.message); }
  };

  return (
    <main className="mx-auto max-w-4xl px-4 py-8">
      <h1 className="mb-6 text-3xl font-extrabold md:text-4xl">My bookings</h1>
      {error && <p role="alert" className="text-red-700">{error}</p>}
      {bookings === null && !error && <p>Loading bookings…</p>}
      {bookings?.length === 0 && (
        <p className="rounded-2xl bg-white p-8 text-center text-ink/70">
          You haven’t booked anything yet. <Link className="font-bold text-stage" to="/">Browse events</Link>
        </p>
      )}
      <ul className="space-y-4">
        {bookings?.map((b) => (
          <li key={b.id} className={`ticket flex flex-col gap-3 p-5 sm:flex-row sm:items-center sm:justify-between ${b.status === "cancelled" ? "opacity-60" : ""}`}>
            <div>
              <div className="flex items-center gap-2">
                <h2 className="text-lg font-bold">{b.event_name}</h2>
                <span className={`rounded-full px-2 py-0.5 text-xs font-bold ${b.status === "confirmed" ? "bg-green-100 text-green-800" : "bg-sold/20 text-ink"}`}>{b.status}</span>
              </div>
              <p className="text-sm text-ink/70">{b.venue} · {formatDateTime(b.starts_at)}</p>
              <p className="mt-1 text-sm">{b.tickets} × {formatPrice(b.unit_price)} = <strong>{formatPrice(b.total_price)}</strong></p>
              <p className="text-xs text-sold">Booked {formatDateTime(b.booked_at)} · #{b.id}</p>
            </div>
            {b.can_cancel && <button className="btn-danger" onClick={() => cancel(b)}>Cancel booking</button>}
          </li>
        ))}
      </ul>
    </main>
  );
}
