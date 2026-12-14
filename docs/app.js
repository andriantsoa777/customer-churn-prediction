const $ = (s) => document.querySelector(s);
const pct = (x, d = 0) => (x * 100).toFixed(d).replace(".", ",") + " %";
const fr = (x) => Number(x).toLocaleString("fr-FR");

const LABELS = {
  "Month-to-month": "Mensuel", "One year": "1 an", "Two year": "2 ans",
  "Electronic check": "Chèque électronique", "Mailed check": "Chèque postal",
  "Bank transfer (automatic)": "Virement auto.", "Credit card (automatic)": "Carte auto.",
  "Fiber optic": "Fibre", "DSL": "ADSL", "No": "Non", "Yes": "Oui", "No internet service": "Sans internet",
};
const L = (k) => LABELS[k] || k;

const FEATURE_FR = {
  "numeric__tenure": "Ancienneté", "categorical__Contract_Month-to-month": "Contrat mensuel",
  "numeric__TotalCharges": "Total facturé", "numeric__MonthlyCharges": "Facture mensuelle",
  "categorical__OnlineSecurity_No": "Pas de sécurité en ligne", "categorical__Contract_Two year": "Contrat 2 ans",
  "categorical__TechSupport_No": "Pas de support technique", "categorical__InternetService_Fiber optic": "Internet fibre",
  "categorical__PaymentMethod_Electronic check": "Paiement chèque électronique", "categorical__Contract_One year": "Contrat 1 an",
  "categorical__OnlineBackup_No": "Pas de sauvegarde en ligne", "categorical__InternetService_DSL": "Internet ADSL",
};

const BASE = {
  gender: "Female", SeniorCitizen: "0", Partner: "No", Dependents: "No", tenure: 2, PhoneService: "Yes",
  MultipleLines: "No", InternetService: "Fiber optic", OnlineSecurity: "No", OnlineBackup: "No",
  DeviceProtection: "No", TechSupport: "No", StreamingTV: "No", StreamingMovies: "No",
  Contract: "Month-to-month", PaperlessBilling: "Yes", PaymentMethod: "Electronic check", MonthlyCharges: 70.7,
};
const PRESETS = {
  fragile: { ...BASE },
  moyen: { ...BASE, Partner: "Yes", tenure: 20, InternetService: "DSL", TechSupport: "Yes", MonthlyCharges: 58,
    PaymentMethod: "Mailed check", OnlineBackup: "Yes" },
  fidele: { ...BASE, Partner: "Yes", Dependents: "Yes", tenure: 60, InternetService: "DSL", TechSupport: "Yes",
    OnlineSecurity: "Yes", OnlineBackup: "Yes", Contract: "Two year", PaymentMethod: "Credit card (automatic)",
    PaperlessBilling: "No", MonthlyCharges: 65 },
};
const INET = ["OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies"];

let MODEL = null, DATA = null;
const form = $("#form");

function readForm() {
  const c = {};
  for (const el of form.elements) if (el.name) c[el.name] = el.type === "range" ? Number(el.value) : el.value;
  if (c.InternetService === "No") INET.forEach((k) => (c[k] = "No internet service"));
  if (c.PhoneService === "No") c.MultipleLines = "No phone service";
  c.SeniorCitizen = Number(c.SeniorCitizen);
  c.TotalCharges = +(c.tenure * c.MonthlyCharges).toFixed(2);
  return c;
}
function setForm(c) {
  for (const el of form.elements) if (el.name && c[el.name] !== undefined) el.value = c[el.name];
  update();
}
function level(p) {
  const t = DATA.risk_thresholds;
  if (p >= t.critical) return ["Risque critique", "critique", "#e5484d"];
  if (p >= t.high) return ["Risque élevé", "eleve", "#f07020"];
  if (p >= t.medium) return ["Risque moyen", "moyen", "#f0a020"];
  return ["Risque faible", "faible", "#16a37f"];
}
const ACTIONS_FR = {
  faible: "Pas d'action immédiate.",
  moyen: "Surveiller le client et analyser les signaux faibles.",
  eleve: "Contacter le client et proposer une action de rétention.",
  critique: "Appel prioritaire et offre de rétention personnalisée.",
};

function update() {
  const inetOff = form.InternetService.value === "No";
  form.querySelectorAll(".inet").forEach((s) => (s.disabled = inetOff));
  form.querySelector(".phone").disabled = form.PhoneService.value === "No";
  $("#o_tenure").textContent = form.tenure.value + " mois";
  $("#o_mc").textContent = Number(form.MonthlyCharges.value).toFixed(1).replace(".", ",") + " $";
  if (!MODEL) return;
  const c = readForm();
  const p = predictChurn(MODEL, c);
  const [name, key, color] = level(p);
  $("#prob").textContent = pct(p);
  const arc = $("#g-arc"), len = arc.getTotalLength();
  arc.style.strokeDasharray = len;
  arc.style.strokeDashoffset = len * (1 - p);
  arc.style.stroke = color;
  const lv = $("#level");
  lv.textContent = name; lv.style.background = color + "22"; lv.style.color = color;
  $("#action").textContent = ACTIONS_FR[key];

  const levers = [];
  const tryIt = (label, patch) => {
    const q = predictChurn(MODEL, { ...c, ...patch, TotalCharges: +(((patch.tenure ?? c.tenure)) * (patch.MonthlyCharges ?? c.MonthlyCharges)).toFixed(2) });
    if (p - q >= 0.01) levers.push([label, p - q]);
  };
  if (c.Contract !== "Two year") tryIt("Proposer un engagement 2 ans", { Contract: "Two year" });
  if (c.Contract === "Month-to-month") tryIt("Proposer un engagement 1 an", { Contract: "One year" });
  if (c.InternetService !== "No" && c.TechSupport === "No") tryIt("Offrir le support technique", { TechSupport: "Yes" });
  if (c.InternetService !== "No" && c.OnlineSecurity === "No") tryIt("Offrir la sécurité en ligne", { OnlineSecurity: "Yes" });
  if (!c.PaymentMethod.includes("automatic")) tryIt("Passer au prélèvement automatique", { PaymentMethod: "Credit card (automatic)" });
  if (c.MonthlyCharges > 30) tryIt("Remise de 10 $ / mois", { MonthlyCharges: c.MonthlyCharges - 10 });
  levers.sort((a, b) => b[1] - a[1]);
  $("#levers").innerHTML = levers.length
    ? levers.slice(0, 4).map(([l, d]) => `<li>${l}<b>−${(d * 100).toFixed(0)} pts</b></li>`).join("")
    : `<li class="none">Client déjà bien installé : aucun levier simple ne change grand-chose.</li>`;
}

