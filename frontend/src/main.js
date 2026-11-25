import "./styles/tokens.css";
import "./styles/base.css";
import "./styles/layout.css";
import "./styles/components.css";
import "./styles/pages.css";
import "./styles/motion.css";

import { initCart } from "./js/cart.js";
import { initCatalog } from "./js/catalog.js";
import { initFavorites } from "./js/favorites.js";
import { initCursor } from "./js/motion/cursor.js";
import "./js/motion/effects.js";
import { finePointer, mount, prefersReducedMotion } from "./js/motion/index.js";
import { runIntro } from "./js/motion/intro.js";
import { initSmoothScroll } from "./js/motion/scroll.js";
import { initTransitions } from "./js/motion/transitions.js";
import { initProduct } from "./js/product.js";
import { initQr } from "./js/qr.js";
import { initTheme } from "./js/theme.js";
import { initNav } from "./js/ui.js";

function init() {
  initNav();
  initTheme();
  initCart();
  initCatalog();
  initFavorites();
  initProduct();
  initQr();
  if (prefersReducedMotion()) {
    document.documentElement.classList.remove("intro-pending");
    return;
  }
  // Анимации первого экрана ждут, пока уедет шторка интро.
  window.__ibuyIntro = runIntro();
  initSmoothScroll();
  initTransitions();
  if (finePointer()) initCursor();
  mount(document);
}

if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
else init();
