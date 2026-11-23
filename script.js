// ===== Каталог — отредактируйте под свой ассортимент =====
const CATEGORIES = [
  { name: "Смартфоны", icon: "i-phone" },
  { name: "Ноутбуки", icon: "i-laptop" },
  { name: "Аудио", icon: "i-headphones" },
  { name: "Гаджеты", icon: "i-watch" },
  { name: "Аксессуары", icon: "i-plug" },
];

const PRODUCTS = [
  { id: 1, name: "Смартфон Nova X", cat: "Смартфоны", price: 49990, old: 59990, icon: "i-phone", rating: 4.8, reviews: 312, pop: 10 },
  { id: 2, name: "Смартфон Lite 12", cat: "Смартфоны", price: 19990, icon: "i-phone", rating: 4.5, reviews: 158, pop: 7 },
  { id: 3, name: "Ноутбук AirBook 14", cat: "Ноутбуки", price: 89990, old: 99990, icon: "i-laptop", rating: 4.9, reviews: 241, pop: 9, tag: "Хит" },
  { id: 4, name: "Ноутбук ProBook 16", cat: "Ноутбуки", price: 129990, old: 149990, icon: "i-laptop", rating: 4.7, reviews: 96, pop: 6 },
  { id: 5, name: "Наушники SoundPods", cat: "Аудио", price: 8990, icon: "i-headphones", rating: 4.6, reviews: 527, pop: 8 },
  { id: 6, name: "Колонка BoomBox Mini", cat: "Аудио", price: 5490, icon: "i-speaker", rating: 4.4, reviews: 203, pop: 4 },
  { id: 7, name: "Смарт-часы Pulse 3", cat: "Гаджеты", price: 14990, icon: "i-watch", rating: 4.7, reviews: 188, pop: 8, tag: "Новинка" },
  { id: 8, name: "Планшет Tab S", cat: "Гаджеты", price: 34990, icon: "i-tablet", rating: 4.5, reviews: 74, pop: 5 },
  { id: 9, name: "Игровая консоль Play", cat: "Гаджеты", price: 54990, icon: "i-gamepad", rating: 4.9, reviews: 403, pop: 9 },
  { id: 10, name: "Зарядка FastCharge 65W", cat: "Аксессуары", price: 2490, icon: "i-plug", rating: 4.6, reviews: 611, pop: 6 },
  { id: 11, name: "Power Bank 20000", cat: "Аксессуары", price: 3290, old: 3990, icon: "i-battery", rating: 4.5, reviews: 289, pop: 5 },
  { id: 12, name: "Камера ActionCam 4K", cat: "Гаджеты", price: 22990, icon: "i-camera", rating: 4.3, reviews: 57, pop: 3 },
];

// ===== Утилиты =====
const $ = (s) => document.querySelector(s);
const fmt = (n) => n.toLocaleString("ru-RU") + " ₽";
const icon = (id, cls = "ic") => `<svg class="${cls}" aria-hidden="true"><use href="#${id}"/></svg>`;
const byId = (id) => PRODUCTS.find((p) => p.id === Number(id));
const plural = (n, [one, few, many]) => {
  const m10 = n % 10, m100 = n % 100;
  if (m10 === 1 && m100 !== 11) return one;
  if (m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14)) return few;
  return many;
};

const state = { cat: "Все", query: "", sort: "popular" };
let cart = load();

function load() {
  try { return JSON.parse(localStorage.getItem("ibuy-cart")) || {}; } catch { return {}; }
}
function save() {
  try { localStorage.setItem("ibuy-cart", JSON.stringify(cart)); } catch {}
}

// ===== Категории =====
function renderCats() {
  $("#cats").innerHTML = CATEGORIES.map((c) => {
    const n = PRODUCTS.filter((p) => p.cat === c.name).length;
    return `<button class="cat" data-goto="${c.name}">
      <span class="cat__icon">${icon(c.icon)}</span>
      <span><span class="cat__name">${c.name}</span><br><span class="cat__count">${n} ${plural(n, ["товар", "товара", "товаров"])}</span></span>
    </button>`;
  }).join("");
}

// ===== Каталог =====
function renderChips() {
  $("#chips").innerHTML = ["Все", ...CATEGORIES.map((c) => c.name)]
    .map((c) => `<button class="chip" data-cat="${c}" aria-pressed="${c === state.cat}">${c}</button>`)
    .join("");
}