function bars(el, rows, { max, avg, fmt = (v) => pct(v, 1), sub } = {}) {
  max = max ?? Math.max(...rows.map((r) => r.v));
  el.innerHTML = `<div class="bars">${rows.map((r) => `
    <div class="bar"><span class="lab" title="${r.k}">${r.k}${sub ? `<small>${sub(r)}</small>` : ""}</span>
      <div class="track"><div class="fill" data-w="${(100 * r.v) / max}"></div>${avg != null ? `<div class="avg" style="left:${(100 * avg) / max}%"></div>` : ""}</div>
      <span class="val">${fmt(r.v)}</span></div>`).join("")}</div>`;
  requestAnimationFrame(() => el.querySelectorAll(".fill").forEach((f) => (f.style.width = f.dataset.w + "%")));
}

function renderData() {
  const e = DATA.eda, g = e.global, n = (r) => fr(r.n) + " clients";
  const rows = (k, order) => {
    let rs = e[k].map((r) => ({ k: L(r.k), v: r.rate, n: r.n, raw: r.k }));
    if (order) rs.sort((a, b) => b.v - a.v);
    return rs;
  };
  bars($("#c_contract"), rows("Contract"), { max: 0.5, avg: g, sub: n });
  bars($("#c_tenure"), rows("tenure_bucket"), { max: 0.5, avg: g, sub: n });
  bars($("#c_pay"), rows("PaymentMethod", true), { max: 0.5, avg: g, sub: n });
  bars($("#c_inet"), rows("InternetService", true).map((r) => ({ ...r, k: r.raw === "No" ? "Pas d'internet" : r.k })), { max: 0.5, avg: g, sub: n });
  bars($("#c_imp"), DATA.importance.slice(0, 9).map((r) => ({ k: FEATURE_FR[r.f] || r.f, v: r.v })), { fmt: (v) => pct(v, 1) });

  const thr = $("#thr"), T = DATA.thresholds;
  thr.max = T.length - 1;
  thr.value = T.findIndex((t) => Math.abs(t.threshold - 0.45) < 1e-6);
  const showThr = () => {
    const t = T[thr.value];
    $("#thr_v").textContent = t.threshold.toFixed(2).replace(".", ",");
    $("#t_contact").textContent = fr(t.customers_to_contact);
    $("#t_tp").textContent = `${t.true_positives} / ${t.true_positives + t.false_negatives}`;
    $("#t_fn").textContent = t.false_negatives;
    $("#t_prec").textContent = pct(t.precision);
  };
  thr.oninput = showThr; showThr();

  const S = DATA.risk_segments, tot = DATA.scored;
  const segs = [["very_high", "Critique", "#e5484d"], ["high", "Élevé", "#f07020"], ["medium", "Moyen", "#f0a020"], ["low", "Faible", "#16a37f"]];
  $("#segbar").innerHTML = segs.map(([k, l, c]) => `<div style="flex:${S[k]};background:${c}" title="${l} : ${fr(S[k])}">${l} · ${fr(S[k])}</div>`).join("");
  $("#n_contact").textContent = fr(DATA.to_contact);
  $("#toplist").innerHTML = `<thead><tr><th>#</th><th>Client</th><th>Risque</th><th>Contrat</th><th>Ancienneté</th><th>Facture</th><th>Paiement</th><th>Internet</th></tr></thead><tbody>` +
    DATA.top.map((r, i) => `<tr><td>${i + 1}</td><td>${r.customerID}</td><td><span class="pill">${pct(r.churn_probability)}</span></td><td>${L(r.Contract)}</td><td>${r.tenure} mois</td><td>${String(r.MonthlyCharges).replace(".", ",")} $</td><td>${L(r.PaymentMethod)}</td><td>${L(r.InternetService)}</td></tr>`).join("") + "</tbody>";
}

document.querySelectorAll("[data-preset]").forEach((b) => (b.onclick = () => setForm(PRESETS[b.dataset.preset])));
form.addEventListener("input", update);
setForm(PRESETS.fragile);

Promise.all([fetch("data/churn_data.json").then((r) => r.json()), fetch("data/rf_model.json").then((r) => r.json())])
  .then(([d, m]) => { DATA = d; MODEL = m; renderData(); update(); })
  .catch((err) => { $("#level").textContent = "Impossible de charger le modèle"; console.error(err); });
