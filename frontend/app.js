const state = {
  clinics: [],
  appointments: [],
  conversations: [],
  alerts: [],
  faqs: [],
  currentView: "dashboard",
  selectedClinicId: null,
  selectedClinicDetail: null,
  integrations: null,
};

const API_BASE = window.location.protocol === "file:" ? "http://127.0.0.1:8000" : "";

const viewCopy = {
  dashboard: {
    title: "Market-ready admin cockpit",
    subtitle: "WhatsApp-first onboarding, appointments, conversations, and owner alerts in one quiet premium control room.",
  },
  clinics: {
    title: "Clinics",
    subtitle: "Onboard clinics, configure slots, manage FAQs, and track plans.",
  },
  appointments: {
    title: "Appointments",
    subtitle: "Manual schedule view across every onboarded clinic.",
  },
  conversations: {
    title: "Conversations",
    subtitle: "Mock WhatsApp, patient conversations, and owner alert previews.",
  },
  settings: {
    title: "Settings",
    subtitle: "MVP defaults for pilots, pricing, languages, and integrations.",
  },
};

const money = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 0,
});

const els = {
  loginScreen: document.getElementById("loginScreen"),
  loginForm: document.getElementById("loginForm"),
  loginPassword: document.getElementById("loginPassword"),
  loginError: document.getElementById("loginError"),
  pageTitle: document.querySelector(".topbar h1"),
  pageSubtitle: document.querySelector(".topbar p"),
  botStatus: document.getElementById("botStatus"),
  metricClinics: document.getElementById("metricClinics"),
  metricAppointments: document.getElementById("metricAppointments"),
  metricLeads: document.getElementById("metricLeads"),
  metricMrr: document.getElementById("metricMrr"),
  pulseChart: document.getElementById("pulseChart"),
  dashboardClinicCards: document.getElementById("dashboardClinicCards"),
  dashboardClinicDetail: document.getElementById("dashboardClinicDetail"),
  clinicTable: document.getElementById("clinicTable"),
  appointmentList: document.getElementById("appointmentList"),
  conversationList: document.getElementById("conversationList"),
  clinicSelect: document.getElementById("clinicSelect"),
  selectedClinicLabel: document.getElementById("selectedClinicLabel"),
  chatStream: document.getElementById("chatStream"),
  mockForm: document.getElementById("mockForm"),
  refreshButton: document.getElementById("refreshButton"),
  clinicForm: document.getElementById("clinicForm"),
  clinicFormNote: document.getElementById("clinicFormNote"),
  slotForm: document.getElementById("slotForm"),
  faqForm: document.getElementById("faqForm"),
  faqList: document.getElementById("faqList"),
  alertList: document.getElementById("alertList"),
  dashboardAlertList: document.getElementById("dashboardAlertList"),
  clinicDetailForm: document.getElementById("clinicDetailForm"),
  onboardingChecklist: document.getElementById("onboardingChecklist"),
  ownerAlertPreview: document.getElementById("ownerAlertPreview"),
  integrationStatus: document.getElementById("integrationStatus"),
  themeToggle: document.getElementById("themeToggle"),
  logoutButton: document.getElementById("logoutButton"),
  passwordForm: document.getElementById("passwordForm"),
  passwordNote: document.getElementById("passwordNote"),
};

async function api(path, options = {}) {
  const token = sessionStorage.getItem("jyutrix_token");
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });
  if (!response.ok) {
    const body = await response.text();
    throw new Error(body || `Request failed: ${response.status}`);
  }
  return response.json();
}

