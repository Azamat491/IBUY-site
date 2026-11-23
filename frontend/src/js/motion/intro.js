// Интро «горы и визитки»: при первом заходе за визит над горами кружатся
// мятные визитки IBUY, одна прилетает из глубины в центр, переворачивается
// и «впускает» на сайт. Фото гор — static/img/intro-mountains*.webp.
// Класс intro-pending ставит скрипт в <head> (base.html), чтобы страница
// не мелькнула до интро. Клик или клавиша — пропустить.
import QRCode from "qrcode";
import { gsap } from "./gsap.js";

const BARS = [[70, 15], [90, 10], [107, 8], [123, 5], [138, 3], [151, 2], [163, 6], [177, 7], [191, 11], [207, 15]];
const rand = (a, b) => a + Math.random() * (b - a);

function front() {
  const bars = (y, h, grad) => BARS.map(([x, w]) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="url(#${grad})"/>`).join("");
  return `<div class="bcard__face bcard__front">
    <svg class="bcard__logo" viewBox="0 -120 1036 430" aria-hidden="true">
      <defs>
        <linearGradient id="bc-up" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#070707"/><stop offset="1" stop-color="#070707" stop-opacity="0"/></linearGradient>
        <linearGradient id="bc-down" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070707"/><stop offset="1" stop-color="#070707" stop-opacity="0"/></linearGradient>
      </defs>
      ${bars(-120, 123, "bc-up")}<use href="#ibuy-logo" width="1036" height="190"/>${bars(187, 123, "bc-down")}
    </svg>
    <span class="bcard__sub">resale × buyer</span>
  </div>`;
}

function back(qr) {
  return `<div class="bcard__face bcard__back">
    <span class="bcard__more">more<br>items</span>
    <span class="bcard__qr">${qr}<small>telegram</small></span>
    <span class="bcard__qr">${qr}<small>website</small></span>
  </div>`;
}

function card(qr, cls = "") {
  const el = document.createElement("div");
  el.className = `bcard ${cls}`;
  el.innerHTML = front() + back(qr);
  return el;
}

export function runIntro() {
  const root = document.documentElement;
  if (!root.classList.contains("intro-pending")) return null;
  let done;
  const finished = new Promise((r) => (done = r));
  try {
    sessionStorage.setItem("ibuy-intro", "1");
  } catch {}

  const meta = document.querySelector('meta[name="ibuy-intro"]')?.content.split("|") || [];
  const [imgWide, imgNarrow] = meta;
  const channel = document.querySelector('meta[name="ibuy-channel"]')?.content || "https://t.me/IBUYrussia";

  const el = document.createElement("div");
  el.className = "intro";
  el.setAttribute("aria-hidden", "true");
  el.innerHTML = `
    <picture class="intro__bg">
      <source media="(max-width: 700px)" srcset="${imgNarrow}">
      <img src="${imgWide}" alt="" decoding="async">
    </picture>
    <div class="intro__haze"></div>
    <div class="intro__sun"></div>
    <div class="intro__stage"></div>
    <div class="intro__corners"><span>IBUY</span><span>CN · KR → RU</span><span>вещи под заказ и в наличии</span><span>${new Date().getFullYear()}</span></div>`;
  document.body.append(el);
  document.dispatchEvent(new CustomEvent("ibuy:lock", { detail: true }));

  const stage = el.querySelector(".intro__stage");
  const bg = el.querySelector(".intro__bg");
  const img = bg.querySelector("img");
  const small = window.innerWidth < 700;

  // Какой стороной визитка смотрит на зрителя. Считаем сами: размытие и
  // прозрачность «сплющивают» 3D, и backface-visibility перестаёт работать.
  const faces = () => {
    stage.querySelectorAll(".bcard").forEach((c) => {
      const ry = (gsap.getProperty(c, "rotationY") * Math.PI) / 180;
      const rx = (gsap.getProperty(c, "rotationX") * Math.PI) / 180;
      c.classList.toggle("is-back", Math.cos(ry) * Math.cos(rx) < 0);
    });
  };
  gsap.ticker.add(faces);

  let closed = false;
  const finish = () => {
    if (closed) return;
    closed = true;
    gsap.ticker.remove(faces);
    tl.kill();
    el.remove();
    document.dispatchEvent(new CustomEvent("ibuy:lock", { detail: false }));
  };
  const tl = gsap.timeline({ paused: true, defaults: { ease: "power3.out" }, onComplete: finish });

  // Белый QR на мятной визитке — генерируем один раз и копируем.
  QRCode.toString(channel, { type: "svg", margin: 0, color: { dark: "#070707", light: "#00000000" } })
    .catch(() => "")
    .then((qr) => {
      // Фоновые визитки: падают и кувыркаются на разной глубине.
      const count = small ? 7 : 11;
      for (let i = 0; i < count; i++) {
        const c = card(qr, "bcard--ambient");
        const depth = rand(0, 1); // 0 — далеко, 1 — близко
        const w = (small ? 90 : 120) + depth * (small ? 110 : 200);
        c.style.setProperty("--w", `${w}px`);
        c.style.left = `${rand(-5, 95)}%`;
        if (!small) c.style.filter = depth < 0.35 ? "blur(2px)" : depth > 0.85 ? "blur(1.5px)" : "none";
        c.style.zIndex = Math.round(depth * 10);
        stage.append(c);
        const dur = rand(4.5, 7);
        const at = rand(0, 0.9);
        gsap.set(c, { rotationX: rand(-60, 60), rotationY: rand(-180, 180), rotationZ: rand(-40, 40) });
        // Падение — равномерное, кувырки — мягкие, с плавным разгоном и торможением.
        tl.fromTo(c, { y: -w - rand(0, 300), opacity: 0 }, { y: window.innerHeight + w * 1.2, opacity: 1, duration: dur, ease: "none" }, at)
          .to(c, { rotationX: `+=${rand(120, 300)}`, rotationY: `+=${rand(160, 360)}`, rotationZ: `+=${rand(-60, 60)}`, duration: dur, ease: "sine.inOut" }, at);
        tl.to(c, { opacity: 0, duration: 0.6, ease: "none" }, ">-0.6");
      }

      // Главная визитка: из глубины в центр, разворот, «впускает» на сайт.
      const hero = card(qr, "bcard--hero");
      hero.style.setProperty("--w", small ? "78vw" : "min(460px, 40vw)");
      stage.append(hero);
      tl.fromTo(bg, { scale: 1.22, opacity: 0 }, { scale: 1.06, opacity: 1, duration: 3.6, ease: "power2.out" }, 0)
        .fromTo(el.querySelector(".intro__haze"), { opacity: 0 }, { opacity: 1, duration: 1.6, ease: "power1.out" }, 0)
        .fromTo(el.querySelector(".intro__sun"), { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 2.4, ease: "power2.out" }, 0.2)
        .from(el.querySelectorAll(".intro__corners span"), { opacity: 0, y: 10, duration: 1, stagger: 0.08 }, 0.4)
        .fromTo(hero,
          { z: -1800, x: small ? 60 : 240, y: -120, rotationX: 55, rotationY: -200, rotationZ: -25, opacity: 0 },
          { z: 0, x: 0, y: 0, rotationX: 8, rotationY: -12, rotationZ: -4, opacity: 1, duration: 2, ease: "power3.out" }, 0.35)
        .to(hero, { y: -10, duration: 1.6, ease: "sine.inOut" }, 2.0)
        .to(hero, { rotationY: 172, rotationX: -6, rotationZ: 3, duration: 1.2, ease: "sine.inOut" }, 2.2)
        .addLabel("exit", 3.3)
        .call(() => done(), null, "exit+=0.4")
        .to(hero, { z: 900, rotationY: 230, opacity: 0, duration: 1.1, ease: "power2.in" }, "exit")
        .to(bg, { scale: 1.25, duration: 1.2, ease: "power2.in" }, "exit")
        .set(el, { pointerEvents: "none" }, "exit+=0.35")
        .to(el, { opacity: 0, duration: 0.9, ease: "power2.inOut" }, "exit+=0.35")
        .call(finish, null, "exit+=1.3");

      const start = () => tl.play();
      // Ждём фото гор, но не дольше 1,2 с.
      Promise.race([img.decode?.() ?? Promise.resolve(), new Promise((r) => setTimeout(r, 1200))]).finally(start);
    });

  const skip = () => {
    if (tl.time() < tl.labels.exit) tl.seek("exit");
  };
  el.addEventListener("pointerdown", skip);
  window.addEventListener("keydown", skip, { once: true });

  root.classList.remove("intro-pending");
  // Анимации первого экрана стартуют, когда интро начинает растворяться.
  return finished;
}
