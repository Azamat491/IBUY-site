// Переходы между страницами на View Transitions API (между документами).
// Сам эффект «штрихкод-шторки» описан в motion.css (::view-transition-*).
// Здесь — только «перелёт» фото: при клике по карточке её фото получает
// view-transition-name, а первое фото галереи на странице товара — такое же.
// Браузеры без поддержки (Firefox) просто открывают страницу как обычно.

const NAME = "product-photo";

export function initTransitions() {
  if (!("onpagereveal" in window)) return;

  document.addEventListener("click", (e) => {
    const link = e.target.closest(".card__link");
    if (!link || e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
    const img = link.closest(".card")?.querySelector(".card__media img, .card__media .sketch");
    if (!img) return;
    document.querySelectorAll(`[style*="${NAME}"]`).forEach((n) => (n.style.viewTransitionName = ""));
    img.style.viewTransitionName = NAME;
    try {
      sessionStorage.setItem("ibuy-vt-photo", "1");
    } catch {}
  });

  // Назад со страницы товара: фото «возвращается» в свою карточку.
  window.addEventListener("pagereveal", (e) => {
    if (!e.viewTransition || !navigation?.activation?.from) return;
    const from = new URL(navigation.activation.from.url);
    const link = [...document.querySelectorAll(".card__link")].find((a) => new URL(a.href).pathname === from.pathname);
    const img = link?.closest(".card")?.querySelector(".card__media img, .card__media .sketch");
    if (!img) return;
    img.style.viewTransitionName = NAME;
    e.viewTransition.finished.finally(() => (img.style.viewTransitionName = ""));
  });

  // Уходим со страницы не по карточке — снимаем имя, чтобы не было ложного «перелёта».
  window.addEventListener("pageswap", (e) => {
    if (!e.viewTransition) return;
    const to = e.activation?.entry?.url ? new URL(e.activation.entry.url).pathname : "";
    if (!/\/item[/-]/.test(to)) {
      document.querySelectorAll(`[style*="${NAME}"]`).forEach((n) => (n.style.viewTransitionName = ""));
    }
  });
}
