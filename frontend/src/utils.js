export const CATEGORIES = ["concert", "conference", "sports", "theatre", "other"];

export const formatDateTime = (iso) =>
  new Date(iso).toLocaleString(undefined, { weekday: "short", day: "numeric", month: "short", year: "numeric", hour: "numeric", minute: "2-digit" });

export const formatPrice = (n) =>
  n === 0 ? "Free" : new Intl.NumberFormat(undefined, { style: "currency", currency: "INR", maximumFractionDigits: 2 }).format(n);

export const hasStarted = (iso) => new Date(iso).getTime() <= Date.now();

/** <input type="datetime-local"> (local time) -> ISO string in UTC for the API. */
export const localInputToIso = (value) => new Date(value).toISOString();

/** ISO (UTC) -> value for <input type="datetime-local"> in local time. */
export const isoToLocalInput = (iso) => {
  const d = new Date(iso);
  const pad = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
};
