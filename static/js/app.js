let lastAnalysis = null;
let selectedFile = null;

function showToast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.style.display = "block";
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => {
    el.style.display = "none";
  }, 3000);
}

// Portion slider label
const portionRange = document.getElementById("portion-range");
const portionLabel = document.getElementById("portion-label");
if (portionRange) {
  portionRange.addEventListener("input", () => {
    portionLabel.textContent = `${parseFloat(portionRange.value).toFixed(2).replace(/\.00$/, ".0")}x`;
  });
}

// Dropzone & File Preview
const dropzone = document.getElementById("dropzone");
const fileInput = document.getElementById("food-file");
const previewBox = document.getElementById("preview-box");
const previewImg = document.getElementById("preview-img");
const dropText = document.getElementById("drop-text");

function setPreview(src, labelText) {
  previewImg.src = src;
  previewBox.style.display = "flex";
  dropText.innerHTML = `<small style="color:#a7f3d0;">Selected: ${labelText}</small>`;
}

if (dropzone && fileInput) {
  dropzone.addEventListener("click", () => fileInput.click());
  dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropzone.classList.add("dragover");
  });
  dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
  dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("dragover");
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      selectedFile = e.dataTransfer.files[0];
      const reader = new FileReader();
      reader.onload = (ev) => setPreview(ev.target.result, selectedFile.name);
      reader.readAsDataURL(selectedFile);
    }
  });
  fileInput.addEventListener("change", () => {
    if (fileInput.files && fileInput.files[0]) {
      selectedFile = fileInput.files[0];
      const reader = new FileReader();
      reader.onload = (ev) => setPreview(ev.target.result, selectedFile.name);
      reader.readAsDataURL(selectedFile);
    }
  });
}

// Render Recognition + More/Less Food Instruction Panel
function renderAnalysis(data) {
  lastAnalysis = data;
  const rec = data.recognition;
  const g = data.guidance;

  document.getElementById("empty-result").style.display = "none";
  document.getElementById("analysis-result").style.display = "block";

  document.getElementById("res-food-name").textContent = rec.food_name;
  document.getElementById("res-serving").textContent =
    `${rec.category} • ${rec.serving_label} (${rec.portion_multiplier}x = ${rec.serving_grams}g)`;
  document.getElementById("res-calories").textContent = `${rec.calories} kcal`;
  document.getElementById("res-protein").textContent = `${rec.protein_g}g`;
  document.getElementById("res-carbs").textContent = `${rec.carbs_g}g`;
  document.getElementById("res-fat").textContent = `${rec.fat_g}g`;
  document.getElementById("res-fiber").textContent = `${rec.fiber_g}g`;
  document.getElementById("res-meal-target").textContent = `${g.meal_target}`;

  const confBadge = document.getElementById("confidence-badge");
  confBadge.textContent = `${rec.confidence}% Match`;
  confBadge.className = "status-badge status-BALANCED";

  const candWrap = document.getElementById("res-candidates");
  candWrap.innerHTML = "";
  (rec.candidates || []).forEach((c) => {
    const chip = document.createElement("span");
    chip.className = "candidate-chip";
    chip.textContent = `${c.name} (${c.confidence}%)`;
    candWrap.appendChild(chip);
  });

  const gBox = document.getElementById("guidance-box");
  gBox.className = `guidance-box ${g.status}`;
  document.getElementById("guidance-headline").textContent = g.headline;
  document.getElementById("guidance-summary").textContent = g.summary;

  const pill = document.getElementById("guidance-status-pill");
  pill.className = `status-badge status-${g.status}`;
  pill.textContent =
    g.status === "MORE" ? "MORE CALORIES" : g.status === "LESS" ? "LESS CALORIES" : "BALANCED";

  const ul = document.getElementById("guidance-list");
  ul.innerHTML = "";
  (g.instructions || []).forEach((line) => {
    const li = document.createElement("li");
    li.textContent = line;
    ul.appendChild(li);
  });
}

// Analyze Uploaded Image
const analyzeUploadBtn = document.getElementById("analyze-upload-btn");
if (analyzeUploadBtn) {
  analyzeUploadBtn.addEventListener("click", async () => {
    if (!selectedFile) {
      showToast("Please upload a food image or click a sample food first.");
      return;
    }
    const fd = new FormData();
    fd.append("image", selectedFile);
    fd.append("portion", portionRange.value);
    fd.append("meal_type", document.getElementById("meal-type").value);
    fd.append("food_hint", document.getElementById("food-hint").value);

    const res = await fetch("/api/analyze", { method: "POST", body: fd });
    const data = await res.json();
    if (!res.ok) {
      showToast(data.error || "Could not analyze image.");
      return;
    }
    renderAnalysis(data);
  });
}

