// Избранное: сердечко без перезагрузки страницы. Без JS форма работает обычным POST.
import { $$, toast } from "./ui.js";

export function initFavorites() {
  document.addEventListener("submit", async (e) => {
    const form = e.target;
    if (!form.matches("[data-fav-form]")) return;
    e.preventDefault();
    const btn = form.querySelector("button");
    try {
      const res = await fetch(form.action, { method: "POST", body: new FormData(form), headers: { "X-Requested-With": "fetch" } });
      const data = await res.json();
      const id = form.querySelector("[name=product]").value;
      // Одна и та же вещь может быть на странице дважды (товар и «может понравиться»).
      $$(`[data-fav-form] [name=product][value="${id}"]`).forEach((input) => {
        const b = input.form.querySelector("button");
        b.setAttribute("aria-pressed", String(data.active));
        b.setAttribute("aria-label", (data.active ? "Убрать из избранного" : "В избранное") + b.getAttribute("aria-label").replace(/^[^:]*/, ""));
        const label = b.querySelector("span");
        if (label) label.textContent = data.active ? "в избранном" : "в избранное";
      });
      btn.classList.remove("is-pop");
      void btn.offsetWidth;
      if (data.active) btn.classList.add("is-pop");
      $$("[data-fav-count]").forEach((el) => {
        el.textContent = data.count;
        el.dataset.count = data.count;
      });
      toast(data.active ? "Добавлено в избранное" : "Убрано из избранного");
      // На странице избранного убранная вещь пропадает из списка.
      if (!data.active && document.body.dataset.page === "favorites") {
        const card = form.closest(".card");
        if (card) card.style.display = "none";
        if (![...document.querySelectorAll(".card")].some((c) => c.style.display !== "none")) location.reload();
      }
    } catch {
      form.submit();
    }
  });
}
