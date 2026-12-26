import { h } from "./dom.js";
import { day, number } from "./format.js";

// A round step (1, 2 or 5 times a power of ten) giving about four gridlines.
function stepFor(max) {
  const rough = max / 4;
  const power = 10 ** Math.floor(Math.log10(rough));
  return [1, 2, 5, 10].map((n) => n * power).find((n) => n >= rough);
}

export function dailyChart(goal, progress) {
  const { days, daily_target: target } = progress;
  const highest = Math.max(target * 1.2, ...days.map((d) => d.amount));
  const step = stepFor(highest);
  const top = Math.ceil(highest / step - 1e-9) * step;
  const percent = (value) => `${(value / top) * 100}%`;

  const resting = `Average ${number(progress.average)} per day`;
  const readout = h("div", { class: "muted" }, progress.status === "upcoming" ? "" : resting);

  const chart = h("div", { class: "chart", role: "img",
    "aria-label": `${goal.name} per day. ${days.map((d) => `${day(d.date)}: ${number(d.amount)}`).join(", ")}` });
  for (let n = 0; n * step <= top + 1e-9; n++) {
    chart.append(h("div", { class: "grid", style: { bottom: percent(n * step) } }, h("span", {}, number(n * step))));
  }
  const labelEvery = days.length > 10 ? 7 : 2;
  chart.append(h("div", { class: "days", onmouseleave: () => { readout.textContent = progress.status === "upcoming" ? "" : resting; } },
    ...days.map((d, index) => h("div", { class: "day",
      onmouseenter: () => { readout.textContent = `${day(d.date)}: ${number(d.amount)}`; } },
      h("div", { style: { height: percent(d.amount) } }),
      index % labelEvery === 0 ? h("span", {}, day(d.date)) : null))));
  chart.append(h("div", { class: "target", style: { bottom: percent(target) } }, h("span", {}, `${number(target)}/day`)));

  return h("div", { class: "wide" },
    h("div", { class: "between" }, h("h3", {}, `${goal.name} per day`), readout), chart);
}
