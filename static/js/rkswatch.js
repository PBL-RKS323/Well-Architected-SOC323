/* ==========================================================================
   RKSWATCH Vanilla JS Interactions
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  if (window.lucide) {
    window.lucide.createIcons();
  }

  // Toast helper
  window.showToast = function (message) {
    let container = document.getElementById("toastContainer");
    if (!container) {
      container = document.createElement("div");
      container.id = "toastContainer";
      container.className = "toast-container";
      document.body.appendChild(container);
    }
    const el = document.createElement("div");
    el.className = "toast";
    el.textContent = message;
    container.appendChild(el);
    setTimeout(() => {
      el.style.opacity = "0";
      el.style.transition = "opacity 0.25s ease";
      setTimeout(() => el.remove(), 260);
    }, 2600);
  };

  // Navbar Kategori dropdown
  const dropdown = document.querySelector(".nav-dropdown");
  if (dropdown) {
    const trigger = dropdown.querySelector("[data-dropdown-toggle]");
    trigger.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      dropdown.classList.toggle("open");
    });
    document.addEventListener("click", () => dropdown.classList.remove("open"));
  }

  // Search overlay toggle
  const searchBtn = document.getElementById("searchToggleBtn");
  const searchOverlay = document.getElementById("searchOverlay");
  if (searchBtn && searchOverlay) {
    searchBtn.addEventListener("click", () => {
      searchOverlay.classList.toggle("open");
      const inp = searchOverlay.querySelector("input");
      if (searchOverlay.classList.contains("open") && inp) inp.focus();
    });
  }

  // Mobile nav drawer
  const mobileMenuBtn = document.getElementById("mobileMenuBtn");
  const mobileNavDrawer = document.getElementById("mobileNavDrawer");
  if (mobileMenuBtn && mobileNavDrawer) {
    mobileMenuBtn.addEventListener("click", () => {
      mobileNavDrawer.classList.toggle("open");
    });
  }

  // Admin sidebar drawer
  const adminToggle = document.getElementById("adminSidebarToggle");
  const adminSidebar = document.getElementById("adminSidebar");
  const adminBackdrop = document.getElementById("adminBackdrop");
  if (adminToggle && adminSidebar) {
    const closeAdminDrawer = () => {
      adminSidebar.classList.remove("open");
      if (adminBackdrop) adminBackdrop.classList.remove("open");
    };
    adminToggle.addEventListener("click", () => {
      adminSidebar.classList.toggle("open");
      if (adminBackdrop) adminBackdrop.classList.toggle("open");
    });
    if (adminBackdrop) adminBackdrop.addEventListener("click", closeAdminDrawer);
  }

  // Product Detail: gallery thumbnails, angle arrows, and keyboard nav
  const mainImg = document.getElementById("pdpMainImage");
  const pdpThumbsRow = document.getElementById("pdpThumbsRow");
  const pdpAngleCounter = document.getElementById("pdpAngleCounter");
  const pdpGalleryStage = document.getElementById("pdpGalleryStage");
  const AUTO_SWITCH_MS = 500;
  const pdpGalleryCol = document.querySelector(".pdp-gallery-col");
  const pdpProductName = pdpGalleryCol?.dataset.productName || "Produk";
  let pdpActiveIdx = 0;

  const preloadUrls = (urls) => {
    urls.forEach((url) => {
      if (!url) return;
      const pre = new Image();
      pre.src = url;
    });
  };

  const swapImageSmooth = (imgEl, src, altText) => {
    if (!imgEl || !src) return;
    if (imgEl.getAttribute("src") === src) {
      if (altText) imgEl.alt = altText;
      return;
    }
    if (imgEl._fadeTimer) window.clearTimeout(imgEl._fadeTimer);
    imgEl.classList.add("is-fading");
    imgEl._fadeTimer = window.setTimeout(() => {
      imgEl.src = src;
      if (altText) imgEl.alt = altText;
      imgEl.classList.remove("is-fading");
      imgEl._fadeTimer = null;
    }, 65);
  };

  const getVisiblePdpThumbs = () =>
    pdpThumbsRow
      ? Array.from(pdpThumbsRow.querySelectorAll(".pdp-thumb")).filter(
          (t) => t.style.display !== "none"
        )
      : [];

  const setPdpAngle = (idx) => {
    if (!mainImg || !pdpThumbsRow) return;
    const thumbs = getVisiblePdpThumbs();
    if (!thumbs.length) return;
    pdpActiveIdx = ((idx % thumbs.length) + thumbs.length) % thumbs.length;
    const active = thumbs[pdpActiveIdx];
    thumbs.forEach((t, i) => t.classList.toggle("active", i === pdpActiveIdx));
    swapImageSmooth(mainImg, active.dataset.src, `${pdpProductName} ${pdpActiveIdx + 1}`);
    if (pdpAngleCounter) pdpAngleCounter.textContent = `${pdpActiveIdx + 1} / ${thumbs.length}`;
  };

  // PDP gallery: manual navigation only (arrows, thumbnails, keyboard)
  if (mainImg && pdpThumbsRow) {
    preloadUrls(getVisiblePdpThumbs().map((t) => t.dataset.src));

    pdpThumbsRow.addEventListener("click", (e) => {
      const thumb = e.target.closest(".pdp-thumb");
      if (!thumb) return;
      const thumbs = getVisiblePdpThumbs();
      const idx = thumbs.indexOf(thumb);
      if (idx !== -1) setPdpAngle(idx);
    });

    const prevBtn = document.getElementById("pdpPrevAngle");
    const nextBtn = document.getElementById("pdpNextAngle");
    if (prevBtn) prevBtn.addEventListener("click", () => setPdpAngle(pdpActiveIdx - 1));
    if (nextBtn) nextBtn.addEventListener("click", () => setPdpAngle(pdpActiveIdx + 1));

    if (pdpGalleryStage) {
      pdpGalleryStage.addEventListener("keydown", (e) => {
        if (e.key === "ArrowLeft") {
          e.preventDefault();
          setPdpAngle(pdpActiveIdx - 1);
        } else if (e.key === "ArrowRight") {
          e.preventDefault();
          setPdpAngle(pdpActiveIdx + 1);
        }
      });
    }
  }

  // Product Card: hover auto-switch (0.5s) with indicator dots
  const updateCardAngle = (media, idx) => {
    let items = [];
    try {
      items = JSON.parse(media.dataset.cardGallery || "[]");
    } catch {
      return;
    }
    if (!items.length) return;
    const nextIdx = ((idx % items.length) + items.length) % items.length;
    media.dataset.angleIdx = String(nextIdx);
    const img = media.querySelector("img");
    const item = items[nextIdx];
    const cardName = media.closest(".product-card")?.dataset.name || "Produk";
    swapImageSmooth(img, item.src, `${cardName} - ${item.label || ""}`);
    media.querySelectorAll(".card-angle-dot").forEach((dot, i) => {
      dot.classList.toggle("active", i === nextIdx);
    });
  };

  document.querySelectorAll(".product-card-media.has-angles").forEach((media) => {
    let hoverTimer = null;
    const stopCardHover = () => {
      if (hoverTimer) {
        window.clearInterval(hoverTimer);
        hoverTimer = null;
      }
    };
    media.addEventListener("mouseenter", () => {
      try {
        const items = JSON.parse(media.dataset.cardGallery || "[]");
        if (items.length <= 1) return;
        preloadUrls(items.map((it) => it.src));
      } catch {
        return;
      }
      stopCardHover();
      hoverTimer = window.setInterval(() => {
        const current = Number(media.dataset.angleIdx || 0);
        updateCardAngle(media, current + 1);
      }, AUTO_SWITCH_MS);
    });
    media.addEventListener("mouseleave", () => {
      stopCardHover();
      updateCardAngle(media, 0);
    });
  });

  // Color swatches (with dynamic image & angle gallery swap)
  document.querySelectorAll(".swatch-row").forEach((row) => {
    row.addEventListener("click", (e) => {
      const btn = e.target.closest(".swatch");
      if (!btn) return;
      row.querySelectorAll(".swatch").forEach((s) => s.classList.remove("active"));
      btn.classList.add("active");

      const labelTarget = row.dataset.labelTarget;
      if (labelTarget && btn.dataset.colorName) {
        const el = document.getElementById(labelTarget);
        if (el) el.textContent = btn.dataset.colorName;
      }

      // Product card swatch image & gallery swap
      const card = row.closest(".product-card");
      if (card) {
        const media = card.querySelector(".product-card-media");
        const img = media?.querySelector("img");
        if (btn.dataset.gallery && media) {
          media.dataset.cardGallery = btn.dataset.gallery;
          const keepIdx = Number(media.dataset.angleIdx || 0);
          updateCardAngle(media, keepIdx);
        } else if (btn.dataset.image && img) {
          swapImageSmooth(img, btn.dataset.image, `${card.dataset.name || "Produk"} - ${btn.dataset.colorName || ""}`);
        }
        return;
      }

      // PDP swatch gallery swap (preserves current view angle & handles variable counts)
      if (labelTarget === "selectedColorName" && mainImg && pdpThumbsRow && btn.dataset.gallery) {
        let items = [];
        try {
          items = JSON.parse(btn.dataset.gallery);
        } catch {
          return;
        }
        if (!items.length) return;
        const thumbs = Array.from(pdpThumbsRow.querySelectorAll(".pdp-thumb"));
        thumbs.forEach((thumb, i) => {
          const item = items[i];
          if (!item) {
            thumb.style.display = "none";
            thumb.classList.remove("active");
            return;
          }
          thumb.style.display = "";
          thumb.dataset.src = item.src;
          thumb.setAttribute("aria-label", `Lihat gambar ${i + 1}`);
          const tImg = thumb.querySelector("img");
          if (tImg) {
            tImg.src = item.src;
            tImg.alt = `${pdpProductName} ${i + 1}`;
          }
        });
        ["cols-3", "cols-4", "cols-5", "cols-6"].forEach((c) => pdpThumbsRow.classList.remove(c));
        if (items.length >= 3 && items.length <= 6) {
          pdpThumbsRow.classList.add(`cols-${items.length}`);
        }
        preloadUrls(items.map((it) => it.src));
        setPdpAngle(Math.min(pdpActiveIdx, items.length - 1));
      }
    });
  });

  // Wishlist heart toggle
  document.querySelectorAll(".wishlist-toggle").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      btn.classList.toggle("active");
      const active = btn.classList.contains("active");
      window.showToast(active ? "Ditambahkan ke Wishlist." : "Dihapus dari Wishlist.");
    });
  });

  // Generic Add to Cart toast
  document.querySelectorAll("[data-add-cart]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      const name = btn.dataset.addCart || "Produk";
      window.showToast(`${name} ditambahkan ke keranjang.`);
    });
  });

  // Product Detail: size buttons
  document.querySelectorAll(".size-btn-row").forEach((row) => {
    row.addEventListener("click", (e) => {
      const btn = e.target.closest(".size-btn");
      if (!btn) return;
      row.querySelectorAll(".size-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
    });
  });

  // Tabs (PDP)
  document.querySelectorAll(".tabs-nav").forEach((nav) => {
    nav.addEventListener("click", (e) => {
      const btn = e.target.closest(".tab-btn");
      if (!btn) return;
      const target = btn.dataset.tab;
      const wrapper = nav.closest(".tabs-card");
      nav.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      wrapper.querySelectorAll(".tab-panel").forEach((p) => {
        p.classList.toggle("active", p.id === target);
      });
    });
  });

  // FAQ Accordion
  document.querySelectorAll(".faq-trigger").forEach((btn) => {
    btn.addEventListener("click", () => {
      const item = btn.closest(".faq-item");
      item.classList.toggle("open");
    });
  });

  // FAQ search filter
  const faqSearch = document.getElementById("faqSearchInput");
  if (faqSearch) {
    faqSearch.addEventListener("input", () => {
      const q = faqSearch.value.toLowerCase().trim();
      document.querySelectorAll(".faq-item").forEach((item) => {
        const text = item.textContent.toLowerCase();
        item.style.display = text.includes(q) ? "" : "none";
      });
    });
  }

  // Catalog filtering & sorting
  const catalogGrid = document.getElementById("catalogGrid");
  if (catalogGrid) {
    const searchInput = document.getElementById("catalogSearch");
    const sortSelect = document.getElementById("catalogSort");
    const stockOnly = document.getElementById("stockOnlyToggle");
    const countLabel = document.getElementById("catalogCountLabel");
    const resetBtn = document.getElementById("catalogResetBtn");
    let activeCat = new URLSearchParams(window.location.search).get("kategori") || "all";

    const updateCatBtns = () => {
      document.querySelectorAll(".filter-cat-btn").forEach((b) => {
        b.classList.toggle("active", b.dataset.cat === activeCat);
      });
    };

    const applyCatalogFilters = () => {
      const q = (searchInput?.value || "").toLowerCase().trim();
      const priceVal = document.querySelector('input[name="priceRange"]:checked')?.value || "all";
      const inStockOnly = stockOnly?.checked || false;
      const cards = Array.from(catalogGrid.querySelectorAll(".product-card"));

      let visible = [];
      cards.forEach((card) => {
        const cat = card.dataset.category;
        const price = Number(card.dataset.price);
        const stock = Number(card.dataset.stock);
        const text = card.textContent.toLowerCase();

        let show = true;
        if (activeCat !== "all" && cat !== activeCat) show = false;
        if (q && !text.includes(q)) show = false;
        if (inStockOnly && stock <= 0) show = false;
        if (priceVal === "under15" && price >= 1500000) show = false;
        if (priceVal === "mid" && (price < 1500000 || price > 3000000)) show = false;
        if (priceVal === "over30" && price <= 3000000) show = false;

        card.style.display = show ? "" : "none";
        if (show) visible.push(card);
      });

      const sortVal = sortSelect?.value || "featured";
      if (sortVal === "price-asc") {
        visible.sort((a, b) => Number(a.dataset.price) - Number(b.dataset.price));
      } else if (sortVal === "price-desc") {
        visible.sort((a, b) => Number(b.dataset.price) - Number(a.dataset.price));
      } else if (sortVal === "name") {
        visible.sort((a, b) => a.dataset.name.localeCompare(b.dataset.name));
      }
      visible.forEach((c) => catalogGrid.appendChild(c));

      if (countLabel) countLabel.textContent = `Menampilkan ${visible.length} produk`;
    };

    const qParam = new URLSearchParams(window.location.search).get("q");
    if (qParam && searchInput) searchInput.value = qParam;

    document.querySelectorAll(".filter-cat-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeCat = btn.dataset.cat;
        updateCatBtns();
        applyCatalogFilters();
      });
    });
    if (searchInput) searchInput.addEventListener("input", applyCatalogFilters);
    if (sortSelect) sortSelect.addEventListener("change", applyCatalogFilters);
    if (stockOnly) stockOnly.addEventListener("change", applyCatalogFilters);
    document.querySelectorAll('input[name="priceRange"]').forEach((r) => {
      r.addEventListener("change", applyCatalogFilters);
    });
    if (resetBtn) {
      resetBtn.addEventListener("click", () => {
        activeCat = "all";
        if (searchInput) searchInput.value = "";
        if (stockOnly) stockOnly.checked = false;
        const allRadio = document.querySelector('input[name="priceRange"][value="all"]');
        if (allRadio) allRadio.checked = true;
        if (sortSelect) sortSelect.value = "featured";
        updateCatBtns();
        applyCatalogFilters();
      });
    }
    updateCatBtns();
    applyCatalogFilters();
  }

  // Shopping Cart calculations
  const cartList = document.getElementById("cartItemsList");
  if (cartList) {
    let discount = 0;
    const fmtRp = (n) => "Rp " + Math.max(0, n).toLocaleString("id-ID");

    const recalcCart = () => {
      let subtotal = 0;
      let checkedCount = 0;
      const rows = cartList.querySelectorAll(".cart-item-row");
      rows.forEach((row) => {
        const cb = row.querySelector(".cart-item-check");
        const qty = Number(row.querySelector(".qty-value").textContent);
        const unit = Number(row.dataset.price);
        if (cb && cb.checked) {
          subtotal += unit * qty;
          checkedCount += 1;
        }
      });
      const total = subtotal - (subtotal > 0 ? discount : 0);
      document.getElementById("cartSubtotalVal").textContent = fmtRp(subtotal);
      document.getElementById("cartTotalVal").textContent = fmtRp(total);
      document.getElementById("cartCountLabel").textContent = `${checkedCount} produk`;
      const discRow = document.getElementById("cartDiscountRow");
      if (discRow) {
        discRow.style.display = discount > 0 && subtotal > 0 ? "flex" : "none";
      }
      const selectAll = document.getElementById("selectAllCart");
      if (selectAll) {
        selectAll.checked = rows.length > 0 && checkedCount === rows.length;
      }
      const allLabel = document.getElementById("selectAllLabel");
      if (allLabel) allLabel.textContent = `Semua (${rows.length})`;
    };

    const selectAll = document.getElementById("selectAllCart");
    if (selectAll) {
      selectAll.addEventListener("change", () => {
        cartList.querySelectorAll(".cart-item-check").forEach((cb) => (cb.checked = selectAll.checked));
        recalcCart();
      });
    }

    cartList.addEventListener("click", (e) => {
      const inc = e.target.closest("[data-qty-inc]");
      const dec = e.target.closest("[data-qty-dec]");
      const del = e.target.closest("[data-remove-item]");
      if (inc || dec) {
        const row = e.target.closest(".cart-item-row");
        const valEl = row.querySelector(".qty-value");
        let q = Number(valEl.textContent);
        q = inc ? q + 1 : Math.max(1, q - 1);
        valEl.textContent = q;
        recalcCart();
      } else if (del) {
        e.target.closest(".cart-item-row").remove();
        window.showToast("Produk dihapus dari keranjang.");
        recalcCart();
      }
    });

    cartList.addEventListener("change", (e) => {
      if (e.target.classList.contains("cart-item-check")) recalcCart();
    });

    const applyCouponBtn = document.getElementById("applyCouponBtn");
    if (applyCouponBtn) {
      applyCouponBtn.addEventListener("click", () => {
        discount = 250000;
        recalcCart();
        window.showToast("Kupon RKSWATCH10 diterapkan! Hemat Rp 250.000.");
      });
    }
    const clearAllBtn = document.getElementById("clearCartBtn");
    if (clearAllBtn) {
      clearAllBtn.addEventListener("click", () => {
        cartList.querySelectorAll(".cart-item-check").forEach((cb) => (cb.checked = false));
        recalcCart();
      });
    }
    recalcCart();
  }

  // Standalone PDP stepper
  const pdpQtyDec = document.getElementById("pdpQtyDec");
  const pdpQtyInc = document.getElementById("pdpQtyInc");
  const pdpQtyVal = document.getElementById("pdpQtyVal");
  if (pdpQtyDec && pdpQtyInc && pdpQtyVal) {
    pdpQtyDec.addEventListener("click", () => {
      pdpQtyVal.textContent = Math.max(1, Number(pdpQtyVal.textContent) - 1);
    });
    pdpQtyInc.addEventListener("click", () => {
      pdpQtyVal.textContent = Number(pdpQtyVal.textContent) + 1;
    });
  }

  // Checkout shipping & payment radio cards
  const checkoutTotal = document.getElementById("checkoutTotalVal");
  if (checkoutTotal) {
    const baseSub = Number(checkoutTotal.dataset.subtotal);
    const fmtRp = (n) => "Rp " + n.toLocaleString("id-ID");

    document.querySelectorAll('input[name="shippingMethod"]').forEach((r) => {
      r.addEventListener("change", () => {
        document.querySelectorAll("[data-ship-card]").forEach((c) => c.classList.remove("active"));
        r.closest("[data-ship-card]")?.classList.add("active");
        const fee = Number(r.dataset.fee || 0);
        document.getElementById("checkoutShippingVal").textContent = fee === 0 ? "Gratis" : fmtRp(fee);
        checkoutTotal.textContent = fmtRp(baseSub + fee);
      });
    });

    document.querySelectorAll('input[name="paymentMethod"]').forEach((r) => {
      r.addEventListener("change", () => {
        document.querySelectorAll("[data-pay-card]").forEach((c) => c.classList.remove("active"));
        r.closest("[data-pay-card]")?.classList.add("active");
      });
    });
  }

  // Copy VA number
  const copyVaBtn = document.getElementById("copyVaBtn");
  if (copyVaBtn) {
    copyVaBtn.addEventListener("click", () => {
      const code = copyVaBtn.dataset.copy;
      navigator.clipboard?.writeText(code).catch(() => {});
      window.showToast("Nomor Virtual Account disalin.");
    });
  }

  // Star rating picker
  const starPicker = document.getElementById("starPicker");
  if (starPicker) {
    const ratingText = document.getElementById("ratingLabel");
    const labels = ["", "1 / 5 Kurang Puas", "2 / 5 Cukup", "3 / 5 Baik", "4 / 5 Puas", "5 / 5 Sangat Puas"];
    starPicker.querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        const val = Number(btn.dataset.star);
        starPicker.querySelectorAll("button").forEach((b) => {
          b.classList.toggle("active", Number(b.dataset.star) <= val);
        });
        if (ratingText) ratingText.textContent = labels[val];
      });
    });
  }

  document.querySelectorAll(".feedback-chip").forEach((chip) => {
    chip.addEventListener("click", () => chip.classList.toggle("active"));
  });

  // Auth tabs & password visibility
  const authTabs = document.querySelectorAll(".auth-tab");
  if (authTabs.length) {
    authTabs.forEach((tab) => {
      tab.addEventListener("click", () => {
        const mode = tab.dataset.authTab;
        authTabs.forEach((t) => t.classList.toggle("active", t.dataset.authTab === mode));
        document.getElementById("loginFormBox").style.display = mode === "login" ? "block" : "none";
        document.getElementById("registerFormBox").style.display = mode === "register" ? "block" : "none";
      });
    });
  }

  document.querySelectorAll("[data-toggle-pw]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = document.getElementById(btn.dataset.togglePw);
      if (!target) return;
      target.type = target.type === "password" ? "text" : "password";
    });
  });

  // Filter pill groups (Account Orders, Admin Products/Orders/Reviews/Users)
  document.querySelectorAll("[data-filter-group]").forEach((group) => {
    const targetId = group.dataset.filterGroup;
    const container = document.getElementById(targetId);
    if (!container) return;

    group.addEventListener("click", (e) => {
      const pill = e.target.closest(".filter-pill");
      if (!pill) return;
      const val = pill.dataset.filter;
      group.querySelectorAll(".filter-pill").forEach((p) => p.classList.remove("active"));
      pill.classList.add("active");
      container.querySelectorAll("[data-filter-item]").forEach((item) => {
        const keys = (item.dataset.filterItem || "").split(",");
        item.style.display = val === "all" || keys.includes(val) ? "" : "none";
      });
    });
  });

  // Admin topbar live search filtering tables/cards
  const adminSearch = document.getElementById("adminGlobalSearch");
  if (adminSearch) {
    adminSearch.addEventListener("input", () => {
      const q = adminSearch.value.toLowerCase().trim();
      document.querySelectorAll("[data-searchable]").forEach((el) => {
        el.style.display = el.textContent.toLowerCase().includes(q) ? "" : "none";
      });
    });
  }

  // Modal helpers
  document.querySelectorAll("[data-open-modal]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const modal = document.getElementById(btn.dataset.openModal);
      if (modal) modal.classList.add("open");
    });
  });
  document.querySelectorAll("[data-close-modal]").forEach((btn) => {
    btn.addEventListener("click", () => {
      btn.closest(".modal-backdrop")?.classList.remove("open");
    });
  });
  document.querySelectorAll(".modal-backdrop").forEach((m) => {
    m.addEventListener("click", (e) => {
      if (e.target === m) m.classList.remove("open");
    });
  });

  // Newsletter form & demo forms
  document.querySelectorAll("[data-toast-submit]").forEach((form) => {
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      window.showToast(form.dataset.toastSubmit || "Data berhasil disimpan.");
      if (form.dataset.resetOnSubmit === "true") form.reset();
    });
  });

  // Admin CSV Download
  const csvBtn = document.getElementById("downloadCsvBtn");
  if (csvBtn) {
    csvBtn.addEventListener("click", () => {
      const csv = [
        "ID Transaksi,Tanggal,Pelanggan,Metode,Nominal",
        "#TRX-8891,24 Des 2026,Raka Pratama,Transfer BCA,1199000",
        "#TRX-8890,24 Des 2026,Nadia Kusuma,QRIS,1299000",
        "#TRX-8889,23 Des 2026,Dimas Wijaya,Kartu Kredit,2499000",
      ].join("\n");
      const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "laporan-transaksi-rkswatch.csv";
      a.click();
      URL.revokeObjectURL(url);
      window.showToast("Laporan CSV berhasil diunduh.");
    });
  }

  // Admin review reply submission
  document.querySelectorAll(".reply-form").forEach((form) => {
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const input = form.querySelector("input");
      const msg = input.value.trim();
      if (!msg) return;
      const box = document.createElement("div");
      box.className = "review-reply-box";
      box.innerHTML = `<strong>Balasan Admin RKSWATCH</strong>${msg.replace(/</g, "&lt;")}`;
      form.replaceWith(box);
      window.showToast("Balasan ulasan berhasil dikirim.");
    });
  });

  // Admin product modal: photo upload with preview, drag-drop, & live table update
  const adminProductForm = document.getElementById("adminProductForm");
  const adminProductsTable = document.getElementById("adminProductsTable");
  if (adminProductForm && adminProductsTable) {
    const modal = document.getElementById("addProductModal");
    const modalTitle = document.getElementById("productModalTitle");
    const uploadZone = document.getElementById("prodUploadZone");
    const photoInput = document.getElementById("prodPhotoInput");
    const previewGrid = document.getElementById("prodPhotoPreview");
    const nameInput = document.getElementById("prodNameInput");
    const skuInput = document.getElementById("prodSkuInput");
    const catInput = document.getElementById("prodCategoryInput");
    const priceInput = document.getElementById("prodPriceInput");
    const stockInput = document.getElementById("prodStockInput");
    const openAddBtn = document.getElementById("openAddProductBtn");

    let uploadedPhotos = [];
    let editingRow = null;
    const ALLOWED_TYPES = ["image/png", "image/jpeg", "image/webp"];
    const MAX_BYTES = 5 * 1024 * 1024;

    const renderPhotoPreviews = () => {
      if (!previewGrid) return;
      previewGrid.innerHTML = "";
      if (!uploadedPhotos.length) {
        previewGrid.hidden = true;
        return;
      }
      previewGrid.hidden = false;
      uploadedPhotos.forEach((url, idx) => {
        const item = document.createElement("div");
        item.className = "upload-preview-item";

        const img = document.createElement("img");
        img.src = url;
        img.alt = `Preview foto ${idx + 1}`;
        item.appendChild(img);

        if (idx === 0) {
          const badge = document.createElement("span");
          badge.className = "upload-preview-badge";
          badge.textContent = "Utama";
          item.appendChild(badge);
        }

        const rm = document.createElement("button");
        rm.type = "button";
        rm.className = "upload-preview-remove";
        rm.setAttribute("aria-label", `Hapus foto ${idx + 1}`);
        rm.textContent = "×";
        rm.addEventListener("click", (e) => {
          e.stopPropagation();
          uploadedPhotos.splice(idx, 1);
          renderPhotoPreviews();
        });
        item.appendChild(rm);

        previewGrid.appendChild(item);
      });
    };

    const handleFiles = (fileList) => {
      const files = Array.from(fileList || []);
      let added = 0;
      files.forEach((file) => {
        if (!ALLOWED_TYPES.includes(file.type)) {
          window.showToast(`Format ${file.name} tidak didukung. Gunakan PNG, JPG, atau WEBP.`);
          return;
        }
        if (file.size > MAX_BYTES) {
          window.showToast(`Ukuran ${file.name} melebihi batas 5 MB.`);
          return;
        }
        const reader = new FileReader();
        reader.onload = (ev) => {
          uploadedPhotos.push(ev.target.result);
          renderPhotoPreviews();
        };
        reader.readAsDataURL(file);
        added += 1;
      });
      if (added > 0 && photoInput) photoInput.value = "";
    };

    if (uploadZone && photoInput) {
      uploadZone.addEventListener("click", () => photoInput.click());
      uploadZone.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          photoInput.click();
        }
      });
      photoInput.addEventListener("change", () => handleFiles(photoInput.files));
      ["dragenter", "dragover"].forEach((evt) => {
        uploadZone.addEventListener(evt, (e) => {
          e.preventDefault();
          uploadZone.classList.add("is-dragover");
        });
      });
      ["dragleave", "drop"].forEach((evt) => {
        uploadZone.addEventListener(evt, (e) => {
          e.preventDefault();
          uploadZone.classList.remove("is-dragover");
        });
      });
      uploadZone.addEventListener("drop", (e) => {
        handleFiles(e.dataTransfer?.files);
      });
    }

    const resetModalForAdd = () => {
      editingRow = null;
      adminProductForm.reset();
      uploadedPhotos = [];
      renderPhotoPreviews();
      if (modalTitle) modalTitle.textContent = "Tambah Produk";
    };

    if (openAddBtn) {
      openAddBtn.addEventListener("click", resetModalForAdd);
    }

    adminProductsTable.addEventListener("click", (e) => {
      const editBtn = e.target.closest(".admin-edit-product-btn");
      if (!editBtn) return;
      const row = editBtn.closest("tr");
      if (!row) return;
      editingRow = row;
      if (modalTitle) modalTitle.textContent = "Edit Produk";
      nameInput.value = row.dataset.prodName || "";
      skuInput.value = row.dataset.prodSku || "";
      catInput.value = row.dataset.prodCategory || "Smartwatch Harian";
      const numericPrice = (row.dataset.prodPrice || "").replace(/[^\d]/g, "");
      priceInput.value = numericPrice;
      stockInput.value = row.dataset.prodStock || "0";
      uploadedPhotos = row.dataset.prodImage ? [row.dataset.prodImage] : [];
      renderPhotoPreviews();
      if (modal) modal.classList.add("open");
    });

    const formatRp = (val) => `Rp ${Number(val || 0).toLocaleString("id-ID")}`;
    const escapeHtml = (str) =>
      String(str || "").replace(/[&<>"']/g, (ch) =>
        ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch])
      );

    adminProductForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const name = nameInput.value.trim();
      const sku = skuInput.value.trim();
      const category = catInput.value;
      const priceNum = Number(priceInput.value || 0);
      const stockNum = Number(stockInput.value || 0);
      const priceFmt = formatRp(priceNum);
      const tone = stockNum <= 2 ? "red" : stockNum <= 5 ? "amber" : "green";
      const imgSrc =
        uploadedPhotos[0] ||
        editingRow?.dataset.prodImage ||
        "/static/images/smartwatch-harian/silver-mist/front.jpg";

      const rowHtml = `
        <td>
          <div class="table-prod-cell">
            <img class="table-thumb" src="${escapeHtml(imgSrc)}" alt="${escapeHtml(name)}">
            <div>
              <strong>${escapeHtml(name)}</strong>
              <span>SKU: ${escapeHtml(sku)}</span>
            </div>
          </div>
        </td>
        <td style="color:var(--text-secondary);">${escapeHtml(category)}</td>
        <td><strong>${escapeHtml(priceFmt)}</strong></td>
        <td><span class="pill-badge ${tone}">${stockNum} unit</span></td>
        <td style="text-align:right;white-space:nowrap;">
          <button type="button" class="btn btn-outline btn-sm admin-edit-product-btn" style="margin-right:6px;">Edit</button>
          <button type="button" class="btn btn-outline btn-sm" style="color:var(--danger);" onclick="this.closest('tr').remove(); showToast('Produk dihapus (demo frontend).');">Hapus</button>
        </td>`;

      if (editingRow) {
        editingRow.innerHTML = rowHtml;
        editingRow.dataset.filterItem = category;
        editingRow.dataset.prodName = name;
        editingRow.dataset.prodSku = sku;
        editingRow.dataset.prodCategory = category;
        editingRow.dataset.prodPrice = priceFmt;
        editingRow.dataset.prodStock = String(stockNum);
        editingRow.dataset.prodImage = imgSrc;
        window.showToast("Produk berhasil diperbarui (demo frontend).");
      } else {
        const tr = document.createElement("tr");
        tr.dataset.filterItem = category;
        tr.dataset.searchable = "";
        tr.dataset.prodName = name;
        tr.dataset.prodSku = sku;
        tr.dataset.prodCategory = category;
        tr.dataset.prodPrice = priceFmt;
        tr.dataset.prodStock = String(stockNum);
        tr.dataset.prodImage = imgSrc;
        tr.innerHTML = rowHtml;
        adminProductsTable.prepend(tr);
        window.showToast(`Produk "${name}" ditambahkan (demo frontend).`);
      }

      if (modal) modal.classList.remove("open");
      resetModalForAdd();
    });
  }

  // Admin settings: live avatar photo preview
  const adminAvatarBtn = document.getElementById("adminAvatarBtn");
  const adminAvatarInput = document.getElementById("adminAvatarInput");
  const adminAvatarPreview = document.getElementById("adminAvatarPreview");
  if (adminAvatarBtn && adminAvatarInput && adminAvatarPreview) {
    adminAvatarBtn.addEventListener("click", () => adminAvatarInput.click());
    adminAvatarInput.addEventListener("change", () => {
      const file = adminAvatarInput.files?.[0];
      if (!file) return;
      if (!["image/png", "image/jpeg", "image/webp"].includes(file.type)) {
        window.showToast("Format tidak didukung. Gunakan JPG, PNG, atau WEBP.");
        return;
      }
      if (file.size > 2 * 1024 * 1024) {
        window.showToast("Ukuran foto maksimal 2 MB.");
        return;
      }
      const reader = new FileReader();
      reader.onload = (ev) => {
        adminAvatarPreview.innerHTML = "";
        const img = document.createElement("img");
        img.src = ev.target.result;
        img.alt = "Foto Profil Admin";
        adminAvatarPreview.appendChild(img);
        window.showToast("Foto profil diperbarui (demo frontend).");
      };
      reader.readAsDataURL(file);
      adminAvatarInput.value = "";
    });
  }

  // Customer profile: live avatar upload preview (updates card & sidebar)
  const customerAvatarBtn = document.getElementById("customerAvatarBtn");
  const customerAvatarInput = document.getElementById("customerAvatarInput");
  const customerAvatarPreview = document.getElementById("customerAvatarPreview");
  if (customerAvatarBtn && customerAvatarInput && customerAvatarPreview) {
    customerAvatarBtn.addEventListener("click", () => customerAvatarInput.click());
    customerAvatarInput.addEventListener("change", () => {
      const file = customerAvatarInput.files?.[0];
      if (!file) return;
      if (!["image/png", "image/jpeg", "image/webp"].includes(file.type)) {
        window.showToast("Format tidak didukung. Gunakan JPG, PNG, atau WEBP.");
        return;
      }
      if (file.size > 2 * 1024 * 1024) {
        window.showToast("Ukuran foto avatar maksimal 2 MB.");
        return;
      }
      const reader = new FileReader();
      reader.onload = (ev) => {
        const applyImg = (el) => {
          if (!el) return;
          el.style.overflow = "hidden";
          el.innerHTML = "";
          const img = document.createElement("img");
          img.src = ev.target.result;
          img.alt = "Foto Profil Pelanggan";
          img.style.width = "100%";
          img.style.height = "100%";
          img.style.objectFit = "cover";
          el.appendChild(img);
        };
        applyImg(customerAvatarPreview);
        applyImg(document.querySelector(".account-user-card .avatar-circle"));
        window.showToast("Foto avatar berhasil diperbarui (demo frontend).");
      };
      reader.readAsDataURL(file);
      customerAvatarInput.value = "";
    });
  }

  // Customer order confirmation: payment proof upload
  const paymentProofForm = document.getElementById("paymentProofForm");
  const proofUploadZone = document.getElementById("proofUploadZone");
  const proofFileInput = document.getElementById("proofFileInput");
  const proofFilePreview = document.getElementById("proofFilePreview");
  if (paymentProofForm && proofUploadZone && proofFileInput && proofFilePreview) {
    let selectedProof = null;
    const PROOF_TYPES = ["image/png", "image/jpeg", "image/webp", "application/pdf"];
    const PROOF_MAX = 5 * 1024 * 1024;

    const renderProofPreview = () => {
      proofFilePreview.innerHTML = "";
      if (!selectedProof) {
        proofFilePreview.hidden = true;
        return;
      }
      proofFilePreview.hidden = false;
      if (selectedProof.dataUrl) {
        const img = document.createElement("img");
        img.src = selectedProof.dataUrl;
        img.alt = "Preview bukti transfer";
        proofFilePreview.appendChild(img);
      } else {
        const iconBox = document.createElement("span");
        iconBox.className = "option-icon-box";
        iconBox.style.width = "48px";
        iconBox.style.height = "48px";
        iconBox.textContent = "PDF";
        iconBox.style.fontSize = "11px";
        iconBox.style.fontWeight = "800";
        proofFilePreview.appendChild(iconBox);
      }
      const meta = document.createElement("div");
      meta.className = "proof-file-meta";
      const nm = document.createElement("strong");
      nm.textContent = selectedProof.name;
      const sz = document.createElement("span");
      sz.textContent = `${Math.max(1, Math.round(selectedProof.size / 1024))} KB`;
      meta.appendChild(nm);
      meta.appendChild(sz);
      proofFilePreview.appendChild(meta);

      const rm = document.createElement("button");
      rm.type = "button";
      rm.className = "btn btn-outline btn-sm";
      rm.textContent = "Hapus";
      rm.addEventListener("click", () => {
        selectedProof = null;
        proofFileInput.value = "";
        renderProofPreview();
      });
      proofFilePreview.appendChild(rm);
    };

    const handleProofFile = (file) => {
      if (!file) return;
      if (!PROOF_TYPES.includes(file.type)) {
        window.showToast("Format tidak didukung. Gunakan JPG, PNG, WEBP, atau PDF.");
        return;
      }
      if (file.size > PROOF_MAX) {
        window.showToast("Ukuran file bukti bayar maksimal 5 MB.");
        return;
      }
      if (file.type === "application/pdf") {
        selectedProof = { name: file.name, size: file.size, dataUrl: null };
        renderProofPreview();
        return;
      }
      const reader = new FileReader();
      reader.onload = (ev) => {
        selectedProof = { name: file.name, size: file.size, dataUrl: ev.target.result };
        renderProofPreview();
      };
      reader.readAsDataURL(file);
    };

    proofUploadZone.addEventListener("click", () => proofFileInput.click());
    proofUploadZone.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        proofFileInput.click();
      }
    });
    proofFileInput.addEventListener("change", () => handleProofFile(proofFileInput.files?.[0]));
    ["dragenter", "dragover"].forEach((evt) => {
      proofUploadZone.addEventListener(evt, (e) => {
        e.preventDefault();
        proofUploadZone.classList.add("is-dragover");
      });
    });
    ["dragleave", "drop"].forEach((evt) => {
      proofUploadZone.addEventListener(evt, (e) => {
        e.preventDefault();
        proofUploadZone.classList.remove("is-dragover");
      });
    });
    proofUploadZone.addEventListener("drop", (e) => {
      handleProofFile(e.dataTransfer?.files?.[0]);
    });

    paymentProofForm.addEventListener("submit", (e) => {
      e.preventDefault();
      if (!selectedProof) {
        window.showToast("Pilih file bukti pembayaran terlebih dahulu.");
        return;
      }
      const badge = document.getElementById("orderStatusBadge");
      if (badge) {
        badge.textContent = "Menunggu Verifikasi";
        badge.className = "pill-badge blue";
      }
      window.showToast("Bukti pembayaran terkirim! Menunggu verifikasi admin (demo frontend).");
    });
  }

  // PDP: interactive product review form
  const pdpReviewForm = document.getElementById("pdpReviewForm");
  const pdpStarPicker = document.getElementById("pdpStarPicker");
  if (pdpReviewForm && pdpStarPicker) {
    let selectedStar = 5;
    const ratingLbl = document.getElementById("pdpRatingLabel");
    const tabBtn = document.getElementById("pdpReviewsTabBtn");
    const list = document.getElementById("pdpReviewsList");
    const labels = ["", "1 / 5 Kurang Puas", "2 / 5 Cukup", "3 / 5 Baik", "4 / 5 Puas", "5 / 5 Sangat Puas"];
    let count = Number(pdpReviewForm.dataset.reviewCount || 0);

    pdpStarPicker.querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        selectedStar = Number(btn.dataset.star);
        pdpStarPicker.querySelectorAll("button").forEach((b) => {
          b.classList.toggle("active", Number(b.dataset.star) <= selectedStar);
        });
        if (ratingLbl) ratingLbl.textContent = labels[selectedStar];
      });
    });

    pdpReviewForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const nameVal = (document.getElementById("pdpReviewName")?.value || "").trim() || "Pelanggan RKSWATCH";
      const textVal = (document.getElementById("pdpReviewText")?.value || "").trim();
      if (!textVal) return;

      const box = document.createElement("div");
      box.className = "review-reply-box";
      box.style.marginTop = "0";
      const safeName = nameVal.replace(/</g, "&lt;").replace(/>/g, "&gt;");
      const safeText = textVal.replace(/</g, "&lt;").replace(/>/g, "&gt;");
      box.innerHTML = `<strong>${safeName} · ${selectedStar}.0 ★ · Ulasan Baru</strong>${safeText}`;
      if (list) {
        const first = list.firstElementChild;
        if (first) first.style.marginTop = "";
        list.prepend(box);
      }
      count += 1;
      if (tabBtn) tabBtn.textContent = `Ulasan (${count})`;
      pdpReviewForm.reset();
      selectedStar = 5;
      pdpStarPicker.querySelectorAll("button").forEach((b) => b.classList.add("active"));
      if (ratingLbl) ratingLbl.textContent = labels[5];
      window.showToast("Terima kasih! Ulasan Anda berhasil ditambahkan (demo frontend).");
    });
  }

  // Admin orders: payment proof modal & approve/reject
  const verifyModal = document.getElementById("verifyPaymentModal");
  const adminOrdersTable = document.getElementById("adminOrdersTable");
  if (verifyModal && adminOrdersTable) {
    let activeOrderRow = null;
    const noteInput = document.getElementById("vpAdminNote");
    const approveBtn = document.getElementById("vpApproveBtn");
    const rejectBtn = document.getElementById("vpRejectBtn");

    adminOrdersTable.addEventListener("click", (e) => {
      const btn = e.target.closest(".admin-verify-order-btn");
      if (!btn) return;
      const row = btn.closest("tr");
      if (!row) return;
      activeOrderRow = row;
      document.getElementById("vpOrderId").textContent = row.dataset.orderId || "";
      document.getElementById("vpOrderCustomer").textContent = row.dataset.orderCustomer || "";
      document.getElementById("vpOrderProduct").textContent = row.dataset.orderProduct || "";
      document.getElementById("vpOrderTotal").textContent = row.dataset.orderTotal || "";
      document.getElementById("vpProofSender").textContent = row.dataset.orderCustomer || "";
      document.getElementById("vpProofDate").textContent = row.dataset.orderDate || "";
      document.getElementById("vpProofAmount").textContent = row.dataset.orderTotal || "";
      if (noteInput) noteInput.value = "";
      verifyModal.classList.add("open");
    });

    const resolveOrder = (approved) => {
      if (!activeOrderRow) return;
      const badge = activeOrderRow.querySelector("[data-order-badge]");
      const actionBtn = activeOrderRow.querySelector(".admin-verify-order-btn");
      if (approved) {
        if (badge) {
          badge.textContent = "Perlu Dikirim";
          badge.className = "pill-badge amber";
        }
        activeOrderRow.dataset.filterItem = "dikirim_segera";
        if (actionBtn) {
          actionBtn.textContent = "Input Resi";
          actionBtn.className = "btn btn-outline btn-sm";
        }
        window.showToast(`Pembayaran ${activeOrderRow.dataset.orderId} disetujui (demo frontend).`);
      } else {
        if (badge) {
          badge.textContent = "Ditolak";
          badge.className = "pill-badge red";
        }
        activeOrderRow.dataset.filterItem = "belum_bayar";
        if (actionBtn) {
          actionBtn.textContent = "Lihat Bukti";
          actionBtn.className = "btn btn-outline btn-sm";
        }
        window.showToast(`Pembayaran ${activeOrderRow.dataset.orderId} ditolak (demo frontend).`);
      }
      verifyModal.classList.remove("open");
      activeOrderRow = null;
    };

    if (approveBtn) approveBtn.addEventListener("click", () => resolveOrder(true));
    if (rejectBtn) rejectBtn.addEventListener("click", () => resolveOrder(false));
  }

  // Admin users: add, edit, deactivate, and delete accounts
  const adminUsersTable = document.getElementById("adminUsersTable");
  const addUserForm = document.getElementById("adminAddUserForm");
  const editUserForm = document.getElementById("adminEditUserForm");
  const editUserModal = document.getElementById("editUserModal");
  if (adminUsersTable && addUserForm && editUserForm && editUserModal) {
    let activeUserRow = null;
    const esc = (s) =>
      String(s || "").replace(/[&<>"']/g, (ch) =>
        ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch])
      );
    const getInitials = (name) =>
      name
        .split(/\s+/)
        .filter(Boolean)
        .slice(0, 2)
        .map((w) => w[0].toUpperCase())
        .join("") || "US";

    const renderUserRowHtml = (name, email, role, status, initials, joined) => `
      <td>
        <div class="table-prod-cell">
          <div class="avatar-circle" style="width:36px;height:36px;font-size:12px;${role === "Admin" ? "" : "background:var(--bg-muted);color:var(--text-primary);"}">${esc(initials)}</div>
          <div>
            <strong>${esc(name)}</strong>
            <span>${esc(email)}</span>
          </div>
        </div>
      </td>
      <td style="${role === "Admin" ? "color:var(--accent-blue);font-weight:700;" : ""}">${esc(role)}</td>
      <td><span class="pill-badge ${status === "Aktif" ? "green" : "red"}">${esc(status)}</span></td>
      <td style="color:var(--text-muted);">${esc(joined)}</td>
      <td style="text-align:right;">
        <button type="button" class="btn btn-outline btn-sm admin-edit-user-btn">Kelola</button>
      </td>`;

    addUserForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const name = document.getElementById("addUserName").value.trim();
      const email = document.getElementById("addUserEmail").value.trim();
      const role = document.getElementById("addUserRole").value;
      const initials = getInitials(name);
      const joined = "29 Des 2026";
      const tr = document.createElement("tr");
      tr.dataset.filterItem = role;
      tr.dataset.searchable = "";
      tr.dataset.userName = name;
      tr.dataset.userEmail = email;
      tr.dataset.userRole = role;
      tr.dataset.userStatus = "Aktif";
      tr.dataset.userInitials = initials;
      tr.dataset.userJoined = joined;
      tr.innerHTML = renderUserRowHtml(name, email, role, "Aktif", initials, joined);
      adminUsersTable.prepend(tr);
      document.getElementById("addUserModal")?.classList.remove("open");
      addUserForm.reset();
      window.showToast(`Pengguna "${name}" ditambahkan (demo frontend).`);
    });

    adminUsersTable.addEventListener("click", (e) => {
      const btn = e.target.closest(".admin-edit-user-btn");
      if (!btn) return;
      const row = btn.closest("tr");
      if (!row) return;
      activeUserRow = row;
      document.getElementById("editUserName").value = row.dataset.userName || "";
      document.getElementById("editUserEmail").value = row.dataset.userEmail || "";
      document.getElementById("editUserRole").value = row.dataset.userRole || "Pelanggan";
      document.getElementById("editUserStatus").value = row.dataset.userStatus || "Aktif";
      editUserModal.classList.add("open");
    });

    editUserForm.addEventListener("submit", (e) => {
      e.preventDefault();
      if (!activeUserRow) return;
      const name = document.getElementById("editUserName").value.trim();
      const email = document.getElementById("editUserEmail").value.trim();
      const role = document.getElementById("editUserRole").value;
      const status = document.getElementById("editUserStatus").value;
      const initials = getInitials(name);
      const joined = activeUserRow.dataset.userJoined || "-";
      activeUserRow.dataset.filterItem = role;
      activeUserRow.dataset.userName = name;
      activeUserRow.dataset.userEmail = email;
      activeUserRow.dataset.userRole = role;
      activeUserRow.dataset.userStatus = status;
      activeUserRow.dataset.userInitials = initials;
      activeUserRow.innerHTML = renderUserRowHtml(name, email, role, status, initials, joined);
      editUserModal.classList.remove("open");
      activeUserRow = null;
      window.showToast(`Akun "${name}" berhasil diperbarui (demo frontend).`);
    });

    const delUserBtn = document.getElementById("deleteUserBtn");
    if (delUserBtn) {
      delUserBtn.addEventListener("click", () => {
        if (!activeUserRow) return;
        const name = activeUserRow.dataset.userName || "pengguna";
        activeUserRow.remove();
        editUserModal.classList.remove("open");
        activeUserRow = null;
        window.showToast(`Akun "${name}" dihapus (demo frontend).`);
      });
    }
  }
});
