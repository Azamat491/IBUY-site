// Эффекты, привязанные к data-animate="…" в шаблонах.
// Общий характер — мягкий и плавный: длинные выходы power3/power4, без резких пружин.
import { finePointer, register } from "./index.js";
import { gsap, ScrollTrigger, SplitText } from "./gsap.js";
import { lenis } from "./scroll.js";

const onView = (el, start = "top 88%") => ({ trigger: el, start, once: true });
// Запустить после интро (если оно идёт), иначе сразу.
const afterIntro = (fn) => (window.__ibuyIntro ? window.__ibuyIntro.then(fn) : fn());

const SCRAMBLE = "IBUY|01/×";

// --- Первый экран: штрихкод логотипа -------------------------------------
register("hero-mark", (el) => {
  const top = [...el.querySelectorAll("svg:first-of-type [data-bar]")];
  const bottom = [...el.querySelectorAll(".mark__below [data-bar]")];
  const logo = el.querySelector("use");
  gsap.set([...top, ...bottom], { scaleY: 0 });
  gsap.set(logo, { opacity: 0, y: 30 });
  afterIntro(() =>
    gsap.timeline({ delay: 0.05 })
      .to(top, { scaleY: 1, duration: 1.8, ease: "power4.out", stagger: { each: 0.06, from: "random" } })
      .to(bottom, { scaleY: 1, duration: 1.8, ease: "power4.out", stagger: { each: 0.06, from: "random" } }, "<0.15")
      .to(logo, { opacity: 1, y: 0, duration: 1.6, ease: "power3.out" }, "<0.1"),
  );

  // Штрихи тянутся к курсору: ближние к указателю — длиннее.
  const bars = top.map((b, i) => ({
    x: +b.getAttribute("x") + +b.getAttribute("width") / 2,
    top: gsap.quickTo(b, "scaleY", { duration: 1.2, ease: "power3.out" }),
    bottom: gsap.quickTo(bottom[i], "scaleY", { duration: 1.4, ease: "power3.out" }),
  }));
  const svg = el.querySelector("svg");
  const move = (e) => {
    const r = svg.getBoundingClientRect();
    const x = ((e.clientX - r.left) / r.width) * 1036;
    bars.forEach((b) => {
      const k = Math.exp(-((x - b.x) ** 2) / (2 * 110 ** 2));
      b.top(1 + k * 0.4);
      b.bottom(1 + k * 0.6);
    });
  };
  const leave = () => bars.forEach((b) => (b.top(1), b.bottom(1)));
  const hero = el.closest(".hero") || el;
  if (finePointer()) {
    hero.addEventListener("pointermove", move);
    hero.addEventListener("pointerleave", leave);
  }

  const st = gsap.timeline({ scrollTrigger: { trigger: hero, start: "top top", end: "bottom top", scrub: 1.2 } })
    .to(el, { yPercent: 16, ease: "none" }, 0)
    .to(bottom, { scaleY: 1.6, ease: "none", stagger: 0.01 }, 0);

  return () => {
    hero.removeEventListener("pointermove", move);
    hero.removeEventListener("pointerleave", leave);
    st.scrollTrigger?.kill();
    st.kill();
  };
});

// --- Заголовки: строки выплывают снизу, буквы перебираются как табло -----
register("page-title", (el) => {
  const text = el.textContent.trim();
  el.setAttribute("aria-label", text);
  const split = SplitText.create(el, { type: "lines", mask: "lines", linesClass: "split-line" });
  split.lines.forEach((l) => l.setAttribute("aria-hidden", "true"));
  gsap.set(split.lines, { yPercent: 105 });
  let tl;
  afterIntro(() => {
    // После появления возвращаем обычный текст, чтобы перенос строк работал при смене размера окна.
    tl = gsap.timeline({ scrollTrigger: onView(el, "top 92%"), onComplete: () => split.revert() });
    tl.to(split.lines, { yPercent: 0, duration: 1.6, ease: "power4.out", stagger: 0.12 });
    split.lines.forEach((line, i) => {
      tl.to(line, { duration: 1.4, ease: "none", scrambleText: { text: line.textContent, chars: SCRAMBLE, speed: 0.35, revealDelay: 0.35 } }, i * 0.12);
    });
  });
  return () => (tl?.scrollTrigger?.kill(), tl?.kill(), split.revert());
});

