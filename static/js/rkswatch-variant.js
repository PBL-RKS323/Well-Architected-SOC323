/* Memilih varian warna di halaman detail produk: memperbarui input tersembunyi warna_id,
   label warna, foto utama, dan thumbnail galeri. Aman tanpa JavaScript (default varian pertama). */
(function () {
  "use strict";

  function parseGallery(raw) {
    if (!raw) {
      return [];
    }
    try {
      var data = JSON.parse(raw);
      return Array.isArray(data) ? data : [];
    } catch (err) {
      return [];
    }
  }

  function init() {
    var tombol = Array.prototype.slice.call(document.querySelectorAll("[data-warna-pilihan]"));
    var input = document.querySelector("[data-warna-input]");
    var label = document.querySelector("[data-color-label]");
    var mainImg = document.getElementById("pdpMainImage");
    var thumbs = Array.prototype.slice.call(document.querySelectorAll("[data-gallery-thumb]"));
    var counter = document.querySelector("[data-gallery-counter]");
    if (!tombol.length) {
      return;
    }

    function swapGallery(aktif) {
      var items = parseGallery(aktif.getAttribute("data-gallery"));
      var singleImg = aktif.getAttribute("data-image");
      if (!items.length && singleImg) {
        items = [{ src: singleImg, label: aktif.getAttribute("data-warna-nama") || "" }];
      }
      if (!items.length) {
        return;
      }

      if (thumbs.length) {
        var activeIdx = 0;
        thumbs.forEach(function (t, i) {
          if (t.classList.contains("border-brand")) {
            activeIdx = i;
          }
        });
        var targetIdx = Math.min(activeIdx, items.length - 1);

        thumbs.forEach(function (t, i) {
          var item = items[i];
          if (!item || !item.src) {
            t.classList.add("hidden");
            t.classList.remove("border-brand", "ring-2", "ring-brand/15");
            return;
          }
          t.classList.remove("hidden");
          t.dataset.src = item.src;
          var tImg = t.querySelector("img");
          if (tImg) {
            tImg.src = item.src;
          }
          var isCur = i === targetIdx;
          t.classList.toggle("border-brand", isCur);
          t.classList.toggle("ring-2", isCur);
          t.classList.toggle("ring-brand/15", isCur);
          t.classList.toggle("border-slate-200", !isCur);
        });

        if (mainImg && items[targetIdx] && items[targetIdx].src) {
          mainImg.src = items[targetIdx].src;
        }
        if (counter) {
          counter.textContent = (targetIdx + 1) + " / " + items.length;
        }
      } else if (mainImg && items[0] && items[0].src) {
        mainImg.src = items[0].src;
      }
    }

    function pilih(aktif) {
      if (input) {
        input.value = aktif.getAttribute("data-warna-pilihan");
      }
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
      swapGallery(aktif);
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
