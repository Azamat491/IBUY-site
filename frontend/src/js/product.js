// Страница товара: галерея и выбор размера.
import { $, $$ } from "./ui.js";

export function initProduct() {
  const main = $("#gallery-main");
  if (main) {
    const slides = $$(".gallery__slide", main);
    const thumbs = $$("#gallery-thumbs button");
    const counter = $("#gallery-count");
    const setActive = (i) => {
      thumbs.forEach((t, j) => t.setAttribute("aria-current", String(i === j)));
      if (counter) counter.textContent = `${i + 1} / ${slides.length}`;
    };
    thumbs.forEach((t, i) =>
      t.addEventListener("click", () => {
        main.scrollTo({ left: slides[i].offsetLeft, behavior: "smooth" });
        setActive(i);
      }),
    );
    let raf;
    main.addEventListener("scroll", () => {
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(() => setActive(Math.round(main.scrollLeft / main.clientWidth)));
    });
    main.addEventListener("keydown", (e) => {
      const i = Math.round(main.scrollLeft / main.clientWidth);
      const next = e.key === "ArrowRight" ? i + 1 : e.key === "ArrowLeft" ? i - 1 : null;
      if (next === null || !slides[next]) return;
      main.scrollTo({ left: slides[next].offsetLeft, behavior: "smooth" });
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
