function readJSON(id) {
    const element = document.getElementById(id);
    return element ? JSON.parse(element.textContent) : [];
}

function chartColors() {
    return {
        primary: "#0f8a7b",
        secondary: "#f2b84b",
        grid: "rgba(99, 112, 131, .18)"
    };
}

function drawLineChart(id, labels, values, label) {
    const canvas = document.getElementById(id);
    if (!canvas || !window.Chart) return;
    const colors = chartColors();
    new Chart(canvas, {
        type: "line",
        data: {
            labels,
            datasets: [{
                label,
                data: values,
                borderColor: colors.primary,
                backgroundColor: "rgba(15, 138, 123, .12)",
                fill: true,
                tension: .35
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: true, grid: { color: colors.grid } }, x: { grid: { display: false } } }
        }
    });
}

function drawBarChart(id, labels, values, label) {
    const canvas = document.getElementById(id);
    if (!canvas || !window.Chart) return;
    const colors = chartColors();
    new Chart(canvas, {
        type: "bar",
        data: {
            labels,
            datasets: [{ label, data: values, backgroundColor: colors.secondary, borderRadius: 6 }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: true, grid: { color: colors.grid } }, x: { grid: { display: false } } }
        }
    });
}

document.addEventListener("DOMContentLoaded", () => {
    const root = document.documentElement;
    const savedTheme = localStorage.getItem("bst-theme");
    if (savedTheme) root.setAttribute("data-bs-theme", savedTheme);

    const toggle = document.getElementById("themeToggle");
    if (toggle) {
        toggle.addEventListener("click", () => {
            const next = root.getAttribute("data-bs-theme") === "dark" ? "light" : "dark";
            root.setAttribute("data-bs-theme", next);
            localStorage.setItem("bst-theme", next);
            toggle.textContent = next === "dark" ? "Light mode" : "Dark mode";
        });
    }

    const matchType = document.getElementById("id_match_type");
    const doublesFields = document.querySelectorAll(".doubles-field");
    function syncDoublesFields() {
        if (!matchType) return;
        const isDoubles = matchType.value === "DOUBLES";
        doublesFields.forEach((field) => field.style.display = isDoubles ? "" : "none");
    }
    if (matchType) {
        matchType.addEventListener("change", syncDoublesFields);
        syncDoublesFields();
    }
});
