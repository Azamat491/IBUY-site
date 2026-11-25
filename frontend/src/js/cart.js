// Корзина: добавление без перезагрузки и шторка.
// Без JS формы работают как обычные POST-запросы.
import { flyToCart } from "./motion/cartfly.js";
import { $, $$, sheet, toast } from "./ui.js";

const HEADERS = { "X-Requested-With": "fetch" };

function updateCount(n) {
  $$("[data-cart-count]").forEach((el) => {
    el.textContent = n;
    el.dataset.count = n;
  });
}

export function initCart() {
  const drawer = $("#cart-drawer");
  const body = $("#cart-drawer-body");
  if (!drawer) return;
  const panel = sheet(drawer, { overlay: $("#cart-overlay") });

  const render = (data) => {
    updateCount(data.count);
    body.innerHTML = data.drawer;
    // Кнопка, на которой был фокус, исчезла вместе со строкой — возвращаем фокус в шторку.
    if (panel.isOpen() && !drawer.contains(document.activeElement)) $("#cart-close")?.focus();
  };

  async function post(form) {
    const res = await fetch(form.action, { method: "POST", body: new FormData(form), headers: HEADERS });
    if (!res.ok) throw new Error(res.status);
    return res.json();
  }

  // Кнопка корзины в шапке открывает шторку (ссылка на /cart/ остаётся для no-JS).
  $$("[data-cart-open]").forEach((btn) =>
    btn.addEventListener("click", async (e) => {
      e.preventDefault();
      panel.open();
      try {
        const res = await fetch(btn.dataset.drawerUrl, { headers: HEADERS });
        render(await res.json());
      } catch {
        /* оставляем то, что было */
      }
    }),
  );
  $("#cart-close")?.addEventListener("click", panel.close);

  document.addEventListener("submit", async (e) => {
    const form = e.target;
    if (!form.matches("[data-cart-form]")) return;
    e.preventDefault();
    const btn = form.querySelector("[type=submit]");
    btn && (btn.disabled = true);
    try {
      const data = await post(form);
      if (form.dataset.cartForm === "add" && data.ok) {
        // Счётчик обновим, когда фото долетит до корзины.
        body.innerHTML = data.drawer;
        await flyToCart(form);
        updateCount(data.count);
        panel.open();
        return;
      }
      render(data);
      if (form.dataset.cartForm === "add") toast(data.message);
      // На странице /cart/ после изменения количества просто перерисовываем страницу.
      if (form.dataset.reload !== undefined) location.reload();
    } catch {
      form.submit();
    } finally {
      btn && (btn.disabled = false);
    }
  });
}
