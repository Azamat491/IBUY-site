// Каталог товаров — отредактируйте этот список под свой ассортимент
const PRODUCTS = [
  { id: 1, name: "Смартфон Nova X", cat: "Смартфоны", price: 49990, old: 59990, icon: "📱", rating: 4.8, tag: "-17%" },
  { id: 2, name: "Смартфон Lite 12", cat: "Смартфоны", price: 19990, icon: "📱", rating: 4.5 },
  { id: 3, name: "Ноутбук AirBook 14", cat: "Ноутбуки", price: 89990, icon: "💻", rating: 4.9, tag: "Хит" },
  { id: 4, name: "Ноутбук ProBook 16", cat: "Ноутбуки", price: 129990, old: 149990, icon: "💻", rating: 4.7, tag: "-13%" },
  { id: 5, name: "Наушники SoundPods", cat: "Аудио", price: 8990, icon: "🎧", rating: 4.6 },
  { id: 6, name: "Колонка BoomBox Mini", cat: "Аудио", price: 5490, icon: "🔊", rating: 4.4 },
  { id: 7, name: "Смарт-часы Pulse 3", cat: "Гаджеты", price: 14990, icon: "⌚", rating: 4.7, tag: "Новинка" },
  { id: 8, name: "Планшет Tab S", cat: "Гаджеты", price: 34990, icon: "📟", rating: 4.5 },
  { id: 9, name: "Игровая консоль Play", cat: "Гаджеты", price: 54990, icon: "🎮", rating: 4.9 },
  { id: 10, name: "Зарядка FastCharge 65W", cat: "Аксессуары", price: 2490, icon: "🔌", rating: 4.6 },
  { id: 11, name: "Power Bank 20000", cat: "Аксессуары", price: 3290, old: 3990, icon: "🔋", rating: 4.5, tag: "-18%" },
  { id: 12, name: "Камера ActionCam 4K", cat: "Гаджеты", price: 22990, icon: "📷", rating: 4.3 },
];

const fmt = (n) => n.toLocaleString("ru-RU") + " ₽";
const $ = (s) => document.querySelector(s);

let activeCat = "Все";
let query = "";
let cart = loadCart();

function loadCart() {
  try { return JSON.parse(localStorage.getItem("ibuy-cart")) || {}; } catch { return {}; }
}
function saveCart() {
  try { localStorage.setItem("ibuy-cart", JSON.stringify(cart)); } catch {}
}

// Фильтры
function renderFilters() {
  const cats = ["Все", ...new Set(PRODUCTS.map((p) => p.cat))];
  $("#filters").innerHTML = cats
    .map((c) => `<button class="chip${c === activeCat ? " active" : ""}" data-cat="${c}">${c}</button>`)
    .join("");
}

// Товары
function renderProducts() {
  const q = query.trim().toLowerCase();
  const list = PRODUCTS.filter(
    (p) => (activeCat === "Все" || p.cat === activeCat) && p.name.toLowerCase().includes(q)
  );
  $("#empty").hidden = list.length > 0;
  $("#products").innerHTML = list
    .map(
      (p) => `
    <article class="product">
      <div class="product__img">${p.tag ? `<span class="product__tag">${p.tag}</span>` : ""}${p.icon}</div>
      <span class="product__cat">${p.cat}</span>
      <h3 class="product__name">${p.name}</h3>
      <div class="product__rating">★ ${p.rating}</div>
      <div class="product__bottom">
        <div class="product__price">${p.old ? `<span class="product__old">${fmt(p.old)}</span>` : ""}${fmt(p.price)}</div>
        <button class="add-btn" data-add="${p.id}" aria-label="В корзину">+</button>
      </div>
    </article>`
    )
    .join("");
}

// Корзина
function renderCart() {
  const ids = Object.keys(cart);
  const count = ids.reduce((s, id) => s + cart[id], 0);
  const total = ids.reduce((s, id) => s + PRODUCTS.find((p) => p.id == id).price * cart[id], 0);
  $("#cartCount").textContent = count;
  $("#cartTotal").textContent = fmt(total);
  $("#checkout").disabled = count === 0;
  $("#cartItems").innerHTML = ids.length
    ? ids
        .map((id) => {
          const p = PRODUCTS.find((x) => x.id == id);
          return `
        <div class="cart-item">
          <div class="cart-item__img">${p.icon}</div>
          <div class="cart-item__info">
            <div class="cart-item__name">${p.name}</div>
            <div class="cart-item__price">${fmt(p.price)}</div>
          </div>
          <div class="qty">
            <button data-dec="${id}" aria-label="Меньше">−</button>
            <span>${cart[id]}</span>
            <button data-inc="${id}" aria-label="Больше">+</button>
          </div>
        </div>`;
        })
        .join("")
    : `<p class="cart__empty">Корзина пуста 🛒</p>`;
}

function changeQty(id, d) {
  cart[id] = (cart[id] || 0) + d;
  if (cart[id] <= 0) delete cart[id];
  saveCart();
  renderCart();
}

function toggleCart(open) {
  $("#cart").classList.toggle("open", open);
  $("#overlay").hidden = !open;
}

let toastTimer;
function toast(msg) {
  const t = $("#toast");
  t.textContent = msg;
  t.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove("show"), 2000);
}

// События
$("#filters").addEventListener("click", (e) => {
  const btn = e.target.closest("[data-cat]");
  if (!btn) return;
  activeCat = btn.dataset.cat;
  renderFilters();
  renderProducts();
});

$("#search").addEventListener("input", (e) => {
  query = e.target.value;
  renderProducts();
});

$("#products").addEventListener("click", (e) => {
  const btn = e.target.closest("[data-add]");
  if (!btn) return;
  changeQty(btn.dataset.add, 1);
  toast("Товар добавлен в корзину");
});

$("#cartItems").addEventListener("click", (e) => {
  const inc = e.target.closest("[data-inc]");
  const dec = e.target.closest("[data-dec]");
  if (inc) changeQty(inc.dataset.inc, 1);
  if (dec) changeQty(dec.dataset.dec, -1);
});

$("#cartOpen").addEventListener("click", () => toggleCart(true));
$("#cartClose").addEventListener("click", () => toggleCart(false));
$("#overlay").addEventListener("click", () => toggleCart(false));
document.addEventListener("keydown", (e) => e.key === "Escape" && toggleCart(false));

$("#checkout").addEventListener("click", () => {
  cart = {};
  saveCart();
  renderCart();
  toggleCart(false);
  toast("Спасибо за заказ! Мы свяжемся с вами 🎉");
});

$("#burger").addEventListener("click", () => $("#nav").classList.toggle("open"));
$("#nav").addEventListener("click", (e) => e.target.tagName === "A" && $("#nav").classList.remove("open"));

$("#contactForm").addEventListener("submit", (e) => {
  e.preventDefault();
  e.target.reset();
  $("#formOk").hidden = false;
});

$("#year").textContent = new Date().getFullYear();

renderFilters();
renderProducts();
renderCart();
