// Интро-сканер: при первом заходе за визит собирается штрихкод IBUY,
// по нему проходит «лазер», затем экран уезжает вверх.
// Класс intro-pending ставит маленький скрипт в <head> (base.html), чтобы
// страница не мелькнула до интро. Клик или клавиша — пропустить.
import { gsap } from "./gsap.js";

const BARS = [[0, 65], [70, 15], [90, 10], [107, 8], [123, 5], [138, 3], [151, 2], [163, 6], [177, 7], [191, 11], [207, 15]];

export function runIntro() {
  const root = document.documentElement;
  if (!root.classList.contains("intro-pending")) return 0;
  try {
    sessionStorage.setItem("ibuy-intro", "1");
  } catch {}

  const el = document.createElement("div");
  el.className = "intro";
  el.setAttribute("aria-hidden", "true");
  el.innerHTML = `
    <div class="intro__code">
      <svg viewBox="0 0 230 190">${BARS.map(([x, w]) => `<rect x="${x}" y="0" width="${w}" height="190"/>`).join("")}</svg>
      <div class="intro__laser"></div>
    </div>
    <svg class="intro__word" viewBox="0 0 1036 190"><use href="#ibuy-logo"/></svg>
    <p class="intro__cap"><span>resale × buyer</span><span class="intro__count">000</span></p>`;
  document.body.append(el);
  root.classList.remove("intro-pending");
  document.dispatchEvent(new CustomEvent("ibuy:lock", { detail: true }));

  const counter = { n: 0 };
  const count = el.querySelector(".intro__count");
  const tl = gsap.timeline({
    defaults: { ease: "expo.out" },
    onComplete: () => {
      el.remove();
      document.dispatchEvent(new CustomEvent("ibuy:lock", { detail: false }));
    },
  });
  tl.from(el.querySelectorAll(".intro__code rect"), { scaleY: 0, transformOrigin: "50% 50%", duration: 0.6, stagger: { each: 0.035, from: "start" } })
    .to(counter, { n: 100, duration: 0.9, ease: "power2.inOut", onUpdate: () => (count.textContent = String(Math.round(counter.n)).padStart(3, "0")) }, 0)
    .fromTo(el.querySelector(".intro__laser"), { top: "0%", opacity: 1 }, { top: "100%", duration: 0.55, ease: "power2.inOut" }, 0.35)
    .to(el.querySelector(".intro__laser"), { opacity: 0, duration: 0.15 })
    .from(el.querySelector(".intro__word"), { clipPath: "inset(0 100% 0 0)", duration: 0.6, ease: "expo.inOut" }, 0.55)
    .to(el, { clipPath: "inset(0 0 100% 0)", duration: 0.75, ease: "expo.inOut" }, "+=0.15");

  const skip = () => tl.progress() < 0.8 && tl.seek(tl.duration() - 0.75);
  el.addEventListener("pointerdown", skip);
  window.addEventListener("keydown", skip, { once: true });

  // Сколько ждать анимациям первого экрана, чтобы стартовать, когда шторка уходит.
  return tl.duration() - 0.6;
}
