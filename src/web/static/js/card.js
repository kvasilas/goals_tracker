import { dailyChart } from "./chart.js";
import { h, icon } from "./dom.js";
import { day, number, when } from "./format.js";

const UP = "M12 20V4M5 11l7-7 7 7";
const DOWN = "M12 4v16M5 13l7 7 7-7";
const TRASH = "M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13";

// Dark text on light accents, white text on dark ones.
function textOn(color) {
  const [r, g, b] = [1, 3, 5].map((i) => {
    const c = parseInt(color.slice(i, i + 2), 16) / 255;
    return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.18 ? "#14100c" : "#ffffff";
}

const tile = (label, value, note, mark = null) =>
  h("div", { class: "tile" }, h("div", { class: "label" }, label),
    h("div", { class: "value" }, mark, value), h("div", { class: "muted" }, note));

function todayTile({ today, daily_target: target }) {
  const left = target - today;
  // A daily count means little for goals like 24 books a year.
  const note = target < 1 ? "logged today" : left > 0 ? `${number(left)} more to reach ${number(target)}` : `Daily ${number(target)} reached`;
  return tile("Today", number(today), note);
}

function paceTile(goal, { status, difference, expected }) {
  if (status === "upcoming") return tile("Pace", `Starts ${day(`${goal.year}-01-01`)}`, "Entries before then are saved but don't count");
  const value = difference === 0 ? "On pace" : `${number(Math.abs(difference))} ${difference > 0 ? "ahead" : "behind"}`;
  const mark = difference >= 0 ? icon(UP, "ahead") : icon(DOWN, "behind");
  return tile("Pace", value, status === "finished" ? "Final result" : `Target by tonight: ${number(expected)}`, mark);
}

function neededTile({ status, needed_per_day: needed, days_left: daysLeft, remaining }) {
  if (remaining === 0) return tile("Still needed", "Done!", "Goal reached");
  if (needed === null) return tile("Still needed", number(remaining), status === "finished" ? "The year is over" : "Last day of the year");
  return tile(status === "upcoming" ? "Needed" : "Needed from tomorrow", number(needed),
    `per day, ${number(daysLeft)} ${daysLeft === 1 ? "day" : "days"} left`);
}

function recentTable(goal, recent, today, onDelete) {
  if (!recent.length) return h("p", { class: "muted" }, "Nothing logged yet.");
  return h("table", {},
    h("thead", {}, h("tr", {}, h("th", { scope: "col" }, "When"),
      h("th", { scope: "col", class: "number" }, goal.unit[0].toUpperCase() + goal.unit.slice(1)),
      h("th", { scope: "col", class: "action", "aria-label": "Delete" }))),
    h("tbody", {}, ...recent.map((entry) => {
      const time = when(entry.timestamp, today);
      return h("tr", {}, h("td", {}, time), h("td", { class: "number" }, number(entry.amount)),
        h("td", { class: "action" }, h("button", { class: "delete", type: "button",
          "aria-label": `Delete ${number(entry.amount)} from ${time}`,
          onclick: () => onDelete(entry, time) }, icon(TRASH))));
    })));
}

export function goalCard({ goal, progress, recent }, { onAdd, onDelete }) {
  const percent = (progress.total / goal.target) * 100;
  const inputId = `amount-${goal.id}`;
  const step = 1 / 10 ** goal.decimals;
  const input = h("input", { id: inputId, name: "amount", type: "number", min: step, step, required: true,
    inputmode: goal.decimals ? "decimal" : "numeric", placeholder: "How many?", autocomplete: "off" });

  return h("section", { class: "card", "aria-label": goal.name, "data-goal": goal.id,
    style: { "--accent": goal.color, "--on-accent": textOn(goal.color) } },
    h("div", { class: "row top" },
      h("div", { class: "wide" },
        h("h2", {}, h("span", { class: "swatch" }), goal.name),
        h("div", { class: "total" }, h("strong", {}, number(progress.total)), h("span", {}, `of ${number(goal.target)} in ${goal.year}`)),
        h("div", { class: "bar" }, h("div", { style: { width: `${Math.min(100, percent)}%` } })),
        h("div", { class: "between muted" }, h("span", {}, `${percent.toFixed(1)}% done`), h("span", {}, `${number(progress.remaining)} to go`))),
      h("div", { class: "side" },
        h("label", { for: inputId }, h("strong", {}, `Log ${goal.unit}`)),
        h("form", { class: "log", onsubmit: (event) => { event.preventDefault(); onAdd(input.value); } },
          input, h("button", { type: "submit" }, "Log")),
        goal.quick_add.length ? h("div", { class: "quick" }, ...goal.quick_add.map((amount) =>
          h("button", { type: "button", onclick: () => onAdd(amount) }, `+${number(amount)}`))) : null)),
    h("div", { class: "tiles" }, todayTile(progress), paceTile(goal, progress), neededTile(progress)),
    h("div", { class: "row" }, dailyChart(goal, progress),
      h("div", { class: "side" }, h("h3", {}, "Recent entries"), recentTable(goal, recent, progress.date, onDelete))));
}
