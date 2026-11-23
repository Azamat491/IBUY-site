/**
 * Реестр анимаций IBUY.
 *
 * Шаблоны помечают элементы атрибутом data-animate="<имя> [<имя> …]".
 * Каждое имя — функция, зарегистрированная через register(name, setup).
 * setup(el) может вернуть функцию очистки.
 *
 *   mount(root)   — запустить анимации внутри root (страница или фрагмент)
 *   destroy(root) — снять обработчики/таймлайны
 *
 * При prefers-reduced-motion ничего не запускается: сайт работает как без JS.
 * Подробности и список эффектов — docs/ANIMATIONS.md.
 */
import { gsap, ScrollTrigger } from "./gsap.js";

const registry = new Map();
const cleanups = new WeakMap();

export const prefersReducedMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;
export const finePointer = () => window.matchMedia("(hover: hover) and (pointer: fine)").matches;

export function register(name, setup) {
  registry.set(name, setup);
}

export function mount(root = document) {
  if (prefersReducedMotion()) return;
  document.documentElement.classList.add("motion-ready");
  root.querySelectorAll("[data-animate]").forEach((el) => {
    if (cleanups.has(el)) return;
    const fns = el.dataset.animate
      .split(/\s+/)
      .map((name) => registry.get(name)?.(el))
      .filter((fn) => typeof fn === "function");
    cleanups.set(el, () => fns.forEach((fn) => fn()));
  });
  // Фото и шрифты меняют высоту страницы — пересчитываем точки срабатывания.
  window.addEventListener("load", () => ScrollTrigger.refresh(), { once: true });
  document.fonts?.ready.then(() => ScrollTrigger.refresh());
}

export function destroy(root = document) {
  root.querySelectorAll("[data-animate]").forEach((el) => {
    cleanups.get(el)?.();
    cleanups.delete(el);
  });
}

export { gsap, ScrollTrigger };
