let vitalsChartInstance = null;

function switchTab(tabName) {
  document.querySelectorAll(".tab-panel").forEach((el) => el.classList.add("hidden"));
  const target = document.getElementById(`tab-${tabName}`);
  if (target) target.classList.remove("hidden");

  document.querySelectorAll(".nav-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.tab === tabName);
  });
}

document.querySelectorAll(".nav-btn").forEach((btn) => {
  btn.addEventListener("click", () => switchTab(btn.dataset.tab));
});

document.querySelectorAll("[data-tab-jump]").forEach((btn) => {
  btn.addEventListener("click", () => switchTab(btn.dataset.tabJump));
});

function severityBadge(sev) {
  if (sev === "high") return "bg-rose-50 border-rose-200 text-rose-800";
  if (sev === "moderate") return "bg-amber-50 border-amber-200 text-amber-800";
  return "bg-emerald-50 border-emerald-200 text-emerald-800";
}

function statusPill(status) {
  if (status === "taken") return '<span class="px-2 py-0.5 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800">Taken</span>';
  if (status === "missed") return '<span class="px-2 py-0.5 rounded-full text-xs font-semibold bg-rose-100 text-rose-800">Missed</span>';
  return '<span class="px-2 py-0.5 rounded-full text-xs font-semibold bg-amber-100 text-amber-800">Pending</span>';
}

async function loadDashboard() {
  const res = await fetch("/api/dashboard");
  const data = await res.json();

  const s = data.summary;
  document.getElementById("kpi-adherence").textContent = `${s.adherence_rate}%`;
  document.getElementById("kpi-doses").textContent = `${s.taken_today} / ${s.total_meds} doses`;
  document.getElementById("kpi-adherence-bar").style.width = `${s.adherence_rate}%`;

  const lv = s.latest_vital;
  document.getElementById("kpi-bp").textContent = `${lv.systolic_bp}/${lv.diastolic_bp}`;
  document.getElementById("kpi-glucose").textContent = `${lv.fasting_glucose}`;
  document.getElementById("kpi-streak").textContent = `Best adherence streak: ${s.max_streak} days`;

  const riskEl = document.getElementById("kpi-risk-level");
  riskEl.textContent = data.risk.risk_level;
  riskEl.className = `text-2xl font-bold ${
    data.risk.risk_class === 2 ? "text-rose-600" : data.risk.risk_class === 1 ? "text-amber-600" : "text-emerald-600"
  }`;
  document.getElementById("kpi-risk-score").textContent = `Score ${data.risk.risk_score}`;

  renderVitalsChart(data.vitals);
  renderQuickMeds(data.medications);
  renderFullMeds(data.medications);
  renderDriversAndActions("dashboard-drivers", "dashboard-actions", data.risk);
  renderResources(data.resources);
}

function renderVitalsChart(vitals) {
  const ctx = document.getElementById("vitalsChart").getContext("2d");
  const labels = vitals.map((v) => v.recorded_at.slice(5));
  const sbpData = vitals.map((v) => v.systolic_bp);
  const gluData = vitals.map((v) => v.fasting_glucose);

  if (vitalsChartInstance) vitalsChartInstance.destroy();

  vitalsChartInstance = new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: [
        {
          label: "Systolic BP (mmHg)",
          data: sbpData,
          borderColor: "#059669",
          backgroundColor: "rgba(5, 150, 105, 0.1)",
          tension: 0.35,
          fill: true,
        },
        {
          label: "Fasting Glucose (mg/dL)",
          data: gluData,
          borderColor: "#0284c7",
          backgroundColor: "rgba(2, 132, 199, 0.08)",
          tension: 0.35,
          fill: true,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "bottom" } },
      scales: { y: { beginAtZero: false, suggestedMin: 70 } },
    },
  });
}

