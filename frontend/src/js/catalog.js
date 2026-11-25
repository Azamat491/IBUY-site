// Каталог: фильтры на мобильных, автоприменение сортировки.
import { $, sheet } from "./ui.js";

export function initCatalog() {
  const panel = $("#filters-panel");
  if (panel) {
    const s = sheet(panel);
    $("#filters-open")?.addEventListener("click", s.open);
    $("#filters-close")?.addEventListener("click", s.close);
  }
  // Сортировка и чекбоксы применяются сразу.
  document.addEventListener("change", (e) => {
    if (e.target.matches("[data-autosubmit]")) e.target.form.requestSubmit();
  });
}
