// Эффекты, привязанные к data-animate="…" в шаблонах.
import { finePointer, register } from "./index.js";
import { gsap, ScrollTrigger, SplitText } from "./gsap.js";
import { lenis } from "./scroll.js";

const onView = (el, start = "top 88%") => ({ trigger: el, start, once: true });

// Символы «табло» — штрихкод и цифры, как на этикетке.
const SCRAMBLE = "IBUY|01▮/×";

// --- Первый экран: штрихкод логотипа -------------------------------------
register("hero-mark", (el) => {
  const top = [...el.querySelectorAll("svg:first-of-type [data-bar]")];
  const bottom = [...el.querySelectorAll(".mark__below [data-bar]")];
  const logo = el.querySelector("use");
  const tl = gsap.timeline({ delay: window.__ibuyIntroDelay || 0.1 });
  tl.from(top, { scaleY: 0, duration: 1.1, stagger: { each: 0.05, from: "random" } })
    .from(bottom, { scaleY: 0, duration: 1.1, stagger: { each: 0.05, from: "random" } }, "<0.1")
    .from(logo, { opacity: 0, y: 24, duration: 1 }, "<0.15");

  // Штрихи тянутся к курсору: ближние к указателю — длиннее.
  const bars = top.map((b, i) => ({
    x: +b.getAttribute("x") + +b.getAttribute("width") / 2,
    top: gsap.quickTo(b, "scaleY", { duration: 0.6, ease: "power3.out" }),
    bottom: gsap.quickTo(bottom[i], "scaleY", { duration: 0.7, ease: "power3.out" }),
  }));
  const svg = el.querySelector("svg");
  const move = (e) => {
    const r = svg.getBoundingClientRect();
    const x = ((e.clientX - r.left) / r.width) * 1036;
    bars.forEach((b) => {
      const k = Math.exp(-((x - b.x) ** 2) / (2 * 90 ** 2));
      b.top(1 + k * 0.45);
      b.bottom(1 + k * 0.7);
    });
  };
  const leave = () => bars.forEach((b) => (b.top(1), b.bottom(1)));
  const hero = el.closest(".hero") || el;
  if (finePointer()) {
    hero.addEventListener("pointermove", move);
    hero.addEventListener("pointerleave", leave);
  }

  // При прокрутке логотип уходит медленнее страницы, штрихи вытягиваются.
  const st = gsap.timeline({ scrollTrigger: { trigger: hero, start: "top top", end: "bottom top", scrub: true } })
    .to(el, { yPercent: 18, ease: "none" }, 0)
    .to(bottom, { scaleY: 1.8, ease: "none", stagger: 0.01 }, 0);

  return () => {
    hero.removeEventListener("pointermove", move);
    hero.removeEventListener("pointerleave", leave);
    tl.kill();
    st.scrollTrigger?.kill();
    st.kill();
  };
});

// --- Заголовки: строки выезжают снизу, буквы перебираются как табло ------
register("page-title", (el) => {
  const text = el.textContent.trim();
  el.setAttribute("aria-label", text);
  const split = SplitText.create(el, { type: "lines", mask: "lines", linesClass: "split-line" });
  split.lines.forEach((l) => l.setAttribute("aria-hidden", "true"));
  const tl = gsap.timeline({ scrollTrigger: onView(el, "top 92%"), delay: window.__ibuyIntroDelay || 0 });
  tl.from(split.lines, { yPercent: 110, duration: 1.1, stagger: 0.08 });
  split.lines.forEach((line, i) => {
    tl.to(line, { duration: 1, scrambleText: { text: line.textContent, chars: SCRAMBLE, speed: 0.6, revealDelay: 0.25 } }, i * 0.08);
  });
  return () => (tl.scrollTrigger?.kill(), tl.kill(), split.revert());
});

// --- Каскадное появление: карточки, шаги, услуги --------------------------
register("stagger", (el) => {
  const items = [...el.children];
  gsap.set(items, { autoAlpha: 0, y: 40 });
  const triggers = ScrollTrigger.batch(items, {
    start: "top 92%",
    once: true,
    onEnter: (batch) => {
      gsap.to(batch, { autoAlpha: 1, y: 0, duration: 1, stagger: 0.07, overwrite: true });
      // Фото в карточке раскрывается «шторкой» снизу вверх.
      batch.forEach((item, i) => {
        const media = item.querySelector(".card__media");
        if (media) gsap.from(media, { clipPath: "inset(100% 0% 0% 0%)", duration: 1.2, delay: i * 0.07, ease: "expo.inOut" });
      });
    },
  });
  return () => triggers.forEach((t) => t.kill());
});

