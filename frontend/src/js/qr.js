// QR-коды как на обратной стороне визитки.
import QRCode from "qrcode";
import { $$ } from "./ui.js";

export async function initQr() {
  for (const el of $$("[data-qr]")) {
    try {
      el.innerHTML = await QRCode.toString(el.dataset.qr, {
        type: "svg",
        margin: 0,
        errorCorrectionLevel: "M",
        color: { dark: "#070707", light: "#00000000" },
      });
      el.classList.add("is-ready");
    } catch {
      /* без QR остаётся подпись-ссылка */
    }
  }
}
