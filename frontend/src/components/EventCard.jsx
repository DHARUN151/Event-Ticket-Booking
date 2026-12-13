import { formatDateTime, formatPrice, hasStarted } from "../utils";

/** Ticket-shaped card. The perforated line separates the details from the booking stub. */
export default function EventCard({ event, onBook }) {
  const started = hasStarted(event.starts_at);
  const soldOut = event.seats_available === 0;
  const disabled = started || soldOut;
  const label = started ? "Event started" : soldOut ? "Sold out" : "Book tickets";

  return (
    <article className="ticket flex flex-col overflow-visible">
      <div className="p-5 pb-4">
        <div className="mb-2 flex items-center justify-between text-xs font-bold text-stage">
          <span className="rounded-full bg-stage/10 px-2 py-0.5 capitalize">{event.category}</span>
          <span className="text-sold">{event.code}</span>
        </div>
        <h3 className="text-xl font-bold leading-snug">{event.name}</h3>
        <p className="mt-1 text-sm text-ink/70">{event.venue}</p>
        <p className="mt-3 text-sm font-medium">{formatDateTime(event.starts_at)}</p>
      </div>
      <div className="relative">
        <span className="stub-notch-l -top-[11px]" />
        <span className="stub-notch-r -top-[11px]" />
        <div className="perforation mx-4" />
      </div>
      <div className="flex items-center justify-between gap-3 p-5 pt-4">
        <div>
          <p className="font-display text-2xl font-extrabold">{formatPrice(event.price)}</p>
          <p className={`text-xs font-medium ${event.seats_available <= 10 && !soldOut ? "text-red-700" : "text-sold"}`}>
            {soldOut ? "No seats left" : `${event.seats_available} seats left`}
          </p>
        </div>
        <button className="btn-primary" disabled={disabled} onClick={() => onBook(event)}>{label}</button>
      </div>
    </article>
  );
}