// --- Каскадное появление ---------------------------------------------------
// Карточки: фото проявляется из лёгкого размытия и мягко «садится» на место,
// подпись выплывает следом. Остальные элементы — плавный подъём.
register("stagger", (el) => {
  const items = [...el.children];
  gsap.set(items, { autoAlpha: 0, y: 48 });
  let triggers = [];
  afterIntro(() => {
    triggers = ScrollTrigger.batch(items, {
      start: "top 94%",
      once: true,
      onEnter: (batch) => {
        batch.forEach((item, i) => {
          const d = i * 0.12;
          gsap.to(item, { autoAlpha: 1, y: 0, duration: 1.6, ease: "power3.out", delay: d });
          const imgs = item.querySelectorAll(".card__media img:first-of-type, .card__media .sketch");
          if (imgs.length) {
            // Размытие — только на компьютере: на телефонах оно даёт рывки.
            const blur = finePointer();
            gsap.fromTo(imgs, { scale: 1.18, filter: blur ? "blur(10px)" : "none" }, {
              scale: 1, filter: blur ? "blur(0px)" : "none", duration: 2, ease: "power3.out", delay: d, clearProps: "filter,transform",
            });
          }
          const body = item.querySelectorAll(".card__body > *");
          if (body.length) gsap.from(body, { y: 14, autoAlpha: 0, duration: 1.2, ease: "power3.out", stagger: 0.06, delay: d + 0.25 });
        });
      },
    });
  });
  return () => triggers.forEach((t) => t.kill());
});

register("reveal", (el) => {
  gsap.set(el, { autoAlpha: 0, y: 30 });
  let tw;
  afterIntro(() => (tw = gsap.to(el, { autoAlpha: 1, y: 0, duration: 1.6, ease: "power3.out", scrollTrigger: onView(el) })));
  return () => (tw?.scrollTrigger?.kill(), tw?.kill());
});

// --- Карточка товара: лёгкий наклон за курсором ---------------------------
register("tilt", (el) => {
  if (!finePointer()) return;
  gsap.set(el, { transformPerspective: 900 });
  const rx = gsap.quickTo(el, "rotationX", { duration: 0.9, ease: "power3.out" });
  const ry = gsap.quickTo(el, "rotationY", { duration: 0.9, ease: "power3.out" });
  const media = el.querySelector(".card__media");
  const mx = media && gsap.quickTo(media, "x", { duration: 1.1, ease: "power3.out" });
  const my = media && gsap.quickTo(media, "y", { duration: 1.1, ease: "power3.out" });
  const move = (e) => {
    const r = el.getBoundingClientRect();
    const px = (e.clientX - r.left) / r.width - 0.5;
    const py = (e.clientY - r.top) / r.height - 0.5;
    rx(-py * 6);
    ry(px * 6);
    mx?.(px * 8);
    my?.(py * 8);
  };
  const enter = () => gsap.to(el, { y: -6, duration: 0.9, ease: "power3.out" });
  const leave = () => {
    gsap.to(el, { rotationX: 0, rotationY: 0, y: 0, duration: 1.2, ease: "power3.out", overwrite: "auto" });
    if (media) gsap.to(media, { x: 0, y: 0, duration: 1.2, ease: "power3.out" });
  };
  el.addEventListener("pointerenter", enter);
  el.addEventListener("pointermove", move);
  el.addEventListener("pointerleave", leave);
  return () => {
    el.removeEventListener("pointerenter", enter);
    el.removeEventListener("pointermove", move);
    el.removeEventListener("pointerleave", leave);
  };
});

// --- Шкала состояния: деления заполняются по одному ----------------------
register("ticks", (el) => {
  const on = el.querySelectorAll("i.on, i.half");
  const tw = gsap.from(on, {
    scaleY: 0.15, opacity: 0.2, transformOrigin: "50% 100%",
    duration: 0.9, stagger: 0.07, ease: "power3.out", scrollTrigger: onView(el, "top 95%"),
  });
  return () => (tw.scrollTrigger?.kill(), tw.kill());
});

