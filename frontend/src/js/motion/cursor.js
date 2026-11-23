// Курсор-прицел: мятное перекрестие, над товаром — рамка сканера с подписью.
// Только для мыши; на тач-экранах и при «уменьшить движение» не включается.
import { gsap } from "./gsap.js";

export function initCursor() {
  const root = document.documentElement;
  const el = document.createElement("div");
  el.className = "cursor";
  el.setAttribute("aria-hidden", "true");
  el.innerHTML =
    '<div class="cursor__frame"><i></i><i></i><i></i><i></i><span class="cursor__label"></span></div><div class="cursor__cross"></div>';
  document.body.append(el);
  const frame = el.querySelector(".cursor__frame");
  const label = el.querySelector(".cursor__label");

  const fx = gsap.quickTo(frame, "x", { duration: 0.55, ease: "power3.out" });
  const fy = gsap.quickTo(frame, "y", { duration: 0.55, ease: "power3.out" });
  const cross = el.querySelector(".cursor__cross");
  const cx = gsap.quickSetter(cross, "x", "px");
  const cy = gsap.quickSetter(cross, "y", "px");

  let state = "";
  const setState = (next, text = "") => {
    if (next === state && label.textContent === text) return;
    state = next;
    el.dataset.state = next;
    label.textContent = text;
  };

  const onMove = (e) => {
    if (!e.clientX && !e.clientY) return;
    root.classList.add("has-cursor");
    el.classList.add("is-visible");
    cx(e.clientX);
    cy(e.clientY);
    fx(e.clientX);
    fy(e.clientY);

    const t = e.target instanceof Element ? e.target : null;
    if (!t) return;
    // На мятных блоках курсор становится чёрным.
    el.classList.toggle("on-mint", !!t.closest(".mint, .idcard, .backcard, .btn--mint, .badge, .chip[aria-pressed=true]"));
    if (t.closest("input, textarea, select, [contenteditable]")) return setState("text");
    const hint = t.closest("[data-cursor]");
    if (hint) return setState("view", hint.dataset.cursor);
    if (t.closest("a, button, label, summary, [role=button]")) return setState("link");
    setState("");
  };

  window.addEventListener("pointermove", onMove, { passive: true });
  window.addEventListener("pointerdown", () => el.classList.add("is-down"));
  window.addEventListener("pointerup", () => el.classList.remove("is-down"));
  document.addEventListener("pointerleave", () => el.classList.remove("is-visible"));
  // Мышь ушла в тач-режим (планшет с клавиатурой) — возвращаем обычный курсор.
  window.addEventListener("touchstart", () => {
    root.classList.remove("has-cursor");
    el.classList.remove("is-visible");
  }, { passive: true });
}