register("reveal", (el) => {
  const tw = gsap.from(el, { autoAlpha: 0, y: 30, duration: 1, scrollTrigger: onView(el) });
  return () => (tw.scrollTrigger?.kill(), tw.kill());
});

// --- Шкала состояния: деления заполняются по одному ----------------------
register("ticks", (el) => {
  const on = el.querySelectorAll("i.on, i.half");
  const tw = gsap.from(on, {
    scaleY: 0.15, opacity: 0.2, transformOrigin: "50% 100%",
    duration: 0.5, stagger: 0.05, ease: "back.out(3)", scrollTrigger: onView(el, "top 95%"),
  });
  return () => (tw.scrollTrigger?.kill(), tw.kill());
});

// --- Эскиз-чертёж прорисовывается линией ---------------------------------
register("sketch", (el) => {
  const paths = [...el.querySelectorAll(".sketch__draw > *, .sketch__dim > *")].filter((p) => p.getTotalLength);
  // Пунктирные линии (размерные) оставляем пунктиром, остальные «прорисовываем».
  const draw = paths.filter((p) => !p.getAttribute("stroke-dasharray"));
  draw.forEach((p) => {
    const len = Math.ceil(p.getTotalLength());
    p.style.strokeDasharray = `${len}`;
    p.dataset.len = len;
  });
  const tw = gsap.fromTo(draw, { strokeDashoffset: (i, p) => p.dataset.len }, {
    strokeDashoffset: 0, duration: 1.6, ease: "power2.inOut", stagger: 0.08, scrollTrigger: onView(el, "top 95%"),
  });
  return () => (tw.scrollTrigger?.kill(), tw.kill());
});

// --- Бегущая строка: ускоряется и разворачивается от прокрутки -----------
register("marquee", (el) => {
  const track = el.querySelector(".marquee__track");
  track.style.animation = "none";
  const loop = gsap.to(track, { xPercent: -50, duration: 40, ease: "none", repeat: -1 });
  let dir = 1;
  const onScroll = ({ velocity }) => {
    if (velocity) dir = Math.sign(velocity);
    gsap.to(loop, { timeScale: dir * (1 + Math.min(Math.abs(velocity) * 0.35, 6)), duration: 0.3, overwrite: true });
    gsap.to(loop, { timeScale: dir, duration: 1.2, delay: 0.3, overwrite: false });
  };
  lenis?.on("scroll", onScroll);
  const pause = () => gsap.to(loop, { timeScale: 0, duration: 0.6, overwrite: true });
  const resume = () => gsap.to(loop, { timeScale: dir, duration: 0.6, overwrite: true });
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
  const x = gsap.quickTo(el, "x", { duration: 0.5, ease: "power3.out" });
  const y = gsap.quickTo(el, "y", { duration: 0.5, ease: "power3.out" });
  const move = (e) => {
    const r = el.getBoundingClientRect();
    x((e.clientX - r.left - r.width / 2) * 0.3);
    y((e.clientY - r.top - r.height / 2) * 0.35);
  };
  const leave = () => {
    gsap.to(el, { x: 0, y: 0, duration: 0.9, ease: "elastic.out(1, 0.4)", overwrite: true });
  };
  el.addEventListener("pointermove", move);
  el.addEventListener("pointerleave", leave);
  return () => (el.removeEventListener("pointermove", move), el.removeEventListener("pointerleave", leave));
});

// --- Галерея товара: фото выплывает -------------------------------------
register("gallery", (el) => {
  // Если фото уже «прилетело» из карточки (View Transitions), второй эффект не нужен.
  let flew = false;
  try {
    flew = sessionStorage.getItem("ibuy-vt-photo") === "1";
    sessionStorage.removeItem("ibuy-vt-photo");
  } catch {}
  if (flew && document.startViewTransition) return;
  const tw = gsap.from(el.querySelector(".gallery__main"), { clipPath: "inset(8% 8% 8% 8% round 24px)", scale: 1.04, duration: 1.3, ease: "expo.out" });
  return () => tw.kill();
});
