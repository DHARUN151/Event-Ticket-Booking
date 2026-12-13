import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client";
import { useToast } from "../context/ToastContext";
import { CATEGORIES, formatDateTime, formatPrice, isoToLocalInput, localInputToIso } from "../utils";

const BLANK = { code: "", name: "", venue: "", category: "concert", starts_at: "", price: "", seats_available: "" };

function EventForm({ initial, editing, onSubmit, onCancel }) {
  const [form, setForm] = useState(initial);
  const [error, setError] = useState("");
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    const body = {
      code: form.code, name: form.name, venue: form.venue, category: form.category,
      starts_at: localInputToIso(form.starts_at), price: Number(form.price),
    };
    if (!editing) body.seats_available = Number(form.seats_available); // seats change via "Add seats" afterwards
    try { await onSubmit(body); setForm(BLANK); } catch (err) { setError(err.message); }
  };

  const text = (id, label, extra = {}) => (
    <div>
      <label className="label" htmlFor={`ev-${id}`}>{label}</label>
      <input id={`ev-${id}`} className="field" required value={form[id]} onChange={set(id)} {...extra} />
    </div>
  );

  return (
    <form onSubmit={submit} className="mb-8 rounded-2xl bg-white p-5 shadow-sm" aria-label={editing ? "Update event" : "Add event"}>
      <h2 className="mb-4 text-xl font-bold">{editing ? `Update ${initial.code}` : "Add an event"}</h2>
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {text("code", "Event code")}
        {text("name", "Name")}
        {text("venue", "Venue")}
        <div>
          <label className="label" htmlFor="ev-category">Category</label>
          <select id="ev-category" className="field capitalize" value={form.category} onChange={set("category")}>
            {CATEGORIES.map((c) => <option key={c}>{c}</option>)}
          </select>
        </div>
        {text("starts_at", "Date and time", { type: "datetime-local" })}
        {text("price", "Ticket price", { type: "number", min: 0, step: "0.01" })}
        {!editing && text("seats_available", "Seats", { type: "number", min: 0, step: 1 })}
      </div>
      {error && <p role="alert" className="mt-3 text-sm font-medium text-red-700">{error}</p>}
      <div className="mt-4 flex gap-2">
        <button className="btn-primary">{editing ? "Save changes" : "Add event"}</button>
        {editing && <button type="button" className="btn-ghost" onClick={onCancel}>Cancel</button>}
      </div>
    </form>
  );
}

export default function AdminPage() {
  const [events, setEvents] = useState([]);
  const [editing, setEditing] = useState(null);
  const [seatInputs, setSeatInputs] = useState({});
  const toast = useToast();

  const load = useCallback(async () => {
    try { setEvents(await api.events({ include_past: true })); } catch (e) { toast.error(e.message); }
  }, [toast]);
  useEffect(() => { load(); }, [load]);

  const create = async (body) => { await api.createEvent(body); toast.success("Event added"); load(); };
  const update = async (body) => { await api.updateEvent(editing.id, body); toast.success("Event updated"); setEditing(null); load(); };
  const remove = async (e) => {
    if (!window.confirm(`Delete ${e.name}?`)) return;
    try { await api.deleteEvent(e.id); toast.success("Event deleted"); load(); } catch (err) { toast.error(err.message); }
  };
  const addSeats = async (e) => {
    try {
      await api.addSeats(e.id, Number(seatInputs[e.id]));
      toast.success(`Added ${seatInputs[e.id]} seats to ${e.name}`);
      setSeatInputs({ ...seatInputs, [e.id]: "" });
      load();
    } catch (err) { toast.error(err.message); }
  };

  return (
    <main className="mx-auto max-w-6xl px-4 py-8">
      <h1 className="mb-6 text-3xl font-extrabold md:text-4xl">Manage events</h1>
      {editing ? (
        <EventForm key={editing.id} editing initial={{ ...editing, starts_at: isoToLocalInput(editing.starts_at), price: String(editing.price) }} onSubmit={update} onCancel={() => setEditing(null)} />
      ) : (
        <EventForm initial={BLANK} onSubmit={create} />
      )}
      <div className="overflow-x-auto rounded-2xl bg-white shadow-sm">
        <table className="w-full min-w-[720px] text-left text-sm">
          <thead className="border-b border-ink/10 text-ink/70">
            <tr><th className="p-3">Code</th><th>Event</th><th>When</th><th>Price</th><th>Seats</th><th>Add seats</th><th className="pr-3 text-right">Actions</th></tr>
          </thead>
          <tbody>
            {events.map((e) => (
              <tr key={e.id} className="border-b border-ink/5 last:border-0">
                <td className="p-3 font-bold">{e.code}</td>
                <td>{e.name}<div className="text-xs text-sold">{e.venue} · {e.category}</div></td>
                <td>{formatDateTime(e.starts_at)}</td>
                <td>{formatPrice(e.price)}</td>
                <td>{e.seats_available}</td>
                <td>
                  <div className="flex gap-1">
                    <input aria-label={`Seats to add to ${e.name}`} type="number" min="1" step="1" className="field w-20" value={seatInputs[e.id] ?? ""} onChange={(ev) => setSeatInputs({ ...seatInputs, [e.id]: ev.target.value })} />
                    <button className="btn-spot" disabled={!seatInputs[e.id]} onClick={() => addSeats(e)}>Add</button>
                  </div>
                </td>
                <td className="pr-3 text-right">
                  <button className="btn-ghost mr-1" onClick={() => { setEditing(e); window.scrollTo({ top: 0, behavior: "smooth" }); }}>Edit</button>
                  <button className="btn-danger" onClick={() => remove(e)}>Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {events.length === 0 && <p className="p-6 text-center text-ink/70">No events yet. Add your first one above.</p>}
      </div>
    </main>
  );
}
