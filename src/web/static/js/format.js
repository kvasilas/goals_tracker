export const number = (value) => value.toLocaleString("en-US", { maximumFractionDigits: 2 });

// Dates arrive as the server's local date, so read them without shifting time zones.
export const day = (iso, options = { month: "short", day: "numeric" }) =>
  new Date(`${iso.slice(0, 10)}T00:00:00Z`).toLocaleDateString("en-US", { ...options, timeZone: "UTC" });

export function when(timestamp, today) {
  const date = timestamp.slice(0, 10);
  const yesterday = new Date(Date.parse(`${today}T00:00:00Z`) - 864e5).toISOString().slice(0, 10);
  const name = date === today ? "Today" : date === yesterday ? "Yesterday" : day(date);
  const [hour, minute] = timestamp.slice(11, 16).split(":");
  return `${name}, ${hour % 12 || 12}:${minute} ${hour < 12 ? "AM" : "PM"}`;
}
