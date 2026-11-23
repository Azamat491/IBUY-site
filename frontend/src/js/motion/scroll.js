// Плавный скролл (Lenis), синхронизированный с ScrollTrigger.
import Lenis from "lenis";
import { gsap, ScrollTrigger } from "./gsap.js";

export let lenis = null;

export function initSmoothScroll() {
  lenis = new Lenis({ lerp: 0.075, wheelMultiplier: 0.9, anchors: { offset: -80 }, prevent: (node) => node.closest("[data-lenis-prevent]") });
  lenis.on("scroll", ScrollTrigger.update);
  gsap.ticker.add((time) => lenis.raf(time * 1000));
  gsap.ticker.lagSmoothing(0);

  // Открытые шторки (корзина, фильтры, меню) останавливают прокрутку страницы.
  document.addEventListener("ibuy:lock", (e) => (e.detail ? lenis.stop() : lenis.start()));

  // Шапка прячется при прокрутке вниз и возвращается при прокрутке вверх.
  const header = document.querySelector(".header");
  if (header) {
    let hidden = false;
    lenis.on("scroll", ({ scroll, direction }) => {
      const hide = direction === 1 && scroll > 240 && !document.documentElement.classList.contains("nav-open");
      if (hide !== hidden) {
        hidden = hide;
        header.classList.toggle("is-hidden", hide);
      }
    });
  }
  return lenis;
}
