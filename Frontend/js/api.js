// ── CONFIG ────────────────────────────────────────────────
const API = "http://localhost:5000/api";

// ── FETCH HELPERS ─────────────────────────────────────────
async function apiFetch(endpoint, options = {}) {
  try {
    const res = await fetch(API + endpoint, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.error || "Request failed");
    }
    return await res.json();
  } catch (e) {
    throw e;
  }
}

const api = {
  get:   (url)         => apiFetch(url),
  post:  (url, data)   => apiFetch(url, { method: "POST",  body: JSON.stringify(data) }),
  patch: (url, data)   => apiFetch(url, { method: "PATCH", body: JSON.stringify(data) }),
};

// ── TOAST ─────────────────────────────────────────────────
function toast(msg, type = "success") {
  let container = document.querySelector(".toast-container");
  if (!container) {
    container = document.createElement("div");
    container.className = "toast-container";
    document.body.appendChild(container);
  }
  const t = document.createElement("div");
  t.className = `toast ${type}`;
  t.textContent = msg;
  container.appendChild(t);
  setTimeout(() => t.remove(), 3500);
}

// ── MODAL ─────────────────────────────────────────────────
function openModal(id)  { document.getElementById(id).classList.add("open"); }
function closeModal(id) { document.getElementById(id).classList.remove("open"); }

// ── LOADING ───────────────────────────────────────────────
function showLoader(containerId) {
  document.getElementById(containerId).innerHTML = `
    <div class="loader"><div class="spinner"></div>Loading...</div>`;
}

// ── CATEGORY ICONS ────────────────────────────────────────
const ICONS = {
  Electronics: "💻", Accessory: "👜", Study: "📚",
  Document: "🪪",   Accessories: "👜",
};
function categoryIcon(cat) { return ICONS[cat] || "📦"; }

// ── STATUS BADGE ──────────────────────────────────────────
function statusBadge(status) {
  if (!status) return `<span class="badge badge-unclaimed">Unclaimed</span>`;
  if (status === "Verified") return `<span class="badge badge-verified">✓ Verified</span>`;
  return `<span class="badge badge-pending">⏳ Pending</span>`;
}

// ── DATE FORMAT ───────────────────────────────────────────
function fmtDate(d) {
  if (!d) return "—";
  return new Date(d).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" });
}

// ── ACTIVE NAV ────────────────────────────────────────────
(function setActiveNav() {
  const path = location.pathname.split("/").pop();
  document.querySelectorAll(".nav-links a").forEach(a => {
    const href = a.getAttribute("href");
    if (href === path || (path === "" && href === "index.html")) {
      a.classList.add("active");
    }
  });
})();