function renderProducts() {
  const q = state.query.trim().toLowerCase();
  let list = PRODUCTS.filter((p) => (state.cat === "Все" || p.cat === state.cat) && p.name.toLowerCase().includes(q));
  const sorters = {
    popular: (a, b) => b.pop - a.pop,
    cheap: (a, b) => a.price - b.price,
    expensive: (a, b) => b.price - a.price,
  };
  list.sort(sorters[state.sort]);

  $("#empty").hidden = list.length > 0;
  $("#resultCount").textContent = list.length ? `${list.length} ${plural(list.length, ["товар", "товара", "товаров"])}` : "";
  $("#products").innerHTML = list.map((p, i) => {
    const sale = p.old ? Math.round((1 - p.price / p.old) * 100) : 0;
    const tag = sale ? `<span class="tag tag--sale">−${sale}%</span>` : p.tag ? `<span class="tag">${p.tag}</span>` : "";
    return `<article class="product" style="animation-delay:${Math.min(i, 8) * 40}ms">
      <div class="product__art">${tag}${icon(p.icon)}</div>
      <span class="product__cat">${p.cat}</span>
      <h3 class="product__name">${p.name}</h3>
      <div class="rating">${icon("i-star")}<strong>${p.rating.toString().replace(".", ",")}</strong> · ${p.reviews} ${plural(p.reviews, ["отзыв", "отзыва", "отзывов"])}</div>
      <div class="product__bottom">
        <div class="product__price">${p.old ? `<span class="price-old">${fmt(p.old)}</span>` : ""}${fmt(p.price)}</div>
        <button class="add-btn" data-add="${p.id}" aria-label="Добавить «${p.name}» в корзину">${icon("i-plus")}</button>
      </div>
    </article>`;
  }).join("");
}

function setCat(cat) {
  state.cat = cat;
  renderChips();
  renderProducts();
}

// ===== Корзина =====
function cartCount() { return Object.values(cart).reduce((s, n) => s + n, 0); }
function cartTotal() { return Object.entries(cart).reduce((s, [id, n]) => s + byId(id).price * n, 0); }

function renderCart() {
  const ids = Object.keys(cart).filter(byId);
  const count = cartCount();
  $("#cartCount").textContent = count;
  $("#cartCount").hidden = count === 0;
  $("#cartTotal").textContent = fmt(cartTotal());
  $("#checkoutTotal").textContent = fmt(cartTotal());
  $("#toCheckout").disabled = count === 0;
  $("#cartItems").innerHTML = ids.length
    ? ids.map((id) => {
        const p = byId(id);
        return `<div class="cart-item">
          <div class="cart-item__art">${icon(p.icon)}</div>
          <div class="cart-item__info">
            <div class="cart-item__name">${p.name}</div>
            <div class="cart-item__price">${fmt(p.price * cart[id])}</div>
          </div>
          <div class="qty">
            <button data-dec="${id}" aria-label="Уменьшить количество">${icon("i-minus", "ic ic--sm")}</button>
            <span aria-label="Количество">${cart[id]}</span>
            <button data-inc="${id}" aria-label="Увеличить количество">${icon("i-plus", "ic ic--sm")}</button>
          </div>
        </div>`;
      }).join("")
    : `<div class="cart__empty">${icon("i-cart")}<p>В корзине пока пусто</p></div>`;
}

function changeQty(id, d) {
  cart[id] = (cart[id] || 0) + d;
  if (cart[id] <= 0) delete cart[id];
  save();
  renderCart();
}

function showView(name) {
  $("#cartView").hidden = name !== "cart";
  $("#checkoutView").hidden = name !== "checkout";
  $("#doneView").hidden = name !== "done";
  $("#cartTitle").textContent = name === "checkout" ? "Оформление заказа" : "Корзина";
}

let lastFocus = null;
function openCart() {
  lastFocus = document.activeElement;
  showView("cart");
  $("#cart").classList.add("open");
  $("#cart").setAttribute("aria-hidden", "false");
  $("#cartOpen").setAttribute("aria-expanded", "true");
  $("#overlay").hidden = false;
  document.body.style.overflow = "hidden";
  setTimeout(() => $("#cartClose").focus(), 50);
}
function closeCart() {
  if (!$("#cart").classList.contains("open")) return;
  $("#cart").classList.remove("open");
  $("#cart").setAttribute("aria-hidden", "true");
  $("#cartOpen").setAttribute("aria-expanded", "false");
  $("#overlay").hidden = true;
  document.body.style.overflow = "";
  if (lastFocus) lastFocus.focus();
}

// Удерживаем фокус внутри открытой корзины
$("#cart").addEventListener("keydown", (e) => {
  if (e.key !== "Tab") return;
  const f = [...$("#cart").querySelectorAll("button, input, select, textarea, a[href]")].filter((el) => !el.disabled && el.offsetParent !== null);
  if (!f.length) return;
  const first = f[0], last = f[f.length - 1];
  if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
  else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
});

// ===== Уведомление =====
let toastTimer;
function toast(msg) {
  const t = $("#toast");
  t.textContent = msg;
  t.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove("show"), 2200);
}

// ===== Валидация форм =====
const PHONE_RE = /^\+?[\d\s()-]{10,18}$/;
function check(input, errEl, test, msg) {
  const ok = test(input.value.trim());
  input.setAttribute("aria-invalid", String(!ok));
  input.setAttribute("aria-describedby", errEl.id);
  errEl.textContent = ok ? "" : msg;
  return ok;
}
function validate(fields) {
  let firstBad = null;
  fields.forEach(([input, err, test, msg]) => {
    if (!check(input, err, test, msg) && !firstBad) firstBad = input;
  });
  if (firstBad) firstBad.focus();
  return !firstBad;
}
const notEmpty = (v) => v.length >= 2;
const isPhone = (v) => PHONE_RE.test(v) && v.replace(/\D/g, "").length >= 10;