function formatDateTime(value) {
  const dt = new Date(value);
  return dt.toLocaleString("en-IN", {
    day: "2-digit",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function setLoading(isLoading) {
  els.refreshButton.disabled = isLoading;
  els.refreshButton.textContent = isLoading ? "Refreshing" : "Refresh";
}

async function loadAll() {
  setLoading(true);
  try {
    const [summary, clinics, appointments, conversations, alerts, integrations] = await Promise.all([
      api("/api/summary"),
      api("/api/clinics"),
      api("/api/appointments"),
      api("/api/conversations"),
      api("/api/alerts"),
      api("/api/integrations/status"),
    ]);

    state.clinics = clinics;
    state.appointments = appointments;
    state.conversations = conversations;
    state.alerts = alerts;
    state.integrations = integrations;
    if (!state.selectedClinicId && clinics.length) {
      state.selectedClinicId = clinics[0].id;
    }

    renderSummary(summary);
    renderClinics();
    renderAppointments();
    renderConversations();
    renderClinicOptions();
    renderAlerts();
    renderIntegrationStatus();
    await loadClinicDetail();
    await loadFaqsForSelectedClinic();
  } finally {
    setLoading(false);
  }
}

function renderSummary(summary) {
  els.metricClinics.textContent = summary.clinics;
  els.metricAppointments.textContent = summary.appointments;
  els.metricMrr.textContent = money.format(summary.mrr);
  els.metricLeads.textContent = "4.2%";
  els.botStatus.textContent = `${summary.active_bots} bots active`;
  renderPulseChart(summary);
}

function renderPulseChart(summary) {
  if (!els.pulseChart) return;
  const clinics = Math.max(Number(summary.clinics) || 0, 0);
  const demos = Math.max(Number(summary.appointments) || 0, 0);
  const mrrUnits = Math.max((Number(summary.mrr) || 0) / 1000, 0);
  const total = Math.max(clinics + demos + mrrUnits, 1);
  const clinicDeg = (clinics / total) * 360;
  const demoDeg = clinicDeg + (demos / total) * 360;
  els.pulseChart.style.background = `conic-gradient(var(--green) 0deg ${clinicDeg.toFixed(
    1
  )}deg, var(--blue) ${clinicDeg.toFixed(1)}deg ${demoDeg.toFixed(1)}deg, var(--gold) ${demoDeg.toFixed(
    1
  )}deg 360deg)`;
}

function renderClinics() {
  els.clinicTable.innerHTML = `
    <div class="table-head">
      <span>Clinic</span>
      <span>Manual slots</span>
      <span>Plan</span>
      <span>Bot</span>
    </div>
    ${state.clinics
      .map(
        (clinic) => `
          <div class="clinic-row">
            <div class="main-cell">
              <strong>${clinic.name}</strong>
              <span>${clinic.doctor_name} - ${clinic.area}</span>
            </div>
            <div>
              <strong>${clinic.open_time}-${clinic.close_time}</strong>
              <span class="subtle">Break ${clinic.break_start}-${clinic.break_end}</span>
            </div>
            <div>
              <strong>${clinic.plan}</strong>
              <span class="subtle">${money.format(clinic.mrr)}/mo</span>
            </div>
            <span class="status-pill ${clinic.bot_status === "watch" ? "watch" : ""}">
              ${clinic.bot_status}
            </span>
          </div>
        `
      )
      .join("")}
  `;
  document.querySelectorAll(".clinic-row").forEach((row, index) => {
    const clinic = state.clinics[index];
    row.dataset.clinicId = clinic.id;
    row.classList.toggle("selected", clinic.id === state.selectedClinicId);
  });
  renderDashboardClinics();
}

function statusLabel(clinic) {
  if (clinic.bot_status === "watch") return "Slots needed";
  if (clinic.plan === "Pro") return "Mock passed";
  if (clinic.plan === "Trial") return "FAQ needed";
  return "Ready";
}

function renderDashboardClinics() {
  if (!els.dashboardClinicCards) return;
  if (!state.clinics.length) {
    els.dashboardClinicCards.innerHTML = `<div class="empty">No clinics yet. Onboard your first clinic.</div>`;
    return;
  }
  els.dashboardClinicCards.innerHTML = state.clinics
    .slice(0, 4)
    .map((clinic) => {
      const label = statusLabel(clinic);
      const watch = label !== "Ready" ? "watch" : "";
      return `
        <article class="dashboard-clinic-card ${clinic.id === state.selectedClinicId ? "selected" : ""}" data-clinic-id="${clinic.id}">
          <div>
            <strong>${escapeHtml(clinic.name)}</strong>
            <span class="subtle">${escapeHtml(clinic.doctor_name)} - ${escapeHtml(clinic.area)}</span>
            <span class="view-link">View profile -></span>
          </div>
          <span class="status-pill ${watch}">${escapeHtml(label)}</span>
          <span class="price">${money.format(clinic.mrr)}</span>
        </article>
      `;
    })
    .join("");
}

function renderDashboardClinicDetail() {
  if (!els.dashboardClinicDetail) return;
  const clinic = state.selectedClinicDetail?.clinic || selectedClinic();
  if (!clinic) {
    els.dashboardClinicDetail.innerHTML = `<div class="empty">Select a clinic to preview profile details.</div>`;
    return;
  }
  els.dashboardClinicDetail.innerHTML = `
    <h3>${escapeHtml(clinic.name)}</h3>
    <p class="detail-meta">${escapeHtml(clinic.doctor_name)} - General Physician - Consultation ${money.format(clinic.consultation_fee || 0)}</p>
    <div class="dashboard-detail-row">
      <strong>Timings</strong>
      <span>Mon-Sat - ${escapeHtml(clinic.open_time)}-${escapeHtml(clinic.break_start)} - ${escapeHtml(clinic.break_end)}-${escapeHtml(clinic.close_time)}</span>
    </div>
    <div class="dashboard-detail-row">
      <strong>Slots</strong>
      <span>${escapeHtml(clinic.slot_duration || 15)} min slots - manual schedule</span>
    </div>
    <div class="dashboard-detail-row">
      <strong>Languages</strong>
      <span>${escapeHtml(clinic.languages || "English + Telugu")}</span>
    </div>
    <div class="dashboard-detail-row">
      <strong>FAQs</strong>
      <span>Fees, timing, location, appointment, emergency fallback</span>
    </div>
  `;
}

function renderAppointments() {
  if (!state.appointments.length) {
    els.appointmentList.innerHTML = `<div class="empty">No appointments yet. Run the mock WhatsApp demo.</div>`;
    return;
  }

  els.appointmentList.innerHTML = state.appointments
    .map(
      (appointment) => `
        <article class="appointment-row">
          <div class="appointment-top">
            <strong>${appointment.patient_name}</strong>
            <time>${formatDateTime(appointment.scheduled_at)}</time>
          </div>
          <span class="subtle">${appointment.clinic_name} - ${appointment.doctor_name}</span>
          <span class="subtle">${appointment.complaint || "General consultation"} - ${appointment.status}</span>
          <div class="appointment-actions" data-appointment-id="${appointment.id}">
            <button type="button" data-status="confirmed">Confirm</button>
            <button type="button" data-status="completed">Complete</button>
            <button type="button" data-status="no_show">No-show</button>
            <button type="button" data-status="cancelled">Cancel</button>
            <input class="reschedule-input" type="datetime-local" value="${appointment.scheduled_at.slice(0, 16)}" />
            <button type="button" data-reschedule="true">Reschedule</button>
          </div>
        </article>
      `
    )
    .join("");
}

function renderConversations() {
  if (!state.conversations.length) {
    els.conversationList.innerHTML = `<div class="empty">No conversations yet. Send a mock patient message.</div>`;
    return;
  }

  els.conversationList.innerHTML = state.conversations
    .slice(0, 6)
    .map(
      (conversation) => `
        <article class="conversation-row">
          <div class="conversation-top">
            <strong>${conversation.patient_name}</strong>
            <span>${conversation.intent}</span>
          </div>
          <span class="subtle">${conversation.clinic_name}</span>
          <span class="subtle">${conversation.last_message}</span>
        </article>
      `
    )
    .join("");
}

function renderClinicOptions() {
  const current = els.clinicSelect.value;
  els.clinicSelect.innerHTML = state.clinics
    .map((clinic) => `<option value="${clinic.id}">${clinic.name}</option>`)
    .join("");

  if (current && state.clinics.some((clinic) => String(clinic.id) === current)) {
    els.clinicSelect.value = current;
  }
  updateSelectedClinicLabel();
  prefillSlotForm();
}

function updateSelectedClinicLabel() {
  const clinic = state.clinics.find((item) => String(item.id) === els.clinicSelect.value);
  els.selectedClinicLabel.textContent = clinic ? clinic.name : "Clinic";
}

function selectedClinic() {
  return state.clinics.find((item) => String(item.id) === String(state.selectedClinicId || els.clinicSelect.value));
}

function prefillSlotForm() {
  const clinic = selectedClinic();
  if (!clinic || !els.slotForm) return;
  els.slotForm.open_time.value = clinic.open_time;
  els.slotForm.close_time.value = clinic.close_time;
  els.slotForm.break_start.value = clinic.break_start;
  els.slotForm.break_end.value = clinic.break_end;
  els.slotForm.closed_days.value = clinic.closed_days || "Sunday";
  els.slotForm.slot_duration.value = clinic.slot_duration || 15;
}

async function loadFaqsForSelectedClinic() {
  const clinic = selectedClinic();
  if (!clinic) {
    state.faqs = [];
    renderFaqs();
    return;
  }
  state.faqs = await api(`/api/clinics/${clinic.id}/faqs`);
  renderFaqs();
}

async function loadClinicDetail() {
  const clinic = selectedClinic();
  if (!clinic) return;
  const detail = await api(`/api/clinics/${clinic.id}`);
  state.selectedClinicDetail = detail;
  fillClinicDetailForm(detail.clinic);
  renderChecklist(detail.checklist);
  renderDashboardClinicDetail();
}

function fillClinicDetailForm(clinic) {
  if (!clinic || !els.clinicDetailForm) return;
  Object.entries(clinic).forEach(([key, value]) => {
    if (els.clinicDetailForm.elements[key]) {
      els.clinicDetailForm.elements[key].value = value ?? "";
    }
  });
}

function renderChecklist(items = []) {
  if (!items.length) {
    els.onboardingChecklist.innerHTML = `<div class="empty">Select a clinic to see readiness.</div>`;
    return;
  }
  els.onboardingChecklist.innerHTML = items
    .map(
      (item) => `
        <div class="check-item ${item.done ? "done" : ""}">
          <span class="check-dot">${item.done ? "✓" : "!"}</span>
          <span>${escapeHtml(item.label)}</span>
        </div>
      `
    )
    .join("");
}

function renderFaqs() {
  if (!state.faqs.length) {
    els.faqList.innerHTML = `<div class="empty">No FAQ answers yet.</div>`;
    return;
  }

  els.faqList.innerHTML = state.faqs
    .slice(0, 4)
    .map(
      (faq) => `
        <article class="mini-row">
          <div class="conversation-top">
            <strong>${escapeHtml(faq.question)}</strong>
            <span>${escapeHtml(faq.category)}</span>
          </div>
          <span class="subtle">${escapeHtml(faq.answer)}</span>
        </article>
      `
    )
    .join("");
}

function renderAlerts() {
  if (!state.alerts.length) {
    els.alertList.innerHTML = `<div class="empty">No owner alerts yet.</div>`;
    if (els.dashboardAlertList) {
      els.dashboardAlertList.innerHTML = `<div class="empty">No owner alerts yet.</div>`;
    }
    return;
  }

  const renderRows = (limit) =>
    state.alerts
      .slice(0, limit)
      .map(
        (alert) => `
          <article class="alert-row">
            <div class="alert-top">
              <strong>${escapeHtml(alert.title)}</strong>
              <span>${escapeHtml(alert.status)}</span>
            </div>
            <span class="subtle">${escapeHtml(alert.clinic_name)}</span>
            <span class="subtle">${escapeHtml(alert.message)}</span>
          </article>
        `
      )
      .join("");

  els.alertList.innerHTML = renderRows(6);
  if (els.dashboardAlertList) {
    els.dashboardAlertList.innerHTML = renderRows(4);
  }
  renderOwnerAlertPreview(state.alerts[0]);
}

function renderOwnerAlertPreview(alert) {
  if (!alert) {
    els.ownerAlertPreview.textContent = "Run a demo conversation to preview the owner alert.";
    return;
  }
  els.ownerAlertPreview.innerHTML = `
    <strong>${escapeHtml(alert.title)}</strong><br>
    ${escapeHtml(alert.message)}<br>
    <span class="subtle">${escapeHtml(alert.clinic_name)} - ${escapeHtml(alert.status)}</span>
  `;
}

function renderIntegrationStatus() {
  if (!state.integrations) return;
  els.integrationStatus.textContent =
    `OpenAI: ${state.integrations.openai_guarded_mode}; Twilio: ${state.integrations.twilio_sandbox}; DB: ${state.integrations.database}; Domain: ${state.integrations.domain}.`;
}

function switchView(view) {
  if (!viewCopy[view]) {
    view = "dashboard";
  }
  state.currentView = view;
  document.querySelectorAll(".view-section").forEach((section) => {
    section.classList.toggle("active", section.dataset.section === view);
  });
  document.querySelectorAll(".nav-item").forEach((item) => {
    item.classList.toggle("active", item.dataset.view === view);
  });
  els.pageTitle.textContent = viewCopy[view].title;
  els.pageSubtitle.textContent = viewCopy[view].subtitle;
  if (window.location.hash !== `#${view}`) {
    history.replaceState(null, "", `#${view}`);
  }
}

function wireNav() {
  document.querySelectorAll(".nav-item").forEach((button) => {
    button.addEventListener("click", () => switchView(button.dataset.view));
  });

  document.querySelectorAll("[data-jump]").forEach((button) => {
    button.addEventListener("click", () => switchView(button.dataset.jump));
  });
}

function setTheme(theme) {
  const nextTheme = theme === "light" ? "light" : "dark";
  document.body.dataset.theme = nextTheme;
  localStorage.setItem("jyutrix_theme", nextTheme);
  if (els.themeToggle) {
    els.themeToggle.textContent = nextTheme === "light" ? "Dark" : "Light";
  }
}

function renderChat(message, reply, result) {
  const alert = result.owner_alert
    ? `<div class="owner-alert">Owner alert prepared for ${result.clinic.doctor_name}. ${
        result.appointment_id ? `Appointment #${result.appointment_id} created.` : "Lead captured."
      }</div>`
    : "";

  els.chatStream.innerHTML = `
    <div class="bubble incoming">${escapeHtml(message)}</div>
    <div class="bubble outgoing">${escapeHtml(reply)}</div>
    ${alert}
  `;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function readForm(form) {
  return Object.fromEntries(new FormData(form).entries());
}

function setButtonLoading(button, isLoading, loadingText, readyText) {
  button.disabled = isLoading;
  button.textContent = isLoading ? loadingText : readyText;
}

async function handleMockSubmit(event) {
  event.preventDefault();
  const form = new FormData(els.mockForm);
  const payload = {
    clinic_id: Number(form.get("clinic_id")),
    patient_name: form.get("patient_name").trim(),
    patient_phone: form.get("patient_phone").trim(),
    message: form.get("message").trim(),
  };

  if (!payload.message) {
    return;
  }

  const submit = els.mockForm.querySelector("button[type='submit']");
  submit.disabled = true;
  submit.textContent = "Running demo";
  try {
    const result = await api("/api/mock-whatsapp", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    renderChat(payload.message, result.reply, result);
    await loadAll();
  } finally {
    submit.disabled = false;
    submit.textContent = "Run demo conversation";
  }
}

async function requireLogin() {
  if (sessionStorage.getItem("jyutrix_token")) {
    els.loginScreen.classList.add("hidden");
    try {
      await loadAll();
    } catch (_error) {
      sessionStorage.removeItem("jyutrix_token");
      els.loginScreen.classList.remove("hidden");
    }
    return;
  }
  els.loginScreen.classList.remove("hidden");
}

els.loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  els.loginError.textContent = "";
  try {
    const result = await api("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ password: els.loginPassword.value }),
    });
    sessionStorage.setItem("jyutrix_token", result.token);
    els.loginScreen.classList.add("hidden");
    await loadAll();
  } catch (_error) {
    els.loginError.textContent = "Invalid password.";
  }
});

els.logoutButton.addEventListener("click", async () => {
  try {
    await api("/api/auth/logout", { method: "POST", body: JSON.stringify({}) });
  } catch (_error) {
    // Logout should clear local state even if the token already expired.
  }
  sessionStorage.removeItem("jyutrix_token");
  els.loginScreen.classList.remove("hidden");
});

els.passwordForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  els.passwordNote.textContent = "";
  const data = readForm(els.passwordForm);
  try {
    await api("/api/auth/change-password", {
      method: "POST",
      body: JSON.stringify(data),
    });
    els.passwordNote.textContent = "Password updated. Use the new password next login.";
    els.passwordForm.reset();
  } catch (error) {
    els.passwordNote.textContent = "Password update failed. Check current password and use 8+ characters.";
  }
});

els.mockForm.addEventListener("submit", handleMockSubmit);
els.clinicSelect.addEventListener("change", async () => {
  state.selectedClinicId = Number(els.clinicSelect.value);
  updateSelectedClinicLabel();
  prefillSlotForm();
  await loadClinicDetail();
  await loadFaqsForSelectedClinic();
});
els.refreshButton.addEventListener("click", loadAll);

if (els.themeToggle) {
  els.themeToggle.addEventListener("click", () => {
    setTheme(document.body.dataset.theme === "light" ? "dark" : "light");
  });
}

els.clinicForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const submit = els.clinicForm.querySelector("button[type='submit']");
  const data = readForm(els.clinicForm);
  const payload = {
    ...data,
    consultation_fee: Number(data.consultation_fee),
  };
  setButtonLoading(submit, true, "Creating clinic", "Create clinic");
  try {
    const result = await api("/api/clinics", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    els.clinicFormNote.textContent = `Clinic created. Setup fee Rs ${result.setup_fee.toLocaleString("en-IN")}, MRR Rs ${result.mrr.toLocaleString("en-IN")}.`;
    await loadAll();
    state.selectedClinicId = result.id;
    els.clinicSelect.value = String(result.id);
    updateSelectedClinicLabel();
    prefillSlotForm();
    await loadFaqsForSelectedClinic();
    switchView("clinics");
  } finally {
    setButtonLoading(submit, false, "Creating clinic", "Create clinic");
  }
});

els.slotForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const clinic = selectedClinic();
  if (!clinic) return;
  const submit = els.slotForm.querySelector("button[type='submit']");
  const data = readForm(els.slotForm);
  const payload = {
    ...data,
    slot_duration: Number(data.slot_duration),
  };
  setButtonLoading(submit, true, "Updating slots", "Update slots");
  try {
    await api(`/api/clinics/${clinic.id}/slots`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
    await loadAll();
    await loadClinicDetail();
  } finally {
    setButtonLoading(submit, false, "Updating slots", "Update slots");
  }
});

els.faqForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const clinic = selectedClinic();
  if (!clinic) return;
  const submit = els.faqForm.querySelector("button[type='submit']");
  const data = readForm(els.faqForm);
  setButtonLoading(submit, true, "Adding FAQ", "Add FAQ");
  try {
    await api("/api/faqs", {
      method: "POST",
      body: JSON.stringify({
        clinic_id: clinic.id,
        question: data.question,
        answer: data.answer,
        category: data.category,
      }),
    });
    await loadFaqsForSelectedClinic();
    await loadClinicDetail();
  } finally {
    setButtonLoading(submit, false, "Adding FAQ", "Add FAQ");
  }
});

els.clinicTable.addEventListener("click", async (event) => {
  const row = event.target.closest(".clinic-row");
  if (!row) return;
  state.selectedClinicId = Number(row.dataset.clinicId);
  els.clinicSelect.value = String(state.selectedClinicId);
  renderClinics();
  updateSelectedClinicLabel();
  prefillSlotForm();
  await loadClinicDetail();
  await loadFaqsForSelectedClinic();
});

if (els.dashboardClinicCards) {
  els.dashboardClinicCards.addEventListener("click", async (event) => {
    const row = event.target.closest(".dashboard-clinic-card");
    if (!row) return;
    state.selectedClinicId = Number(row.dataset.clinicId);
    if (els.clinicSelect) {
      els.clinicSelect.value = String(state.selectedClinicId);
    }
    renderClinics();
    updateSelectedClinicLabel();
    prefillSlotForm();
    await loadClinicDetail();
    await loadFaqsForSelectedClinic();
  });
}

els.clinicDetailForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const clinic = selectedClinic();
  if (!clinic) return;
  const submit = els.clinicDetailForm.querySelector("button[type='submit']");
  const data = readForm(els.clinicDetailForm);
  const payload = {
    ...data,
    consultation_fee: Number(data.consultation_fee),
  };
  setButtonLoading(submit, true, "Saving clinic", "Save clinic detail");
  try {
    await api(`/api/clinics/${clinic.id}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
    await loadAll();
  } finally {
    setButtonLoading(submit, false, "Saving clinic", "Save clinic detail");
  }
});

els.appointmentList.addEventListener("click", async (event) => {
  const action = event.target.closest("button");
  const row = event.target.closest(".appointment-actions");
  if (!action || !row) return;
  const appointmentId = row.dataset.appointmentId;
  const payload = {};
  if (action.dataset.status) {
    payload.status = action.dataset.status;
  }
  if (action.dataset.reschedule) {
    payload.scheduled_at = row.querySelector(".reschedule-input").value + ":00";
  }
  await api(`/api/appointments/${appointmentId}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
  await loadAll();
});

document.querySelectorAll(".quick-flows button").forEach((button) => {
  button.addEventListener("click", () => {
    document.getElementById("messageInput").value = button.dataset.message;
  });
});

wireNav();
setTheme(localStorage.getItem("jyutrix_theme") || "dark");
switchView(window.location.hash.replace("#", "") || "dashboard");
requireLogin();
