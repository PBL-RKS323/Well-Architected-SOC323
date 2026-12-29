/* Memilih varian warna di halaman detail produk: memperbarui input tersembunyi warna_id
   yang dikirim bersama form keranjang/checkout. Aman tanpa JavaScript (default varian pertama). */
(function () {
  "use strict";

  function init() {
    var tombol = Array.prototype.slice.call(document.querySelectorAll("[data-warna-pilihan]"));
    var input = document.querySelector("[data-warna-input]");
    var label = document.querySelector("[data-color-label]");
    if (!tombol.length || !input) {
      return;
    }

    function pilih(aktif) {
      input.value = aktif.getAttribute("data-warna-pilihan");
      if (label) {
        label.textContent = aktif.getAttribute("data-warna-nama") || "";
      }
      tombol.forEach(function (b) {
        var dipilih = b === aktif;
        b.setAttribute("aria-pressed", dipilih ? "true" : "false");
        b.classList.toggle("border-brand", dipilih);
        b.classList.toggle("ring-2", dipilih);
        b.classList.toggle("ring-brand/20", dipilih);
        b.classList.toggle("border-slate-200", !dipilih);
        b.classList.toggle("hover:border-slate-400", !dipilih);
      });
    }

    tombol.forEach(function (b) {
      b.addEventListener("click", function () {
        pilih(b);
      });
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
