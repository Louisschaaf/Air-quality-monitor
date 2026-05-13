const PALETTE = ["#4f8ef7", "#34d399", "#fbbf24", "#f87171", "#a78bfa", "#fb923c"];

function destroyIfExists(id) {
  const existing = Chart.getChart(id);
  if (existing) existing.destroy();
}

export function renderDaily(daily) {
  destroyIfExists("chart-daily");
  const params = [...new Set(daily.map((d) => d.parameter))];
  const datasets = params.flatMap((p, i) => {
    const rows = daily.filter((d) => d.parameter === p).sort((a, b) => a.date.localeCompare(b.date));
    return [
      {
        label: `${p} (daily)`,
        data: rows.map((r) => ({ x: r.date, y: r.value })),
        borderColor: PALETTE[i % PALETTE.length],
        backgroundColor: "transparent",
        borderWidth: 1.5,
        pointRadius: 0,
        tension: 0.3,
      },
      {
        label: `${p} (7-day avg)`,
        data: rows.map((r) => ({ x: r.date, y: r.rolling_7d })),
        borderColor: PALETTE[i % PALETTE.length],
        backgroundColor: "transparent",
        borderWidth: 2.5,
        borderDash: [6, 3],
        pointRadius: 0,
        tension: 0.4,
      },
    ];
  });
  new Chart(document.getElementById("chart-daily"), {
    type: "line",
    data: { datasets },
    options: {
      responsive: true,
      interaction: { mode: "index", intersect: false },
      scales: {
        x: { type: "category", ticks: { color: "#7a80a0", maxTicksLimit: 10 }, grid: { color: "#2e3350" } },
        y: { ticks: { color: "#7a80a0" }, grid: { color: "#2e3350" } },
      },
      plugins: { legend: { labels: { color: "#e4e7f0", font: { size: 11 } } } },
    },
  });
}

export function renderHourly(hourly) {
  destroyIfExists("chart-hourly");
  const params = [...new Set(hourly.map((d) => d.parameter))];
  const labels = Array.from({ length: 24 }, (_, i) => `${i}:00`);
  const datasets = params.map((p, i) => {
    const rows = hourly.filter((d) => d.parameter === p);
    const byHour = Object.fromEntries(rows.map((r) => [r.hour, r.mean]));
    return {
      label: p,
      data: labels.map((_, h) => byHour[h] ?? null),
      borderColor: PALETTE[i % PALETTE.length],
      backgroundColor: PALETTE[i % PALETTE.length] + "33",
      fill: true,
      tension: 0.4,
      pointRadius: 3,
    };
  });
  new Chart(document.getElementById("chart-hourly"), {
    type: "line",
    data: { labels, datasets },
    options: {
      responsive: true,
      scales: {
        x: { ticks: { color: "#7a80a0" }, grid: { color: "#2e3350" } },
        y: { ticks: { color: "#7a80a0" }, grid: { color: "#2e3350" } },
      },
      plugins: { legend: { labels: { color: "#e4e7f0", font: { size: 11 } } } },
    },
  });
}

export function renderWeekday(weekday) {
  destroyIfExists("chart-weekday");
  const params = [...new Set(weekday.map((d) => d.parameter))];
  const days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
  const datasets = params.map((p, i) => {
    const rows = weekday.filter((d) => d.parameter === p);
    const byDay = Object.fromEntries(rows.map((r) => [r.day_of_week, r.mean]));
    return {
      label: p,
      data: days.map((d) => byDay[d] ?? 0),
      backgroundColor: PALETTE[i % PALETTE.length] + "cc",
      borderRadius: 6,
    };
  });
  new Chart(document.getElementById("chart-weekday"), {
    type: "bar",
    data: { labels: days, datasets },
    options: {
      responsive: true,
      scales: {
        x: { ticks: { color: "#7a80a0" }, grid: { color: "#2e3350" } },
        y: { ticks: { color: "#7a80a0" }, grid: { color: "#2e3350" } },
      },
      plugins: { legend: { labels: { color: "#e4e7f0", font: { size: 11 } } } },
    },
  });
}
