const $ = (q) => document.querySelector(q),
  dlg = $("dialog"),
  money = (n) => "$" + (n / 100).toFixed(2),
  esc = (x) =>
    String(x)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll('"', "&quot;"),
  icon = (n) => `<i data-lucide="${n}"></i>`;
const cats = ["Fruit & Veg", "Dairy & Eggs", "Meat & Fish", "Pantry", "Drinks"],
  symbols = ["apple", "milk", "fish", "wheat", "cup-soda"],
  steps = ["New", "Assigned", "On the way", "Delivered"];
let s,
  role = 0,
  tab = 0,
  cat = -1,
  q = "",
  saved = false,
  driver = "Mia",
  filter = "All",
  sort = "Featured",
  busy = false,
  timer;
let local = JSON.parse(
  localStorage.fresh || '{"cart":{},"favorites":[],"name":"","address":""}',
);
const save = () => (localStorage.fresh = JSON.stringify(local)),
  prod = (id) => s.products.find((p) => p.id === id),
  count = () => Object.values(local.cart).reduce((a, b) => a + b, 0),
  image = (p) => `<img src="/${p.img}.webp" alt="${esc(p.name)}">`;
function notify(t) {
  $("#toast").textContent = t;
  clearTimeout(timer);
  timer = setTimeout(() => ($("#toast").textContent = ""), 3100);
}
async function api(data) {
  const res = await fetch(
    "/api",
    data
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ ...data, v: s.version }),
        }
      : {},
  );
  const r = await res.json();
  if (!res.ok) throw Error(r.error);
  s = r;
}
async function act(data) {
  if (busy) return;
  busy = true;
  try {
    await api(data);
    dlg.close();
    if (s.url) {
      location.assign(s.url);
      return;
    }
    if (data.action === "order" || data.action === "paid") {
      local.cart = {};
      save();
      tab = 1;
      scrollTo(0, 0);
    }
    if (data.action === "move" && filter !== "All") filter = "All";
    render();
    notify(
      {
        order: "Order placed",
        product: "Inventory saved",
        assign: "Driver assigned",
        move: "Delivery updated",
        cancel: "Order cancelled",
      }[data.action] || "Order updated",
    );
  } catch (e) {
    if (dlg.open) {
      let msg = $("dialog output");
      if (msg) msg.textContent = e.message;
      else alert(e.message);
    } else notify(e.message);
  } finally {
    busy = false;
  }
}
function switchTo(r, t = 0) {
  notify("");
  role = r;
  tab = t;
  filter = "All";
  q = "";
  cat = -1;
  saved = false;
  render();
  scrollTo(0, 0);
}
function render() {
  $("#root").innerHTML =
    `<div class="bar"><div class="wrap flex"><span>${icon("truck")} Free delivery on orders $35+</span><nav>${["Shop", "Admin", "Driver"].map((n, i) => `<button class="${role === i ? "selected" : ""}" onclick="switchTo(${i})">${icon(["store", "layout-dashboard", "bike"][i])}${n}</button>`).join("")}</nav></div></div>
<header><div class="wrap flex"><button class="brand" onclick="switchTo(0)">${icon("sprout")}FreshGo</button>${
      role === 0
        ? `<button class="address" onclick="addressForm()">${icon("map-pin")}<div><small>Deliver to</small><b>${esc(local.address || "Portland, OR")}</b></div>${icon("chevron-down")}</button>
<label class="search">${icon("search")}<input type="search" placeholder="Search for groceries" value="${esc(q)}" oninput="q=this.value;tab=0;shop()"></label>
<button onclick="switchTo(0,1)" title="My orders">${icon("package")}<em>Orders</em></button>
<button title="Favorites" onclick="saved=!saved;tab=0;q='';cat=-1;render()">${icon("heart")}</button>
<button class="green" onclick="basket()">${icon("shopping-basket")}<em>Cart</em><b id="count">${count()}</b></button>`
        : `<nav>${(role === 1 ? ["Orders", "Products"] : ["Deliveries", "Earnings"]).map((x, i) => `<button class="${i === tab ? "active" : ""}" onclick="switchTo(${role},${i})">${x}</button>`).join("")}</nav>${role === 2 ? `<select aria-label="Driver" onchange="driver=this.value;filter='All';render()">${opts(["Mia", "Sam"], driver)}</select>` : '<b class="admin">Store manager</b>'}`
    }</div></header><main class="wrap"></main>`;
  if (role === 0 && !tab) shop();
  else dashboard();
  lucide.createIcons();
}
function opts(arr, current) {
  return arr
    .map((x) => `<option ${x === current ? "selected" : ""}>${esc(x)}</option>`)
    .join("");
}
function shop() {
  let products = s.products.filter(
    (p) =>
      (cat === -1 || cat === p.cat) &&
      (!saved || local.favorites.includes(p.id)) &&
      p.name.toLowerCase().includes(q.trim().toLowerCase()),
  );
  if (sort !== "Featured")
    products.sort(
      (a, b) => (a.price - b.price) * (sort === "Lowest price" ? 1 : -1),
    );
  $("main").innerHTML =
    `${!q && !saved && cat === -1 ? `<section class="hero"><div class="kicker">${icon("clock-3")} DELIVERY IN 30–45 MIN</div><h1>Fresh picks,<br>at your door.</h1><button class="green" onclick="$('#catalog').scrollIntoView({behavior:'smooth'})">Shop now ${icon("arrow-right")}</button></section>` : ""}
<div class="cats" id="catalog">${["All items", ...cats].map((c, i) => `<button class="${i - 1 === cat ? "active" : ""}" onclick="cat=${i - 1};shop()">${icon(i ? symbols[i - 1] : "layout-grid")}${c}</button>`).join("")}</div>
<div class="flex section"><h2>${saved ? "Favorites" : q ? "Search results" : cat === -1 ? "Popular picks" : cats[cat]}</h2><label>${icon("sliders-horizontal")}<select aria-label="Sort" onchange="sort=this.value;shop()">${opts(["Featured", "Lowest price", "Highest price"], sort)}</select></label></div>
<div class="grid">${products
      .map(
        (
          p,
        ) => `<article>${p.old ? `<strong>−${Math.round(100 - (100 * p.price) / p.old)}%</strong>` : ""}
<button class="heart ${local.favorites.includes(p.id) ? "love" : ""}" aria-label="Save ${esc(p.name)}" onclick="favorite(${p.id})">${icon("heart")}</button>
<div class="photo">${image(p)}</div><b>${esc(p.name)}</b><small>${esc(p.unit)}</small>
<div class="flex price"><div>${money(p.price)} ${p.old ? `<del>${money(p.old)}</del>` : ""}</div>${qty(p)}</div></article>`,
      )
      .join("")}</div>
${products.length ? "" : '<div class="empty">No items here yet.<button class="green" onclick="switchTo(0)">Browse all items</button></div>'}`;
  lucide.createIcons();
}
function favorite(id) {
  let a = local.favorites;
  local.favorites = a.includes(id) ? a.filter((k) => k !== id) : [...a, id];
  save();
  shop();
}
function qty(p) {
  let n = local.cart[p.id] || 0;
  return !p.stock && !n
    ? "Sold out"
    : `<div class="qty">${n ? `<button aria-label="Remove one" onclick="change(${p.id},-1)">${icon("minus")}</button>${n}` : ""}<button aria-label="Add ${esc(p.name)}" onclick="change(${p.id},1)" ${n >= p.stock ? "disabled" : ""}>${icon("plus")}</button></div>`;
}
function change(id, d) {
  let n = (local.cart[id] || 0) + d;
  if (n) local.cart[id] = n;
  else delete local.cart[id];
  save();
  $("#count").textContent = count();
  if (!tab) shop();
  if (dlg.open) basket();
}
function modal(title, html) {
  dlg.innerHTML = `<div class="flex"><h2>${title}</h2><button title="Close" onclick="dlg.close()">${icon("x")}</button></div>${html}<output></output>`;
  if (!dlg.open) dlg.showModal();
  lucide.createIcons();
}
function fields() {
  return `<label>Full name<input required maxlength="80" name="customer" autocomplete="name" value="${esc(local.name)}"></label><label>Delivery address<input name="address" autocomplete="street-address" required maxlength="180" placeholder="Street, apartment, city, ZIP" value="${esc(local.address)}"></label>`;
}
function addressForm() {
  modal(
    "Deliver to",
    `<form onsubmit="event.preventDefault();details(this);dlg.close();render()">${fields()}<button class="green">Save address</button></form>`,
  );
}
function details(f) {
  local.name = f.customer.value;
  local.address = f.address.value;
  save();
}
function basket(checkout = false) {
  const lines = s.products.filter((p) => local.cart[p.id]),
    sum = lines.reduce((a, p) => a + p.price * local.cart[p.id], 0),
    fee = sum >= 3500 ? 0 : 399;
  modal(
    checkout ? "Checkout" : `Your cart (${count()})`,
    !lines.length
      ? '<p>Your cart is empty.</p><button class="green" onclick="dlg.close();switchTo(0)">Shop groceries</button>'
      : `${checkout ? "" : lines.map((p) => `<div class="line">${image(p)}<div><b>${esc(p.name)}</b><small>${money(p.price)} · ${esc(p.unit)}</small></div>${qty(p)}</div>`).join("")}
<div class="summary"><div class="flex">Subtotal<b>${money(sum)}</b></div><div class="flex">Delivery<b>${fee ? money(fee) : "Free"}</b></div><div class="flex">Total<b>${money(sum + fee)}</b></div></div>
${
  checkout
    ? `<form onsubmit="event.preventDefault();details(this);act({action:'order',cart:local.cart,name:local.name,address:local.address,method:this.method.value})">${fields()}
<label>Payment method<select name="method"><option value="Cash">Cash on delivery</option><option value="Card">Card</option><option value="Wallet">Digital wallet</option></select></label>
<small>${s.stripe ? "Stripe test checkout · Wallets shown on eligible devices." : "Demo checkout · Card and wallet payments are simulated. No charges."} Use sample details.</small>
<button class="green">Place order · ${money(sum + fee)}</button><button type="button" onclick="basket()">Back to cart</button></form>`
    : `<button class="green wide" onclick="basket(true)">Checkout ${icon("arrow-right")}</button>`
}`,
  );
}
function dashboard() {
  const admin = role === 1,
    rider = role === 2,
    inventory = admin && tab;
  let list = s.orders.filter(
    (o) => admin || (rider ? o.driver === driver : o.mine),
  );
  let done = list.filter((o) => o.status === "Delivered"),
    active = list.filter((o) => ["Assigned", "On the way"].includes(o.status));
  let stats = admin
    ? [
        ["Total orders", list.length, "package"],
        ["New orders", list.filter((o) => o.status === "New").length, "clock"],
        ["In progress", active.length, "truck"],
        [
          "Delivered sales",
          money(done.reduce((a, o) => a + o.total, 0)),
          "banknote",
        ],
      ]
    : [
        ["Active stops", active.length, "map-pin"],
        ["Completed", done.length, "circle-check"],
        ["Earnings", money(done.length * 550), "wallet"],
      ];
  if (rider && tab) list = done;
  $("main").innerHTML =
    `<div class="section flex"><div><div class="kicker">${admin ? "STORE OPERATIONS" : rider ? "DRIVER PORTAL  /  " + driver.toUpperCase() : "FRESHGO DELIVERY"}</div><h2>${admin ? (tab ? "Product inventory" : "Order management") : rider ? (tab ? "Your earnings" : "Your deliveries") : "My orders"}</h2></div>${inventory ? '<button class="green" onclick="edit()">+ Add product</button>' : '<button class="outline" onclick="refresh()">' + icon("refresh-cw") + " Refresh</button>"}</div>
${
  inventory
    ? `<div class="grid">${s.products.map((p) => `<article><div class="photo">${image(p)}</div><b>${esc(p.name)}</b><small>${p.stock} in stock · ${money(p.price)}</small><button class="outline" onclick="edit(${p.id})">Edit product</button></article>`).join("")}</div>`
    : `${role ? `<div class="stats">${stats.map(([label, n, i]) => `<section>${icon(i)}${label}<h2>${n}</h2></section>`).join("")}</div>` : ""}
${role && !tab ? `<div class="cats">${["All", ...steps.filter((x) => !rider || x !== "New")].map((x) => `<button class="${filter === x ? "active" : ""}" onclick="filter='${x}';dashboard()">${x}</button>`).join("")}</div>` : ""}
<div class="orders ${admin ? "manager" : ""}">${
        list
          .filter((o) => filter === "All" || filter === o.status)
          .map((o) => {
            const idx = steps.indexOf(o.status);
            return `<section class="order">
<div><b>#FG${o.id}</b><small>${new Date(o.time).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" })}</small></div>
<div><b>${esc(o.name)}</b><small>${esc(o.address)}</small></div>
<div><b>${money(o.total)}</b><small>${o.method}</small></div>
<span class="badge s${idx}">${o.status}</span>
${admin ? (idx === 0 || idx === 1 ? `<select aria-label="Assign driver" onchange="act({action:'assign',id:${o.id},driver:this.value})"><option disabled ${!o.driver ? "selected" : ""}>Assign driver</option>${opts(["Mia", "Sam"], o.driver)}</select>` : `<b>${o.driver || "—"}</b>`) : rider ? `<b>${idx === 3 ? "Earned" : "Delivery pay"} · $5.50</b>` : `<b>${o.driver ? "Driver · " + o.driver : ""}</b>`}
<button class="outline" onclick="view(${o.id})">Details ${icon("chevron-right")}</button>
${
  !admin
    ? `<div class="route">${idx < 0 ? "" : steps.map((x, i) => `<span class="${idx >= i ? "reached" : ""}">${x}</span>`).join("")}</div>
${rider && idx < 3 ? `<button class="green wide" onclick="act({action:'move',id:${o.id},driver:driver})">${idx === 1 ? "Start delivery" : o.method === "Cash" ? "Confirm cash received & deliver" : "Mark delivered"} ${icon("arrow-right")}</button>` : ""}`
    : ""
}
</section>`;
          })
          .join("") || '<div class="empty">No orders here yet.</div>'
      }</div>`
}`;
  lucide.createIcons();
}
function view(id) {
  const o = s.orders.find((x) => x.id === id);
  modal(
    "Order #FG" + id,
    `<p>${esc(o.name)} · ${esc(o.address)}</p>${o.lines.map((l) => `<div class="line">${image(l)}<div>${l.qty} × ${esc(l.name)}</div><b>${money(l.qty * l.price)}</b></div>`).join("")}
<p>${o.method} · Delivery ${money(o.total - o.lines.reduce((a, p) => a + p.price * p.qty, 0))}</p><h3>Total ${money(o.total)}</h3>
${["New", "Awaiting payment"].includes(o.status) && !o.method.includes("Stripe") ? `<button class="outline" onclick="if(confirm('Cancel this order?'))act({action:'cancel',id:${id}})">Cancel order</button>` : ""}`,
  );
}
function edit(id) {
  const p = prod(id) || {
    name: "",
    unit: "",
    img: 40,
    cat: 0,
    price: 0,
    stock: 0,
  };
  modal(
    id ? "Edit product" : "Add product",
    `<form onsubmit="event.preventDefault();storeProduct(this,${id || 0})">
<label>Product name<input required maxlength="80" name="titleField" value="${esc(p.name)}"></label>
<label>Product photo<select name="img">${s.products
      .slice(0, 18)
      .map(
        (x) =>
          `<option value="${x.img}" ${x.img === p.img ? "selected" : ""}>${esc(x.name)}</option>`,
      )
      .join("")}</select></label>
<label>Category<select name="cat">${opts(cats, cats[p.cat])}</select></label>
<label>Unit<input required name="unit" value="${esc(p.unit)}"></label>
<label>Price ($)<input required name="price" type="number" min=".01" step=".01" value="${p.price / 100}"></label>
<label>In stock<input required name="stock" type="number" min="0" max="9999" value="${p.stock}"></label>
<button class="green">Save product</button></form>`,
  );
}
function storeProduct(f, id) {
  act({
    action: "product",
    id,
    name: f.titleField.value,
    unit: f.unit.value,
    price: Math.round(f.price.value * 100),
    stock: +f.stock.value,
    cat: f.cat.selectedIndex,
    img: +f.img.value,
  });
}
async function refresh() {
  await api();
  render();
}
async function start() {
  await refresh();
  let params = new URLSearchParams(location.search);
  for (let action of ["paid", "cancel"])
    if (params.has(action)) {
      history.replaceState(null, "", "/");
      tab = 1;
      await act({ action, id: +params.get(action) });
      render();
    }
}
start().catch(() => notify("Cannot connect. Refresh to try again."));
window.addEventListener("focus", () => {
  if (!busy && !dlg.open && (role || tab)) refresh();
});
dlg.addEventListener("click", (e) => {
  if (e.target === dlg && e.clientX < dlg.getBoundingClientRect().left)
    dlg.close();
});
