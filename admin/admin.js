/* Palma Plast 777 — Web admin panel */
(() => {
  "use strict";
  const root = document.getElementById("root");
  const drawerRoot = document.getElementById("drawer-root");
  const DEMO = !!window.PALMA_DEMO;

  // ---------------- Icons ----------------
  const LOGO = `<img src="/assets/logo-icon.png" alt="Palma Plast 777" class="logo logo-img">`;
  const LOGO_OLD = `<svg viewBox="0 0 64 64" class="logo" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2BD67B"/><stop offset="1" stop-color="#0B6E37"/></linearGradient></defs><rect width="64" height="64" rx="18" fill="url(#lg)"/><path d="M32 52V30" stroke="#fff" stroke-width="3.2" stroke-linecap="round"/><path d="M32 30c-3-8-11-11-19-8 6 1 11 4 13 9" fill="#fff"/><path d="M32 30c3-8 11-11 19-8-6 1-11 4-13 9" fill="#fff"/><path d="M32 30c-6-5-8-12-4-18 1 6 3 11 5 14" fill="#fff" opacity=".85"/><path d="M32 30c6-5 8-12 4-18-1 6-3 11-5 14" fill="#fff" opacity=".85"/><path d="M22 52h20" stroke="#fff" stroke-width="3.2" stroke-linecap="round" opacity=".7"/></svg>`;
  const ic = (d) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
  const I = {
    dash: ic('<rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/>'),
    orders: ic('<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8h6M9 12h6M9 16h4"/>'),
    box: ic('<path d="M21 8 12 3 3 8v8l9 5 9-5z"/><path d="M3 8l9 5 9-5M12 13v8"/>'),
    tag: ic('<path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z"/><circle cx="8" cy="8" r="1.5"/>'),
    users: ic('<circle cx="9" cy="8" r="4"/><path d="M2 21c1-4 4-6 7-6s6 2 7 6"/><path d="M16 4a4 4 0 0 1 0 8M22 21c-.6-2.6-2-4.4-4-5.3"/>'),
    send: ic('<path d="m22 2-7 20-4-9-9-4z"/><path d="M22 2 11 13"/>'),
    cog: ic('<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>'),
    out: ic('<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9"/>'),
    ext: ic('<path d="M15 3h6v6M10 14 21 3M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>'),
    menu: ic('<path d="M3 6h18M3 12h18M3 18h18"/>'),
    close: ic('<path d="M6 6l12 12M18 6 6 18"/>'),
    search: ic('<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>'),
    plus: ic('<path d="M12 5v14M5 12h14"/>'),
    dl: ic('<path d="M12 3v12M7 10l5 5 5-5M5 21h14"/>'),
    check: ic('<path d="m5 12.5 4.5 4.5L19 7.5"/>'),
    refresh: ic('<path d="M21 12a9 9 0 1 1-3-6.7L21 8"/><path d="M21 3v5h-5"/>'),
    trash: ic('<path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"/>'),
    img: ic('<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-5-5L5 21"/>'),
  };

  // ---------------- Helpers ----------------
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fmt = (x) => Math.round(x || 0).toString().replace(/\B(?=(\d{3})+(?!\d))/g, " ");
  const money = (x) => fmt(x) + " so'm";
  const short = (x) => (x >= 1e9 ? (x / 1e9).toFixed(1) + " mlrd" : x >= 1e6 ? (x / 1e6).toFixed(1).replace(/\.0$/, "") + " mln" : x >= 1e3 ? Math.round(x / 1e3) + " ming" : String(Math.round(x)));
  const num = (x) => (Math.round(x * 100) / 100).toString();
  const p2 = (n) => String(n).padStart(2, "0");
  const fdate = (iso, withTime = true) => { if (!iso) return "—"; const d = new Date(iso); return `${p2(d.getDate())}.${p2(d.getMonth() + 1)}.${d.getFullYear()}` + (withTime ? `, ${p2(d.getHours())}:${p2(d.getMinutes())}` : ""); };
  const ago = (iso) => { const m = Math.round((Date.now() - new Date(iso)) / 60000); if (m < 1) return "hozir"; if (m < 60) return m + " daq. oldin"; const h = Math.round(m / 60); if (h < 24) return h + " soat oldin"; return fdate(iso, false); };
  let tt;
  function toast(msg, err) { const el = document.getElementById("toast"); el.textContent = msg; el.className = "toast show" + (err ? " err" : ""); clearTimeout(tt); tt = setTimeout(() => (el.className = "toast"), 2800); }
  const store = { get(k) { try { return localStorage.getItem("palma_admin_" + k); } catch (e) { return null; } }, set(k, v) { try { v == null ? localStorage.removeItem("palma_admin_" + k) : localStorage.setItem("palma_admin_" + k, v); } catch (e) {} } };

  const STATUS = { new: "Yangi", production: "Ishlab chiqarilmoqda", ready: "Tayyor", delivering: "Yo'lda", done: "Yetkazildi", cancelled: "Bekor qilindi" };
  const FLOW = ["new", "production", "ready", "delivering", "done"];
  const badge = (s) => `<span class="badge st-${esc(s)}">${esc(STATUS[s] || s)}</span>`;

  // ---------------- API ----------------
  let token = store.get("token");
  async function http(method, path, body, raw) {
    if (DEMO) return Demo.handle(method, path, body);
    const headers = { "Content-Type": "application/json" };
    if (token) headers.Authorization = "Bearer " + token;
    let r;
    try { r = await fetch(path, { method, headers, body: body ? JSON.stringify(body) : undefined }); }
    catch (e) { throw new Error("Internet aloqasini tekshiring"); }
    if (r.status === 401 && path !== "/api/admin/login") { token = null; store.set("token", null); renderLogin(); throw new Error("Sessiya tugadi"); }
    if (raw && r.ok) return r;
    let data = null; try { data = await r.json(); } catch (e) {}
    if (!r.ok) { let m = data && data.detail; if (Array.isArray(m)) m = "Ma'lumotlar noto'g'ri kiritilgan"; throw new Error(m || "Xatolik yuz berdi"); }
    return data;
  }
  const api = { get: (p) => http("GET", p), post: (p, b) => http("POST", p, b || {}), put: (p, b) => http("PUT", p, b), patch: (p, b) => http("PATCH", p, b), del: (p) => http("DELETE", p) };

  // ---------------- Login ----------------
  function renderLogin() {
    drawerRoot.innerHTML = "";
    root.innerHTML = `<div class="login"><form class="login-card" id="lf">
      ${LOGO}<h1>Admin panel</h1><p>Palma Plast 777 boshqaruv paneliga kirish</p>
      <div class="field"><label for="pw">Parol</label><input class="input" id="pw" type="password" autocomplete="current-password" required autofocus></div>
      <button class="btn lg block" style="margin-top:16px" id="lb">Kirish</button></form></div>`;
    document.getElementById("lf").addEventListener("submit", async (e) => {
      e.preventDefault();
      const b = document.getElementById("lb"); b.disabled = true; b.textContent = "Tekshirilmoqda...";
      try {
        const r = await api.post("/api/admin/login", { password: document.getElementById("pw").value });
        token = r.token; store.set("token", token); boot();
      } catch (err) { toast(err.message, true); b.disabled = false; b.textContent = "Kirish"; }
    });
  }

  // ---------------- Shell ----------------
  const PAGES = [
    ["dashboard", "Dashboard", I.dash],
    ["orders", "Buyurtmalar", I.orders],
    ["products", "Mahsulotlar", I.box],
    ["categories", "Kategoriyalar", I.tag],
    ["customers", "Mijozlar", I.users],
    ["broadcast", "Xabar yuborish", I.send],
    ["settings", "Sozlamalar", I.cog],
  ];
  const state = { page: "dashboard", newCount: 0, days: 30, orders: { status: "active", q: "", page: 1 }, customers: { q: "", page: 1, status: "" }, catalog: null };

  function shell() {
    root.innerHTML = `<div class="layout">
      <aside class="side" id="side">
        <div class="side-brand">${LOGO}<div><b>Palma Plast 777</b><small>Boshqaruv paneli</small></div></div>
        <nav class="nav" id="nav"></nav>
        <div class="side-foot">
          <a href="/" target="_blank" rel="noopener">${I.ext} Mini App'ni ochish</a>
          <button id="logout">${I.out} Chiqish</button>
        </div>
      </aside>
      <div class="backdrop hidden" id="bd"></div>
      <main class="main">
        <div class="topbar"><button class="icon-btn" id="burger" style="color:#fff">${I.menu}</button>${LOGO}<b>Palma Plast 777</b></div>
        <div id="page"></div>
      </main></div>`;
    const side = document.getElementById("side"), bd = document.getElementById("bd");
    const closeSide = () => { side.classList.remove("open"); bd.classList.add("hidden"); };
    document.getElementById("burger").onclick = () => { side.classList.add("open"); bd.classList.remove("hidden"); };
    bd.onclick = closeSide;
    document.getElementById("nav").addEventListener("click", closeSide);
    document.getElementById("logout").onclick = () => { token = null; store.set("token", null); location.hash = ""; renderLogin(); };
    renderNav();
  }
  function renderNav() {
    const nav = document.getElementById("nav");
    if (!nav) return;
    nav.innerHTML = PAGES.map(([id, label, icon]) => `<a href="#${id}" class="${state.page === id ? "active" : ""}">${icon}${label}${id === "orders" && state.newCount ? `<span class="cnt">${state.newCount}</span>` : ""}</a>`).join("");
  }
  function route() {
    const h = location.hash.replace("#", "");
    state.page = PAGES.some((p) => p[0] === h) ? h : "dashboard";
    renderNav();
    closeDrawer();
    window.scrollTo(0, 0);
    ({ dashboard: Dashboard, orders: Orders, products: Products, categories: Categories, customers: Customers, broadcast: Broadcast, settings: Settings })[state.page]();
  }
  window.addEventListener("hashchange", () => token || DEMO ? route() : null);
  const page = (html) => { const el = document.getElementById("page"); if (el) el.innerHTML = html; return el; };
  const head = (title, sub, actions = "") => `<div class="page-head"><div><h1>${title}</h1>${sub ? `<p>${sub}</p>` : ""}</div><div class="head-actions">${actions}</div></div>`;
  const loading = () => `<div class="spin"></div>`;

  // ---------------- Drawer ----------------
  function openDrawer(title, body, foot, onMount) {
    drawerRoot.innerHTML = `<div class="drawer-bg" data-x></div><aside class="drawer" role="dialog" aria-label="${esc(title)}">
      <div class="drawer-head"><h2>${title}</h2><button class="icon-btn" data-x aria-label="Yopish">${I.close}</button></div>
      <div class="drawer-body">${body}</div>${foot ? `<div class="drawer-foot">${foot}</div>` : ""}</aside>`;
    drawerRoot.querySelectorAll("[data-x]").forEach((b) => (b.onclick = closeDrawer));
    onMount && onMount(drawerRoot.querySelector(".drawer"));
  }
  function closeDrawer() { drawerRoot.innerHTML = ""; }
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeDrawer(); });

  // ---------------- Dashboard ----------------
  async function Dashboard() {
    page(head("Dashboard", "Savdo va buyurtmalar ko'rsatkichlari") + loading());
    let s;
    try { s = await api.get("/api/admin/stats?days=" + state.days); } catch (e) { return page(head("Dashboard") + `<div class="card empty">${esc(e.message)}</div>`); }
    if (state.page !== "dashboard") return;
    state.newCount = s.new_orders; renderNav();
    const delta = (a, b) => { if (!b) return a ? `<div class="delta up">yangi <span>oldingi davrga nisbatan</span></div>` : `<div class="delta"><span>oldingi davr: 0</span></div>`; const d = Math.round(((a - b) / b) * 100); return `<div class="delta ${d >= 0 ? "up" : "down"}">${d >= 0 ? "▲" : "▼"} ${Math.abs(d)}% <span>oldingi ${s.days} kunga nisbatan</span></div>`; };
    const totalStatus = Object.values(s.by_status).reduce((a, b) => a + b, 0) || 1;
    const maxTop = Math.max(1, ...s.top_products.map((t) => t.sum));
    const el = page(head("Dashboard", `Oxirgi ${s.days} kun`, `<div class="seg" id="days">${[7, 30, 90].map((d) => `<button class="${state.days === d ? "active" : ""}" data-d="${d}">${d} kun</button>`).join("")}</div>`) + `
      <div class="kpis">
        <div class="card kpi hero"><small>Davr savdosi</small><b>${money(s.period.sum)}</b>${delta(s.period.sum, s.previous.sum)}</div>
        <div class="card kpi"><small>Buyurtmalar</small><b>${fmt(s.period.orders)}</b>${delta(s.period.orders, s.previous.orders)}</div>
        <div class="card kpi"><small>O'rtacha chek</small><b>${money(s.avg_check)}</b><div class="delta"><span>Bugun: ${money(s.today.sum)} · ${s.today.orders} ta</span></div></div>
        <div class="card kpi"><small>Mijozlar</small><b>${fmt(s.clients)}</b><div class="delta up">+${s.new_clients} <span>shu davrda yangi</span></div></div>
      </div>
      <div class="dash">
        <div class="card card-pad"><div class="card-title">Kunlik savdo <small>${s.active_orders} ta faol buyurtma</small></div><div class="fig" id="chart"><svg></svg><div class="tip"></div></div></div>
        <div class="card card-pad"><div class="card-title">Holatlar bo'yicha</div><div class="bars">${FLOW.concat("cancelled").map((k) => `
          <div class="brow"><span class="bt">${badge(k)}</span><span class="bv">${s.by_status[k] || 0}</span><div class="bb"><i style="width:${((s.by_status[k] || 0) / totalStatus) * 100}%;background:${{ new: "#F5A524", production: "#3B82F6", ready: "#12A150", delivering: "#7C5CFA", done: "#1C6B3E", cancelled: "#E5484D" }[k]}"></i></div></div>`).join("")}</div></div>
        <div class="card card-pad"><div class="card-title">Top mahsulotlar</div>${s.top_products.length ? `<div class="bars">${s.top_products.map((t) => `
          <div class="brow"><span class="bt">${esc(t.name)} <span class="muted sm">· ${num(t.qty)} ${esc(t.unit)}</span></span><span class="bv">${short(t.sum)}</span><div class="bb"><i style="width:${(t.sum / maxTop) * 100}%"></i></div></div>`).join("")}</div>` : `<div class="empty">Hali savdo yo'q</div>`}</div>
        <div class="card" id="latest"><div class="card-pad card-title" style="margin:0">Oxirgi buyurtmalar <a href="#orders" class="sm">Hammasi →</a></div><div class="spin"></div></div>
      </div>`);
    el.querySelectorAll("[data-d]").forEach((b) => (b.onclick = () => { state.days = +b.dataset.d; Dashboard(); }));
    drawChart(document.getElementById("chart"), s.series);
    try {
      const r = await api.get("/api/admin/orders?limit=6");
      const box = document.getElementById("latest");
      if (box) box.innerHTML = `<div class="card-pad card-title" style="margin:0">Oxirgi buyurtmalar <a href="#orders" class="sm">Hammasi →</a></div>` + (r.items.length ? `<table class="rtable"><tbody>${r.items.map((o) => `
        <tr class="click" data-order="${o.id}"><td><b>#${o.id}</b> <span class="muted sm">${ago(o.created_at)}</span><div class="sm">${esc(o.user && o.user.full_name)}</div></td><td class="num">${badge(o.status)}<div class="strong" style="margin-top:4px">${money(o.total)}</div></td></tr>`).join("")}</tbody></table>` : `<div class="empty">Buyurtmalar yo'q</div>`);
    } catch (e) {}
  }

  function drawChart(box, series) {
    const svg = box.querySelector("svg"), tip = box.querySelector(".tip");
    const draw = () => {
      const W = box.clientWidth, H = box.clientHeight;
      if (!W) return;
      const pad = { l: W < 520 ? 8 : 52, r: 8, t: 10, b: 26 };
      const max = Math.max(1, ...series.map((d) => d.sum));
      const step = Math.pow(10, Math.floor(Math.log10(max)));
      const top = Math.ceil(max / step) * step;
      const iw = W - pad.l - pad.r, ih = H - pad.t - pad.b;
      const bw = iw / series.length;
      const y = (v) => pad.t + ih - (v / top) * ih;
      let g = "";
      for (let i = 0; i <= 4; i++) {
        const v = (top / 4) * i, yy = y(v);
        g += `<line x1="${pad.l}" x2="${W - pad.r}" y1="${yy}" y2="${yy}" stroke="#E3E9E6" stroke-dasharray="${i ? "3 4" : ""}"/>`;
        if (W >= 520) g += `<text x="${pad.l - 8}" y="${yy + 4}" text-anchor="end" font-size="11" fill="#6B7A72">${short(v)}</text>`;
      }
      const every = Math.ceil(series.length / (W < 520 ? 5 : 10));
      series.forEach((d, i) => {
        const x = pad.l + i * bw, h = pad.t + ih - y(d.sum), w = Math.max(2, bw * 0.62);
        g += `<rect x="${x + (bw - w) / 2}" y="${y(d.sum)}" width="${w}" height="${Math.max(0, h)}" rx="${Math.min(4, w / 2)}" fill="${d.sum ? "#12A150" : "#E3E9E6"}"/>`;
        g += `<rect x="${x}" y="${pad.t}" width="${bw}" height="${ih}" fill="transparent" data-i="${i}"/>`;
        if (i % every === 0) { const dt = new Date(d.date); g += `<text x="${x + bw / 2}" y="${H - 6}" text-anchor="middle" font-size="11" fill="#6B7A72">${p2(dt.getDate())}.${p2(dt.getMonth() + 1)}</text>`; }
      });
      svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
      svg.innerHTML = g;
      svg.querySelectorAll("[data-i]").forEach((r) => {
        r.onmouseenter = () => { const d = series[+r.dataset.i]; const dt = new Date(d.date); tip.innerHTML = `${p2(dt.getDate())}.${p2(dt.getMonth() + 1)} · ${d.orders} ta<b>${money(d.sum)}</b>`; tip.style.left = Math.min(W - 70, Math.max(70, +r.getAttribute("x") + bw / 2)) + "px"; tip.style.top = y(d.sum) + "px"; tip.style.opacity = 1; };
        r.onmouseleave = () => (tip.style.opacity = 0);
      });
    };
    const ro = new ResizeObserver(draw); ro.observe(box);
  }

  // ---------------- Orders ----------------
  async function Orders() {
    const o = state.orders;
    const actions = `<button class="btn ghost" id="csv">${I.dl} Excel (CSV)</button><button class="btn ghost" id="rf">${I.refresh}</button>`;
    if (!document.getElementById("olist")) {
      page(head("Buyurtmalar", "Barcha buyurtmalarni boshqarish", actions) + `
        <div style="display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin-bottom:14px">
          <div class="tabs" id="otabs"></div>
          <div class="search" style="margin-left:auto;width:min(320px,100%)">${I.search}<input class="input" id="oq" placeholder="Ism, telefon yoki #raqam" value="${esc(o.q)}"></div>
        </div><div class="card" id="olist">${loading()}</div>`);
      let t;
      document.getElementById("oq").oninput = (e) => { clearTimeout(t); t = setTimeout(() => { o.q = e.target.value; o.page = 1; Orders(); }, 300); };
      document.getElementById("rf").onclick = () => Orders();
      document.getElementById("csv").onclick = exportCsv;
    }
    let r;
    try { r = await api.get(`/api/admin/orders?status=${encodeURIComponent(o.status)}&q=${encodeURIComponent(o.q)}&page=${o.page}&limit=25`); }
    catch (e) { document.getElementById("olist").innerHTML = `<div class="empty">${esc(e.message)}</div>`; return; }
    if (state.page !== "orders") return;
    state.newCount = r.counts.new || 0; renderNav();
    const tabs = [["active", "Faol"], ["new", "Yangi"], ["production", "Ishlab chiq."], ["ready", "Tayyor"], ["delivering", "Yo'lda"], ["done", "Yetkazilgan"], ["cancelled", "Bekor"], ["", "Hammasi"]];
    const all = Object.entries(r.counts).filter(([k]) => k !== "active").reduce((a, [, v]) => a + v, 0);
    document.getElementById("otabs").innerHTML = tabs.map(([k, l]) => `<button class="tab ${o.status === k ? "active" : ""}" data-st="${k}">${l}<span class="n">${k === "" ? all : r.counts[k] || 0}</span></button>`).join("");
    document.querySelectorAll("#otabs [data-st]").forEach((b) => (b.onclick = () => { o.status = b.dataset.st; o.page = 1; Orders(); }));
    const pages = Math.max(1, Math.ceil(r.total / r.limit));
    document.getElementById("olist").innerHTML = r.items.length ? `<div class="table-wrap"><table class="rtable">
      <thead><tr><th>#</th><th>Mijoz</th><th>Mahsulotlar</th><th>Holat</th><th>Qabul</th><th class="num">Summa</th></tr></thead>
      <tbody>${r.items.map((x) => `<tr class="click" data-order="${x.id}">
        <td><b>#${x.id}</b><div class="muted sm nowrap">${fdate(x.created_at)}</div></td>
        <td><div class="strong">${esc(x.user && x.user.full_name)}</div><div class="muted sm">${esc(x.user && x.user.phone)}${x.user && x.user.company_name ? " · " + esc(x.user.company_name) : ""}</div></td>
        <td class="hide-m sm">${x.items.map((i) => `${esc(i.name)} <span class="muted">× ${num(i.qty)} ${esc(i.unit)}</span>`).join("<br>")}</td>
        <td>${badge(x.status)}${x.assigned_name ? `<div class="muted sm" style="margin-top:4px">👨‍💼 ${esc(x.assigned_name)}</div>` : ""}</td>
        <td class="hide-m sm">${x.delivery_type === "pickup" ? "🏭 Olib ketish" : "🚚 Yetkazish"}<div class="muted">${esc(x.payment_label)}</div></td>
        <td class="num strong">${money(x.total)}</td></tr>`).join("")}</tbody></table></div>
      <div class="pager"><span>Jami: ${r.total} ta</span><div style="display:flex;gap:6px;align-items:center">
        <button class="btn ghost sm" id="pp" ${o.page <= 1 ? "disabled" : ""}>‹</button><span>${o.page} / ${pages}</span><button class="btn ghost sm" id="pn" ${o.page >= pages ? "disabled" : ""}>›</button></div></div>`
      : `<div class="empty"><div class="e-ico">📭</div>Buyurtmalar topilmadi</div>`;
    const pp = document.getElementById("pp"), pn = document.getElementById("pn");
    if (pp) pp.onclick = () => { o.page--; Orders(); };
    if (pn) pn.onclick = () => { o.page++; Orders(); };
  }

  async function exportCsv() {
    if (DEMO) return toast("Demo rejimda yuklab olish o'chirilgan");
    try {
      const o = state.orders;
      const r = await http("GET", `/api/admin/orders.csv?status=${encodeURIComponent(o.status)}&q=${encodeURIComponent(o.q)}`, null, true);
      const blob = await r.blob();
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob); a.download = `buyurtmalar-${new Date().toISOString().slice(0, 10)}.csv`;
      document.body.appendChild(a); a.click(); a.remove();
    } catch (e) { toast(e.message, true); }
  }

  document.addEventListener("click", (e) => {
    const r = e.target.closest("[data-order]");
    if (r) openOrder(+r.dataset.order);
  });

  async function openOrder(id) {
    openDrawer(`Buyurtma #${id}`, loading());
    let o;
    try { o = await api.get(`/api/admin/orders/${id}`); } catch (e) { return toast(e.message, true); }
    const u = o.user || {};
    const flow = o.delivery_type === "pickup" ? FLOW.filter((s) => s !== "delivering") : FLOW;
    const idx = flow.indexOf(o.status);
    const steps = o.status === "cancelled" ? `<div class="badge st-cancelled">Buyurtma bekor qilingan</div>` :
      `<div class="stepper">${flow.map((s, i) => `${i ? `<div class="ln ${i <= idx ? "on" : ""}"></div>` : ""}<div class="dot ${i <= idx ? "on" : ""}">${i <= idx ? I.check : ""}</div>`).join("")}</div>
       <div class="step-labels">${flow.map((s) => `<span>${STATUS[s].split(" ")[0]}</span>`).join("")}</div>`;
    const next = o.status === "done" || o.status === "cancelled" ? [] : flow.slice(idx + 1, idx + 3);
    const body = `
      <div class="card card-pad"><div class="card-title">Holat ${badge(o.status)}</div>${steps}
        ${next.length || o.status !== "cancelled" && o.status !== "done" ? `<div class="st-actions" style="margin-top:12px">${next.map((s) => `<button class="btn sm" data-set="${s}">→ ${STATUS[s]}</button>`).join("")}${o.status !== "cancelled" && o.status !== "done" ? `<button class="btn sm danger" data-set="cancelled">Bekor qilish</button>` : ""}</div>` : ""}
        <p class="muted sm" style="margin:10px 0 0">${o.assigned_name ? `👨‍💼 Mas'ul: <b>${esc(o.assigned_name)}</b>${o.taken_at ? ` · ${fdate(o.taken_at)}` : ""}<br>` : ""}Holat o'zgarganda mijozga Telegram'da avtomatik xabar boradi.</p></div>
      <div class="card card-pad"><div class="card-title">Mijoz</div><dl class="kv">
        <dt>Ism</dt><dd>${esc(u.full_name)}</dd>
        <dt>Telefon</dt><dd><a href="tel:${esc(u.phone)}">${esc(u.phone)}</a></dd>
        ${u.username ? `<dt>Telegram</dt><dd><a href="https://t.me/${esc(u.username)}" target="_blank" rel="noopener">@${esc(u.username)}</a></dd>` : ""}
        ${u.company_name ? `<dt>Do'kon</dt><dd>${esc(u.company_name)}${u.inn ? ` · STIR ${esc(u.inn)}` : ""}</dd>` : ""}
        <dt>Qabul qilish</dt><dd>${o.delivery_type === "pickup" ? "🏭 Sexdan olib ketadi" : "🚚 " + esc(o.address || "Lokatsiya bo'yicha")}${o.lat != null ? ` · <a href="https://maps.google.com/?q=${o.lat},${o.lon}" target="_blank" rel="noopener">Xaritada ochish</a>` : ""}</dd>
        <dt>To'lov</dt><dd>${esc(o.payment_label)}</dd>
        <dt>Sana</dt><dd>${fdate(o.created_at)}</dd>
        ${o.comment ? `<dt>Izoh</dt><dd>${esc(o.comment)}</dd>` : ""}
      </dl></div>
      <div class="card card-pad"><div class="card-title">Mahsulotlar</div><div class="items">${o.items.map((i) => `
        <div class="item"><div><div class="strong">${esc(i.name)}</div><div class="muted">${["Eni", "Qalinlik", "Kod", "Rang"].filter((k) => (i.options || {})[k]).map((k) => esc(k === "Kod" ? "kod " + i.options[k] : k === "Qalinlik" ? "qalinlik " + i.options[k] : i.options[k])).join(" · ")}${Object.keys(i.options || {}).length ? " · " : ""}${num(i.qty)} ${esc(i.unit)}${i.unit_price ? ` × ${money(i.unit_price)}` : " · narx kelishiladi"}</div></div>
        <div class="num"><div class="strong">${money(i.total)}</div>${i.discount ? `<div class="muted">−${money(i.discount)}</div>` : ""}</div></div>`).join("")}</div>
        <div style="margin-top:10px">
          <div class="sumrow muted"><span>Mahsulotlar</span><span>${money(o.subtotal)}</span></div>
          ${o.discount ? `<div class="sumrow" style="color:var(--brand-600)"><span>Ulgurji chegirma</span><span>−${money(o.discount)}</span></div>` : ""}
          <div class="sumrow muted"><span>Yetkazib berish</span><span>${money(o.delivery_fee)}</span></div>
          <div class="sumrow total"><span>Jami</span><span>${money(o.total)}</span></div>
        </div></div>
      <div class="card card-pad stack"><div class="card-title" style="margin:0">Admin uchun</div>
        <div class="field"><label>Yetkazib berish narxi (so'm)</label><input class="input" id="dfee" type="number" min="0" value="${o.delivery_fee || 0}"></div>
        <div class="field"><label>Ichki izoh (mijoz ko'rmaydi)</label><textarea class="textarea" id="anote" placeholder="Masalan: Toshkentga 15-dekabr yuboriladi">${esc(o.admin_note || "")}</textarea></div>
        <button class="btn" id="osave">Saqlash</button></div>`;
    openDrawer(`Buyurtma #${o.id}`, body, null, (d) => {
      d.querySelectorAll("[data-set]").forEach((b) => (b.onclick = async () => {
        if (b.dataset.set === "cancelled" && !window.confirm("Buyurtmani bekor qilasizmi?")) return;
        b.disabled = true;
        try { await api.post(`/api/admin/orders/${o.id}/status`, { status: b.dataset.set }); toast("Holat yangilandi — mijozga xabar yuborildi"); openOrder(o.id); refreshCurrent(); }
        catch (e) { toast(e.message, true); b.disabled = false; }
      }));
      d.querySelector("#osave").onclick = async () => {
        try { await api.patch(`/api/admin/orders/${o.id}`, { delivery_fee: parseInt(d.querySelector("#dfee").value, 10) || 0, admin_note: d.querySelector("#anote").value }); toast("✓ Saqlandi"); openOrder(o.id); refreshCurrent(); }
        catch (e) { toast(e.message, true); }
      };
    });
  }
  function refreshCurrent() { if (state.page === "orders") Orders(); else if (state.page === "dashboard") Dashboard(); }

  // ---------------- Products ----------------
  const UNITS = ["kg", "rulon", "dona", "metr"];
  async function loadCatalog() { state.catalog = await api.get("/api/admin/products"); return state.catalog; }
  const thumb = (p, cat) => `<div class="thumb">${p.image_url ? `<img src="${esc(p.image_url)}" alt="" loading="lazy">` : esc((cat && cat.icon) || "📦")}</div>`;

  async function Products() {
    page(head("Mahsulotlar", "Katalog, narxlar va variantlar", `<button class="btn" id="np">${I.plus} Yangi mahsulot</button>`) + `
      <div style="display:flex;gap:12px;flex-wrap:wrap;margin-bottom:14px"><div class="tabs" id="pcats"></div>
      <div class="search" style="margin-left:auto;width:min(280px,100%)">${I.search}<input class="input" id="pq" placeholder="Qidirish..."></div></div>
      <div class="card" id="plist">${loading()}</div>`);
    document.getElementById("np").onclick = () => productForm(null);
    try { await loadCatalog(); } catch (e) { return toast(e.message, true); }
    if (state.page !== "products") return;
    let cat = 0, q = "";
    const cats = state.catalog.categories;
    const draw = () => {
      const P = state.catalog.products.filter((p) => (!cat || p.category_id === cat) && (!q || p.name.toLowerCase().includes(q)));
      document.getElementById("pcats").innerHTML = `<button class="tab ${!cat ? "active" : ""}" data-c="0">Hammasi<span class="n">${state.catalog.products.length}</span></button>` +
        cats.map((c) => `<button class="tab ${cat === c.id ? "active" : ""}" data-c="${c.id}">${esc(c.icon)} ${esc(c.name)}<span class="n">${state.catalog.products.filter((p) => p.category_id === c.id).length}</span></button>`).join("");
      document.querySelectorAll("#pcats [data-c]").forEach((b) => (b.onclick = () => { cat = +b.dataset.c; draw(); }));
      document.getElementById("plist").innerHTML = P.length ? `<div class="table-wrap"><table class="rtable"><thead><tr><th>Mahsulot</th><th>Kategoriya</th><th class="num">Narx</th><th class="num">Min.</th><th>Ulgurji</th><th>Holat</th></tr></thead><tbody>
        ${P.map((p) => { const c = cats.find((x) => x.id === p.category_id); return `<tr class="click" data-pid="${p.id}">
          <td class="full"><div class="pcell">${thumb(p, c)}<div><div class="strong">${esc(p.name)} ${p.is_popular ? "🔥" : ""}</div><div class="muted sm">${[...(p.code_options || []).length ? [`${p.code_options.length} kod`] : [], ...p.thickness_options, ...p.width_options, ...p.color_options].slice(0, 4).map(esc).join(" · ")}</div></div></div></td>
          <td class="hide-m">${c ? esc(c.icon + " " + c.name) : "—"}</td>
          <td class="num strong">${(() => { const vs = Object.values(p.variant_prices || {}).filter(Boolean); const mn = vs.length ? Math.min(...vs) : p.price; return mn ? `${vs.length ? "" : ""}${money(mn)}${vs.length ? '<span class="muted sm"> dan</span>' : ""}<span class="muted sm"> / ${esc(p.unit)}</span>${vs.length ? `<div class="muted sm">${vs.length} ta narx</div>` : ""}` : `<span class="muted">Kelishiladi</span>`; })()}</td>
          <td class="num hide-m">${num(p.min_qty)} ${esc(p.unit)}</td>
          <td class="hide-m sm">${p.wholesale_discount && p.wholesale_qty ? `−${p.wholesale_discount}% · ${num(p.wholesale_qty)}+ ${esc(p.unit)}` : "—"}</td>
          <td>${p.is_active ? `<span class="badge on">Sotuvda</span>` : `<span class="badge off">Yashirin</span>`}</td></tr>`; }).join("")}</tbody></table></div>`
        : `<div class="empty"><div class="e-ico">📦</div>Mahsulot topilmadi</div>`;
      document.querySelectorAll("[data-pid]").forEach((r) => (r.onclick = () => productForm(state.catalog.products.find((p) => p.id === +r.dataset.pid))));
    };
    document.getElementById("pq").oninput = (e) => { q = e.target.value.toLowerCase().trim(); draw(); };
    draw();
  }

  function tagInput(el, values, onChange) {
    const vals = [...values];
    const render = () => {
      if (onChange) setTimeout(() => onChange([...vals]), 0);
      el.innerHTML = vals.map((v, i) => `<span>${esc(v)}<button type="button" data-rm="${i}" aria-label="O'chirish">×</button></span>`).join("") + `<input placeholder="${vals.length ? "" : "Yozing va Enter bosing"}">`;
      const inp = el.querySelector("input");
      const add = () => { inp.value.split(",").map((x) => x.trim()).filter(Boolean).forEach((x) => { if (!vals.includes(x)) vals.push(x); }); render(); el.querySelector("input").focus(); };
      inp.onkeydown = (e) => { if (e.key === "Enter" || e.key === ",") { e.preventDefault(); if (inp.value.trim()) add(); } else if (e.key === "Backspace" && !inp.value && vals.length) { vals.pop(); render(); el.querySelector("input").focus(); } };
      inp.onblur = () => { if (inp.value.trim()) add(); };
      el.querySelectorAll("[data-rm]").forEach((b) => (b.onclick = () => { vals.splice(+b.dataset.rm, 1); render(); }));
    };
    el.onclick = (e) => { if (e.target === el) el.querySelector("input").focus(); };
    render();
    return () => { const inp = el.querySelector("input"); if (inp && inp.value.trim()) inp.value.split(",").map((x) => x.trim()).filter(Boolean).forEach((x) => !vals.includes(x) && vals.push(x)); return vals; };
  }

  function compressImage(file) {
    return new Promise((resolve, reject) => {
      const img = new Image();
      img.onload = () => {
        const max = 1200, k = Math.min(1, max / Math.max(img.width, img.height));
        const c = document.createElement("canvas"); c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
        const ctx = c.getContext("2d"); ctx.fillStyle = "#fff"; ctx.fillRect(0, 0, c.width, c.height); ctx.drawImage(img, 0, 0, c.width, c.height);
        URL.revokeObjectURL(img.src);
        resolve(c.toDataURL("image/jpeg", 0.85));
      };
      img.onerror = () => reject(new Error("Rasmni o'qib bo'lmadi"));
      img.src = URL.createObjectURL(file);
    });
  }

  function productForm(p) {
    const cats = state.catalog.categories;
    if (!cats.length) { toast("Avval kategoriya qo'shing", true); location.hash = "categories"; return; }
    const isNew = !p;
    p = p || { category_id: cats[0].id, name: "", description: "", image_url: "", unit: "kg", price: "", min_qty: 1, code_options: [], thickness_options: [], width_options: [], color_options: [], wholesale_qty: "", wholesale_discount: 0, is_popular: false, is_active: true, sort: 0 };
    let image = p.image_url || "";
    const body = `
      <div class="card card-pad stack">
        <div class="upload"><div class="prev" id="prev">${image ? `<img src="${esc(image)}" alt="">` : I.img}</div>
          <div class="ub"><label class="btn ghost sm" style="cursor:pointer">${I.img} Rasm yuklash<input type="file" accept="image/*" id="file" hidden></label>
          ${image ? `<button class="btn ghost sm" id="rmimg" type="button">Rasmni olib tashlash</button>` : ""}<span class="muted sm">JPG yoki PNG. Avtomatik siqiladi.</span></div></div>
        <div class="field"><label>Nomi *</label><input class="input" id="f_name" value="${esc(p.name)}" placeholder="Masalan: Mayka paket"></div>
        <div class="grid2">
          <div class="field"><label>Kategoriya</label><select class="select" id="f_cat">${cats.map((c) => `<option value="${c.id}" ${c.id === p.category_id ? "selected" : ""}>${esc(c.icon)} ${esc(c.name)}</option>`).join("")}</select></div>
          <div class="field"><label>O'lchov birligi</label><select class="select" id="f_unit">${UNITS.map((u) => `<option ${u === p.unit ? "selected" : ""}>${u}</option>`).join("")}</select></div>
        </div>
        <div class="grid2">
          <div class="field"><label>Narx, so'm (1 birlik)</label><input class="input" id="f_price" type="number" min="0" value="${esc(p.price)}"><span class="help">0 — "Narx kelishiladi" (operator aytadi)</span></div>
          <div class="field"><label>Minimal miqdor</label><input class="input" id="f_min" type="number" min="0" step="any" value="${esc(p.min_qty)}"></div>
        </div>
        <div class="field"><label>Tavsif</label><textarea class="textarea" id="f_desc" placeholder="Mahsulot haqida qisqacha">${esc(p.description)}</textarea></div>
      </div>
      <div class="card card-pad stack"><div class="card-title" style="margin:0">Variantlar <small>Mijoz shulardan tanlaydi</small></div>
        <div class="field"><label>Kod (turi)</label><div class="tags" id="t_code"></div><span class="help">Masalan: 01, 03, 04 … 09</span></div>
        <div class="field"><label>Qalinlik</label><div class="tags" id="t_th"></div></div>
        <div class="field"><label>O'lcham / eni</label><div class="tags" id="t_w"></div></div>
        <div class="field"><label>Rang</label><div class="tags" id="t_c"></div></div>
      </div>
      <div class="card card-pad stack">
        <div class="card-title" style="margin:0">Narxlar jadvali <small>1 ${esc(p.unit || "rulon")} narxi, so'm</small></div>
        <p class="muted sm" style="margin:0">Razmer va qalinlik bo'yicha narx. Bo'sh katak — yuqoridagi umumiy narx ishlatiladi (0 bo'lsa «kelishiladi»).</p>
        <div class="table-wrap" id="pgrid"></div>
        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap"><input class="input" id="fillv" type="number" min="0" placeholder="Hammasiga bir xil narx" style="max-width:220px"><button class="btn ghost sm" type="button" id="fillb">Barchasiga qo'yish</button></div>
      </div>
      <div class="card card-pad stack"><div class="card-title" style="margin:0">Ulgurji chegirma</div>
        <div class="grid2">
          <div class="field"><label>Shu miqdordan boshlab</label><input class="input" id="f_wq" type="number" min="0" step="any" value="${esc(p.wholesale_qty ?? "")}" placeholder="Masalan: 100"></div>
          <div class="field"><label>Chegirma, %</label><input class="input" id="f_wd" type="number" min="0" max="90" value="${esc(p.wholesale_discount)}"></div>
        </div>
      </div>
      <div class="card card-pad stack">
        <label class="switch"><input type="checkbox" id="f_act" ${p.is_active ? "checked" : ""}><i></i>Sotuvda (mijozlarga ko'rinadi)</label>
        <label class="switch"><input type="checkbox" id="f_pop" ${p.is_popular ? "checked" : ""}><i></i>🔥 "Ommabop" bo'limida ko'rsatish</label>
        <div class="field"><label>Tartib raqami</label><input class="input" id="f_sort" type="number" value="${esc(p.sort || 0)}" style="max-width:140px"><span class="help">Kichik raqam katalogda yuqorida turadi</span></div>
      </div>`;
    const foot = `${isNew ? "" : `<button class="btn danger" id="pdel">${I.trash}</button>`}<button class="btn ghost" data-x style="margin-left:auto">Bekor</button><button class="btn" id="psave">Saqlash</button>`;
    openDrawer(isNew ? "Yangi mahsulot" : "Mahsulotni tahrirlash", body, foot, (d) => {
      const prices = { ...(p.variant_prices || {}) };
      let sizes = [...(p.width_options || [])], thicks = [...(p.thickness_options || [])];
      const grid = d.querySelector("#pgrid");
      const readGrid = () => grid.querySelectorAll("[data-vk]").forEach((i) => { const v = parseInt(i.value, 10); if (v > 0) prices[i.dataset.vk] = v; else delete prices[i.dataset.vk]; });
      const drawGrid = () => {
        readGrid();
        const rs = sizes.length ? sizes : [""], cs = thicks.length ? thicks : [""];
        if (!sizes.length && !thicks.length) { grid.innerHTML = `<p class="muted sm">Avval razmer yoki qalinlik qo'shing.</p>`; return; }
        grid.innerHTML = `<table style="min-width:${120 + cs.length * 110}px"><thead><tr><th>Razmer \\ Qalinlik</th>${cs.map((c) => `<th class="num">${esc(c || "—")}</th>`).join("")}</tr></thead><tbody>${rs.map((r) => `<tr><td class="strong nowrap">${esc(r || "—")}</td>${cs.map((c) => { const k = `${r}|${c}`; return `<td><input class="input" style="height:36px;min-width:96px;text-align:right" type="number" min="0" step="1000" data-vk="${esc(k)}" value="${prices[k] || ""}" placeholder="${p.price || ""}"></td>`; }).join("")}</tr>`).join("")}</tbody></table>`;
      };
      const cd = tagInput(d.querySelector("#t_code"), p.code_options || []);
      const th = tagInput(d.querySelector("#t_th"), p.thickness_options, (v) => { thicks = v; drawGrid(); }), wd = tagInput(d.querySelector("#t_w"), p.width_options, (v) => { sizes = v; drawGrid(); }), co = tagInput(d.querySelector("#t_c"), p.color_options);
      drawGrid();
      d.querySelector("#fillb").onclick = () => { const v = parseInt(d.querySelector("#fillv").value, 10); if (!(v > 0)) return toast("Narxni kiriting", true); grid.querySelectorAll("[data-vk]").forEach((i) => (i.value = v)); };
      d.querySelector("#file").onchange = async (e) => {
        const f = e.target.files[0]; if (!f) return;
        const prev = d.querySelector("#prev"); prev.innerHTML = `<div class="spin" style="margin:0"></div>`;
        try { const data = await compressImage(f); const r = await api.post("/api/admin/upload", { data }); image = r.url; prev.innerHTML = `<img src="${esc(DEMO ? data : image)}" alt="">`; if (DEMO) image = data; }
        catch (err) { toast(err.message, true); prev.innerHTML = image ? `<img src="${esc(image)}" alt="">` : I.img; }
      };
      const rm = d.querySelector("#rmimg"); if (rm) rm.onclick = () => { image = ""; d.querySelector("#prev").innerHTML = I.img; rm.remove(); };
      d.querySelector("#psave").onclick = async () => {
        const v = (id) => d.querySelector(id).value.trim();
        const body = { category_id: +v("#f_cat"), name: v("#f_name"), description: v("#f_desc"), image_url: image || null, unit: v("#f_unit"),
          price: parseInt(v("#f_price"), 10), min_qty: parseFloat(v("#f_min")) || 0, code_options: cd(), thickness_options: th(), variant_prices: (readGrid(), Object.fromEntries(Object.entries(prices).filter(([k]) => { const [r, c] = k.split("|"); return (!r || wd().includes(r)) && (!c || th().includes(c)); }))), width_options: wd(), color_options: co(),
          wholesale_qty: v("#f_wq") ? parseFloat(v("#f_wq")) : null, wholesale_discount: parseInt(v("#f_wd"), 10) || 0,
          is_active: d.querySelector("#f_act").checked, is_popular: d.querySelector("#f_pop").checked, sort: parseInt(v("#f_sort"), 10) || 0 };
        if (body.name.length < 2) return toast("Mahsulot nomini kiriting", true);
        if (isNaN(body.price)) return toast("Narxni kiriting", true);
        try { isNew ? await api.post("/api/admin/products", body) : await api.put(`/api/admin/products/${p.id}`, body); toast("✓ Saqlandi"); closeDrawer(); Products(); }
        catch (e) { toast(e.message, true); }
      };
      const del = d.querySelector("#pdel");
      if (del) del.onclick = async () => {
        if (!window.confirm(`«${p.name}» o'chirilsinmi?\nBuyurtmalarda ishlatilgan bo'lsa — yashiriladi.`)) return;
        try { const r = await api.del(`/api/admin/products/${p.id}`); toast(r.hidden ? "Mahsulot yashirildi (buyurtmalar tarixida bor)" : "O'chirildi"); closeDrawer(); Products(); }
        catch (e) { toast(e.message, true); }
      };
    });
  }

  // ---------------- Categories ----------------
  async function Categories() {
    page(head("Kategoriyalar", "Katalog bo'limlari va ularning tartibi") + `<div class="card" id="clist">${loading()}</div>
      <div class="card card-pad" style="margin-top:14px"><div class="card-title">Yangi kategoriya</div>
      <div style="display:flex;gap:10px;flex-wrap:wrap"><input class="input emoji-in" id="nc_i" value="📦" maxlength="4" aria-label="Belgi"><input class="input" id="nc_n" placeholder="Masalan: Shrink plyonka" style="flex:1;min-width:180px"><button class="btn" id="nc_b">${I.plus} Qo'shish</button></div></div>`);
    document.getElementById("nc_b").onclick = async () => {
      const name = document.getElementById("nc_n").value.trim();
      if (name.length < 2) return toast("Nomini kiriting", true);
      try { await api.post("/api/admin/categories", { name, icon: document.getElementById("nc_i").value || "📦", sort: (state.catalog ? state.catalog.categories.length : 0) }); toast("✓ Qo'shildi"); Categories(); }
      catch (e) { toast(e.message, true); }
    };
    try { await loadCatalog(); } catch (e) { return toast(e.message, true); }
    if (state.page !== "categories") return;
    const { categories: cats, products } = state.catalog;
    document.getElementById("clist").innerHTML = cats.length ? cats.map((c) => `<div class="list-row" data-cid="${c.id}">
      <input class="input emoji-in" value="${esc(c.icon)}" maxlength="4" data-f="icon" aria-label="Belgi">
      <input class="input" value="${esc(c.name)}" data-f="name" style="flex:1" aria-label="Nomi">
      <input class="input" type="number" value="${c.sort}" data-f="sort" style="width:76px" aria-label="Tartib" title="Tartib">
      <span class="muted sm nowrap hide-m">${products.filter((p) => p.category_id === c.id).length} ta</span>
      <button class="btn ghost sm" data-save>Saqlash</button><button class="icon-btn" data-del aria-label="O'chirish">${I.trash}</button></div>`).join("")
      : `<div class="empty">Kategoriya yo'q</div>`;
    document.querySelectorAll("[data-cid]").forEach((row) => {
      const id = +row.dataset.cid, g = (f) => row.querySelector(`[data-f="${f}"]`).value;
      row.querySelector("[data-save]").onclick = async () => { try { await api.put(`/api/admin/categories/${id}`, { name: g("name").trim(), icon: g("icon") || "📦", sort: parseInt(g("sort"), 10) || 0 }); toast("✓ Saqlandi"); Categories(); } catch (e) { toast(e.message, true); } };
      row.querySelector("[data-del]").onclick = async () => { if (!window.confirm("Kategoriya o'chirilsinmi?")) return; try { await api.del(`/api/admin/categories/${id}`); toast("O'chirildi"); Categories(); } catch (e) { toast(e.message, true); } };
    });
  }

  // ---------------- Customers ----------------
  async function Customers() {
    const c = state.customers;
    if (!document.getElementById("clist2")) {
      page(head("Mijozlar", "Do'kon egalari — ulgurji mijozlar") + `<div style="display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin-bottom:14px"><div class="tabs" id="ctabs"></div><div class="search" style="margin-left:auto;width:min(340px,100%)">${I.search}<input class="input" id="cq" placeholder="Ism, telefon yoki do'kon" value="${esc(c.q)}"></div></div><div class="card" id="clist2">${loading()}</div>`);
      let t; document.getElementById("cq").oninput = (e) => { clearTimeout(t); t = setTimeout(() => { c.q = e.target.value; c.page = 1; Customers(); }, 300); };
    }
    let r;
    try { r = await api.get(`/api/admin/customers?q=${encodeURIComponent(c.q)}&page=${c.page}&limit=25&status=${c.status}`); } catch (e) { return toast(e.message, true); }
    if (state.page !== "customers") return;
    document.getElementById("ctabs").innerHTML = `<button class="tab ${!c.status ? "active" : ""}" data-cs="">Hammasi</button><button class="tab ${c.status === "pending" ? "active" : ""}" data-cs="pending">Tasdiqlash kutilmoqda<span class="n">${r.pending || 0}</span></button>`;
    document.querySelectorAll("#ctabs [data-cs]").forEach((b) => (b.onclick = () => { c.status = b.dataset.cs; c.page = 1; Customers(); }));
    const pages = Math.max(1, Math.ceil(r.total / r.limit));
    document.getElementById("clist2").innerHTML = r.items.length ? `<div class="table-wrap"><table class="rtable"><thead><tr><th>Mijoz</th><th>Do'kon</th><th class="num">Buyurtmalar</th><th class="num">Jami xarid</th><th>Oxirgi</th><th></th></tr></thead><tbody>
      ${r.items.map((u) => `<tr>
        <td><div class="strong">${esc(u.full_name)}</div><div class="muted sm"><a href="tel:${esc(u.phone)}">${esc(u.phone)}</a>${u.username ? ` · <a href="https://t.me/${esc(u.username)}" target="_blank" rel="noopener">@${esc(u.username)}</a>` : ""}</div></td>
        <td class="hide-m sm">${u.company_name ? `<b>${esc(u.company_name)}</b>` : "—"}${u.address ? `<div class="muted">${esc(u.address)}</div>` : ""}</td>
        <td class="num">${u.orders}</td><td class="num strong">${money(u.spent)}</td>
        <td class="hide-m sm muted nowrap">${u.last_order ? ago(u.last_order) : "—"}</td>
        <td class="num nowrap">${!u.is_approved && !u.is_blocked
          ? `<span class="badge st-new" style="margin-right:6px">Kutilmoqda</span><button class="btn sm" data-appr="${u.id}" data-v="1">Tasdiqlash</button> <button class="btn sm danger" data-appr="${u.id}" data-v="0">Rad etish</button>`
          : `<button class="btn sm ${u.is_blocked ? "" : "ghost"}" data-block="${u.id}" data-v="${u.is_blocked ? 0 : 1}">${u.is_blocked ? "Blokdan chiqarish" : "Bloklash"}</button>`}</td></tr>`).join("")}</tbody></table></div>
      <div class="pager"><span>Jami: ${r.total} ta mijoz</span><div style="display:flex;gap:6px;align-items:center"><button class="btn ghost sm" id="cp" ${c.page <= 1 ? "disabled" : ""}>‹</button><span>${c.page} / ${pages}</span><button class="btn ghost sm" id="cn" ${c.page >= pages ? "disabled" : ""}>›</button></div></div>`
      : `<div class="empty"><div class="e-ico">👥</div>Mijozlar topilmadi</div>`;
    document.querySelectorAll("[data-appr]").forEach((b) => (b.onclick = async () => {
      const v = b.dataset.v === "1";
      if (!v && !window.confirm("Ariza rad etilsinmi? Mijoz buyurtma bera olmaydi.")) return;
      try { await api.patch(`/api/admin/customers/${b.dataset.appr}`, { is_approved: v, ...(v ? {} : { is_blocked: true }) }); toast(v ? "Tasdiqlandi — mijozga xabar yuborildi" : "Rad etildi"); Customers(); } catch (e) { toast(e.message, true); }
    }));
    document.querySelectorAll("[data-block]").forEach((b) => (b.onclick = async () => {
      const v = b.dataset.v === "1";
      if (v && !window.confirm("Mijoz bloklansinmi? U buyurtma bera olmaydi.")) return;
      try { await api.patch(`/api/admin/customers/${b.dataset.block}`, { is_blocked: v }); toast(v ? "Bloklandi" : "Blokdan chiqarildi"); Customers(); } catch (e) { toast(e.message, true); }
    }));
    const cp = document.getElementById("cp"), cn = document.getElementById("cn");
    if (cp) cp.onclick = () => { c.page--; Customers(); };
    if (cn) cn.onclick = () => { c.page++; Customers(); };
  }

  // ---------------- Broadcast ----------------
  function Broadcast() {
    page(head("Xabar yuborish", "Barcha mijozlarga Telegram orqali e'lon") + `<div class="dash">
      <div class="card card-pad stack">
        <div class="field"><label>Xabar matni</label><textarea class="textarea" id="bt" style="min-height:180px" maxlength="3500" placeholder="Masalan: Yangi aksiya! 500 kg dan ortiq issiqxona plyonkasiga −10% chegirma. Taklif 31-dekabrgacha."></textarea><span class="help" id="bc">0 / 3500</span></div>
        <label class="switch"><input type="checkbox" id="bb" checked><i></i>"Do'konni ochish" tugmasini qo'shish</label>
        <button class="btn lg" id="bs">${I.send} Hammaga yuborish</button>
      </div>
      <div class="card card-pad"><div class="card-title">Ko'rinishi</div><div class="preview-msg" id="pv"><b>📢 Palma Plast 777</b>\n\n<span class="muted">Matn shu yerda ko'rinadi</span></div><div class="tg-btn" id="pvb">🛍 Do'konni ochish</div>
        <p class="muted sm">Xabar faqat bloklanmagan, ro'yxatdan o'tgan mijozlarga yuboriladi. Yakunlanganda bot sizga hisobot yuboradi.</p></div></div>`);
    const t = document.getElementById("bt");
    t.oninput = () => { document.getElementById("bc").textContent = `${t.value.length} / 3500`; document.getElementById("pv").innerHTML = `<b>📢 Palma Plast 777</b>\n\n${t.value ? esc(t.value) : '<span class="muted">Matn shu yerda ko\'rinadi</span>'}`; };
    document.getElementById("bb").onchange = (e) => document.getElementById("pvb").classList.toggle("hidden", !e.target.checked);
    document.getElementById("bs").onclick = async () => {
      if (!t.value.trim()) return toast("Matnni yozing", true);
      if (!window.confirm("Xabar barcha mijozlarga yuborilsinmi?")) return;
      try { const r = await api.post("/api/admin/broadcast", { text: t.value.trim(), with_button: document.getElementById("bb").checked }); toast(`📤 ${r.queued} ta mijozga yuborilmoqda`); t.value = ""; t.oninput(); }
      catch (e) { toast(e.message, true); }
    };
  }

  // ---------------- Settings ----------------
  async function Settings() {
    page(head("Sozlamalar", "Do'kon, aloqa va to'lov sozlamalari") + loading());
    let r;
    try { r = await api.get("/api/admin/settings"); } catch (e) { return toast(e.message, true); }
    if (state.page !== "settings") return;
    const s = r.settings, pays = s.payments.split(",");
    const f = (k, label, ph = "", help = "") => `<div class="field"><label for="s_${k}">${label}</label><input class="input" id="s_${k}" data-k="${k}" value="${esc(s[k])}" placeholder="${esc(ph)}">${help ? `<span class="help">${help}</span>` : ""}</div>`;
    const el = page(head("Sozlamalar", "Do'kon, aloqa va to'lov sozlamalari", `<button class="btn" id="ss">${I.check} Saqlash</button>`) + `
      <div class="dash" style="align-items:start">
        <div class="stack">
          <div class="card card-pad stack"><div class="card-title" style="margin:0">Do'kon holati</div>
            <label class="switch"><input type="checkbox" id="s_open" ${s.shop_open === "1" ? "checked" : ""}><i></i>Buyurtmalar qabul qilinmoqda</label>
            <div class="field"><label>Yopiq paytdagi xabar</label><textarea class="textarea" data-k="closed_text" style="min-height:70px">${esc(s.closed_text)}</textarea></div>
            ${f("min_order_sum", "Minimal buyurtma summasi (so'm)", "0", "0 — cheklov yo'q")}
          </div>
          <div class="card card-pad stack"><div class="card-title" style="margin:0">Mini App banneri</div>
            ${f("banner_title", "Sarlavha", "Ulgurji xaridga chegirma")}${f("banner_text", "Matn")}
            ${f("delivery_note", "Yetkazib berish haqida izoh", "", "Rasmiylashtirish sahifasida ko'rinadi")}
            <div class="field"><label>Botdagi xush kelibsiz matni</label><textarea class="textarea" data-k="welcome_text" style="min-height:70px">${esc(s.welcome_text)}</textarea></div>
          </div>
        </div>
        <div class="stack">
          <div class="card card-pad stack"><div class="card-title" style="margin:0">Aloqa</div>
            ${f("support_phone", "Telefon", "+998 90 000 00 00")}${f("support_username", "Telegram username", "openpalma_admin")}
            ${f("working_hours", "Ish vaqti", "Du–Sha, 09:00–18:00")}${f("pickup_address", "Sex manzili (olib ketish uchun)")}
          </div>
          <div class="card card-pad stack"><div class="card-title" style="margin:0">To'lov usullari</div>
            ${Object.entries(r.payments).map(([k, v]) => `<label class="switch"><input type="checkbox" data-pay="${k}" ${pays.includes(k) ? "checked" : ""}><i></i>${esc(v)}</label>`).join("")}
          </div>
          <div class="card card-pad stack"><div class="card-title" style="margin:0">Bildirishnomalar</div>
            ${f("orders_chat_id", "Buyurtmalar guruhi ID si", "-100...", "Botni guruhga qo'shib, guruhda /guruh yozsangiz avtomatik to'ladi. Bo'sh bo'lsa — adminlarga shaxsan.")}
            <label class="switch"><input type="checkbox" id="s_nu" ${s.notify_new_users === "1" ? "checked" : ""}><i></i>Yangi mijoz ro'yxatdan o'tsa xabar berish</label>
            <label class="switch"><input type="checkbox" id="s_ra" ${s.require_approval === "1" ? "checked" : ""}><i></i>Yangi do'konlarni tasdiqlash talab qilinsin</label>
            <div class="grid2">
              ${f("remind_minutes", "Eslatma (daqiqa)", "10", "Yangi buyurtmani hech kim olmasa. 0 — o'chiq")}
              ${f("report_time", "Kunlik hisobot vaqti", "19:00", "Bo'sh — o'chiq")}
            </div>
          </div>
          <div class="card"><div class="card-pad card-title" style="margin:0">Telegram adminlar <small>Botda <code>/admin parol</code> yozib qo'shiladi</small></div>
            ${r.admins.length ? r.admins.map((a) => `<div class="list-row"><div style="flex:1"><div class="strong">${esc(a.name || "Admin")}</div><div class="muted sm">ID ${a.tg_id}${a.username ? " · @" + esc(a.username) : ""}</div></div>${a.fixed ? `<span class="badge off">.env</span>` : `<button class="btn ghost sm" data-rmadmin="${a.tg_id}">Olib tashlash</button>`}</div>`).join("") : `<div class="empty sm">Hali Telegram admin yo'q</div>`}
          </div>
        </div>
      </div>`);
    el.querySelectorAll("[data-rmadmin]").forEach((b) => (b.onclick = async () => { if (!window.confirm("Admin olib tashlansinmi?")) return; try { await api.del(`/api/admin/admins/${b.dataset.rmadmin}`); toast("Olib tashlandi"); Settings(); } catch (e) { toast(e.message, true); } }));
    document.getElementById("ss").onclick = async () => {
      const data = {};
      el.querySelectorAll("[data-k]").forEach((i) => (data[i.dataset.k] = i.value));
      data.shop_open = document.getElementById("s_open").checked ? "1" : "0";
      data.notify_new_users = document.getElementById("s_nu").checked ? "1" : "0";
      data.require_approval = document.getElementById("s_ra").checked ? "1" : "0";
      if (data.report_time && !/^\d{1,2}:\d{2}$/.test(data.report_time.trim())) return toast("Hisobot vaqti 19:00 ko'rinishida bo'lsin", true);
      const ps = [...el.querySelectorAll("[data-pay]")].filter((i) => i.checked).map((i) => i.dataset.pay);
      if (!ps.length) return toast("Kamida bitta to'lov usulini yoqing", true);
      data.payments = ps.join(",");
      try { await api.put("/api/admin/settings", data); toast("✓ Sozlamalar saqlandi"); } catch (e) { toast(e.message, true); }
    };
  }

  // ---------------- Boot ----------------
  async function boot() {
    if (!token && !DEMO) return renderLogin();
    try { await api.get("/api/admin/me"); } catch (e) { return; }
    shell();
    route();
    // Yangi buyurtmalarni har 30 soniyada tekshirish
    clearInterval(window.__poll);
    window.__poll = setInterval(async () => {
      if (document.hidden) return;
      try { const s = await api.get("/api/admin/orders?status=new&limit=1"); if ((s.counts.new || 0) > state.newCount && state.newCount !== null) toast(`🔔 Yangi buyurtma! (#${s.items[0] && s.items[0].id})`); state.newCount = s.counts.new || 0; renderNav(); } catch (e) {}
    }, 30000);
  }

  // ---------------- Demo (preview) ----------------
  const Demo = (() => {
    const cats = [{ id: 1, name: "Oq plyonka", icon: "⚪", sort: 0 }, { id: 2, name: "Ko'k plyonka", icon: "🔵", sort: 1 }, { id: 3, name: "Qora plyonka", icon: "⚫", sort: 2 }];
    let pid = 0;
    const CODES = ["01", "03", "04", "05", "06", "07", "08", "09"];
    const C = { 1: ["Oq polietilen plyonka", "Oq", "/assets/plyonka-oq.jpg"], 2: ["Ko'k polietilen plyonka", "Ko'k", "/assets/plyonka-kok.jpg"], 3: ["Qora polietilen plyonka", "Qora", "/assets/plyonka-qora.jpg"] };
    const P = (c, w, codes, price) => ({ id: ++pid, category_id: c, name: `${C[c][0]} — ${w}`, description: "", image_url: C[c][2], unit: "rulon", price: 0, variant_prices: Object.fromEntries(["01", "03", "04", "05"].map((t, i) => [`${w}|${t}`, price + i * 40000])), min_qty: 1, code_options: [], thickness_options: codes, width_options: [w], color_options: [C[c][1]], wholesale_qty: null, wholesale_discount: 0, is_popular: w === "2 m", is_active: true, sort: pid });
    const prods = [P(1, "150 sm", CODES, 420000), P(1, "2 m", CODES, 520000), P(1, "6 m", CODES, 1450000), P(2, "150 sm", CODES, 440000), P(2, "2 m", CODES, 540000), P(2, "6 m", CODES, 1500000), P(3, "2 m", ["01", "02", ...CODES.slice(1)], 480000)];
    const names = [["Aziz Karimov", "Baraka Market"], ["Dilshod Rahimov", "Agro Fayz MChJ"], ["Nodira Yusupova", null], ["Jasur Tosheva", "Tez Savdo"], ["Sardor Aliyev", "Greenhouse Pro"], ["Malika Ergasheva", null], ["Bekzod Nurmatov", "Logistik Plus"]];
    const users = names.map(([n, c], i) => ({ id: i + 1, tg_id: 1000 + i, username: i % 2 ? null : "user" + i, full_name: n, phone: "+998 9" + (i % 4) + " " + (100 + i * 37) + " " + (10 + i) + " " + (20 + i * 3), client_type: c ? "company" : "person", company_name: c, inn: c ? "30" + (1234567 + i) : null, address: ["Denov, Dehqon bozori", "Sho'rchi, markaziy bozor", "Termiz, Yubiley bozori"][i % 3], is_blocked: false, is_approved: i < 5, created_at: new Date(Date.now() - i * 5 * 864e5).toISOString() }));
    const sts = ["new", "new", "production", "ready", "delivering", "done", "done", "done", "done", "cancelled"];
    let seed = 7; const rnd = () => ((seed = (seed * 9301 + 49297) % 233280) / 233280);
    const orders = [];
    for (let i = 0; i < 64; i++) {
      const u = users[Math.floor(rnd() * users.length)];
      const its = Array.from({ length: 1 + Math.floor(rnd() * 2) }, () => { const p = prods[Math.floor(rnd() * prods.length)]; const qty = Math.round(p.min_qty * (1 + rnd() * 12)); const g = p.price * qty; const d = p.wholesale_qty && qty >= p.wholesale_qty ? Math.round(g * p.wholesale_discount / 100) : 0; return { product_id: p.id, name: p.name, unit: p.unit, options: { Kod: p.code_options[Math.floor(rnd() * p.code_options.length)] }, qty, unit_price: p.price, discount: d, total: g - d }; });
      const sub = its.reduce((s, x) => s + x.total + x.discount, 0), disc = its.reduce((s, x) => s + x.discount, 0);
      const age = i < 3 ? i * 2 : Math.pow(rnd(), 1.3) * 29 * 24 + 6;
      orders.push({ assigned_name: i >= 2 && i % 3 ? ["Ali", "Sardor", "Madina"][i % 3] : null, id: 1100 - i, status: i < 2 ? "new" : i < 4 ? "production" : sts[Math.floor(rnd() * sts.length)], delivery_type: rnd() > 0.3 ? "delivery" : "pickup", address: "Toshkent, Chilonzor", lat: null, lon: null, payment_method: "cash", payment_label: "💵 Naqd", comment: i === 0 ? "Logotip faylini Telegram'da yuboraman" : null, subtotal: sub, discount: disc, delivery_fee: 0, total: sub - disc, admin_note: null, created_at: new Date(Date.now() - age * 36e5).toISOString(), items: its, user: u });
    }
    const settings = { require_approval: "1", notify_new_users: "1", remind_minutes: "10", report_time: "19:00", shop_open: "1", closed_text: "Hozircha buyurtmalar qabul qilinmayapti.", support_phone: "+998 90 000 00 00", support_username: "openpalma", working_hours: "Du–Sha, 09:00–18:00", pickup_address: "Toshkent, Sergeli sanoat zonasi", banner_title: "Zavod narxida polietilen plyonka", banner_text: "Oq, ko'k va qora · 150 sm, 2 m, 6 m · ulgurji va chakana", delivery_note: "Yetkazib berish narxi operator bilan kelishiladi", min_order_sum: "0", payments: "cash,click,payme,transfer", orders_chat_id: "", welcome_text: "Sifatli plyonka va paketlar — to'g'ridan-to'g'ri ishlab chiqaruvchidan." };
    const wait = (v) => new Promise((r) => setTimeout(() => r(JSON.parse(JSON.stringify(v))), 150));
    const ACTIVE = ["new", "production", "ready", "delivering"];
    function counts() { const c = {}; orders.forEach((o) => (c[o.status] = (c[o.status] || 0) + 1)); c.active = ACTIVE.reduce((a, s) => a + (c[s] || 0), 0); return c; }
    function stats(days) {
      const today = new Date(); today.setHours(0, 0, 0, 0);
      const start = new Date(today - (days - 1) * 864e5), prevStart = new Date(start - days * 864e5);
      const series = Array.from({ length: days }, (_, i) => { const d = new Date(start.getTime() + i * 864e5); return { date: `${d.getFullYear()}-${p2(d.getMonth() + 1)}-${p2(d.getDate())}`, orders: 0, sum: 0, _t: d.getTime() }; });
      const cur = { orders: 0, sum: 0 }, prev = { orders: 0, sum: 0 }, td = { orders: 0, sum: 0 }, by = {}, top = {};
      orders.forEach((o) => { const t = new Date(o.created_at); const ok = o.status !== "cancelled";
        if (t >= start) { by[o.status] = (by[o.status] || 0) + 1; if (ok) { cur.orders++; cur.sum += o.total; const i = Math.floor((t - start) / 864e5); if (series[i]) { series[i].orders++; series[i].sum += o.total; } o.items.forEach((it) => { const x = top[it.name] || (top[it.name] = { name: it.name, qty: 0, unit: it.unit, sum: 0 }); x.qty += it.qty; x.sum += it.total; }); if (t >= today) { td.orders++; td.sum += o.total; } } }
        else if (t >= prevStart && ok) { prev.orders++; prev.sum += o.total; } });
      prev.sum = Math.round(cur.sum * 0.82); prev.orders = Math.round(cur.orders * 0.88);
      return { days, today: td, period: cur, previous: prev, avg_check: cur.orders ? Math.round(cur.sum / cur.orders) : 0, active_orders: counts().active, new_orders: counts().new || 0, clients: 128, new_clients: 17, series: series.map(({ _t, ...x }) => x), by_status: by, top_products: Object.values(top).sort((a, b) => b.sum - a.sum).slice(0, 6) };
    }
    function handle(method, path, body) {
      const [p, qs] = path.split("?"); const q = new URLSearchParams(qs || "");
      if (p === "/api/admin/me") return wait({ ok: true });
      if (p === "/api/admin/stats") return wait(stats(+q.get("days") || 30));
      if (p === "/api/admin/orders") {
        const st = q.get("status") || "", s = (q.get("q") || "").toLowerCase(), pg = +q.get("page") || 1, lim = +q.get("limit") || 25;
        let list = orders.filter((o) => (st === "active" ? ACTIVE.includes(o.status) : !st || o.status === st) && (!s || (o.user.full_name + o.user.phone + "#" + o.id).toLowerCase().includes(s)));
        return wait({ items: list.slice((pg - 1) * lim, pg * lim), total: list.length, page: pg, limit: lim, counts: counts() });
      }
      let m = p.match(/^\/api\/admin\/orders\/(\d+)(\/status)?$/);
      if (m) { const o = orders.find((x) => x.id === +m[1]); if (m[2]) o.status = body.status; else if (method === "PATCH") { if (body.delivery_fee != null) { o.delivery_fee = body.delivery_fee; o.total = o.subtotal - o.discount + o.delivery_fee; } o.admin_note = body.admin_note; } return wait(o); }
      if (p === "/api/admin/products" && method === "GET") return wait({ categories: cats, products: prods });
      if (p === "/api/admin/products" && method === "POST") { prods.push({ ...body, id: ++pid }); return wait({}); }
      m = p.match(/^\/api\/admin\/products\/(\d+)$/);
      if (m) { const i = prods.findIndex((x) => x.id === +m[1]); if (method === "DELETE") { prods[i].is_active = false; return wait({ hidden: true }); } prods[i] = { ...body, id: +m[1] }; return wait(prods[i]); }
      if (p === "/api/admin/upload") return wait({ url: body.data });
      if (p === "/api/admin/categories") { cats.push({ ...body, id: cats.length + 10 }); return wait({}); }
      m = p.match(/^\/api\/admin\/categories\/(\d+)$/);
      if (m) { const i = cats.findIndex((x) => x.id === +m[1]); if (method === "DELETE") { if (prods.some((x) => x.category_id === +m[1])) return Promise.reject(new Error("Kategoriyada mahsulotlar bor")); cats.splice(i, 1); } else Object.assign(cats[i], body); return wait({}); }
      if (p === "/api/admin/customers") { const s = (q.get("q") || "").toLowerCase(); const list = users.filter((u) => !s || (u.full_name + u.phone).toLowerCase().includes(s)).map((u) => { const os = orders.filter((o) => o.user.id === u.id && o.status !== "cancelled"); return { ...u, orders: os.length, spent: os.reduce((a, o) => a + o.total, 0), last_order: os[0] && os[0].created_at }; }); return wait({ items: list.filter((u) => q.get("status") !== "pending" || (!u.is_approved && !u.is_blocked)), total: list.length, page: 1, limit: 25, pending: users.filter((u) => !u.is_approved && !u.is_blocked).length }); }
      m = p.match(/^\/api\/admin\/customers\/(\d+)$/);
      if (m) { Object.assign(users.find((u) => u.id === +m[1]), body); return wait({}); }
      if (p === "/api/admin/broadcast") return wait({ queued: 128 });
      if (p === "/api/admin/settings") { if (method === "PUT") Object.assign(settings, body); return wait({ settings, admins: [{ tg_id: 123456789, name: "Bosh admin", username: "openpalma", fixed: false }], payments: { cash: "💵 Naqd", click: "Click", payme: "Payme", transfer: "🏦 Pul o'tkazma" } }); }
      return Promise.reject(new Error("Demo"));
    }
    return { handle };
  })();

  boot();
})();
