import { addEntry, deleteEntry, getGoals } from "./api.js";
import { goalCard } from "./card.js";
import { h } from "./dom.js";
import { day, number } from "./format.js";

const list = document.querySelector("#goals");
const message = document.querySelector("#message");
let busy = false;
let changes = 0;

function showError(error) {
  message.textContent = error.message;
  message.hidden = false;
}

function render(summary) {
  const { goal } = summary;

  // Runs one change at a time, so a double tap can't log twice.
  async function change(action) {
    if (busy) return;
    busy = true;
    changes += 1;
    const card = list.querySelector(`[data-goal="${goal.id}"]`);
    card.querySelectorAll("button").forEach((button) => { button.disabled = true; });
    try {
      const updated = await action();
      message.hidden = true;
      card.replaceWith(render(updated));
    } catch (error) {
      showError(error);
      card.querySelectorAll("button").forEach((button) => { button.disabled = false; });
    } finally {
      busy = false;
    }
  }

  return goalCard(summary, {
    onAdd: (amount) => change(() => addEntry(goal.id, amount)),
    onDelete: (entry, time) => {
      if (confirm(`Delete ${number(entry.amount)} ${goal.unit} from ${time}?`)) change(() => deleteEntry(goal.id, entry.id));
    },
  });
}

async function refresh() {
  // Leave the page alone while a number is being typed or saved.
  if (busy || [...list.querySelectorAll("input")].some((input) => input.value)) return;
  const before = changes;
  try {
    const goals = await getGoals();
    // A number was saved while this was loading, so this copy is out of date.
    if (changes !== before) return;
    message.hidden = true;
    list.replaceChildren(...(goals.length ? goals.map(render) : [h("p", { class: "muted" }, "Add a goal to goals.json to get started.")]));
    if (goals.length) {
      document.querySelector("#date").textContent = day(goals[0].progress.date, { weekday: "long", month: "long", day: "numeric", year: "numeric" });
    }
  } catch (error) {
    showError(error);
  }
}

refresh();
// Picks up a new day, or entries from another device, when the page is reopened.
document.addEventListener("visibilitychange", () => { if (!document.hidden) refresh(); });
setInterval(() => { if (!document.hidden) refresh(); }, 5 * 60 * 1000);
