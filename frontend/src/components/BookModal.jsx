import { useState } from "react";
import { api } from "../api/client";
import { useToast } from "../context/ToastContext";
import { formatPrice } from "../utils";

export default function BookModal({ event, onClose, onBooked }) {
  const [tickets, setTickets] = useState(1);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const toast = useToast();

  const valid = Number.isInteger(tickets) && tickets >= 1 && tickets <= event.seats_available;

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      await api.book(event.id, tickets);
      toast.success(`Booked ${tickets} ticket${tickets > 1 ? "s" : ""} for ${event.name}`);
      onBooked();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="fixed inset-0 z-40 flex items-center justify-center bg-ink/60 p-4" role="dialog" aria-modal="true" aria-labelledby="book-title">
      <form onSubmit={submit} className="w-full max-w-sm rounded-2xl bg-white p-6 shadow-xl">
        <h2 id="book-title" className="text-xl font-bold">{event.name}</h2>
        <p className="mb-4 text-sm text-ink/70">{event.venue}</p>
        <label htmlFor="tickets" className="label">Number of tickets</label>
        <input
          id="tickets" type="number" min={1} max={event.seats_available} step={1} autoFocus
          className="field" value={Number.isNaN(tickets) ? "" : tickets}
          onChange={(e) => setTickets(e.target.value === "" ? NaN : Number(e.target.value))}
        />
        <p className="mt-1 text-xs text-sold">{event.seats_available} seats available</p>
        <div className="mt-4 flex items-baseline justify-between border-t border-dashed border-ink/20 pt-3">
          <span className="text-sm">Total</span>
          <span className="font-display text-2xl font-extrabold">{valid ? formatPrice(event.price * tickets) : "—"}</span>
        </div>
        {error && <p role="alert" className="mt-3 text-sm font-medium text-red-700">{error}</p>}
        <div className="mt-5 flex justify-end gap-2">
          <button type="button" className="btn-ghost" onClick={onClose}>Close</button>
          <button className="btn-primary" disabled={!valid || busy}>{busy ? "Booking…" : "Confirm booking"}</button>
        </div>
      </form>
    </div>
  );
}
