// Переключатель светлой и тёмной темы. Выбор запоминается в браузере.
// Тема ставится ещё до отрисовки маленьким скриптом в <head> (base.html), чтобы не было вспышки.
import { $ } from "./ui.js";

const KEY = "ibuy-theme";
const COLORS = { dark: "#070707", light: "#F6F8F7" };

const current = () => (document.documentElement.dataset.theme === "light" ? "light" : "dark");

function apply(theme) {
  const root = document.documentElement;
  if (theme === "light") root.dataset.theme = "light";
  else delete root.dataset.theme;
  document.querySelector('meta[name="theme-color"]')?.setAttribute("content", COLORS[theme]);
  try {
    localStorage.setItem(KEY, theme);
  } catch {}
}

function label(btn) {
  const next = current() === "light" ? "тёмная" : "светлая";
  btn.setAttribute("aria-label", `Включить: ${next} тема`);
  btn.dataset.theme = current();
}

export function initTheme() {
  const btn = $("#theme-toggle");
  if (!btn) return;
  btn.hidden = false;
  label(btn);
  btn.addEventListener("click", (e) => {
    const next = current() === "light" ? "dark" : "light";
    const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (!document.startViewTransition || reduce) {
      apply(next);
      return label(btn);
    }
    // Новая тема «разливается» кругом от кнопки.
    const r = btn.getBoundingClientRect();
    const x = r.left + r.width / 2;
    const y = r.top + r.height / 2;
    const radius = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    document.documentElement.classList.add("theme-switching");
    const t = document.startViewTransition(() => {
      apply(next);
      label(btn);
    });
    t.ready.then(() => {
      document.documentElement.animate(
        { clipPath: [`circle(0px at ${x}px ${y}px)`, `circle(${radius}px at ${x}px ${y}px)`] },
        { duration: 700, easing: "cubic-bezier(.22, 1, .36, 1)", pseudoElement: "::view-transition-new(root)" },
      );
    });
    t.finished.finally(() => document.documentElement.classList.remove("theme-switching"));
  });
}
