/**
 * Реестр анимаций IBUY.
 *
 * Шаблоны помечают элементы атрибутом data-animate="<имя>".
 * Каждое имя — это функция, зарегистрированная через register().
 * Сейчас зарегистрированы простые заглушки на IntersectionObserver.
 * Когда придёт время сложных анимаций, их заменят реализации на GSAP
 * в этом же файле (или в соседних модулях) — шаблоны трогать не нужно.
 *
 * Хуки жизненного цикла (на будущее, для переходов между страницами):
 *   mount(root)   — запустить анимации внутри root (страница или фрагмент)
 *   destroy(root) — снять обработчики/таймлайны перед уходом со страницы
 */

const registry = new Map();
const cleanups = new WeakMap();

export const prefersReducedMotion = () =>
  window.matchMedia("(prefers-reduced-motion: reduce)").matches;

export function register(name, setup) {
  registry.set(name, setup);
}

export function mount(root = document) {
  if (prefersReducedMotion()) return;
  document.documentElement.classList.add("motion-ready");
  root.querySelectorAll("[data-animate]").forEach((el) => {
    const setup = registry.get(el.dataset.animate);
    if (!setup || cleanups.has(el)) return;
    const cleanup = setup(el);
    cleanups.set(el, typeof cleanup === "function" ? cleanup : () => {});
  });
}

export function destroy(root = document) {
  root.querySelectorAll("[data-animate]").forEach((el) => {
    const cleanup = cleanups.get(el);
    if (cleanup) cleanup();
    cleanups.delete(el);
  });
}

// --- Заглушки -----------------------------------------------------------

const io =
  "IntersectionObserver" in window
    ? new IntersectionObserver(
        (entries) => {
          entries.forEach((e) => {
            if (e.isIntersecting) {
              e.target.classList.add("is-in");
              io.unobserve(e.target);
            }
          });
        },
        { rootMargin: "0px 0px -8% 0px" },
      )
    : null;

function reveal(el) {
  if (!io) return el.classList.add("is-in");
  io.observe(el);
  return () => io.unobserve(el);
}

register("reveal", reveal);
register("stagger", (el) => {
  [...el.children].forEach((child, i) => child.style.setProperty("--i", Math.min(i, 8)));
  return reveal(el);
});

// Имена, которые уже стоят в шаблонах и ждут GSAP-реализации.
// Пока они ничего не делают (элементы просто видны).
["hero-mark", "marquee", "page-title", "gallery", "drop"].forEach((name) => register(name, () => {}));
