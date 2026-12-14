function switchTab(name) {
  document.querySelectorAll(".tab-panel").forEach((p) => p.classList.add("hidden"));
  document.getElementById(`tab-${name}`).classList.remove("hidden");
  document.querySelectorAll(".tab-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.tab === name);
  });
}

document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => switchTab(btn.dataset.tab));
});

async function loadAll() {
  const res = await fetch("/api/data");
  const data = await res.json();

  document.getElementById("kpi-adherence").textContent = `${data.adherence}%`;
  document.getElementById("kpi-doses").textContent = `${data.taken_count} of ${data.total_count} taken`;
  document.getElementById("kpi-bp").textContent = `${data.health.systolic_bp}/${data.health.diastolic_bp}`;
  document.getElementById("kpi-sugar").textContent = data.health.blood_sugar;
  document.getElementById("kpi-risk").textContent = data.risk.level;
  document.getElementById("kpi-sleep").textContent = `Sleep: ${data.health.sleep_hours} hrs`;

  document.getElementById("h-sbp").value = data.health.systolic_bp;
  document.getElementById("h-dbp").value = data.health.diastolic_bp;
  document.getElementById("h-sugar").value = data.health.blood_sugar;
  document.getElementById("h-sleep").value = data.health.sleep_hours;

  document.getElementById("health-risk-badge").textContent = data.risk.level;
  document.getElementById("med-adherence").textContent = `${data.adherence}% (${data.taken_count}/${data.total_count})`;
  document.getElementById("med-risk").textContent = data.risk.level;

  const tipsHtml = data.risk.tips.map((t) => `<li>${t}</li>`).join("");
  document.getElementById("dash-tips").innerHTML = tipsHtml;
  document.getElementById("health-tips").innerHTML = tipsHtml;

  document.getElementById("dash-meds").innerHTML = data.medications
    .map(
      (m) => `
      <div class="med-item">
        <div class="med-info">
          <strong>${m.name} (${m.dose}) <span class="status-tag ${m.taken ? "taken" : "pending"}">${m.taken ? "Taken" : "Pending"}</span></strong>
          <span>Time: ${m.time}</span>
        </div>
        <button onclick="toggleMed(${m.id})" class="btn-small ${m.taken ? "taken" : ""}">
          ${m.taken ? "Undo" : "Mark Taken"}
        </button>
      </div>`
    )
    .join("");

  document.getElementById("full-meds").innerHTML = data.medications
    .map(
      (m) => `
      <div class="med-item">
        <div class="med-info">
          <strong>${m.name} (${m.dose}) <span class="status-tag ${m.taken ? "taken" : "pending"}">${m.taken ? "Taken" : "Pending"}</span></strong>
          <span>Time: ${m.time}</span>
        </div>
        <div class="med-actions">
          <button onclick="toggleMed(${m.id})" class="btn-small ${m.taken ? "taken" : ""}">
            ${m.taken ? "Undo" : "Mark Taken"}
          </button>
          <button onclick="deleteMed(${m.id})" class="btn-small danger">Delete</button>
        </div>
      </div>`
    )
    .join("");
}

window.toggleMed = async (id) => {
  const res = await fetch(`/api/medications/${id}/toggle`, { method: "POST" });
  const result = await res.json();
  if (result.message) {
    document.getElementById("med-feedback").textContent = result.message;
  }
  await loadAll();
};

window.deleteMed = async (id) => {
  const res = await fetch(`/api/medications/${id}`, { method: "DELETE" });
  const result = await res.json();
  if (result.message) {
    document.getElementById("med-feedback").textContent = result.message;
  }
  await loadAll();
};

document.getElementById("med-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const res = await fetch("/api/medications", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      name: document.getElementById("med-name").value,
      dose: document.getElementById("med-dose").value,
      time: document.getElementById("med-time").value,
    }),
  });
  const result = await res.json();
  if (result.message) {
    document.getElementById("med-feedback").textContent = result.message;
  }
  e.target.reset();
  await loadAll();
});

document.getElementById("health-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  await fetch("/api/health-check", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      systolic_bp: document.getElementById("h-sbp").value,
      diastolic_bp: document.getElementById("h-dbp").value,
      blood_sugar: document.getElementById("h-sugar").value,
      sleep_hours: document.getElementById("h-sleep").value,
    }),
  });
  await loadAll();
  const msg = document.getElementById("health-saved-msg");
  msg.classList.remove("hidden");
  setTimeout(() => msg.classList.add("hidden"), 2500);
});

async function askAssistant(question) {
  const box = document.getElementById("chat-box");
  box.innerHTML += `<div class="msg user">${question}</div>`;
  const res = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  const data = await res.json();
  box.innerHTML += `<div class="msg bot">${data.reply}</div>`;
  box.scrollTop = box.scrollHeight;
}

document.getElementById("chat-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const input = document.getElementById("chat-input");
  const q = input.value.trim();
  if (!q) return;
  input.value = "";
  await askAssistant(q);
});

document.querySelectorAll(".quick-btn").forEach((btn) => {
  btn.addEventListener("click", () => askAssistant(btn.textContent));
});

loadAll();

const params = new URLSearchParams(window.location.search);
const tab = params.get("tab");
if (tab) switchTab(tab);
if (params.get("demo") === "1" && tab === "assistant") {
  setTimeout(() => askAssistant("What if I miss a dose?"), 300);
}