function renderQuickMeds(meds) {
  const container = document.getElementById("dashboard-med-list");
  container.innerHTML = meds
    .map(
      (m) => `
      <div class="p-3 rounded-xl border border-slate-200 bg-slate-50 flex items-center justify-between gap-2">
        <div>
          <div class="flex items-center gap-2">
            <span class="text-sm font-semibold text-slate-900">${m.name}</span>
            <span class="text-xs text-slate-500">${m.dosage}</span>
          </div>
          <p class="text-xs text-slate-500">${m.schedule_time} · Streak ${m.streak_days}d</p>
        </div>
        <div class="flex items-center gap-1.5">
          ${statusPill(m.status)}
          ${
            m.status !== "taken"
              ? `<button onclick="setMedStatus(${m.id}, 'taken')" class="px-2 py-1 text-xs font-semibold rounded-lg bg-emerald-600 text-white hover:bg-emerald-700">Take</button>`
              : ""
          }
        </div>
      </div>`
    )
    .join("");
}

function renderFullMeds(meds) {
  const container = document.getElementById("medications-full-list");
  container.innerHTML = meds
    .map(
      (m) => `
      <div class="p-4 rounded-xl border border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <div class="flex items-center gap-2 flex-wrap">
            <span class="text-sm font-bold text-slate-900">${m.name}</span>
            <span class="text-xs px-2 py-0.5 rounded-md bg-slate-100 text-slate-700">${m.dosage}</span>
            <span class="text-xs px-2 py-0.5 rounded-md bg-emerald-50 text-emerald-700">${m.category}</span>
            ${statusPill(m.status)}
          </div>
          <p class="text-xs text-slate-500 mt-1">Schedule: <strong>${m.schedule_time}</strong> · ${m.instructions || "Follow prescription"} · Streak: <strong>${m.streak_days} days</strong></p>
        </div>
        <div class="flex items-center gap-2">
          <button onclick="setMedStatus(${m.id}, 'taken')" class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-emerald-600 text-white hover:bg-emerald-700">Taken</button>
          <button onclick="setMedStatus(${m.id}, 'missed')" class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-rose-50 text-rose-700 border border-rose-200 hover:bg-rose-100">Missed</button>
          <button onclick="removeMed(${m.id})" class="px-2.5 py-1.5 rounded-lg text-xs font-semibold text-slate-500 hover:text-rose-600">Delete</button>
        </div>
      </div>`
    )
    .join("");
}

function renderDriversAndActions(driversId, actionsId, risk) {
  document.getElementById(driversId).innerHTML = risk.drivers
    .map(
      (d) => `
      <div class="p-2.5 rounded-lg border text-xs ${severityBadge(d.severity)}">
        <strong>${d.factor}:</strong> ${d.detail}
      </div>`
    )
    .join("");

  document.getElementById(actionsId).innerHTML = risk.recommended_actions
    .map((a) => `<li>${a}</li>`)
    .join("");
}

function renderResources(resources) {
  const html = resources
    .map(
      (r) => `
      <a href="${r.url}" target="_blank" rel="noopener" class="block p-3 rounded-xl border border-slate-200 hover:border-emerald-400 hover:bg-emerald-50/40 transition">
        <div class="flex items-center justify-between">
          <span class="text-sm font-semibold text-slate-900">${r.title}</span>
          <span class="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800">${r.tag}</span>
        </div>
        <p class="text-xs text-slate-500 mt-1">${r.description}</p>
      </a>`
    )
    .join("");
  document.getElementById("resource-list").innerHTML = html;
  document.getElementById("assistant-resources").innerHTML = html;
}

