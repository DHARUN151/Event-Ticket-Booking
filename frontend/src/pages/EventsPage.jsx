import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client";
import BookModal from "../components/BookModal";
import EventCard from "../components/EventCard";
import SearchFilters, { EMPTY_FILTERS } from "../components/SearchFilters";

/** Date inputs give local dates; convert to the UTC instants covering those whole days. */
const toParams = (f) => ({
  ...f,
  date_from: f.date_from ? new Date(`${f.date_from}T00:00:00`).toISOString() : "",
  date_to: f.date_to ? new Date(`${f.date_to}T23:59:59`).toISOString() : "",
});

export default function EventsPage() {
  const [filters, setFilters] = useState(EMPTY_FILTERS);
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selected, setSelected] = useState(null);

  const load = useCallback(async () => {
    setError("");
    try {
      setEvents(await api.events(toParams(filters)));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [filters]);

  // Debounce so typing in the search box doesn't fire a request per keystroke.
  useEffect(() => {
    const t = setTimeout(load, 300);
    return () => clearTimeout(t);
  }, [load]);

  return (
    <main className="mx-auto max-w-6xl px-4 py-8">
      <h1 className="mb-1 text-3xl font-extrabold md:text-4xl">Upcoming events</h1>
      <p className="mb-6 text-ink/70">Pick a night out, choose your tickets, done.</p>
      <SearchFilters filters={filters} onChange={setFilters} onReset={() => setFilters(EMPTY_FILTERS)} />
      {error && <p role="alert" className="mb-4 font-medium text-red-700">{error}</p>}
      {loading ? (
        <p>Loading events…</p>
      ) : events.length === 0 ? (
        <p className="rounded-2xl bg-white p-8 text-center text-ink/70">No events match these filters. Try clearing some.</p>
      ) : (
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {events.map((e) => <EventCard key={e.id} event={e} onBook={setSelected} />)}
        </div>
      )}
      {selected && (
        <BookModal event={selected} onClose={() => setSelected(null)} onBooked={() => { setSelected(null); load(); }} />
      )}
    </main>
  );
}
