// Общие элементы интерфейса: меню, тост, «шторки».

export const $ = (s, root = document) => root.querySelector(s);
export const $$ = (s, root = document) => [...root.querySelectorAll(s)];

let toastTimer;
export function toast(message) {
  const el = $("#toast");
  if (!el || !message) return;
  el.textContent = message;
  el.classList.add("is-shown");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("is-shown"), 2400);
}

/** Модальная «шторка» с ловушкой фокуса и закрытием по Esc. */
export function sheet(panel, { overlay, onOpen } = {}) {
  let lastFocus = null;
  const focusables = () =>
    $$("a[href], button:not([disabled]), input:not([disabled]), select, textarea", panel).filter(
      (el) => el.offsetParent !== null,
    );
  function open() {
    lastFocus = document.activeElement;
    if (overlay) {
      overlay.hidden = false;
      requestAnimationFrame(() => overlay.classList.add("is-open"));
    }
    panel.classList.add("is-open");
    panel.setAttribute("aria-hidden", "false");
    document.body.style.overflow = "hidden";
    document.dispatchEvent(new CustomEvent("ibuy:lock", { detail: true }));
    onOpen?.();
    setTimeout(() => focusables()[0]?.focus(), 60);
  }
  function close() {
    if (!panel.classList.contains("is-open")) return;
    panel.classList.remove("is-open");
    panel.setAttribute("aria-hidden", "true");
    document.body.style.overflow = "";
    document.dispatchEvent(new CustomEvent("ibuy:lock", { detail: false }));
    if (overlay) {
      overlay.classList.remove("is-open");
      setTimeout(() => (overlay.hidden = true), 300);
    }
    lastFocus?.focus();
  }
  panel.addEventListener("keydown", (e) => {
    if (e.key === "Escape") return close();
    if (e.key !== "Tab") return;
    const f = focusables();
    if (!f.length) return;
    if (e.shiftKey && document.activeElement === f[0]) {
      e.preventDefault();
      f[f.length - 1].focus();
    } else if (!e.shiftKey && document.activeElement === f[f.length - 1]) {
      e.preventDefault();
      f[0].focus();
    }
  });
  overlay?.addEventListener("click", close);
  return { open, close, isOpen: () => panel.classList.contains("is-open") };
}

export function initNav() {
  const burger = $("#burger");
  const nav = $("#nav");
  if (!burger || !nav) return;
  const set = (open) => {
    nav.classList.toggle("is-open", open);
    burger.setAttribute("aria-expanded", String(open));
    burger.setAttribute("aria-label", open ? "Закрыть меню" : "Открыть меню");
    burger.querySelector("use")?.setAttribute("href", open ? "#i-x" : "#i-menu");
  };
  burger.addEventListener("click", () => set(!nav.classList.contains("is-open")));
  nav.addEventListener("click", (e) => e.target.closest("a") && set(false));
  document.addEventListener("keydown", (e) => e.key === "Escape" && set(false));
  window.matchMedia("(min-width: 900px)").addEventListener("change", () => set(false));
}