window.setMedStatus = async (id, status) => {
  await fetch(`/api/medications/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status }),
  });
  await loadDashboard();
};

window.removeMed = async (id) => {
  await fetch(`/api/medications/${id}`, { method: "DELETE" });
  await loadDashboard();
};

document.getElementById("add-med-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    name: document.getElementById("med-name").value,
    dosage: document.getElementById("med-dosage").value,
    schedule_time: document.getElementById("med-time").value,
    category: document.getElementById("med-category").value,
    instructions: document.getElementById("med-instructions").value,
  };
  await fetch("/api/medications", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  e.target.reset();
  await loadDashboard();
});

// Vitals modal
const modal = document.getElementById("vital-modal");
document.getElementById("btn-open-vital-modal").addEventListener("click", () => {
  modal.classList.remove("hidden");
  modal.classList.add("flex");
});
document.getElementById("close-vital-modal").addEventListener("click", () => {
  modal.classList.add("hidden");
  modal.classList.remove("flex");
});
document.getElementById("vital-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  await fetch("/api/vitals", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      systolic_bp: Number(document.getElementById("v-sbp").value),
      diastolic_bp: Number(document.getElementById("v-dbp").value),
      fasting_glucose: Number(document.getElementById("v-glu").value),
      resting_hr: Number(document.getElementById("v-hr").value),
      sleep_hours: Number(document.getElementById("v-sleep").value),
    }),
  });
  modal.classList.add("hidden");
  modal.classList.remove("flex");
  await loadDashboard();
});

// Risk Predictor
async function runRiskPrediction() {
  const payload = {
    age: Number(document.getElementById("pred-age").value),
    adherence_rate: Number(document.getElementById("pred-adherence").value),
    systolic_bp: Number(document.getElementById("pred-sbp").value),
    diastolic_bp: Number(document.getElementById("pred-dbp").value),
    fasting_glucose: Number(document.getElementById("pred-glucose").value),
    resting_hr: Number(document.getElementById("pred-hr").value),
    sleep_hours: Number(document.getElementById("pred-sleep").value),
    missed_doses_7d: Number(document.getElementById("pred-missed").value),
  };
  const res = await fetch("/api/predict-risk", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();

  const badge = document.getElementById("pred-badge");
  badge.textContent = data.risk_level;
  badge.className = `px-3 py-1 rounded-full text-xs font-bold ${
    data.risk_class === 2
      ? "bg-rose-100 text-rose-800"
      : data.risk_class === 1
      ? "bg-amber-100 text-amber-800"
      : "bg-emerald-100 text-emerald-800"
  }`;

  document.getElementById("pred-score-num").textContent = `${data.risk_score} / 100`;
  document.getElementById("prob-low").textContent = `${data.probabilities.low}%`;
  document.getElementById("prob-mod").textContent = `${data.probabilities.moderate}%`;
  document.getElementById("prob-high").textContent = `${data.probabilities.high}%`;
  document.getElementById("bar-low").style.width = `${data.probabilities.low}%`;
  document.getElementById("bar-mod").style.width = `${data.probabilities.moderate}%`;
  document.getElementById("bar-high").style.width = `${data.probabilities.high}%`;

  renderDriversAndActions("pred-drivers", "pred-actions", data);
}

document.getElementById("risk-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  await runRiskPrediction();
});

// AI Assistant Chat
async function sendChatQuery(query) {
  const box = document.getElementById("chat-messages");
  box.innerHTML += `
    <div class="flex justify-end">
      <div class="max-w-[80%] rounded-2xl rounded-tr-none bg-emerald-600 text-white px-4 py-2.5 text-sm">
        ${query}
      </div>
    </div>`;
  box.scrollTop = box.scrollHeight;

  const res = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query }),
  });
  const data = await res.json();

  box.innerHTML += `
    <div class="flex justify-start">
      <div class="max-w-[85%] rounded-2xl rounded-tl-none bg-slate-100 px-4 py-3 text-sm text-slate-800 space-y-1.5">
        <div class="flex items-center gap-2 text-[11px] font-semibold text-emerald-700">
          <span>${data.category}</span>
          <span>·</span>
          <span>Confidence ${(data.confidence * 100).toFixed(0)}%</span>
        </div>
        <p>${data.answer}</p>
        <p class="text-xs text-emerald-800 bg-emerald-50 border border-emerald-200 rounded-lg px-2.5 py-1.5">
          <strong>Tip:</strong> ${data.recommendation}
        </p>
      </div>
    </div>`;
  box.scrollTop = box.scrollHeight;
}

document.getElementById("chat-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const input = document.getElementById("chat-input");
  const q = input.value.trim();
  if (!q) return;
  input.value = "";
  await sendChatQuery(q);
});

document.querySelectorAll(".quick-q").forEach((btn) => {
  btn.addEventListener("click", () => sendChatQuery(btn.textContent));
});

// Initial load
loadDashboard();
runRiskPrediction();

const urlParams = new URLSearchParams(window.location.search);
const initialTab = urlParams.get("tab");
if (initialTab) {
  switchTab(initialTab);
}
if (urlParams.get("demo") === "1" && initialTab === "assistant") {
  setTimeout(() => {
    sendChatQuery("What if I miss a dose?");
  }, 400);
}