// Analyze Sample Food Image
window.analyzeSample = async function (sampleId, sampleUrl) {
  setPreview(sampleUrl, `${sampleId}.png`);
  const res = await fetch("/api/analyze-sample", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      sample_id: sampleId,
      portion: parseFloat(portionRange.value),
      meal_type: document.getElementById("meal-type").value,
    }),
  });
  const data = await res.json();
  if (res.ok) {
    renderAnalysis(data);
  } else {
    showToast(data.error || "Sample analysis failed.");
  }
};

// Live search across 500+ foods catalog
const catalogSearch = document.getElementById("catalog-search");
const catalogSelect = document.getElementById("catalog-select");
if (catalogSearch && catalogSelect) {
  let searchTimer = null;
  catalogSearch.addEventListener("input", () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(async () => {
      const q = catalogSearch.value.trim();
      const res = await fetch(`/api/foods?q=${encodeURIComponent(q)}`);
      if (!res.ok) return;
      const data = await res.json();
      catalogSelect.innerHTML = "";
      const head = document.createElement("option");
      head.value = "";
      head.textContent = `-- ${data.count} matching dishes (of ${data.total_catalog}) --`;
      catalogSelect.appendChild(head);
      (data.foods || []).forEach((f) => {
        const opt = document.createElement("option");
        opt.value = f.id;
        opt.textContent = `${f.name} (${f.calories} kcal)`;
        catalogSelect.appendChild(opt);
      });
    }, 180);
  });
}

// Analyze Direct Catalog Selection
const analyzeCatalogBtn = document.getElementById("analyze-catalog-btn");
if (analyzeCatalogBtn) {
  analyzeCatalogBtn.addEventListener("click", async () => {
    const foodId = document.getElementById("catalog-select").value;
    if (!foodId) {
      showToast("Select a dish from the catalog dropdown first.");
      return;
    }
    const res = await fetch("/api/analyze-catalog", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        food_id: foodId,
        portion: parseFloat(portionRange.value),
        meal_type: document.getElementById("meal-type").value,
      }),
    });
    const data = await res.json();
    if (res.ok) renderAnalysis(data);
  });
}

// Log Analyzed Meal
const logMealBtn = document.getElementById("log-meal-btn");
if (logMealBtn) {
  logMealBtn.addEventListener("click", async () => {
    if (!lastAnalysis) return;
    const rec = lastAnalysis.recognition;
    const g = lastAnalysis.guidance;

    const res = await fetch("/api/log-meal", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        food_id: rec.food_id,
        food_name: rec.food_name,
        meal_type: lastAnalysis.meal_type,
        portion_multiplier: rec.portion_multiplier,
        calories: rec.calories,
        protein_g: rec.protein_g,
        carbs_g: rec.carbs_g,
        fat_g: rec.fat_g,
        fiber_g: rec.fiber_g,
        calorie_status: g.status,
        instruction_summary: g.headline,
      }),
    });
    if (res.ok) {
      showToast("Meal logged! Charts and daily calories updated.");
      await refreshAllData();
    }
  });
}

// BMI Form Submission
const bmiForm = document.getElementById("bmi-form");
if (bmiForm) {
  bmiForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
      weight_kg: parseFloat(document.getElementById("bmi-weight").value),
      height_cm: parseFloat(document.getElementById("bmi-height").value),
      age: parseInt(document.getElementById("bmi-age").value, 10),
      gender: document.getElementById("bmi-gender").value,
      activity_level: document.getElementById("bmi-activity").value,
      goal: document.getElementById("bmi-goal").value,
    };
    const res = await fetch("/api/bmi", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (res.ok) {
      const p = data.profile;
      document.getElementById("bmi-display").textContent = p.bmi;
      document.getElementById("bmi-badge").textContent = p.bmi_category;
      document.getElementById("bmi-healthy-range").textContent = p.healthy_weight_range;
      document.getElementById("bmi-tip").textContent = p.bmi_tip;
      const pct = Math.min(96, Math.max(4, Math.round(((p.bmi - 14) / 24) * 100)));
      document.getElementById("bmi-marker").style.left = `${pct}%`;

      document.getElementById("kpi-bmi").textContent = p.bmi;
      document.getElementById("kpi-bmi-cat").textContent = `${p.bmi_category} • ${p.weight_kg} kg`;
      document.getElementById("kpi-target").textContent = p.daily_calorie_target;
      document.getElementById("kpi-tdee").textContent = p.tdee;
      document.getElementById("kpi-bmr").textContent = p.bmr;
      document.getElementById("kpi-goal").textContent = p.goal.charAt(0).toUpperCase() + p.goal.slice(1);

      showToast("BMI & Daily Calorie Target saved!");
      await refreshAllData();
    }
  });
}

