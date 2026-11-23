import "./styles/tokens.css";
import "./styles/base.css";
import "./styles/layout.css";
import "./styles/components.css";
import "./styles/pages.css";
import "./styles/motion.css";

import { initCart } from "./js/cart.js";
import { initCatalog } from "./js/catalog.js";
import { mount } from "./js/motion/index.js";
import { initProduct } from "./js/product.js";
import { initQr } from "./js/qr.js";
import { initNav } from "./js/ui.js";

function init() {
  initNav();
  initCart();
  initCatalog();
  initProduct();
  initQr();
  mount(document);
}

if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
else init();
