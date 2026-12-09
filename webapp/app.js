/* Palma Plast 777 — Telegram Mini App */
(() => {
  "use strict";

  const tg = window.Telegram && window.Telegram.WebApp;
  const qs = new URLSearchParams(location.search);
  const DEV_USER = qs.get("dev");
  const DEMO = !!window.PALMA_DEMO || qs.has("demo");
  const app = document.getElementById("app");
  const tabbar = document.getElementById("tabbar");
  const sheetRoot = document.getElementById("sheet-root");

  // ---------------- Icons ----------------
  const LOGO_IMG = `<img src="/assets/logo-icon.png" alt="Palma Plast 777" class="logo-img">`;
  const LOGO_OLD = `<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2BD67B"/><stop offset="1" stop-color="#0B6E37"/></linearGradient></defs><rect width="64" height="64" rx="18" fill="url(#lg)"/><path d="M32 52V30" stroke="#fff" stroke-width="3.2" stroke-linecap="round"/><path d="M32 30c-3-8-11-11-19-8 6 1 11 4 13 9" fill="#fff"/><path d="M32 30c3-8 11-11 19-8-6 1-11 4-13 9" fill="#fff"/><path d="M32 30c-6-5-8-12-4-18 1 6 3 11 5 14" fill="#fff" opacity=".85"/><path d="M32 30c6-5 8-12 4-18-1 6-3 11-5 14" fill="#fff" opacity=".85"/><path d="M22 52h20" stroke="#fff" stroke-width="3.2" stroke-linecap="round" opacity=".7"/></svg>`;
  const I = {
    home: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z"/></svg>`,
    cart: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 7h12l-1 13H7z"/><path d="M9 7a3 3 0 0 1 6 0"/></svg>`,
    orders: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8h6M9 12h6M9 16h4"/></svg>`,
    user: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/></svg>`,
    admin: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/></svg>`,
    search: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>`,
    trash: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"/></svg>`,
    check: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>`,
    plus: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>`,
    arrow: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>`,
    close: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg>`,
  };

  // Mahsulot rasmi bo'lmasa — kategoriya bo'yicha chiroyli illyustratsiya
  const ART = {
    bag: (c1, c2) => `<svg viewBox="0 0 100 100"><path d="M24 30h52l-4 58H28z" fill="${c1}"/><path d="M24 30h52l-2 10H26z" fill="${c2}" opacity=".35"/><path d="M36 30V24a14 14 0 0 1 28 0v6" fill="none" stroke="${c2}" stroke-width="6" stroke-linecap="round"/><path d="M38 52h24" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".5"/></svg>`,
    roll: (c1, c2) => `<svg viewBox="0 0 100 100"><rect x="18" y="28" width="56" height="44" rx="6" fill="${c1}"/><ellipse cx="74" cy="50" rx="10" ry="22" fill="${c2}"/><ellipse cx="74" cy="50" rx="4" ry="9" fill="#fff" opacity=".8"/><path d="M18 64c-8 6-8 14 6 16h46" fill="none" stroke="${c1}" stroke-width="5" stroke-linecap="round" opacity=".55"/><path d="M28 38h34" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".45"/></svg>`,
    green: (c1, c2) => `<svg viewBox="0 0 100 100"><path d="M14 80V50a36 30 0 0 1 72 0v30z" fill="${c1}" opacity=".85"/><path d="M50 20v60M30 26v54M70 26v54" stroke="#fff" stroke-width="2.5" opacity=".5"/><path d="M38 80c0-10 4-16 12-20 8 4 12 10 12 20" fill="${c2}"/><path d="M8 80h84" stroke="${c2}" stroke-width="5" stroke-linecap="round"/></svg>`,
    brick: (c1, c2) => `<svg viewBox="0 0 100 100"><rect x="16" y="22" width="68" height="56" rx="6" fill="${c1}"/><path d="M16 41h68M16 60h68M38 22v19M62 22v19M28 41v19M52 41v19M74 41v19M40 60v18M64 60v18" stroke="${c2}" stroke-width="3" opacity=".6"/></svg>`,
    star: (c1, c2) => `<svg viewBox="0 0 100 100"><path d="M24 30h52l-4 58H28z" fill="${c1}"/><path d="M36 30V24a14 14 0 0 1 28 0v6" fill="none" stroke="${c2}" stroke-width="6" stroke-linecap="round"/><path d="m50 46 4.5 9 10 1.5-7.2 7 1.7 10L50 68.8 41 73.5l1.7-10-7.2-7 10-1.5z" fill="#fff"/></svg>`,
  };
  const ART_BY_ICON = {
    "🛍": ["bag", "#B9EBCB", "#12A150", "#EAF9F0"],
    "🎞": ["roll", "#BFD8FF", "#3B82F6", "#EDF4FF"],
    "🌱": ["green", "#C8EFD8", "#16A34A", "#EEFBF3"],
    "🧱": ["brick", "#F5D7B8", "#C2410C", "#FFF4EA"],
    "✨": ["star", "#FFD98A", "#D97706", "#FFF8E6"],
  };
  function productArt(p) {
    if (p.image_url) return `<img src="${esc(p.image_url)}" alt="" loading="lazy">`;
    const cat = state.categories.find((c) => c.id === p.category_id);
    const [kind, c1, c2, bg] = ART_BY_ICON[cat && cat.icon] || ["roll", "#D3E4DC", "#0E8A44", "#F0F6F3"];
    const dark = document.documentElement.dataset.theme === "dark";
    return `<div class="art" style="background:${dark ? "#1B2721" : bg}">${ART[kind](c1, c2)}</div>`;
  }

  // ---------------- Helpers ----------------
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }
  const money = (x) => Math.round(x || 0).toString().replace(/\B(?=(\d{3})+(?!\d))/g, " ") + " so'm";
  const num = (x) => (Math.round(x * 100) / 100).toString();
  const fmtDate = (iso) => {
    if (!iso) return "";
    const d = new Date(iso);
    const p = (n) => String(n).padStart(2, "0");
    return `${p(d.getDate())}.${p(d.getMonth() + 1)}.${d.getFullYear()}, ${p(d.getHours())}:${p(d.getMinutes())}`;
  };
  const haptic = (t = "light") => { try { tg && tg.HapticFeedback && tg.HapticFeedback.impactOccurred(t); } catch (e) {} };
  const notifyHaptic = (t) => { try { tg && tg.HapticFeedback && tg.HapticFeedback.notificationOccurred(t); } catch (e) {} };

  let toastTimer;
  function toast(msg, err = false) {
    const el = document.getElementById("toast");
    el.textContent = msg;
    el.className = "toast show" + (err ? " err" : "");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => (el.className = "toast"), 2600);
  }

  function unitPrice(p, opts) {
    const vp = p.variant_prices || {};
    if (opts && Object.keys(vp).length) {
      const v = vp[`${opts.Eni || ""}|${opts.Qalinlik || ""}`];
      if (v) return v;
    }
    return p.price || 0;
  }
  const minPrice = (p) => { const vals = Object.values(p.variant_prices || {}).filter(Boolean).concat(p.price ? [p.price] : []); return vals.length ? Math.min(...vals) : 0; };
  function lineCalc(p, qty, opts) {
    const gross = Math.round(unitPrice(p, opts) * qty);
    let disc = 0;
    if (p.wholesale_qty && p.wholesale_discount && qty >= p.wholesale_qty) disc = Math.round((gross * p.wholesale_discount) / 100);
    return { gross, disc, total: gross - disc };
  }

  // ---------------- Storage ----------------
  const store = {
    get(k, d) { try { const v = localStorage.getItem("palma_" + k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem("palma_" + k, JSON.stringify(v)); } catch (e) {} },
  };

  // ---------------- API ----------------
  async function http(method, path, body) {
    if (DEMO) return Mock.handle(method, path, body);
    const headers = { "Content-Type": "application/json" };
    if (tg && tg.initData) headers["X-Telegram-Init-Data"] = tg.initData;
    if (DEV_USER) headers["X-Dev-User"] = DEV_USER;
    let r;
    try {
      r = await fetch(path, { method, headers, body: body ? JSON.stringify(body) : undefined });
    } catch (e) {
      throw Object.assign(new Error("Internet aloqasini tekshiring"), { status: 0 });
    }
    let data = null;
    try { data = await r.json(); } catch (e) {}
    if (!r.ok) {
      let msg = data && data.detail;
      if (Array.isArray(msg)) msg = "Ma'lumotlar noto'g'ri kiritilgan";
      throw Object.assign(new Error(msg || "Xatolik yuz berdi"), { status: r.status, detail: data && data.detail });
    }
    return data;
  }
  const api = {
    get: (p) => http("GET", p),
    post: (p, b) => http("POST", p, b || {}),
    put: (p, b) => http("PUT", p, b),
    patch: (p, b) => http("PATCH", p, b),
    del: (p) => http("DELETE", p),
  };

  // ---------------- State ----------------
  const state = {
    config: null,
    user: null,
    categories: [],
    products: [],
    cart: store.get("cart", []), // [{key, product_id, qty, options}]
    orders: [],
    tab: "home",
    stack: [], // ichki sahifalar: {view, params}
    cat: 0,
    q: "",
    checkout: { delivery_type: "delivery", payment_method: "cash", address: "", lat: null, lon: null, comment: "" },
    admin: { tab: "orders", filter: "active", orders: [], stats: null, products: null },
  };

  const optList = (o) => ["Eni", "Qalinlik", "Kod", "Rang"].filter((k) => o && o[k]).map((k) => (k === "Kod" ? `kod ${o[k]}` : k === "Qalinlik" ? `qalinlik ${o[k]}` : o[k]));
  const priceHtml = (p, per = "/", opts) => {
    const hasVar = Object.values(p.variant_prices || {}).some(Boolean);
    const up = opts ? unitPrice(p, opts) : hasVar ? 0 : p.price;
    if (up) return `${money(up)} <small>${per} ${esc(p.unit)}</small>`;
    const mp = minPrice(p);
    return mp ? `${money(mp)} <small>dan ${per} ${esc(p.unit)}</small>` : `<span class="neg">Narx kelishiladi</span>`;
  };
  const totalText = (t) => (t.total ? money(t.total) + (t.neg ? " + kelishiladi" : "") : t.neg ? "Kelishiladi" : money(0));
  const S = (k, d = "") => (state.config && state.config.settings && state.config.settings[k] != null ? state.config.settings[k] : d);
  const saveCart = () => { store.set("cart", state.cart); renderTabbar(); };
  const productById = (id) => state.products.find((p) => p.id === id);
  const cartCount = () => state.cart.length;

  function cartTotals() {
    let gross = 0, disc = 0, neg = false;
    state.cart.forEach((it) => {
      const p = productById(it.product_id);
      if (!p) return;
      const l = lineCalc(p, it.qty, it.options);
      if (!l.total) neg = true;
      gross += l.gross; disc += l.disc;
    });
    return { gross, disc, total: gross - disc, neg };
  }

  // ---------------- Navigation ----------------
  function go(tab) {
    state.tab = tab;
    state.stack = [];
    haptic();
    render();
    window.scrollTo(0, 0);
  }
  function push(view, params = {}) {
    state.stack.push({ view, params });
    render();
    window.scrollTo(0, 0);
  }
  function back() {
    if (sheetRoot.innerHTML) return closeSheet();
    if (state.stack.length) { state.stack.pop(); render(); window.scrollTo(0, 0); }
    else if (state.tab !== "home") go("home");
  }
  window.addEventListener("popstate", () => back());

  function syncTelegramButtons() {
    if (!tg || !tg.BackButton) return;
    if (state.stack.length || sheetRoot.innerHTML) tg.BackButton.show();
    else tg.BackButton.hide();
  }

  // ---------------- Render root ----------------
  function render() {
    const top = state.stack[state.stack.length - 1];
    const view = top ? top.view : state.tab;
    const params = top ? top.params : {};
    const views = { home: Home, cart: Cart, orders: Orders, profile: Profile, admin: Admin, product: ProductPage, checkout: Checkout, success: Success, category: Home };
    const html = (views[view] || Home)(params);
    app.innerHTML = `<div class="fade-in">${html}</div>`;
    const withTabbar = !top;
    app.classList.toggle("no-tabbar", !withTabbar);
    tabbar.classList.toggle("hidden", !withTabbar);
    renderTabbar();
    syncTelegramButtons();
    const after = (views[view] || Home).after;
    if (after) after(params);
  }

  function renderTabbar() {
    const tabs = [
      ["home", "Katalog", I.home],
      ["cart", "Savat", I.cart],
      ["orders", "Buyurtmalar", I.orders],
      ["profile", "Profil", I.user],
    ];
    if (state.config && state.config.is_admin) tabs.push(["admin", "Admin", I.admin]);
    tabbar.innerHTML = tabs
      .map(([id, label, icon]) => {
        const badge = id === "cart" && cartCount() ? `<span class="badge">${cartCount()}</span>` : "";
        return `<button class="tab ${state.tab === id ? "active" : ""}" data-tab="${id}">${icon}<span>${label}</span>${badge}</button>`;
      })
      .join("");
  }
  tabbar.addEventListener("click", (e) => {
    const b = e.target.closest("[data-tab]");
    if (!b) return;
    go(b.dataset.tab);
    if (b.dataset.tab === "orders") loadOrders();
    if (b.dataset.tab === "admin") loadAdmin();
  });

  // ---------------- Views: Home ----------------
  function productCard(p) {
    const badge = p.wholesale_discount ? `<span class="pbadge">−${p.wholesale_discount}% ulgurji</span>` : "";
    const inCart = state.cart.some((x) => x.product_id === p.id);
    return `<div class="card pcard" data-product="${p.id}" role="button" tabindex="0">
      <div class="pimg">${productArt(p)}${badge}</div>
      <div class="pbody">
        <div class="pname">${esc(p.name)}</div>
        <div class="pmeta">${(p.code_options || []).length ? `${p.code_options.length} xil kod · ` : ""}min. ${num(p.min_qty)} ${esc(p.unit)}</div>
        <div class="prow"><div class="pprice">${priceHtml(p)}</div>
        <button class="qadd ${inCart ? "in" : ""}" data-qadd="${p.id}" aria-label="Savatga qo'shish">${inCart ? I.check : I.plus}</button></div>
      </div>
    </div>`;
  }

  function Home() {
    const name = state.user && state.user.full_name ? state.user.full_name.split(" ")[0] : "";
    const q = state.q.trim().toLowerCase();
    let list = state.products;
    if (state.cat) list = list.filter((p) => p.category_id === state.cat);
    if (q) list = list.filter((p) => (p.name + " " + p.description).toLowerCase().includes(q));
    const popular = state.products.filter((p) => p.is_popular);
    const showPopular = !state.cat && !q && popular.length;
    const maxDisc = Math.max(0, ...state.products.map((p) => p.wholesale_discount || 0));
    return `
      <header class="hero-head">
        <div class="brand-row">
          <div class="brand-logo">${LOGO_IMG}</div>
          <div><div class="brand-title">Palma Plast 777</div><div class="brand-sub">Polietilen plyonka ishlab chiqaruvchisi</div></div>
        </div>
        <div class="hello">${name ? `Salom, ${esc(name)} 👋 ` : ""}Bugun nima buyurtma qilamiz?</div>
      </header>
      <label class="search">${I.search}<input id="q" type="search" placeholder="Mahsulot qidirish..." value="${esc(state.q)}" autocomplete="off"></label>

      ${S("shop_open", "1") !== "1" ? `<div class="section"><div class="promo closed"><div class="promo-ico">⏸</div><div><b>Do'kon vaqtincha yopiq</b><span>${esc(S("closed_text"))}</span></div></div></div>`
        : !q && (S("banner_title") || maxDisc) ? `<div class="section"><div class="promo"><div class="promo-ico">🏭</div><div><b>${esc(S("banner_title") || "Ulgurji xaridga chegirma")}${maxDisc ? ` — ${maxDisc}% gacha` : ""}</b><span>${esc(S("banner_text"))}</span></div></div></div>` : ""}

      <div class="section">
        <div class="chips" id="chips">
          <button class="chip ${!state.cat ? "active" : ""}" data-cat="0">Hammasi</button>
          ${state.categories.map((c) => `<button class="chip ${state.cat === c.id ? "active" : ""}" data-cat="${c.id}">${esc(c.icon)} ${esc(c.name)}</button>`).join("")}
        </div>
      </div>

      ${showPopular ? `<div class="section"><h2 class="section-title">🔥 Ommabop</h2><div class="grid">${popular.slice(0, 4).map(productCard).join("")}</div></div>` : ""}

      <div class="section">
        <h2 class="section-title">${q ? "Qidiruv natijalari" : state.cat ? esc((state.categories.find((c) => c.id === state.cat) || {}).name) : "Barcha mahsulotlar"} <small>${list.length} ta</small></h2>
        ${list.length ? `<div class="grid">${list.map(productCard).join("")}</div>` : `<div class="empty"><div class="empty-ico">🔍</div><h3>Hech narsa topilmadi</h3>Boshqa so'z bilan qidirib ko'ring</div>`}
      </div>
      ${state.cart.length ? `<button class="cartbar" data-go="cart"><span class="cb-n">${state.cart.length}</span><span>Savat</span><b>${totalText(cartTotals())}</b>${I.arrow}</button>` : ""}`;
  }
  Home.after = () => {
    const inp = document.getElementById("q");
    let t;
    inp.addEventListener("input", () => {
      clearTimeout(t);
      t = setTimeout(() => {
        state.q = inp.value;
        const pos = inp.selectionStart;
        render();
        const n = document.getElementById("q");
        n.focus();
        try { n.setSelectionRange(pos, pos); } catch (e) {}
      }, 250);
    });
  };

  app.addEventListener("click", (e) => {
    const c = e.target.closest("[data-cat]");
    if (c) { state.cat = +c.dataset.cat; haptic(); render(); return; }
    const qa = e.target.closest("[data-qadd]");
    if (qa) {
      e.stopPropagation();
      const p = productById(+qa.dataset.qadd);
      if (state.cart.some((x) => x.product_id === p.id)) { go("cart"); return; }
      const options = {};
      OPT_KEYS.forEach(([k, f]) => { if ((p[f] || []).length) options[k] = p[f][0]; });
      const qty = Math.max(p.min_qty || 1, 1);
      state.cart.push({ key: p.id + "|" + OPT_KEYS.map(([k]) => options[k] || "").join("|"), product_id: p.id, qty, options });
      saveCart(); notifyHaptic("success"); toast(`✓ ${p.name} — ${num(qty)} ${p.unit} savatda`); render();
      return;
    }
    const p = e.target.closest("[data-product]");
    if (p) { haptic(); push("product", { id: +p.dataset.product }); }
  });

  // ---------------- Views: Product ----------------
  const OPT_KEYS = [["Eni", "width_options"], ["Qalinlik", "thickness_options"], ["Kod", "code_options"], ["Rang", "color_options"]];
  let draft = null;

  function ProductPage({ id }) {
    const p = productById(id);
    if (!p) return `<div class="empty"><div class="empty-ico">📦</div><h3>Mahsulot topilmadi</h3></div>`;
    if (!draft || draft.product_id !== id) {
      draft = { product_id: id, qty: Math.max(p.min_qty || 1, 1), options: {} };
      OPT_KEYS.forEach(([k, f]) => { if ((p[f] || []).length) draft.options[k] = p[f][0]; });
    }
    return `
      <div class="detail-img">${productArt(p)}</div>
      <div class="detail">
        <h1>${esc(p.name)}</h1>
        <div class="price-big" id="pbig">${priceHtml(p, "/ 1", draft.options)}</div>
        ${p.description ? `<p class="desc">${esc(p.description)}</p>` : ""}
        ${OPT_KEYS.map(([k, f]) => (p[f] || []).length ? `
          <div class="opt-label">${{ Eni: "Razmer" }[k] || k}</div>
          <div class="opts">${p[f].map((v) => `<button class="opt ${draft.options[k] === v ? "active" : ""}" data-opt="${esc(k)}" data-val="${esc(v)}">${esc(v)}</button>`).join("")}</div>` : "").join("")}
        <div class="opt-label">Miqdor</div>
        <div class="qty-row">
          <div class="stepper"><button data-step="-1">−</button><input id="qty" type="number" inputmode="decimal" min="0" step="any" value="${num(draft.qty)}"><button data-step="1">+</button></div>
          <span class="unit">${esc(p.unit)}</span>
        </div>
        <div class="hint">Minimal buyurtma: ${num(p.min_qty)} ${esc(p.unit)}</div>
        <div id="ws"></div>
      </div>
      <div class="actionbar">
        <div class="sum" id="psum"></div>
        <button class="btn" id="add">${I.cart} Savatga</button>
      </div>`;
  }
  ProductPage.after = ({ id }) => {
    const p = productById(id);
    if (!p) return;
    const qtyEl = document.getElementById("qty");
    const step = p.unit === "kg" ? (p.min_qty >= 50 ? 10 : 5) : 1;
    const update = () => {
      const l = lineCalc(p, draft.qty || 0, draft.options);
      document.getElementById("pbig").innerHTML = priceHtml(p, "/ 1", draft.options);
      document.getElementById("psum").innerHTML = l.total
        ? `<small>Jami${l.disc ? ` <s>${money(l.gross)}</s>` : ""}</small><b>${money(l.total)}</b>`
        : `<small>Narx</small><b>Kelishiladi</b>`;
      const ws = document.getElementById("ws");
      if (p.wholesale_qty && p.wholesale_discount) {
        const pct = Math.min(100, ((draft.qty || 0) / p.wholesale_qty) * 100);
        ws.innerHTML = `<div class="wholesale">${draft.qty >= p.wholesale_qty
          ? `🎉 Ulgurji chegirma qo'llandi: <b>−${p.wholesale_discount}% (${money(l.disc)})</b>`
          : `${num(p.wholesale_qty)} ${esc(p.unit)} dan buyurtma qilsangiz <b>−${p.wholesale_discount}% chegirma</b>. Yana ${num(p.wholesale_qty - (draft.qty || 0))} ${esc(p.unit)} qoldi`}
          <div class="bar"><i style="width:${pct}%"></i></div></div>`;
      } else ws.innerHTML = "";
    };
    update();
    qtyEl.addEventListener("input", () => { draft.qty = parseFloat(qtyEl.value.replace(",", ".")) || 0; update(); });
    document.querySelectorAll("[data-step]").forEach((b) =>
      b.addEventListener("click", () => {
        haptic();
        draft.qty = Math.max(0, Math.round(((draft.qty || 0) + step * +b.dataset.step) * 100) / 100);
        qtyEl.value = num(draft.qty);
        update();
      })
    );
    document.querySelectorAll("[data-opt]").forEach((b) =>
      b.addEventListener("click", () => {
        haptic();
        draft.options[b.dataset.opt] = b.dataset.val;
        document.querySelectorAll(`[data-opt="${CSS.escape(b.dataset.opt)}"]`).forEach((x) => x.classList.toggle("active", x === b));
        update();
      })
    );
    document.getElementById("add").addEventListener("click", () => {
      if (!draft.qty || draft.qty < (p.min_qty || 0)) {
        notifyHaptic("error");
        return toast(`Minimal miqdor: ${num(p.min_qty)} ${p.unit}`, true);
      }
      const key = p.id + "|" + OPT_KEYS.map(([k]) => draft.options[k] || "").join("|");
      const ex = state.cart.find((x) => x.key === key);
      if (ex) ex.qty = Math.round((ex.qty + draft.qty) * 100) / 100;
      else state.cart.push({ key, product_id: p.id, qty: draft.qty, options: { ...draft.options } });
      saveCart();
      notifyHaptic("success");
      toast("✓ Savatga qo'shildi");
      draft = null;
      back();
    });
  };

  // ---------------- Views: Cart ----------------
  function Cart() {
    state.cart = state.cart.filter((it) => productById(it.product_id));
    if (!state.cart.length)
      return `<div class="page-head"><h1 class="page-title">Savat</h1></div>
        <div class="empty"><div class="empty-ico">🛒</div><h3>Savat bo'sh</h3>Katalogdan kerakli mahsulotlarni tanlang<br><button class="btn" data-go="home">Katalogga o'tish</button></div>`;
    const t = cartTotals();
    return `
      <div class="page-head"><h1 class="page-title">Savat</h1><button class="btn sm ghost" id="clear">Tozalash</button></div>
      <div class="list">
        ${state.cart.map((it, i) => {
          const p = productById(it.product_id);
          const l = lineCalc(p, it.qty, it.options);
          const opts = optList(it.options).join(" · ");
          return `<div class="card citem">
            <div class="cthumb">${productArt(p)}</div>
            <div class="cinfo">
              <div class="cname">${esc(p.name)}</div>
              ${opts ? `<div class="copts">${esc(opts)}</div>` : ""}
              <div class="copts">${unitPrice(p, it.options) ? `${money(unitPrice(p, it.options))} / ${esc(p.unit)}` : "Narx kelishiladi"}${l.disc ? ` · <span style="color:var(--brand-600);font-weight:600">−${p.wholesale_discount}%</span>` : ""}</div>
              <div class="crow">
                <div class="stepper sm"><button data-cstep="${i}" data-d="-1">−</button><input data-cqty="${i}" type="number" inputmode="decimal" value="${num(it.qty)}"><button data-cstep="${i}" data-d="1">+</button></div>
                <span class="unit" style="font-size:13px">${esc(p.unit)}</span>
                <button class="icon-btn" data-del="${i}" aria-label="O'chirish">${I.trash}</button>
              </div>
              <div class="ctotal">${l.total ? money(l.total) : '<span class="neg">Operator aytadi</span>'}</div>
            </div>
          </div>`;
        }).join("")}
      </div>
      <div class="card summary">
        <div class="srow muted"><span>Mahsulotlar (${state.cart.length})</span><span>${t.gross ? money(t.gross) : "—"}</span></div>
        ${t.disc ? `<div class="srow green"><span>Ulgurji chegirma</span><span>−${money(t.disc)}</span></div>` : ""}
        <div class="srow total"><span>Jami</span><span>${totalText(t)}</span></div>
        ${t.neg ? `<p class="hint">Narxi kelishiladigan mahsulotlar uchun operator buyurtmani tasdiqlashda narxni aytadi.</p>` : ""}
      </div>
      <div class="section"><button class="btn block" data-checkout>Rasmiylashtirish →</button></div>`;
  }
  Cart.after = () => {
    const clear = document.getElementById("clear");
    if (clear) clear.addEventListener("click", () => {
      const doClear = () => { state.cart = []; saveCart(); render(); };
      if (tg && tg.showConfirm && !DEMO) tg.showConfirm("Savatni tozalaysizmi?", (ok) => ok && doClear());
      else doClear();
    });
    document.querySelectorAll("[data-cstep]").forEach((b) => b.addEventListener("click", () => {
      const it = state.cart[+b.dataset.cstep];
      const p = productById(it.product_id);
      const step = p.unit === "kg" ? (p.min_qty >= 50 ? 10 : 5) : 1;
      it.qty = Math.max(p.min_qty || step, Math.round((it.qty + step * +b.dataset.d) * 100) / 100);
      haptic(); saveCart(); render();
    }));
    document.querySelectorAll("[data-cqty]").forEach((inp) => inp.addEventListener("change", () => {
      const it = state.cart[+inp.dataset.cqty];
      const p = productById(it.product_id);
      const v = parseFloat(inp.value.replace(",", ".")) || 0;
      if (v < (p.min_qty || 0)) toast(`Minimal miqdor: ${num(p.min_qty)} ${p.unit}`, true);
      it.qty = Math.max(p.min_qty || 1, v);
      saveCart(); render();
    }));
    document.querySelectorAll("[data-del]").forEach((b) => b.addEventListener("click", () => {
      state.cart.splice(+b.dataset.del, 1); haptic("medium"); saveCart(); render();
    }));
  };
  app.addEventListener("click", (e) => {
    const g = e.target.closest("[data-go]");
    if (g) { go(g.dataset.go); if (g.dataset.go === "orders") loadOrders(); return; }
    if (e.target.closest("[data-checkout]")) {
      const c = state.checkout;
      if (!c.address && state.user && state.user.address) c.address = state.user.address;
      push("checkout");
    }
  });

  // ---------------- Views: Checkout ----------------
  function Checkout() {
    const c = state.checkout;
    const t = cartTotals();
    const pays = (state.config && state.config.payments) || { cash: "💵 Naqd", click: "Click", payme: "Payme", transfer: "🏦 Pul o'tkazma" };
    return `
      <div class="page-head"><h1 class="page-title">Rasmiylashtirish</h1></div>
      <div class="form">
        <div class="card fcard">
          <h3>Qabul qilish usuli</h3>
          <div class="seg">
            <button data-dt="delivery" class="${c.delivery_type === "delivery" ? "active" : ""}">🚚 Yetkazib berish</button>
            <button data-dt="pickup" class="${c.delivery_type === "pickup" ? "active" : ""}">🏭 Olib ketish</button>
          </div>
          ${c.delivery_type === "delivery" ? `
            <div class="field mt"><label>Manzil</label><textarea class="textarea" id="addr" placeholder="Shahar, tuman, ko'cha, uy / mo'ljal">${esc(c.address)}</textarea></div>
            <button class="loc-btn ${c.lat != null ? "ok" : ""}" id="loc">📍 ${c.lat != null ? "Lokatsiya qo'shildi ✓" : "Lokatsiyani yuborish"}</button>`
          : `<p class="hint">Buyurtma tayyor bo'lganda xabar beramiz.${S("pickup_address") ? `<br>🏭 ${esc(S("pickup_address"))}` : ""}${S("working_hours") ? `<br>🕘 ${esc(S("working_hours"))}` : ""}</p>`}
        </div>
        <div class="card fcard">
          <h3>To'lov usuli</h3>
          <div class="radio-list">${Object.entries(pays).map(([k, v]) => `<button class="radio ${c.payment_method === k ? "active" : ""}" data-pay="${k}">${esc(v)}</button>`).join("")}</div>
          ${c.payment_method === "transfer" ? `<p class="hint">Hisob-faktura va shartnoma ma'lumotlarini operator yuboradi.</p>` : ""}
          ${c.payment_method === "click" || c.payment_method === "payme" ? `<p class="hint">To'lov havolasini operator buyurtma tasdiqlangach yuboradi.</p>` : ""}
        </div>
        <div class="card fcard">
          <h3>Izoh <span class="muted" style="font-weight:500">(ixtiyoriy)</span></h3>
          <textarea class="textarea" id="cmt" placeholder="Masalan: logotip faylini Telegram'da yuboraman">${esc(c.comment)}</textarea>
        </div>
        <div class="card fcard">
          <div class="srow muted"><span>Mahsulotlar</span><span>${t.gross ? money(t.gross) : "—"}</span></div>
          ${t.disc ? `<div class="srow green"><span>Chegirma</span><span>−${money(t.disc)}</span></div>` : ""}
          <div class="srow muted"><span>Yetkazib berish</span><span>${c.delivery_type === "pickup" ? "—" : "Kelishiladi"}</span></div>
          <div class="srow total"><span>Jami</span><span>${totalText(t)}</span></div>
          ${c.delivery_type === "delivery" && S("delivery_note") ? `<p class="hint">${esc(S("delivery_note"))}</p>` : ""}
        </div>
      </div>
      <div class="actionbar">
        <div class="sum"><small>To'lov uchun</small><b>${totalText(t)}</b></div>
        <button class="btn" id="place">Buyurtma berish</button>
      </div>`;
  }
  Checkout.after = () => {
    const c = state.checkout;
    const addr = document.getElementById("addr");
    if (addr) addr.addEventListener("input", () => (c.address = addr.value));
    const cmt = document.getElementById("cmt");
    cmt.addEventListener("input", () => (c.comment = cmt.value));
    document.querySelectorAll("[data-dt]").forEach((b) => b.addEventListener("click", () => { c.delivery_type = b.dataset.dt; haptic(); render(); }));
    document.querySelectorAll("[data-pay]").forEach((b) => b.addEventListener("click", () => { c.payment_method = b.dataset.pay; haptic(); render(); }));
    const loc = document.getElementById("loc");
    if (loc) loc.addEventListener("click", requestLocation);
    document.getElementById("place").addEventListener("click", placeOrder);
  };

  function setLocation(lat, lon) {
    state.checkout.lat = lat; state.checkout.lon = lon;
    notifyHaptic("success"); toast("📍 Lokatsiya qo'shildi"); render();
  }
  function requestLocation() {
    const fallback = () => {
      if (!navigator.geolocation) return toast("Lokatsiya mavjud emas — manzilni yozing", true);
      navigator.geolocation.getCurrentPosition(
        (pos) => setLocation(pos.coords.latitude, pos.coords.longitude),
        () => toast("Lokatsiyaga ruxsat berilmadi — manzilni yozing", true),
        { enableHighAccuracy: true, timeout: 10000 }
      );
    };
    const lm = tg && tg.LocationManager;
    if (lm && tg.isVersionAtLeast && tg.isVersionAtLeast("8.0")) {
      lm.init(() => {
        if (!lm.isLocationAvailable) return fallback();
        lm.getLocation((data) => {
          if (data) setLocation(data.latitude, data.longitude);
          else if (lm.isAccessRequested && !lm.isAccessGranted) {
            toast("Lokatsiyaga ruxsat bering", true);
            lm.openSettings();
          } else fallback();
        });
      });
    } else fallback();
  }

  let placing = false;
  async function placeOrder() {
    if (placing) return;
    const c = state.checkout;
    if (c.delivery_type === "delivery" && !c.address.trim() && c.lat == null) {
      notifyHaptic("error");
      return toast("Manzilni yozing yoki lokatsiya yuboring", true);
    }
    const minSum = parseInt(S("min_order_sum", "0"), 10) || 0;
    if (minSum && cartTotals().total < minSum) { notifyHaptic("error"); return toast(`Minimal buyurtma: ${money(minSum)}`, true); }
    if (S("shop_open", "1") !== "1") { notifyHaptic("error"); return toast(S("closed_text") || "Do'kon vaqtincha yopiq", true); }
    placing = true;
    const btn = document.getElementById("place");
    btn.disabled = true; btn.textContent = "Yuborilmoqda...";
    try {
      const order = await api.post("/api/orders", {
        items: state.cart.map((it) => ({ product_id: it.product_id, qty: it.qty, options: it.options })),
        delivery_type: c.delivery_type,
        address: c.delivery_type === "delivery" ? c.address : null,
        lat: c.delivery_type === "delivery" ? c.lat : null,
        lon: c.delivery_type === "delivery" ? c.lon : null,
        payment_method: c.payment_method,
        comment: c.comment,
      });
      state.cart = []; saveCart();
      if (state.user && !state.user.address && c.address) state.user.address = c.address;
      state.checkout = { ...c, comment: "", lat: null, lon: null };
      state.orders.unshift(order);
      notifyHaptic("success");
      state.stack = [{ view: "success", params: { id: order.id, total: order.total } }];
      render();
    } catch (e) {
      notifyHaptic("error");
      toast(e.message, true);
      btn.disabled = false; btn.textContent = "Buyurtma berish";
    } finally {
      placing = false;
    }
  }

  function Success({ id, total }) {
    return `<div class="success">
      <div class="success-ico">${I.check}</div>
      <h2>Buyurtma #${id} qabul qilindi!</h2>
      <p>${total ? `Jami: <b>${money(total)}</b><br>` : ""}Operatorimiz tez orada siz bilan bog'lanadi. Holat o'zgarishlarini botda xabar qilamiz.</p>
      <button class="btn block" data-go="orders">Buyurtmalarimni ko'rish</button>
      <button class="btn block ghost mt" data-go="home">Xaridni davom ettirish</button>
    </div>`;
  }

  // ---------------- Views: Orders ----------------
  const FLOW = ["new", "production", "ready", "delivering", "done"];
  const FLOW_LABELS = { new: "Qabul", production: "Ishlab chiq.", ready: "Tayyor", delivering: "Yo'lda", done: "Yetkazildi" };

  function statusPill(o) {
    return `<span class="status st-${esc(o.status)}">${esc(o.status_label || o.status)}</span>`;
  }
  function progress(o) {
    if (o.status === "cancelled") return "";
    const flow = o.delivery_type === "pickup" ? FLOW.filter((s) => s !== "delivering") : FLOW;
    const idx = flow.indexOf(o.status);
    const dots = flow.map((s, i) => `${i ? `<div class="step-line ${i <= idx ? "on" : ""}"></div>` : ""}<div class="step ${i <= idx ? "on" : ""}"></div>`).join("");
    return `<div class="steps">${dots}</div><div class="step-labels">${flow.map((s) => `<span>${FLOW_LABELS[s]}</span>`).join("")}</div>`;
  }
  function orderItems(o) {
    return `<div class="oitems">${o.items.map((it) => {
      const opts = optList(it.options).join(" · ");
      return `<div class="oitem"><span>${esc(it.name)}${opts ? ` (${esc(opts)})` : ""} × ${num(it.qty)} ${esc(it.unit)}</span><span>${it.unit_price ? money(it.total) : "kelishiladi"}</span></div>`;
    }).join("")}</div>`;
  }

  let ordersLoading = false;
  async function loadOrders() {
    ordersLoading = true;
    if (state.tab === "orders" && !state.stack.length) render();
    try { state.orders = await api.get("/api/orders"); } catch (e) { toast(e.message, true); }
    ordersLoading = false;
    if (state.tab === "orders" && !state.stack.length) render();
  }

  function Orders() {
    if (ordersLoading && !state.orders.length) return `<div class="page-head"><h1 class="page-title">Buyurtmalar</h1></div><div class="boot" style="height:50vh"><div class="spinner"></div></div>`;
    if (!state.orders.length)
      return `<div class="page-head"><h1 class="page-title">Buyurtmalar</h1></div>
        <div class="empty"><div class="empty-ico">📋</div><h3>Hali buyurtma yo'q</h3>Birinchi buyurtmangizni bering — holatini shu yerda kuzatasiz<br><button class="btn" data-go="home">Katalogga o'tish</button></div>`;
    return `<div class="page-head"><h1 class="page-title">Buyurtmalar</h1></div>
      <div class="list">${state.orders.map((o) => `
        <div class="card ocard">
          <div class="ohead"><div><div class="onum">#${o.id}</div><div class="odate">${fmtDate(o.created_at)}</div></div>${statusPill(o)}</div>
          ${progress(o)}
          ${orderItems(o)}
          ${o.delivery_fee ? `<div class="oitem" style="font-size:14px;margin-top:6px"><span class="muted">Yetkazib berish</span><span>${money(o.delivery_fee)}</span></div>` : ""}
          <div class="ofoot">
            <div class="ototal">${o.total ? money(o.total) : "Narx kelishiladi"}</div>
            <div class="obtns">
              ${o.status === "new" ? `<button class="btn sm danger-ghost" data-cancel="${o.id}">Bekor qilish</button>` : ""}
              <button class="btn sm ghost" data-repeat="${o.id}">🔁 Qayta</button>
            </div>
          </div>
        </div>`).join("")}</div>`;
  }
  app.addEventListener("click", async (e) => {
    const r = e.target.closest("[data-repeat]");
    if (r) {
      const o = state.orders.find((x) => x.id === +r.dataset.repeat);
      let added = 0;
      o.items.forEach((it) => {
        const p = productById(it.product_id);
        if (!p) return;
        const key = p.id + "|" + OPT_KEYS.map(([k]) => (it.options || {})[k] || "").join("|");
        const ex = state.cart.find((x) => x.key === key);
        if (ex) ex.qty += it.qty; else state.cart.push({ key, product_id: p.id, qty: it.qty, options: { ...(it.options || {}) } });
        added++;
      });
      saveCart();
      if (!added) return toast("Bu mahsulotlar hozir sotuvda yo'q", true);
      notifyHaptic("success"); toast("Savatga qo'shildi"); go("cart");
      return;
    }
    const c = e.target.closest("[data-cancel]");
    if (c) {
      const doCancel = async () => {
        try {
          const upd = await api.post(`/api/orders/${c.dataset.cancel}/cancel`);
          state.orders = state.orders.map((o) => (o.id === upd.id ? upd : o));
          toast("Buyurtma bekor qilindi"); render();
        } catch (err) { toast(err.message, true); }
      };
      if (tg && tg.showConfirm && !DEMO) tg.showConfirm("Buyurtmani bekor qilasizmi?", (ok) => ok && doCancel());
      else doCancel();
    }
  });

  // ---------------- Views: Profile ----------------
  function Profile() {
    const u = state.user || {};
    const initials = (u.full_name || "?").split(" ").map((x) => x[0]).slice(0, 2).join("").toUpperCase();
    const cfg = state.config || {};
    return `
      <div class="page-head"><h1 class="page-title">Profil</h1></div>
      <div class="card" style="margin:0 16px"><div class="pfhead">
        <div class="avatar">${esc(initials)}</div>
        <div><div class="pfname">${esc(u.full_name)}</div><div class="pfsub">${esc(u.phone)}</div>
        <div class="pfsub">${u.company_name ? `Do'kon: ${esc(u.company_name)}` : ""}</div></div>
      </div></div>
      <div class="section"><h2 class="section-title">Sozlamalar</h2></div>
      <div class="card menu">
        <button class="menu-item" id="edit"><span class="mi">✏️</span>Ma'lumotlarni tahrirlash<span class="chev">›</span></button>
        <button class="menu-item" data-go="orders"><span class="mi">📋</span>Buyurtmalar tarixi<span class="chev">›</span></button>
      </div>
      <div class="section"><h2 class="section-title">Yordam</h2></div>
      <div class="card menu">
        <a class="menu-item" href="tel:${esc(S("support_phone").replace(/\s/g, ""))}"><span class="mi">📞</span><span style="color:var(--text)">${esc(S("support_phone"))}</span><span class="chev">›</span></a>
        ${S("support_username") ? `<button class="menu-item" id="tgsupport"><span class="mi">💬</span>Telegram orqali yozish<span class="chev">›</span></button>` : ""}
        ${S("working_hours") ? `<div class="menu-item"><span class="mi">🕘</span><span>${esc(S("working_hours"))}</span></div>` : ""}
        ${S("pickup_address") ? `<div class="menu-item"><span class="mi">🏭</span><span>${esc(S("pickup_address"))}</span></div>` : ""}
      </div>
      <div class="brand-foot"><img src="/assets/logo-full.png" alt="Palma Plast 777 — polietilen plyonka"></div>
      <p class="center muted" style="font-size:12px;margin-top:8px">© Palma Plast 777 · Polietilen plyonka ishlab chiqaruvchisi</p>`;
  }
  Profile.after = () => {
    document.getElementById("edit").addEventListener("click", openProfileSheet);
    const s = document.getElementById("tgsupport");
    if (s) s.addEventListener("click", () => {
      const url = "https://t.me/" + S("support_username").replace(/^@/, "");
      if (tg && tg.openTelegramLink) tg.openTelegramLink(url); else window.open(url);
    });
  };

  // ---------------- Sheet (modal) ----------------
  function openSheet(title, body, onMount) {
    sheetRoot.innerHTML = `<div class="sheet-bg" data-close></div><div class="sheet"><div class="sheet-grip"></div><div class="sheet-head"><h2>${esc(title)}</h2><button class="icon-btn" data-close>${I.close}</button></div>${body}</div>`;
    sheetRoot.querySelectorAll("[data-close]").forEach((b) => b.addEventListener("click", closeSheet));
    syncTelegramButtons();
    onMount && onMount();
  }
  function closeSheet() { sheetRoot.innerHTML = ""; syncTelegramButtons(); }

  function openProfileSheet() {
    const u = state.user;
    openSheet("Ma'lumotlarim", `<div class="form">
      <div class="field"><label>Ism familiya</label><input class="input" id="f_name" value="${esc(u.full_name)}"></div>
      ${u.company_name ? `<div class="row2"><div class="field"><label>Do'kon nomi</label><input class="input" id="f_comp" value="${esc(u.company_name)}"></div><div class="field"><label>STIR (ixtiyoriy)</label><input class="input" id="f_inn" inputmode="numeric" value="${esc(u.inn)}"></div></div>` : ""}
      <div class="field"><label>Do'kon manzili</label><textarea class="textarea" id="f_addr">${esc(u.address)}</textarea></div>
      <div class="field"><label>Telefon</label><input class="input" value="${esc(u.phone)}" disabled></div>
      <button class="btn block" id="f_save">Saqlash</button></div>`, () => {
      document.getElementById("f_save").addEventListener("click", async () => {
        const v = (id) => { const el = document.getElementById(id); return el ? el.value : null; };
        try {
          state.user = await api.patch("/api/me", { full_name: v("f_name"), company_name: v("f_comp") ?? u.company_name, inn: v("f_inn") ?? u.inn, address: v("f_addr") });
          closeSheet(); toast("✓ Saqlandi"); render();
        } catch (e) { toast(e.message, true); }
      });
    });
  }

  // ---------------- Views: Admin ----------------
  async function loadAdmin() {
    const a = state.admin;
    try {
      const [stats, orders] = await Promise.all([api.get("/api/admin/stats?days=30"), api.get("/api/admin/orders?limit=50&status=" + encodeURIComponent(a.filter))]);
      a.stats = stats; a.orders = orders.items || [];
      if (a.tab === "products" || !a.products) a.products = await api.get("/api/admin/products");
    } catch (e) { toast(e.message, true); }
    if (state.tab === "admin" && !state.stack.length) render();
  }

  function Admin() {
    const a = state.admin;
    const s = a.stats;
    const statuses = (state.config && state.config.statuses) || {};
    const head = `<div class="page-head"><h1 class="page-title">Admin panel</h1><button class="btn sm ghost" id="a_reload">↻</button></div>
      <div class="section" style="padding-top:0;padding-bottom:12px"><button class="btn block ghost" id="a_web">🖥 To'liq web admin panelni ochish</button></div>`;
    if (!s) return head + `<div class="boot" style="height:50vh"><div class="spinner"></div></div>`;
    const stats = `<div class="stats">
      <div class="card stat hl"><small>Bugun</small><b>${money(s.today.sum)}</b><small>${s.today.orders} ta buyurtma</small></div>
      <div class="card stat"><small>30 kun</small><b>${money(s.period.sum)}</b><small>${s.period.orders} ta buyurtma</small></div>
      <div class="card stat"><small>Faol buyurtmalar</small><b>${s.active_orders}</b></div>
      <div class="card stat"><small>Mijozlar</small><b>${s.clients}</b></div>
    </div>`;
    const tabs = `<div class="tabs">
      <button class="chip ${a.tab === "orders" ? "active" : ""}" data-atab="orders">📦 Buyurtmalar</button>
      <button class="chip ${a.tab === "products" ? "active" : ""}" data-atab="products">🏷 Mahsulotlar</button>
    </div>`;
    let body = "";
    if (a.tab === "orders") {
      const filters = [["active", "Faol"], ["new", "Yangi"], ["done", "Yetkazilgan"], ["cancelled", "Bekor"], ["", "Hammasi"]];
      body = `<div class="tabs" style="padding-top:0">${filters.map(([k, l]) => `<button class="chip ${a.filter === k ? "active" : ""}" data-afilter="${k}">${l}</button>`).join("")}</div>
      <div class="list">${a.orders.length ? a.orders.map((o) => {
        const u = o.user || {};
        const flow = o.delivery_type === "pickup" ? FLOW.filter((x) => x !== "delivering") : FLOW;
        const btns = o.status === "done" || o.status === "cancelled" ? "" :
          flow.filter((x) => flow.indexOf(x) > flow.indexOf(o.status)).slice(0, 2).map((x) => `<button class="btn sm" data-setst="${o.id}" data-st="${x}">→ ${esc(statuses[x] || x)}</button>`).join("") +
          `<button class="btn sm danger-ghost" data-setst="${o.id}" data-st="cancelled">Bekor</button>`;
        return `<div class="card ocard">
          <div class="ohead"><div><div class="onum">#${o.id}</div><div class="odate">${fmtDate(o.created_at)}</div></div>${statusPill(o)}</div>
          <div class="cust">
            <b>👤 ${esc(u.full_name)}${u.client_type === "company" && u.company_name ? ` · 🏢 ${esc(u.company_name)}` : ""}</b>
            <a href="tel:${esc(u.phone)}">📞 ${esc(u.phone)}</a>
            <span class="muted">${o.delivery_type === "pickup" ? "🏭 Olib ketadi" : "🚚 " + esc(o.address || "lokatsiya bo'yicha")}${o.lat != null ? ` · <a href="https://maps.google.com/?q=${o.lat},${o.lon}" target="_blank">xarita</a>` : ""}</span>
            <span class="muted">💳 ${esc(o.payment_label)}${o.comment ? ` · 💬 ${esc(o.comment)}` : ""}</span>
          </div>
          ${orderItems(o)}
          <div class="ofoot"><div class="ototal">${money(o.total)}</div></div>
          ${btns ? `<div class="st-btns">${btns}</div>` : ""}
        </div>`;
      }).join("") : `<div class="empty"><div class="empty-ico">📭</div><h3>Buyurtma yo'q</h3></div>`}</div>`;
    } else {
      const P = a.products || { categories: [], products: [] };
      body = `<div class="section" style="padding-top:0"><button class="btn block" id="a_new">+ Yangi mahsulot</button></div>
        <div class="list mt">${P.categories.map((c) => {
          const items = P.products.filter((p) => p.category_id === c.id);
          return `<div class="section-title" style="margin:8px 0 0">${esc(c.icon)} ${esc(c.name)} <small>${items.length}</small></div>` +
            items.map((p) => `<button class="card aprod ${p.is_active ? "" : "off"}" data-aedit="${p.id}">
              <div class="cthumb">${productArt(p)}</div>
              <div class="cinfo"><div class="cname">${esc(p.name)}${p.is_active ? "" : " · <span class='muted'>yashirin</span>"}</div><div class="copts">${p.price ? `${money(p.price)} / ${esc(p.unit)}` : "Narx kelishiladi"}${p.is_popular ? " · 🔥" : ""}</div></div>
              <span class="chev muted">›</span></button>`).join("");
        }).join("")}</div>`;
    }
    return head + stats + tabs + body;
  }
  Admin.after = () => {
    const a = state.admin;
    document.getElementById("a_reload").addEventListener("click", () => { haptic(); loadAdmin(); });
    document.getElementById("a_web").addEventListener("click", () => { const u = location.origin + "/admin"; if (tg && tg.openLink && !DEMO) tg.openLink(u); else window.open(u, "_blank"); });
    document.querySelectorAll("[data-atab]").forEach((b) => b.addEventListener("click", () => { a.tab = b.dataset.atab; render(); if (a.tab === "products") loadAdmin(); }));
    document.querySelectorAll("[data-afilter]").forEach((b) => b.addEventListener("click", () => { a.filter = b.dataset.afilter; haptic(); loadAdmin(); }));
    document.querySelectorAll("[data-setst]").forEach((b) => b.addEventListener("click", async () => {
      b.disabled = true;
      try {
        const upd = await api.post(`/api/admin/orders/${b.dataset.setst}/status`, { status: b.dataset.st });
        a.orders = a.orders.map((o) => (o.id === upd.id ? upd : o));
        notifyHaptic("success"); toast("Holat yangilandi — mijozga xabar yuborildi");
        loadAdmin();
      } catch (e) { toast(e.message, true); b.disabled = false; }
    }));
    const nb = document.getElementById("a_new");
    if (nb) nb.addEventListener("click", () => openProductForm(null));
    document.querySelectorAll("[data-aedit]").forEach((b) => b.addEventListener("click", () => openProductForm(a.products.products.find((p) => p.id === +b.dataset.aedit))));
  };

  function openProductForm(p) {
    const P = state.admin.products;
    const isNew = !p;
    p = p || { category_id: (P.categories[0] || {}).id, name: "", description: "", image_url: "", unit: "kg", price: "", min_qty: 1, thickness_options: [], width_options: [], color_options: [], wholesale_qty: "", wholesale_discount: 0, is_popular: false, is_active: true, sort: 0 };
    const units = ["kg", "rulon", "dona", "metr"];
    openSheet(isNew ? "Yangi mahsulot" : "Mahsulotni tahrirlash", `<div class="form">
      <div class="field"><label>Nomi *</label><input class="input" id="p_name" value="${esc(p.name)}" placeholder="Masalan: Mayka paket"></div>
      <div class="row2">
        <div class="field"><label>Kategoriya</label><select class="select" id="p_cat">${P.categories.map((c) => `<option value="${c.id}" ${c.id === p.category_id ? "selected" : ""}>${esc(c.icon)} ${esc(c.name)}</option>`).join("")}</select></div>
        <div class="field"><label>Birlik</label><select class="select" id="p_unit">${units.map((u) => `<option ${u === p.unit ? "selected" : ""}>${u}</option>`).join("")}</select></div>
      </div>
      <div class="row2">
        <div class="field"><label>Narx (so'm, 0 — kelishiladi)</label><input class="input" id="p_price" type="number" inputmode="numeric" value="${esc(p.price)}"></div>
        <div class="field"><label>Minimal miqdor</label><input class="input" id="p_min" type="number" inputmode="decimal" value="${esc(p.min_qty)}"></div>
      </div>
      <div class="field"><label>Tavsif</label><textarea class="textarea" id="p_desc">${esc(p.description)}</textarea></div>
      <div class="field"><label>Rasm havolasi (URL)</label><input class="input" id="p_img" value="${esc(p.image_url || "")}" placeholder="https://..."></div>
      <div class="field"><label>Kodlar (vergul bilan)</label><input class="input" id="p_code" value="${esc((p.code_options || []).join(", "))}" placeholder="01, 03, 04"></div>
      <div class="field"><label>Qalinliklar (vergul bilan)</label><input class="input" id="p_th" value="${esc((p.thickness_options || []).join(", "))}" placeholder="20 mkm, 30 mkm"></div>
      <div class="field"><label>O'lcham / eni (vergul bilan)</label><input class="input" id="p_w" value="${esc((p.width_options || []).join(", "))}" placeholder="50 sm, 100 sm"></div>
      <div class="field"><label>Ranglar (vergul bilan)</label><input class="input" id="p_col" value="${esc((p.color_options || []).join(", "))}" placeholder="Oq, Qora"></div>
      <div class="row2">
        <div class="field"><label>Ulgurji: miqdordan</label><input class="input" id="p_wq" type="number" inputmode="decimal" value="${esc(p.wholesale_qty ?? "")}"></div>
        <div class="field"><label>Chegirma %</label><input class="input" id="p_wd" type="number" inputmode="numeric" value="${esc(p.wholesale_discount)}"></div>
      </div>
      <label class="check"><input type="checkbox" id="p_pop" ${p.is_popular ? "checked" : ""}> 🔥 Ommabop bo'limida ko'rsatish</label>
      <label class="check"><input type="checkbox" id="p_act" ${p.is_active ? "checked" : ""}> Sotuvda (mijozlarga ko'rinadi)</label>
      <button class="btn block" id="p_save">Saqlash</button>
    </div>`, () => {
      document.getElementById("p_save").addEventListener("click", async () => {
        const v = (id) => document.getElementById(id).value.trim();
        const list = (id) => v(id).split(",").map((x) => x.trim()).filter(Boolean);
        const body = {
          category_id: +v("p_cat"), name: v("p_name"), description: v("p_desc"), image_url: v("p_img") || null, unit: v("p_unit"),
          price: parseInt(v("p_price"), 10), min_qty: parseFloat(v("p_min")) || 0,
          code_options: list("p_code"), thickness_options: list("p_th"), width_options: list("p_w"), color_options: list("p_col"),
          wholesale_qty: v("p_wq") ? parseFloat(v("p_wq")) : null, wholesale_discount: parseInt(v("p_wd"), 10) || 0,
          is_popular: document.getElementById("p_pop").checked, is_active: document.getElementById("p_act").checked, sort: p.sort || 0,
        };
        if (body.name.length < 2 || isNaN(body.price)) return toast("Nomi va narxini kiriting", true);
        try {
          if (isNew) await api.post("/api/admin/products", body);
          else await api.put(`/api/admin/products/${p.id}`, body);
          closeSheet(); toast("✓ Saqlandi");
          await reloadCatalog();
          state.admin.products = await api.get("/api/admin/products");
          render();
        } catch (e) { toast(e.message, true); }
      });
    });
  }

  async function reloadCatalog() {
    const cat = await api.get("/api/catalog");
    state.categories = cat.categories;
    state.products = cat.products;
  }

  // ---------------- Blocked screens ----------------
  function gate(title, text, btn) {
    tabbar.classList.add("hidden");
    app.innerHTML = `<div class="success fade-in"><div class="brand-logo" style="width:84px;height:84px;margin:0 auto 22px">${LOGO_IMG}</div>
      <h2>${title}</h2><p>${text}</p>${btn || ""}</div>`;
    const c = document.getElementById("closeapp");
    if (c) c.addEventListener("click", () => tg && tg.close());
  }

  // ---------------- Theme & boot ----------------
  function applyTheme() {
    const dark = tg && tg.colorScheme ? tg.colorScheme === "dark" : window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches;
    document.documentElement.dataset.theme = dark ? "dark" : "light";
    if (tg && tg.setHeaderColor) {
      try { tg.setHeaderColor(dark ? "#0D1411" : "#0B3D2E"); tg.setBackgroundColor(dark ? "#0D1411" : "#F3F5F4"); tg.setBottomBarColor && tg.setBottomBarColor(dark ? "#151F1A" : "#FFFFFF"); } catch (e) {}
    }
  }

  async function boot() {
    document.querySelector(".boot-logo").innerHTML = LOGO_IMG;
    if (tg) {
      tg.ready();
      tg.expand();
      try { tg.disableVerticalSwipes && tg.disableVerticalSwipes(); } catch (e) {}
      tg.BackButton && tg.BackButton.onClick(back);
      tg.onEvent && tg.onEvent("themeChanged", () => { applyTheme(); render(); });
    }
    applyTheme();

    if (!DEMO && !DEV_USER && !(tg && tg.initData)) {
      return gate("Telegram orqali oching", "Bu do'kon Telegram ichida ishlaydi. Botimizga kirib, <b>🛍 Do'konni ochish</b> tugmasini bosing.");
    }
    try {
      state.config = await api.get("/api/config");
      state.user = await api.get("/api/me");
      await reloadCatalog();
    } catch (e) {
      if (e.detail === "not_registered")
        return gate("Avval ro'yxatdan o'ting", "Buyurtma berish uchun botda qisqa ro'yxatdan o'ting — atigi 1 daqiqa.", `<button class="btn block" id="closeapp">Botga qaytish</button>`);
      if (e.detail === "blocked") return gate("Kirish cheklangan", "Iltimos, administrator bilan bog'laning.");
      if (e.detail === "pending") return gate("Hisobingiz tasdiqlanmoqda", "Menejerimiz do'koningiz ma'lumotlarini tekshiryapti. Tasdiqlangach, botda xabar beramiz.", `<button class="btn block" id="closeapp">Botga qaytish</button>`);
      return gate("Ulanishda xatolik", esc(e.message), `<button class="btn block" onclick="location.reload()">Qayta urinish</button>`);
    }
    render();
    loadOrders();
    if (state.config.is_admin) loadAdmin();
  }

  // ---------------- Demo (preview) mode ----------------
  const Mock = (() => {
    const cats = [{ id: 1, name: "Oq plyonka", icon: "⚪" }, { id: 2, name: "Ko'k plyonka", icon: "🔵" }, { id: 3, name: "Qora plyonka", icon: "⚫" }];
    let pid = 0;
    const CODES = ["01", "03", "04", "05", "06", "07", "08", "09"];
    const C = { 1: ["Oq polietilen plyonka", "Oq", "/assets/plyonka-oq.jpg", "Yorug'likni yaxshi o'tkazadi. Issiqxona, qurilish va qadoqlash uchun."], 2: ["Ko'k polietilen plyonka", "Ko'k", "/assets/plyonka-kok.jpg", "Yomg'ir, qor va changdan himoya. Tom yopish va yuklarni o'rash uchun."], 3: ["Qora polietilen plyonka", "Qora", "/assets/plyonka-qora.jpg", "Yorug'lik o'tkazmaydi. Mulcha va gidroizolyatsiya uchun."] };
    const TH = ["01", "03", "04", "05", "06", "07", "08", "09"];
    const P = (cat, sizes, th, base) => ({ id: ++pid, category_id: cat, name: C[cat][0], description: C[cat][3], image_url: C[cat][2], unit: "rulon", price: 0,
      variant_prices: Object.fromEntries(sizes.flatMap((w, si) => th.map((t, ti) => [`${w}|${t}`, base + si * 180000 + ti * 35000]))),
      min_qty: 1, code_options: [], thickness_options: th, width_options: sizes, color_options: [C[cat][1]], wholesale_qty: null, wholesale_discount: 0, is_popular: true, is_active: true, sort: pid });
    const prods = [P(1, ["150 sm", "2 m", "6 m"], TH, 380000), P(2, ["150 sm", "2 m", "6 m"], TH, 400000), P(3, ["2 m"], ["01", "02", ...TH.slice(1)], 420000)];
    const LABELS = { new: "🟡 Qabul qilindi", production: "🔵 Ishlab chiqarilmoqda", ready: "🟢 Tayyor", delivering: "🚚 Yo'lda", done: "✅ Yetkazildi", cancelled: "❌ Bekor qilindi" };
    const PAYS = { cash: "💵 Naqd", click: "Click", payme: "Payme", transfer: "🏦 Pul o'tkazma" };
    const me = { id: 1, tg_id: 1, full_name: "Aziz Karimov", phone: "+998 90 123 45 67", client_type: "company", company_name: "Baraka Market", inn: "301234567", address: "Toshkent, Chilonzor 9-kvartal" };
    const mk = (id, status, items, ago, extra = {}) => {
      const its = items.map(([pidx, qty, opts]) => { const p = prods[pidx]; const l = lineCalc(p, qty, opts); return { product_id: p.id, name: p.name, unit: p.unit, options: opts, qty, unit_price: unitPrice(p, opts), discount: l.disc, total: l.total }; });
      const sub = its.reduce((s, i) => s + i.total + i.discount, 0), disc = its.reduce((s, i) => s + i.discount, 0);
      return { id, status, status_label: LABELS[status], delivery_type: "delivery", address: me.address, lat: null, lon: null, payment_method: "cash", payment_label: PAYS.cash, comment: null, subtotal: sub, discount: disc, total: sub - disc, created_at: new Date(Date.now() - ago * 3600e3).toISOString(), items: its, user: me, ...extra };
    };
    let orders = [
      mk(1042, "production", [[0, 12, { Eni: "2 m", Qalinlik: "05", Rang: "Oq" }], [1, 8, { Eni: "6 m", Qalinlik: "07", Rang: "Ko'k" }]], 5),
      mk(1031, "done", [[2, 20, { Eni: "2 m", Qalinlik: "03", Rang: "Qora" }]], 96, { payment_method: "transfer", payment_label: PAYS.transfer }),
    ];
    let nextId = 1043;
    const wait = (v) => new Promise((r) => setTimeout(() => r(JSON.parse(JSON.stringify(v))), 180));
    const err = (m) => Promise.reject(Object.assign(new Error(m), { status: 400 }));
    function handle(method, path, body) {
      const [p, q] = path.split("?");
      if (p === "/api/config") return wait({ brand: "Palma Plast 777", is_admin: true, statuses: LABELS, payments: PAYS, settings: { shop_open: "1", support_phone: "+998 90 000 00 00", support_username: "openpalma", working_hours: "Du–Sha, 09:00–18:00", pickup_address: "Toshkent, Sergeli sanoat zonasi", banner_title: "Zavod narxida polietilen plyonka", banner_text: "Oq, ko'k va qora · 150 sm, 2 m, 6 m · ulgurji va chakana", delivery_note: "Yetkazib berish narxi operator bilan kelishiladi", min_order_sum: "0" } });
      if (p === "/api/me" && method === "GET") return wait(me);
      if (p === "/api/me" && method === "PATCH") { Object.assign(me, body); return wait(me); }
      if (p === "/api/catalog" || p === "/api/admin/products" && method === "GET")
        return wait({ categories: cats, products: p === "/api/catalog" ? prods.filter((x) => x.is_active) : prods });
      if (p === "/api/orders" && method === "GET") return wait(orders.filter((o) => o.user === me));
      if (p === "/api/orders" && method === "POST") {
        const o = mk(nextId++, "new", [], 0, { delivery_type: body.delivery_type, address: body.address, lat: body.lat, lon: body.lon, payment_method: body.payment_method, payment_label: PAYS[body.payment_method], comment: body.comment || null });
        body.items.forEach((it) => { const pr = prods.find((x) => x.id === it.product_id); const l = lineCalc(pr, it.qty, it.options); o.items.push({ product_id: pr.id, name: pr.name, unit: pr.unit, options: it.options, qty: it.qty, unit_price: unitPrice(pr, it.options), discount: l.disc, total: l.total }); o.subtotal += l.gross; o.discount += l.disc; });
        o.total = o.subtotal - o.discount;
        orders.unshift(o);
        return wait(o);
      }
      let m = p.match(/^\/api\/orders\/(\d+)\/cancel$/);
      if (m) { const o = orders.find((x) => x.id === +m[1]); if (o.status !== "new") return err("Bekor qilib bo'lmaydi"); o.status = "cancelled"; o.status_label = LABELS.cancelled; return wait(o); }
      if (p === "/api/admin/stats") {
        const ok = orders.filter((o) => o.status !== "cancelled");
        const today = ok.filter((o) => Date.now() - new Date(o.created_at) < 86400e3);
        return wait({ today: { orders: today.length, sum: today.reduce((s, o) => s + o.total, 0) }, period: { orders: ok.length, sum: ok.reduce((s, o) => s + o.total, 0) }, active_orders: orders.filter((o) => ["new", "production", "ready", "delivering"].includes(o.status)).length, clients: 128 });
      }
      if (p === "/api/admin/orders") {
        const st = new URLSearchParams(q || "").get("status");
        let list = orders;
        if (st === "active") list = orders.filter((o) => ["new", "production", "ready", "delivering"].includes(o.status));
        else if (st) list = orders.filter((o) => o.status === st);
        return wait({ items: list, total: list.length });
      }
      m = p.match(/^\/api\/admin\/orders\/(\d+)\/status$/);
      if (m) { const o = orders.find((x) => x.id === +m[1]); o.status = body.status; o.status_label = LABELS[body.status]; return wait(o); }
      if (p === "/api/admin/products" && method === "POST") { const np = { ...body, id: ++pid }; prods.push(np); return wait(np); }
      m = p.match(/^\/api\/admin\/products\/(\d+)$/);
      if (m && method === "PUT") { const i = prods.findIndex((x) => x.id === +m[1]); prods[i] = { ...body, id: +m[1] }; return wait(prods[i]); }
      return err("Demo: " + p);
    }
    return { handle };
  })();

  boot();
})();