// --- Эскиз-чертёж прорисовывается линией ---------------------------------
register("sketch", (el) => {
  // Пунктирные линии (размерные) оставляем пунктиром, остальные «прорисовываем».
  const draw = [...el.querySelectorAll(".sketch__draw > *, .sketch__dim > *")]
    .filter((p) => p.getTotalLength && !p.getAttribute("stroke-dasharray"));
  draw.forEach((p) => {
    const len = Math.ceil(p.getTotalLength());
    p.style.strokeDasharray = `${len}`;
    p.dataset.len = len;
  });
  const tw = gsap.fromTo(draw, { strokeDashoffset: (i, p) => p.dataset.len }, {
    strokeDashoffset: 0, duration: 2.2, ease: "power2.inOut", stagger: 0.1, scrollTrigger: onView(el, "top 95%"),
  });
  return () => (tw.scrollTrigger?.kill(), tw.kill());
});

// --- Бегущая строка: ускоряется и разворачивается от прокрутки -----------
register("marquee", (el) => {
  const track = el.querySelector(".marquee__track");
  track.style.animation = "none";
  const loop = gsap.to(track, { xPercent: -50, duration: 48, ease: "none", repeat: -1 });
  let dir = 1;
  const onScroll = ({ velocity }) => {
    if (velocity) dir = Math.sign(velocity);
    gsap.to(loop, { timeScale: dir * (1 + Math.min(Math.abs(velocity) * 0.25, 4)), duration: 0.6, ease: "power2.out", overwrite: true });
    gsap.to(loop, { timeScale: dir, duration: 1.8, ease: "power2.out", delay: 0.6, overwrite: false });
  };
  lenis?.on("scroll", onScroll);
  const pause = () => gsap.to(loop, { timeScale: 0, duration: 1, ease: "power2.out", overwrite: true });
  const resume = () => gsap.to(loop, { timeScale: dir, duration: 1, ease: "power2.in", overwrite: true });
  el.addEventListener("pointerenter", pause);
  el.addEventListener("pointerleave", resume);
  return () => {
    lenis?.off("scroll", onScroll);
    loop.kill();
    track.style.animation = "";
  };
});

// --- Магнитные кнопки (только мышь) --------------------------------------
register("magnetic", (el) => {
  if (!finePointer()) return;
  const x = gsap.quickTo(el, "x", { duration: 0.9, ease: "power3.out" });
  const y = gsap.quickTo(el, "y", { duration: 0.9, ease: "power3.out" });
  const move = (e) => {
    const r = el.getBoundingClientRect();
    x((e.clientX - r.left - r.width / 2) * 0.22);
    y((e.clientY - r.top - r.height / 2) * 0.28);
  };
  const leave = () => gsap.to(el, { x: 0, y: 0, duration: 1.2, ease: "power3.out", overwrite: true });
  el.addEventListener("pointermove", move);
  el.addEventListener("pointerleave", leave);
  return () => (el.removeEventListener("pointermove", move), el.removeEventListener("pointerleave", leave));
});

// --- Галерея товара: фото мягко проявляется ------------------------------
register("gallery", (el) => {
  // Если фото уже «прилетело» из карточки (View Transitions), второй эффект не нужен.
  let flew = false;
  try {
    flew = sessionStorage.getItem("ibuy-vt-photo") === "1";
    sessionStorage.removeItem("ibuy-vt-photo");
  } catch {}
  if (flew && document.startViewTransition) return;
  const main = el.querySelector(".gallery__main");
  const first = main.querySelector("img, .sketch");
  const tw = gsap.timeline()
    .from(main, { autoAlpha: 0, duration: 1.4, ease: "power2.out" })
    .from(first, { scale: 1.12, filter: "blur(12px)", duration: 2, ease: "power3.out", clearProps: "filter,transform" }, 0);
  return () => tw.kill();
});