// Meal History Table
async function loadMeals() {
  const res = await fetch("/api/meals");
  const data = await res.json();
  const tbody = document.getElementById("meal-table-body");
  tbody.innerHTML = "";

  const todayTotal = data.today_calories || 0;
  const target = parseInt(document.getElementById("kpi-target").textContent, 10) || 2200;
  document.getElementById("kpi-today").textContent = todayTotal;
  const rem = target - todayTotal;
  document.getElementById("kpi-remaining").textContent = `${rem} kcal`;
  document.getElementById("kpi-remaining-note").textContent =
    rem >= 0 ? "Available for upcoming meals" : "Over today's calorie target";
  document.getElementById("kpi-progress").style.width = `${Math.min(100, Math.round((todayTotal / target) * 100))}%`;

  if (!data.meals.length) {
    tbody.innerHTML = `<tr><td colspan="6" style="text-align:center;color:var(--text-muted);">No meals logged yet.</td></tr>`;
    return;
  }

  data.meals.forEach((m) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${m.logged_date}</td>
      <td>${m.meal_type}</td>
      <td><strong>${m.food_name}</strong></td>
      <td>${m.calories} kcal</td>
      <td><span class="status-badge status-${m.calorie_status}">${m.calorie_status}</span></td>
      <td><button class="btn-danger-sm" onclick="removeMeal(${m.id})">Delete</button></td>
    `;
    tbody.appendChild(tr);
  });
}

window.removeMeal = async function (id) {
  const res = await fetch(`/api/meals/${id}`, { method: "DELETE" });
  if (res.ok) {
    showToast("Meal deleted.");
    await refreshAllData();
  }
};

// Custom Responsive Canvas Charts (100% offline-friendly)
function setupCanvas(canvas) {
  const rect = canvas.parentElement.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  canvas.width = Math.max(280, rect.width) * dpr;
  canvas.height = Math.max(200, rect.height) * dpr;
  const ctx = canvas.getContext("2d");
  ctx.scale(dpr, dpr);
  return { ctx, w: Math.max(280, rect.width), h: Math.max(200, rect.height) };
}

function drawWeeklyChart(series) {
  const canvas = document.getElementById("weeklyChart");
  if (!canvas || !series.length) return;
  const { ctx, w, h } = setupCanvas(canvas);
  ctx.clearRect(0, 0, w, h);

  const padL = 44, padR = 14, padT = 20, padB = 34;
  const cw = w - padL - padR;
  const ch = h - padT - padB;
  const maxVal = Math.max(...series.map((d) => Math.max(d.calories, d.target)), 1000) * 1.15;

  // Grid lines
  ctx.strokeStyle = "rgba(148,163,184,0.16)";
  ctx.fillStyle = "#94a3b8";
  ctx.font = "11px Segoe UI, sans-serif";
  for (let i = 0; i <= 4; i++) {
    const val = Math.round((maxVal / 4) * i);
    const y = padT + ch - (val / maxVal) * ch;
    ctx.beginPath();
    ctx.moveTo(padL, y);
    ctx.lineTo(w - padR, y);
    ctx.stroke();
    ctx.fillText(val, 4, y + 4);
  }

  const slot = cw / series.length;
  const barW = Math.min(34, slot * 0.56);

  series.forEach((d, idx) => {
    const x = padL + idx * slot + (slot - barW) / 2;
    const barH = (d.calories / maxVal) * ch;
    const y = padT + ch - barH;

    const grad = ctx.createLinearGradient(0, y, 0, padT + ch);
    if (d.calories > d.target) {
      grad.addColorStop(0, "#fb7185");
      grad.addColorStop(1, "#e11d48");
    } else {
      grad.addColorStop(0, "#34d399");
      grad.addColorStop(1, "#059669");
    }
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.roundRect(x, y, barW, Math.max(2, barH), [6, 6, 0, 0]);
    ctx.fill();

    ctx.fillStyle = "#cbd5e1";
    ctx.textAlign = "center";
    ctx.fillText(d.label, x + barW / 2, h - 10);
  });

  // Target dashed line
  const targetVal = series[series.length - 1].target;
  const ty = padT + ch - (targetVal / maxVal) * ch;
  ctx.save();
  ctx.setLineDash([6, 5]);
  ctx.strokeStyle = "#fbbf24";
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(padL, ty);
  ctx.lineTo(w - padR, ty);
  ctx.stroke();
  ctx.restore();

  ctx.fillStyle = "#fbbf24";
  ctx.textAlign = "right";
  ctx.fillText(`Target: ${targetVal}`, w - padR, Math.max(12, ty - 5));
}

function drawMacroChart(macros) {
  const canvas = document.getElementById("macroChart");
  if (!canvas) return;
  const { ctx, w, h } = setupCanvas(canvas);
  ctx.clearRect(0, 0, w, h);

  const items = [
    { label: "Protein", val: macros.protein || 0, color: "#34d399" },
    { label: "Carbs", val: macros.carbs || 0, color: "#38bdf8" },
    { label: "Fat", val: macros.fat || 0, color: "#fbbf24" },
  ];
  const total = items.reduce((a, b) => a + b.val, 0);
  const cx = w * 0.36;
  const cy = h * 0.5;
  const r = Math.min(w * 0.28, h * 0.36);

  if (total <= 0) {
    ctx.strokeStyle = "rgba(148,163,184,0.28)";
    ctx.lineWidth = 18;
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.stroke();
    ctx.fillStyle = "#94a3b8";
    ctx.textAlign = "center";
    ctx.font = "12px Segoe UI, sans-serif";
    ctx.fillText("Log a meal today", cx, cy + 4);
  } else {
    let start = -Math.PI / 2;
    items.forEach((it) => {
      const slice = (it.val / total) * Math.PI * 2;
      ctx.beginPath();
      ctx.arc(cx, cy, r, start, start + slice);
      ctx.strokeStyle = it.color;
      ctx.lineWidth = 22;
      ctx.stroke();
      start += slice;
    });
    ctx.fillStyle = "#f8fafc";
    ctx.textAlign = "center";
    ctx.font = "bold 15px Segoe UI, sans-serif";
    ctx.fillText(`${Math.round(macros.calories || 0)}`, cx, cy);
    ctx.fillStyle = "#94a3b8";
    ctx.font = "11px Segoe UI, sans-serif";
    ctx.fillText("kcal today", cx, cy + 16);
  }

  // Legend
  items.forEach((it, idx) => {
    const lx = w * 0.68;
    const ly = h * 0.32 + idx * 32;
    ctx.fillStyle = it.color;
    ctx.fillRect(lx, ly - 9, 12, 12);
    ctx.fillStyle = "#e2e8f0";
    ctx.textAlign = "left";
    ctx.font = "12px Segoe UI, sans-serif";
    ctx.fillText(`${it.label}: ${it.val}g`, lx + 18, ly + 1);
  });
}

function drawBmiChart(trend) {
  const canvas = document.getElementById("bmiChart");
  if (!canvas || !trend.length) return;
  const { ctx, w, h } = setupCanvas(canvas);
  ctx.clearRect(0, 0, w, h);

  const padL = 38, padR = 16, padT = 22, padB = 34;
  const cw = w - padL - padR;
  const ch = h - padT - padB;
  const vals = trend.map((t) => t.bmi);
  const minV = Math.floor(Math.min(...vals, 18) - 1);
  const maxV = Math.ceil(Math.max(...vals, 26) + 1);

  ctx.strokeStyle = "rgba(148,163,184,0.16)";
  ctx.fillStyle = "#94a3b8";
  ctx.font = "11px Segoe UI, sans-serif";
  for (let i = 0; i <= 3; i++) {
    const val = minV + ((maxV - minV) / 3) * i;
    const y = padT + ch - ((val - minV) / (maxV - minV)) * ch;
    ctx.beginPath();
    ctx.moveTo(padL, y);
    ctx.lineTo(w - padR, y);
    ctx.stroke();
    ctx.fillText(val.toFixed(1), 4, y + 4);
  }

  ctx.strokeStyle = "#38bdf8";
  ctx.lineWidth = 3;
  ctx.beginPath();
  trend.forEach((t, idx) => {
    const x = trend.length === 1 ? padL + cw / 2 : padL + (idx / (trend.length - 1)) * cw;
    const y = padT + ch - ((t.bmi - minV) / (maxV - minV)) * ch;
    if (idx === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.stroke();

  trend.forEach((t, idx) => {
    const x = trend.length === 1 ? padL + cw / 2 : padL + (idx / (trend.length - 1)) * cw;
    const y = padT + ch - ((t.bmi - minV) / (maxV - minV)) * ch;
    ctx.fillStyle = "#f8fafc";
    ctx.beginPath();
    ctx.arc(x, y, 4.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#38bdf8";
    ctx.textAlign = "center";
    ctx.fillText(t.bmi, x, y - 10);
    ctx.fillStyle = "#94a3b8";
    ctx.fillText(t.recorded_date.slice(5), x, h - 10);
  });
}

async function loadAnalytics() {
  const res = await fetch("/api/analytics");
  const data = await res.json();
  drawWeeklyChart(data.weekly_series || []);
  drawMacroChart(data.today_macros || {});
  drawBmiChart(data.bmi_trend || []);
}

async function refreshAllData() {
  await Promise.all([loadMeals(), loadAnalytics()]);
}

window.addEventListener("resize", () => loadAnalytics());
document.addEventListener("DOMContentLoaded", () => refreshAllData());
