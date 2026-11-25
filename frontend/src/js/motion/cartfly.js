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
    objectFit: "cover", borderRadius: "16px", zIndex: 150, pointerEvents: "none", background: "var(--surface)",
  });
  document.body.append(clone);

  const dx = b.left + b.width / 2 - (a.left + a.width / 2);
  const dy = b.top + b.height / 2 - (a.top + a.height / 2);
  return new Promise((resolve) => {
    gsap.timeline({ onComplete: () => (clone.remove(), resolve()) })
      .to(clone, { scale: 28 / Math.max(a.width, a.height), borderRadius: "50%", duration: 0.7, ease: "power3.out" }, 0)
      .to(clone, { x: dx, duration: 0.95, ease: "power2.inOut" }, 0.1)
      .to(clone, { y: dy, duration: 0.95, ease: "power3.inOut" }, 0.1)
      .to(clone, { opacity: 0, duration: 0.25 }, 0.85)
      .fromTo(target, { scale: 1 }, { scale: 1.25, duration: 0.3, yoyo: true, repeat: 1, ease: "power2.out" }, 0.9);
  });
}
