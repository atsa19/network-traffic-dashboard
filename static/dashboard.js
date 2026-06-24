/**
 * dashboard.js
 * Récupère les données depuis l'API Flask toutes les 3 secondes
 * et met à jour les KPIs, graphiques Chart.js et le tableau d'événements.
 */

const POLL_INTERVAL_MS = 3000;

let timelineChart, typeChart;

function initCharts() {
    const timelineCtx = document.getElementById("timelineChart").getContext("2d");
    timelineChart = new Chart(timelineCtx, {
        type: "line",
        data: {
            labels: [],
            datasets: [{
                label: "Événements / 30s",
                data: [],
                borderColor: "#3b9eff",
                backgroundColor: "rgba(59, 158, 255, 0.15)",
                fill: true,
                tension: 0.35,
                pointRadius: 2,
            }],
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
                x: { ticks: { color: "#8b96a5" }, grid: { color: "#2a3340" } },
                y: { ticks: { color: "#8b96a5" }, grid: { color: "#2a3340" }, beginAtZero: true },
            },
        },
    });

    const typeCtx = document.getElementById("typeChart").getContext("2d");
    typeChart = new Chart(typeCtx, {
        type: "doughnut",
        data: {
            labels: [],
            datasets: [{
                data: [],
                backgroundColor: [
                    "#3b9eff", "#3ddc97", "#ffb84d", "#a78bfa", "#ff5c5c", "#5ce1e6", "#ff8fab",
                ],
                borderWidth: 0,
            }],
        },
        options: {
            responsive: true,
            plugins: {
                legend: { position: "right", labels: { color: "#e6e9ef", boxWidth: 12 } },
            },
        },
    });
}

async function fetchJSON(url) {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`Erreur API: ${res.status}`);
    return res.json();
}

function updateKPIs(summary) {
    document.getElementById("kpiTotal").textContent = summary.total_events;
    document.getElementById("kpiRate").textContent = summary.events_per_minute;
    document.getElementById("kpiAnomalies").textContent = summary.anomaly_count;
}

function updateTypeChart(summary) {
    const labels = Object.keys(summary.by_type);
    const values = Object.values(summary.by_type);
    typeChart.data.labels = labels;
    typeChart.data.datasets[0].data = values;
    typeChart.update();
}

function updateTimelineChart(timeline) {
    timelineChart.data.labels = timeline.labels;
    timelineChart.data.datasets[0].data = timeline.values;
    timelineChart.update();
}

function updateEventsTable(events) {
    const tbody = document.querySelector("#eventsTable tbody");
    tbody.innerHTML = "";
    events.slice(0, 15).forEach((e) => {
        const tr = document.createElement("tr");
        if (e.is_anomaly) tr.classList.add("anomaly-row");
        const time = new Date(e.timestamp).toLocaleTimeString("fr-FR");
        tr.innerHTML = `
            <td>${time}</td>
            <td>${e.source_ip}</td>
            <td>${e.event_type}</td>
            <td>${e.port}</td>
            <td>${e.payload_size} o</td>
        `;
        tbody.appendChild(tr);
    });
}

async function refreshDashboard() {
    try {
        const [summary, timeline, events] = await Promise.all([
            fetchJSON("/api/stats/summary"),
            fetchJSON("/api/stats/timeline"),
            fetchJSON("/api/events/recent"),
        ]);

        updateKPIs(summary);
        updateTypeChart(summary);
        updateTimelineChart(timeline);
        updateEventsTable(events);

        document.getElementById("lastUpdate").textContent =
            "Dernière mise à jour : " + new Date().toLocaleTimeString("fr-FR");
        document.getElementById("liveDot").style.background = "#3ddc97";
    } catch (err) {
        console.error(err);
        document.getElementById("lastUpdate").textContent = "Erreur de connexion à l'API";
        document.getElementById("liveDot").style.background = "#ff5c5c";
    }
}

document.addEventListener("DOMContentLoaded", () => {
    initCharts();
    refreshDashboard();
    setInterval(refreshDashboard, POLL_INTERVAL_MS);
});
