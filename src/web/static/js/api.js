async function send(path, options) {
  let response;
  try {
    response = await fetch(path, options);
  } catch {
    throw new Error("Can't reach the tracker. Check that Tailscale is connected.");
  }
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(body.error || `Something went wrong (${response.status}).`);
  return body;
}

const entries = (goalId) => `/api/goals/${encodeURIComponent(goalId)}/entries`;

export const getGoals = async () => (await send("/api/goals")).goals;

export const addEntry = (goalId, amount) =>
  send(entries(goalId), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ amount }),
  });

export const deleteEntry = (goalId, entryId) =>
  send(`${entries(goalId)}/${encodeURIComponent(entryId)}`, { method: "DELETE" });
