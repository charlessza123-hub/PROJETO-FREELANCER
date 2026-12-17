import { createServer } from "node:http";
import { readFileSync, existsSync } from "node:fs";
import { DatabaseSync } from "node:sqlite";
import { randomUUID } from "node:crypto";
import Stripe from "stripe";
const key = process.env.STRIPE_SECRET_KEY,
  stripe = key?.startsWith("sk_test_") ? new Stripe(key) : null;
const db = new DatabaseSync("demo.sqlite");
db.exec("CREATE TABLE IF NOT EXISTS shops(id TEXT PRIMARY KEY, data TEXT)");
const items = [
  [40, "Sweet Strawberries", "1 lb", 449, 0, 599],
  [32, "Whole Milk", "1 gallon", 379, 1],
  [16, "Red Apples", "1 lb", 249, 0],
  [23, "Free Range Eggs", "12 pack", 549, 1, 649],
  [17, "Beef Steak", "12 oz", 1099, 2],
  [31, "Fresh Lemons", "4 pack", 299, 0],
  [21, "Cucumber", "Each", 129, 0],
  [27, "Wildflower Honey", "12 oz", 749, 3],
  [29, "Fruit Juice", "1 liter", 399, 4],
  [30, "Green Kiwi", "3 pack", 349, 0],
  [19, "Chicken", "1 lb", 699, 2],
  [25, "Green Bell Pepper", "Each", 149, 0],
  [28, "Ice Cream", "1 pint", 499, 1],
  [38, "Long Grain Rice", "2 lb", 359, 3],
  [42, "Spring Water", "1 liter", 159, 4],
  [24, "Fish Steak", "8 oz", 899, 2],
  [35, "Potatoes", "3 lb", 449, 0],
  [37, "Red Onions", "1 lb", 179, 0],
];
function seed() {
  const products = items.map(([img, name, unit, price, cat, old], i) => ({
    id: i + 1,
    img,
    name,
    unit,
    price,
    cat,
    old,
    stock: 26 + i,
  }));
  const orders = [
    "New",
    "Assigned",
    "On the way",
    "Delivered",
    "Delivered",
    "Delivered",
    "Delivered",
  ].map((status, i) => {
    const lines = [products[i], products[i + 1]].map((p) => ({ ...p, qty: 2 }));
    return {
      id: 1047 - i,
      lines,
      status,
      total: lines.reduce((a, p) => a + p.price * p.qty, 399),
      driver: i ? (i === 2 || i === 5 ? "Sam" : "Mia") : "",
      name: [
        "Evan Brooks",
        "Lily Chen",
        "Owen Bell",
        "Alex Reed",
        "Ava Diaz",
        "Joe Hall",
        "Robin Lee",
      ][i],
      address:
        213 +
        i * 52 +
        " " +
        ["Pine", "Broad", "Market", "Cedar", "Lake", "Park", "West"][i] +
        " St, Portland",
      method: i % 2 ? "Cash" : "Card · demo",
      time: Date.now() - 60000 * (i * 21 + 6),
    };
  });
  return { products, orders, version: 0 };
}
const files = {
  "/": "public/index.html",
  "/icons.js": "node_modules/lucide/dist/umd/lucide.min.js",
  "/sans.woff2":
    "node_modules/@fontsource-variable/dm-sans/files/dm-sans-latin-wght-normal.woff2",
  "/serif.woff2":
    "node_modules/@fontsource-variable/fraunces/files/fraunces-latin-wght-normal.woff2",
};
const check = (ok, m = "Invalid request") => {
  if (!ok) throw Error(m);
};
const str = (v, n = 80) => {
  check(typeof v === "string" && v.trim() && v.length <= n);
  return v.trim();
};
createServer(async (req, res) => {
  try {
    const path = new URL(req.url, "http://local").pathname;
    if (path != "/api") {
      const file =
        files[path] ||
        (/^\/(\d+\.webp|hero.jpg|app.js|style.css)$/.test(path) &&
          "public" + path);
      if (!file || !existsSync(file)) {
        res.writeHead(404);
        return res.end();
      }
      res.setHeader(
        "Content-Type",
        {
          html: "text/html; charset=utf-8",
          js: "text/javascript",
          css: "text/css",
          woff2: "font/woff2",
          jpg: "image/jpeg",
          webp: "image/webp",
        }[file.split(".").pop()],
      );
      return res.end(readFileSync(file));
    }
    res.setHeader("Cache-Control", "no-store");
    res.setHeader("Content-Type", "application/json");
    let id = req.headers.cookie?.match(/(?:^|; )fresh=([a-f0-9-]{36})/)?.[1];
    if (!id) {
      id = randomUUID();
      res.setHeader(
        "Set-Cookie",
        "fresh=" + id + "; Path=/; HttpOnly; SameSite=Lax; Max-Age=604800",
      );
    }
    let raw = "";
    for await (const c of req) {
      raw += c;
      check(raw.length < 20000);
    }
    const b = JSON.parse(raw || "{}"),
      get = () =>
        JSON.parse(
          db.prepare("select data from shops where id=?").get(id)?.data ||
            "null",
        );
    let s = get(),
      initial = !s;
    if (!s) s = seed();
    const find = (k) => s.products.find((p) => p.id === Number(k));
    let url;
    if (req.method === "POST") {
      check(req.headers["content-type"] === "application/json");
      check(b.v === s.version, "Shop updated. Refresh and retry.");
      if (b.action === "product") {
        const p = b.id ? find(b.id) : { id: s.products.length + 1 };
        check(
          p &&
            Number.isInteger(b.price) &&
            b.price > 0 &&
            b.price < 1000000 &&
            Number.isInteger(b.stock) &&
            b.stock >= 0 &&
            b.stock <= 9999 &&
            items.some((i) => i[0] === b.img) &&
            [0, 1, 2, 3, 4].includes(b.cat),
        );
        Object.assign(p, {
          name: str(b.name),
          unit: str(b.unit),
          price: b.price,
          stock: b.stock,
          img: b.img,
          cat: b.cat,
          old: null,
        });
        if (!b.id) s.products.push(p);
      } else if (b.action === "order") {
        const lines = Object.entries(b.cart).map(([k, qty]) => {
          const p = find(k);
          check(
            p &&
              String(p.id) === k &&
              Number.isInteger(qty) &&
              qty > 0 &&
              qty <= p.stock,
            "Check stock before ordering.",
          );
          p.stock -= qty;
          return { ...p, qty };
        });
        check(lines.length && ["Card", "Wallet", "Cash"].includes(b.method));
        const sum = lines.reduce((a, p) => a + p.price * p.qty, 0),
          total = sum + (sum >= 3500 ? 0 : 399);
        const o = {
          id: s.orders[0].id + 1,
          lines,
          total,
          name: str(b.name),
          address: str(b.address, 180),
          driver: "",
          status: "New",
          method: b.method,
          time: Date.now(),
          mine: true,
        };
        if (b.method !== "Cash") {
          if (stripe) {
            const base = new URL(process.env.PUBLIC_URL).origin;
            const pay = await stripe.checkout.sessions.create({
              mode: "payment",
              payment_method_types: ["card"],
              line_items: [
                {
                  quantity: 1,
                  price_data: {
                    currency: "usd",
                    unit_amount: total,
                    product_data: { name: "FreshGo #" + o.id },
                  },
                },
              ],
              success_url: base + "/?paid=" + o.id,
              cancel_url: base + "/?cancel=" + o.id,
            });
            check(get()?.version === s.version, "Please retry.");
            o.session = pay.id;
            o.status = "Awaiting payment";
            url = pay.url;
          } else o.method += " · demo";
        }
        s.orders.unshift(o);
      } else {
        let o = s.orders.find((x) => x.id === b.id);
        check(o);
        if (b.action === "assign") {
          check(
            ["New", "Assigned"].includes(o.status) &&
              ["Mia", "Sam"].includes(b.driver),
          );
          o.driver = b.driver;
          o.status = "Assigned";
        } else if (b.action === "move") {
          check(
            o.driver === b.driver &&
              ["Assigned", "On the way"].includes(o.status),
          );
          o.status = o.status === "Assigned" ? "On the way" : "Delivered";
        } else if (b.action === "cancel" || b.action === "paid") {
          check(["New", "Awaiting payment"].includes(o.status));
          if (o.session) {
            const pay = await (b.action === "paid"
              ? stripe.checkout.sessions.retrieve(o.session)
              : stripe.checkout.sessions.expire(o.session));
            check(get()?.version === s.version, "Please refresh.");
            if (pay.payment_status === "paid" && pay.amount_total === o.total) {
              o.status = "New";
              o.method += " · Stripe test";
              delete o.session;
            } else check(pay.status === "expired", "Payment not confirmed");
          } else
            check(
              b.action === "cancel" &&
                o.method !== "Card · Stripe test" &&
                o.method !== "Wallet · Stripe test",
            );
          if (b.action === "cancel" || o.session) {
            o.status = "Cancelled";
            for (const l of o.lines) find(l.id).stock += l.qty;
          }
        } else check(false);
      }
      s.version++;
    }
    if (initial || req.method === "POST")
      db.prepare("INSERT OR REPLACE INTO shops VALUES (?,?)").run(
        id,
        JSON.stringify(s),
      );
    res.end(
      JSON.stringify({
        ...s,
        orders: s.orders.map(({ session, ...o }) => o),
        url,
        stripe: !!stripe,
      }),
    );
  } catch (e) {
    res.statusCode = 400;
    res.end(
      JSON.stringify({
        error: e.type ? "Payment service unavailable" : e.message,
      }),
    );
  }
}).listen(Number(process.env.PORT || 3000), "0.0.0.0");
