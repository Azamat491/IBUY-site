// «В корзину»: мини-фото товара улетает в иконку корзины, счётчик подпрыгивает.
import { prefersReducedMotion } from "./index.js";
import { gsap } from "./gsap.js";

export function flyToCart(form) {
  const target = document.querySelector("[data-cart-open]");
  const source =
    form.closest(".product")?.querySelector(".gallery__slide img, .gallery__slide .sketch") ||
    form.closest(".card")?.querySelector(".card__media img");
  if (!target || !source || prefersReducedMotion()) return Promise.resolve();

  const a = source.getBoundingClientRect();
  const b = target.getBoundingClientRect();
  const clone = source.cloneNode(true);
  clone.removeAttribute("style");
  Object.assign(clone.style, {
    position: "fixed", left: `${a.left}px`, top: `${a.top}px`, width: `${a.width}px`, height: `${a.height}px`,
    objectFit: "cover", borderRadius: "16px", zIndex: 150, pointerEvents: "none", background: "var(--coal)",
  });
  document.body.append(clone);

  const dx = b.left + b.width / 2 - (a.left + a.width / 2);
  const dy = b.top + b.height / 2 - (a.top + a.height / 2);
  return new Promise((resolve) => {
    gsap.timeline({ onComplete: () => (clone.remove(), resolve()) })
      .to(clone, { x: dx, duration: 0.75, ease: "power2.in" }, 0)
      .to(clone, { y: dy, duration: 0.75, ease: "back.in(1.4)" }, 0)
      .to(clone, { scale: 28 / Math.max(a.width, a.height), borderRadius: "50%", duration: 0.6, ease: "expo.out" }, 0)
      .to(clone, { opacity: 0, duration: 0.15 }, 0.65)
      .fromTo(target, { scale: 1 }, { scale: 1.35, duration: 0.18, yoyo: true, repeat: 1, ease: "power2.out" }, 0.68);
  });
}
