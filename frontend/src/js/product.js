// Страница товара: галерея и выбор размера.
import { $, $$ } from "./ui.js";

export function initProduct() {
  const main = $("#gallery-main");
  if (main) {
    const slides = $$(".gallery__slide", main);
    const thumbs = $$("#gallery-thumbs button");
    const counter = $("#gallery-count");
    const prev = $("#gallery-prev");
    const next = $("#gallery-next");
    let current = 0;
    const setActive = (i) => {
      current = i;
      thumbs.forEach((t, j) => t.setAttribute("aria-current", String(i === j)));
      if (counter) counter.textContent = `${i + 1} / ${slides.length}`;
      if (prev) prev.disabled = i <= 0;
      if (next) next.disabled = i >= slides.length - 1;
    };
    const go = (i) => {
      if (!slides[i]) return;
      main.scrollTo({ left: slides[i].offsetLeft, behavior: "smooth" });
      setActive(i);
    };
    // Стрелки по бокам фото.
    [prev, next].forEach((b) => b && (b.hidden = false));
    prev?.addEventListener("click", () => go(current - 1));
    next?.addEventListener("click", () => go(current + 1));
    if (slides.length) setActive(0);
    thumbs.forEach((t, i) => t.addEventListener("click", () => go(i)));
    let raf;
    main.addEventListener("scroll", () => {
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(() => setActive(Math.round(main.scrollLeft / main.clientWidth)));
    });
    main.addEventListener("keydown", (e) => {
      if (e.key === "ArrowRight") go(current + 1);
      if (e.key === "ArrowLeft") go(current - 1);
    });
  }

  // Ссылка «заказать в telegram» подставляет выбранный размер.
  const tgBtn = $("[data-tg-order]");
  $$("input[name=variant]").forEach((r) =>
    r.addEventListener("change", () => {
      if (!tgBtn) return;
      const url = new URL(tgBtn.href);
      const text = tgBtn.dataset.tgOrder.replace("{size}", r.dataset.size);
      url.searchParams.set("text", text);
      tgBtn.href = url.toString();
    }),
  );
}
