// Inject navbar into every page
document.addEventListener("DOMContentLoaded", () => {
  const nav = document.getElementById("navbar");
  if (!nav) return;
  nav.innerHTML = `
    <a class="nav-brand" href="../index.html">
      🔍 <span>Lost</span>&Found
    </a>
    <nav class="nav-links">
      <a href="../index.html">🏠 <span>Home</span></a>
      <a href="../pages/items.html">📦 <span>Items</span></a>
      <a href="../pages/claims.html">📋 <span>Claims</span></a>
      <a href="../pages/admin.html">⚙️ <span>Admin</span></a>
      <a href="../pages/report.html" class="btn-report">+ Report Item</a>
    </nav>
  `;

  // set active link
  const path = location.pathname;
  nav.querySelectorAll("a").forEach(a => {
    if (path.includes(a.getAttribute("href").replace("../",""))) {
      a.classList.add("active");
    }
  });
});