// Повторная проверка при уходе с поля
document.querySelectorAll(".field input[required]").forEach((input) => {
  input.addEventListener("blur", () => {
    if (input.getAttribute("aria-invalid") !== "true") return;
    const err = $("#" + input.id + "Err");
    input.type === "tel"
      ? check(input, err, isPhone, "Введите номер телефона, например +7 900 000-00-00")
      : check(input, err, notEmpty, "Заполните это поле");
  });
});

// ===== События =====
$("#cats").addEventListener("click", (e) => {
  const b = e.target.closest("[data-goto]");
  if (!b) return;
  setCat(b.dataset.goto);
  $("#catalog").scrollIntoView();
});
$("#chips").addEventListener("click", (e) => {
  const b = e.target.closest("[data-cat]");
  if (b) setCat(b.dataset.cat);
});
let searchTimer;
$("#search").addEventListener("input", (e) => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => { state.query = e.target.value; renderProducts(); }, 150);
});
$("#sort").addEventListener("change", (e) => { state.sort = e.target.value; renderProducts(); });
$("#resetFilters").addEventListener("click", () => {
  state.query = ""; $("#search").value = "";
  setCat("Все");
});

document.addEventListener("click", (e) => {
  const b = e.target.closest("[data-add]");
  if (!b) return;
  changeQty(b.dataset.add, 1);
  const c = $("#cartCount");
  c.classList.remove("bump"); void c.offsetWidth; c.classList.add("bump");
  setTimeout(() => c.classList.remove("bump"), 200);
  if (b.classList.contains("add-btn")) {
    b.classList.add("added");
    b.innerHTML = icon("i-check");
    setTimeout(() => { b.classList.remove("added"); b.innerHTML = icon("i-plus"); }, 1200);
  }
  toast(`«${byId(b.dataset.add).name}» в корзине`);
});

$("#cartItems").addEventListener("click", (e) => {
  const inc = e.target.closest("[data-inc]");
  const dec = e.target.closest("[data-dec]");
  if (inc) changeQty(inc.dataset.inc, 1);
  if (dec) changeQty(dec.dataset.dec, -1);
});

$("#cartOpen").addEventListener("click", openCart);
$("#cartClose").addEventListener("click", closeCart);
$("#overlay").addEventListener("click", closeCart);
$("#doneClose").addEventListener("click", closeCart);
document.addEventListener("keydown", (e) => { if (e.key === "Escape") { closeCart(); closeNav(); } });

$("#toCheckout").addEventListener("click", () => { showView("checkout"); $("#coName").focus(); });
$("#backToCart").addEventListener("click", () => showView("cart"));
$("#checkoutView").addEventListener("submit", (e) => {
  e.preventDefault();
  const ok = validate([
    [$("#coName"), $("#coNameErr"), notEmpty, "Укажите имя"],
    [$("#coPhone"), $("#coPhoneErr"), isPhone, "Введите номер телефона, например +7 900 000-00-00"],
    [$("#coAddress"), $("#coAddressErr"), notEmpty, "Укажите адрес доставки"],
  ]);
  if (!ok) return;
  // Здесь заказ можно отправить на сервер, в Telegram или CRM
  cart = {};
  save();
  renderCart();
  e.target.reset();
  showView("done");
  $("#doneClose").focus();
});

$("#leadForm").addEventListener("submit", (e) => {
  e.preventDefault();
  const ok = validate([
    [$("#leadName"), $("#leadNameErr"), notEmpty, "Укажите, как к вам обращаться"],
    [$("#leadPhone"), $("#leadPhoneErr"), isPhone, "Введите номер телефона, например +7 900 000-00-00"],
  ]);
  if (!ok) return;
  // Здесь заявку можно отправить на сервер, в Telegram или CRM
  e.target.reset();
  $("#leadOk").hidden = false;
});

// Мобильное меню
function closeNav() {
  $("#nav").classList.remove("open");
  $("#burger").setAttribute("aria-expanded", "false");
  $("#burger").setAttribute("aria-label", "Открыть меню");
  $("#burger").innerHTML = icon("i-menu");
}
$("#burger").addEventListener("click", () => {
  const open = $("#nav").classList.toggle("open");
  $("#burger").setAttribute("aria-expanded", String(open));
  $("#burger").setAttribute("aria-label", open ? "Закрыть меню" : "Открыть меню");
  $("#burger").innerHTML = icon(open ? "i-x" : "i-menu");
});
$("#nav").addEventListener("click", (e) => { if (e.target.tagName === "A") closeNav(); });

$("#year").textContent = new Date().getFullYear();

renderCats();
renderChips();
renderProducts();
renderCart();
